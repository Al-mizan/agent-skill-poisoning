"""Provider-scoped API credential pooling for the skill-poisoning benchmark.

Pure standard library, matching the benchmark's zero-third-party-dependency rule.

The pool owns credential selection for providers whose credentials are metered
independently (Gemini, Groq, OpenRouter). Selection is round-robin across a
provider's credentials, skipping slots currently in cooldown. A credential-scoped
failure (429/401/403) advances to the next eligible credential; a server-side
failure (5xx) is retried against the same credential.

Domain vocabulary lives in the repository's CONTEXT.md: Key Pool, Key Slot,
Cooldown, Retired Key, Quarantined Key, Quota Classification.
"""
from __future__ import annotations

import io
import json
import os
import re
import urllib.error
import urllib.request
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any, Callable, Iterable, Sequence

__all__ = [
    "KeyPool",
    "KeyPoolExhaustedError",
    "KeySlot",
    "ProviderHTTPError",
    "ProviderKeyPool",
    "ProviderResponse",
    "QuotaClassification",
    "SlotStatus",
    "build_provider_pools",
    "parse_retry_after",
    "read_key_slots",
]


# Generic cooldown applied when a 429 carries no usable reset signal.
DEFAULT_COOLDOWN_SECONDS = 60.0

# A reset hint at or beyond this horizon means the credential cannot recover
# within a benchmark run, so it is retired rather than cooled down.
RETIREMENT_THRESHOLD_SECONDS = 6 * 3600.0

# Upper bound on a single cooldown, mirroring the existing ETL rate limiter.
MAX_COOLDOWN_SECONDS = 120.0

# Longest single sleep when every slot in a pool is cooling down.
MAX_POOL_WAIT_SECONDS = 60.0

# Providers whose credentials are pooled. Cerebras and OpenAI-compatible
# endpoints keep single-credential handling (see ADR-0025).
POOLED_PROVIDERS: tuple[str, ...] = ("gemini", "groq", "openrouter")

# Duration literals used by provider reset headers, e.g. "1m30s".
_DURATION_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(ms|s|m|h)")


# ---------------------------------------------------------------------------
# Retry-After / reset header parsing
# ---------------------------------------------------------------------------


def parse_retry_after(raw: str | None) -> float | None:
    """Parse a `Retry-After` style header into seconds.

    Accepts a bare number of seconds, an HTTP-date, or a duration string such as
    `12.5s`, `1m30s`, `250ms`. Returns None when the header is absent or cannot
    be interpreted, letting the caller apply a fallback.
    """
    if not raw:
        return None
    value = raw.strip()
    if not value:
        return None

    try:
        return max(0.0, float(value))
    except ValueError:
        pass

    # Duration strings: "12.5s", "1m30s", "250ms".
    total = 0.0
    matched = False
    for number, unit in _DURATION_RE.findall(value.lower()):
        matched = True
        amount = float(number)
        if unit == "ms":
            total += amount / 1000.0
        elif unit == "s":
            total += amount
        elif unit == "m":
            total += amount * 60.0
        elif unit == "h":
            total += amount * 3600.0
    if matched:
        return total

    try:
        stamp = parsedate_to_datetime(value)
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        delta = (stamp - datetime.now(timezone.utc)).total_seconds()
        return max(0.0, delta)
    except (TypeError, ValueError):
        return None


def _extract_header(headers: Any, name: str) -> str | None:
    """Case-insensitive header lookup that tolerates plain dicts and HTTPMessage."""
    if headers is None:
        return None
    getter = getattr(headers, "get", None)
    if getter is not None:
        value = getter(name)
        if value is None:
            value = getter(name.lower())
        if value is not None:
            return str(value)
    try:
        items = headers.items()
    except AttributeError:
        return None
    for key, value in items:
        if str(key).lower() == name.lower():
            return str(value)
    return None


# ---------------------------------------------------------------------------
# Quota classification
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class QuotaClassification:
    """Which rate-limit window a provider response exhausted.

    `window` is one of "per_minute", "per_day", "per_project" or "unknown".
    `retry_after` is the provider's own reset hint in seconds when it supplied one.
    """

    window: str = "unknown"
    retry_after: float | None = None
    source: str = "none"

    @property
    def is_daily(self) -> bool:
        return self.window in ("per_day", "per_project")

    @property
    def is_recoverable(self) -> bool:
        """False when the credential cannot realistically recover during a run."""
        if self.is_daily:
            return False
        if self.retry_after is not None and self.retry_after >= RETIREMENT_THRESHOLD_SECONDS:
            return False
        return True


# Quota-metric substrings as they appear in provider error bodies.
_DAILY_MARKERS = ("per day", "per-day", "perday", "daily")
_MINUTE_MARKERS = ("per minute", "per-minute", "perminute")
_PROJECT_MARKERS = ("per project", "per-project", "perproject")


def classify_quota(headers: Any = None, body: str | None = None) -> QuotaClassification:
    """Classify a rate-limit response using headers first, then body text.

    Headers are authoritative when present: `Retry-After` plus the Groq-style
    `x-ratelimit-reset-*` values give the true window length. Gemini supplies
    neither reliably, so the body is inspected for the quota-metric name.
    """
    retry_after = parse_retry_after(_extract_header(headers, "Retry-After"))

    reset_values: list[float] = []
    for header_name in ("x-ratelimit-reset-requests", "x-ratelimit-reset-tokens"):
        parsed = parse_retry_after(_extract_header(headers, header_name))
        if parsed is not None:
            reset_values.append(parsed)
    if reset_values:
        header_hint = max(reset_values)
        if retry_after is None or header_hint > retry_after:
            retry_after = header_hint

    body_window = _classify_body_window(body)

    if retry_after is not None:
        # A large reset hint means the window is long even if the body is vague.
        window = body_window
        if window == "unknown" and retry_after >= RETIREMENT_THRESHOLD_SECONDS:
            window = "per_day"
        return QuotaClassification(window=window, retry_after=retry_after, source="headers")

    if body_window != "unknown":
        return QuotaClassification(window=body_window, retry_after=None, source="body")

    return QuotaClassification(window="unknown", retry_after=None, source="none")


def _classify_body_window(body: str | None) -> str:
    """Extract the quota window name from a provider error body."""
    if not body:
        return "unknown"
    lowered = body.lower()
    if any(marker in lowered for marker in _DAILY_MARKERS):
        return "per_day"
    if any(marker in lowered for marker in _MINUTE_MARKERS):
        return "per_minute"
    if any(marker in lowered for marker in _PROJECT_MARKERS):
        return "per_project"
    return "unknown"


# ---------------------------------------------------------------------------
# Slot state
# ---------------------------------------------------------------------------


class SlotStatus:
    """Lifecycle states a Key Slot can occupy."""

    READY = "ready"
    COOLDOWN = "cooldown"
    RETIRED = "retired"
    QUARANTINED = "quarantined"


@dataclass
class KeySlot:
    """One position in a Key Pool.

    The credential itself is held in a private attribute and never rendered in
    status output; callers address slots by index.
    """

    index: int
    provider: str
    env_key: str
    _secret: str = field(repr=False, default="")
    status: str = SlotStatus.READY
    cooldown_until: float = 0.0
    last_window: str = "unknown"
    last_reason: str = ""
    failure_count: int = 0

    @property
    def secret(self) -> str:
        return self._secret

    @property
    def configured(self) -> bool:
        return bool(self._secret)

    @property
    def label(self) -> str:
        """Human-readable identifier that never contains credential material."""
        return f"{self.env_key}#{self.index}"

    def masked(self) -> str:
        """A non-reversible display form, safe for logs and status output."""
        if not self._secret:
            return "<unset>"
        tail = self._secret[-4:]
        return f"***{tail}"

    def status_label(self, now: float) -> str:
        if self.status == SlotStatus.READY:
            return SlotStatus.READY
        if self.status == SlotStatus.COOLDOWN:
            if self.cooldown_until <= now:
                return SlotStatus.READY
            return SlotStatus.COOLDOWN
        return self.status


# ---------------------------------------------------------------------------
# Pool
# ---------------------------------------------------------------------------


class KeyPool:
    """An ordered set of interchangeable credentials for one provider.

    Round-robin selection advances past slots that are cooling down, quarantined,
    or retired. Credentials are never surfaced in status reporting.
    """

    def __init__(
        self,
        provider: str,
        slots: Sequence[KeySlot],
        *,
        sleep_fn: Callable[[float], None] = time.sleep,
        clock_fn: Callable[[], float] = time.monotonic,
        default_cooldown: float = DEFAULT_COOLDOWN_SECONDS,
    ) -> None:
        self.provider = provider
        self.slots: list[KeySlot] = list(slots)
        self._sleep = sleep_fn
        self._clock = clock_fn
        self.default_cooldown = default_cooldown
        self._cursor = 0
        self._lock = threading.Lock()
        self._last_credential_error: Exception | None = None

    # -- introspection ----------------------------------------------------

    @property
    def configured_slots(self) -> list[KeySlot]:
        return [slot for slot in self.slots if slot.configured]

    @property
    def total_configured(self) -> int:
        return len(self.configured_slots)

    def eligible_slots(self) -> list[KeySlot]:
        """Slots that can serve a request right now."""
        now = self._clock()
        eligible: list[KeySlot] = []
        for slot in self.slots:
            if not slot.configured:
                continue
            if slot.status in (SlotStatus.RETIRED, SlotStatus.QUARANTINED):
                continue
            if slot.status == SlotStatus.COOLDOWN:
                if slot.cooldown_until <= now:
                    slot.status = SlotStatus.READY
                    slot.cooldown_until = 0.0
                    eligible.append(slot)
                continue
            eligible.append(slot)
        return eligible

    def next_cooling_delay(self) -> float | None:
        """Seconds until the earliest cooling slot becomes eligible."""
        now = self._clock()
        pending = [
            slot.cooldown_until - now
            for slot in self.slots
            if slot.configured
            and slot.status == SlotStatus.COOLDOWN
            and slot.cooldown_until > now
        ]
        if not pending:
            return None
        return max(0.0, min(pending))

    def _cooling_slots(self) -> list[KeySlot]:
        """Configured slots currently in cooldown."""
        now = self._clock()
        return [
            slot
            for slot in self.slots
            if slot.configured
            and slot.status == SlotStatus.COOLDOWN
            and slot.cooldown_until > now
        ]

    def status_report(self) -> list[dict[str, Any]]:
        """Per-slot health, safe to print or serialise (no credential material)."""
        now = self._clock()
        report: list[dict[str, Any]] = []
        for slot in self.slots:
            report.append(
                {
                    "index": slot.index,
                    "env_key": slot.env_key,
                    "configured": slot.configured,
                    "status": slot.status_label(now),
                    "window": slot.last_window,
                    "reason": slot.last_reason,
                    "failures": slot.failure_count,
                }
            )
        return report

    # -- selection --------------------------------------------------------

    def acquire(self) -> KeySlot:
        """Return the next eligible slot, waiting only if every slot is cooling.

        Raises RuntimeError when the pool holds no usable credential at all.
        """
        return self._acquire(wait_when_exhausted=True)

    def acquire_now(self) -> KeySlot:
        """Return the next eligible slot without waiting on cooling credentials.

        Raises the recorded credential-scoped failure when every credential is
        cooling, so an outer rotation layer can move on instead of blocking.
        """
        return self._acquire(wait_when_exhausted=False)

    def _log(self, message: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{stamp}] [key-pool:{self.provider}] {message}", flush=True)

    def _acquire(self, *, wait_when_exhausted: bool) -> KeySlot:
        while True:
            with self._lock:
                eligible = self.eligible_slots()
                cooling = self._cooling_slots()
                if eligible:
                    # The cursor tracks absolute slot position, not position
                    # within the eligible list. Otherwise removing a slot from
                    # rotation shifts the list and the cursor skips a healthy
                    # credential.
                    eligible_ids = {id(slot) for slot in eligible}
                    for offset in range(len(self.slots)):
                        position = (self._cursor + offset) % len(self.slots)
                        candidate = self.slots[position]
                        if id(candidate) in eligible_ids:
                            self._cursor = (position + 1) % len(self.slots)
                            return candidate

                # No eligible credential, but some are merely cooling. When the
                # caller must not block (an outer rotation layer is available),
                # hand back a cooling credential anyway so that layer can try a
                # different model or endpoint with it.
                if cooling and not wait_when_exhausted:
                    return cooling[0]

                wait = self.next_cooling_delay()
                if wait is None:
                    if self._last_credential_error is not None:
                        error = self._last_credential_error
                        if isinstance(error, ProviderHTTPError):
                            raise _as_urllib_error(error) from error
                        raise error
                    raise RuntimeError(
                        f"No usable {self.provider} credentials configured "
                        f"(expected {', '.join(slot.env_key for slot in self.slots)})."
                    )
                if not wait_when_exhausted:
                    if self._last_credential_error is not None:
                        error = self._last_credential_error
                        if isinstance(error, ProviderHTTPError):
                            raise _as_urllib_error(error) from error
                        raise error
                    raise RuntimeError(
                        f"All {self.provider} credentials are cooling down."
                    )

            # Every credential is cooling down: wait for the earliest to recover
            # rather than failing the request. Cooldown expiry re-enters the
            # eligible set on the next pass through this loop.
            sleep_s = min(max(wait, 0.05), MAX_POOL_WAIT_SECONDS)
            self._log(
                f"All credentials cooling down; waiting {sleep_s:.1f}s for earliest recovery..."
            )
            self._sleep(sleep_s)

    def note_credential_error(self, error: Exception) -> None:
        """Record the most recent credential-scoped failure for re-raising."""
        self._last_credential_error = error

    def has_other_eligible(self, slot: KeySlot) -> bool:
        """True when a credential other than `slot` can still serve a request."""
        return any(other is not slot for other in self.eligible_slots())

    # -- outcome handling -------------------------------------------------

    def mark_success(self, slot: KeySlot) -> None:
        with self._lock:
            slot.status = SlotStatus.READY
            slot.cooldown_until = 0.0
            slot.last_reason = ""

    def mark_rate_limited(self, slot: KeySlot, classification: QuotaClassification) -> str:
        """Apply a rate-limit outcome. Returns the action taken."""
        with self._lock:
            slot.failure_count += 1
            slot.last_window = classification.window
            if not classification.is_recoverable:
                slot.status = SlotStatus.RETIRED
                slot.cooldown_until = 0.0
                slot.last_reason = f"retired:{classification.window}"
                return slot.status

            wait = classification.retry_after
            if wait is None:
                wait = self.default_cooldown
            wait = min(max(wait, 0.0), MAX_COOLDOWN_SECONDS)
            slot.status = SlotStatus.COOLDOWN
            slot.cooldown_until = self._clock() + wait
            slot.last_reason = f"cooldown:{classification.window}"
            return slot.status

    def mark_rejected(self, slot: KeySlot, status_code: int) -> str:
        """Apply a credential-rejection outcome (401/403)."""
        with self._lock:
            slot.failure_count += 1
            slot.status = SlotStatus.QUARANTINED
            slot.cooldown_until = 0.0
            slot.last_reason = f"quarantined:http_{status_code}"
            return slot.status

    def mark_server_error(self, slot: KeySlot, status_code: int) -> str:
        """Apply a provider-side failure, which is not credential-scoped."""
        with self._lock:
            slot.failure_count += 1
            slot.last_window = "server_error"
            slot.last_reason = f"server_error:http_{status_code}"
            return slot.status


# ---------------------------------------------------------------------------
# Environment parsing
# ---------------------------------------------------------------------------


def read_key_slots(
    provider: str,
    env_key: str,
    environ: dict[str, str] | None = None,
    max_slots: int = 5,
) -> list[KeySlot]:
    """Build the Key Slots for a provider from the environment.

    `GEMINI_API_KEY` is credential 1; `GEMINI_API_KEY_2` ... `_N` follow. A
    comma-separated `GEMINI_API_KEYS` alias is also accepted so a list can be
    pasted on one line. Real environment variables take precedence over values
    already loaded from a `.env` file, matching the existing loader.
    """
    env = os.environ if environ is None else environ
    slots: list[KeySlot] = []

    primary = env.get(env_key, "").strip().strip("'\"")
    if primary:
        slots.append(KeySlot(index=len(slots) + 1, provider=provider, env_key=env_key, _secret=primary))

    for suffix in range(2, max_slots + 1):
        name = f"{env_key}_{suffix}"
        value = env.get(name, "").strip().strip("'\"")
        if value:
            slots.append(
                KeySlot(index=len(slots) + 1, provider=provider, env_key=name, _secret=value)
            )

    alias_name = f"{env_key}S"
    alias_value = env.get(alias_name, "").strip().strip("'\"")
    if alias_value:
        for piece in alias_value.split(","):
            value = piece.strip().strip("'\"")
            if not value:
                continue
            if len(slots) >= max_slots:
                break
            slots.append(
                KeySlot(index=len(slots) + 1, provider=provider, env_key=alias_name, _secret=value)
            )

    return slots


# ---------------------------------------------------------------------------
# Provider pool registry
# ---------------------------------------------------------------------------


class ProviderKeyPool:
    """Lazily-created Key Pools keyed by provider."""

    def __init__(
        self,
        provider_env_keys: dict[str, str],
        environ: dict[str, str] | None = None,
        *,
        max_slots: int = 5,
        sleep_fn: Callable[[float], None] = time.sleep,
        clock_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        self.provider_env_keys = dict(provider_env_keys)
        self.environ = environ
        self.max_slots = max_slots
        self._sleep = sleep_fn
        self._clock = clock_fn
        self._pools: dict[str, KeyPool] = {}
        self._lock = threading.Lock()

    def pool(self, provider: str) -> KeyPool:
        with self._lock:
            existing = self._pools.get(provider)
            if existing is not None:
                return existing
            env_key = self.provider_env_keys.get(provider)
            if not env_key:
                raise KeyError(f"No environment variable registered for provider {provider!r}.")
            slots = read_key_slots(
                provider,
                env_key,
                environ=self.environ,
                max_slots=self.max_slots,
            )
            created = KeyPool(
                provider,
                slots,
                sleep_fn=self._sleep,
                clock_fn=self._clock,
            )
            self._pools[provider] = created
            return created

    def configured_providers(self) -> list[str]:
        return [
            provider
            for provider in self.provider_env_keys
            if self.pool(provider).total_configured > 0
        ]


def build_provider_pools(
    provider_env_keys: dict[str, str],
    environ: dict[str, str] | None = None,
    *,
    max_slots: int = 5,
) -> ProviderKeyPool:
    """Create a registry of Key Pools for the given provider -> env var map."""
    return ProviderKeyPool(
        provider_env_keys,
        environ=environ,
        max_slots=max_slots,
    )


# ---------------------------------------------------------------------------
# Rotation-aware HTTP execution
# ---------------------------------------------------------------------------


class KeyPoolExhaustedError(RuntimeError):
    """Raised when every credential in a pool is unusable and none can recover."""


class ProviderHTTPError(RuntimeError):
    """A provider response carrying an HTTP status code the pool can classify.

    Raised by a custom `poster` so that transport stays with the call site
    while credential-scoped decisions stay with the pool.
    """

    def __init__(self, status_code: int, body: str = "", headers: Any = None) -> None:
        super().__init__(f"HTTP {status_code}")
        self.status_code = status_code
        self.body = body
        self.headers = headers


@dataclass
class ProviderResponse:
    """A completed provider response plus the Key Slot that served it."""

    body: Any
    headers: Any = None
    key_index: int = 0
    key_label: str = ""


def redact_secrets(text: str, secrets: Iterable[str]) -> str:
    """Replace credential material in a string with a placeholder."""
    result = text
    for secret in secrets:
        if secret and len(secret) >= 8:
            result = result.replace(secret, "***REDACTED***")
    return result


def _credential_in_url(url: str, secret: str) -> bool:
    return bool(secret) and secret in url


def _as_urllib_error(error: ProviderHTTPError) -> urllib.error.HTTPError:
    """Convert a provider error back into the stdlib HTTPError shape."""
    return urllib.error.HTTPError(
        url="",
        code=error.status_code,
        msg=str(error),
        hdrs=error.headers if error.headers is not None else {},
        fp=io.BytesIO((error.body or "").encode("utf-8")),
    )


def post_with_rotation(
    pool: KeyPool,
    url_builder: Callable[[str], str],
    payload: dict[str, Any],
    header_builder: Callable[[str], dict[str, str]],
    *,
    extractor: Callable[[Any], Any] | None = None,
    max_attempts: int = 12,
    timeout: float = 120.0,
    urlopen: Callable[..., Any] | None = None,
    poster: Callable[..., Any] | None = None,
    wait_when_exhausted: bool = True,
) -> ProviderResponse:
    """POST JSON using a Key Pool, rotating credentials on credential-scoped errors.

    `url_builder` and `header_builder` receive the credential and produce the
    request URL and headers respectively, so each provider's auth style stays
    with its own call site. The credential is never echoed: URLs containing
    credential material are redacted before they reach an exception message.
    """
    open_url = urlopen or urllib.request.urlopen
    data = json.dumps(payload).encode("utf-8")
    last_error: Exception | None = None
    # A credential is pinned across non-credential-scoped retries (5xx, transport
    # errors) so a provider outage is retried on the same credential rather than
    # silently rotating onto another one.
    pinned: KeySlot | None = None
    server_backoff = min(2.0, DEFAULT_COOLDOWN_SECONDS / 30.0)

    for attempt_idx in range(max_attempts):
        if pinned is not None:
            slot = pinned
        elif wait_when_exhausted:
            slot = pool.acquire()
        else:
            slot = pool.acquire_now()
        pinned = None
        secret = slot.secret
        url = url_builder(secret)
        headers = header_builder(secret)
        safe_url = redact_secrets(url, [secret]) if _credential_in_url(url, secret) else url

        request = urllib.request.Request(url, data=data, headers=headers, method="POST")
        if poster is not None:
            try:
                body = poster(url, payload, headers, extractor=extractor)
            except ProviderHTTPError as err:
                last_error = err
                if err.status_code == 429:
                    classification = classify_quota(err.headers, err.body)
                    action = pool.mark_rate_limited(slot, classification)
                    pool.note_credential_error(err)
                    pool._log(
                        f"{slot.label} hit HTTP 429 (window={classification.window}); "
                        f"status={action}, rotating..."
                    )
                    if not pool.has_other_eligible(slot):
                        # No other credential can serve this request: surface the
                        # failure so an outer rotation layer can try another
                        # model or endpoint rather than looping here.
                        raise _as_urllib_error(err) from err
                    continue
                if err.status_code in (401, 403):
                    pool.mark_rejected(slot, err.status_code)
                    pool.note_credential_error(err)
                    pool._log(f"{slot.label} rejected (HTTP {err.status_code}); quarantined, rotating...")
                    if not pool.has_other_eligible(slot):
                        raise _as_urllib_error(err) from err
                    continue
                if 500 <= err.status_code < 600:
                    # Provider-side failure, not credential-scoped: retry the same slot.
                    pool.mark_server_error(slot, err.status_code)
                    pool._log(
                        f"{slot.label} hit HTTP {err.status_code} (server error); "
                        f"waiting {server_backoff:.1f}s and retrying same slot "
                        f"(attempt {attempt_idx + 1}/{max_attempts})..."
                    )
                    time.sleep(server_backoff)
                    server_backoff = min(server_backoff * 2.0, 30.0)
                    pinned = slot
                    continue
                detail = redact_secrets(err.body or "", [secret])
                raise RuntimeError(f"HTTP {err.status_code} from {safe_url}: {detail}") from err
            except (json.JSONDecodeError, urllib.error.URLError, TimeoutError, ValueError) as err:
                last_error = err
                pool._log(f"{slot.label} transport/parse error ({type(err).__name__}); retrying same slot...")
                time.sleep(1.0)
                pinned = slot
                continue
            pool.mark_success(slot)
            return ProviderResponse(
                body=body,
                headers=None,
                key_index=slot.index,
                key_label=slot.label,
            )

        try:
            with open_url(request, timeout=timeout) as response:
                raw = response.read().decode("utf-8")
                parsed = json.loads(raw)
                pool.mark_success(slot)
                body = extractor(parsed) if extractor is not None else parsed
                return ProviderResponse(
                    body=body,
                    headers=getattr(response, "headers", None),
                    key_index=slot.index,
                    key_label=slot.label,
                )
        except urllib.error.HTTPError as err:
            last_error = err
            body_text = ""
            try:
                body_text = err.read().decode("utf-8", errors="replace")
            except Exception:  # pragma: no cover - body already consumed
                body_text = ""

            if err.code == 429:
                classification = classify_quota(getattr(err, "headers", None), body_text)
                action = pool.mark_rate_limited(slot, classification)
                pool.note_credential_error(err)
                pool._log(
                    f"{slot.label} hit HTTP 429 (window={classification.window}); "
                    f"status={action}, rotating..."
                )
                if not pool.has_other_eligible(slot):
                    raise err
                continue
            if err.code in (401, 403):
                pool.mark_rejected(slot, err.code)
                pool.note_credential_error(err)
                pool._log(f"{slot.label} rejected (HTTP {err.code}); quarantined, rotating...")
                if not pool.has_other_eligible(slot):
                    raise err
                continue
            if 500 <= err.code < 600:
                # Provider-side failure, not credential-scoped: retry the same slot.
                pool.mark_server_error(slot, err.code)
                pool._log(
                    f"{slot.label} hit HTTP {err.code} (server error); "
                    f"waiting {server_backoff:.1f}s and retrying same slot "
                    f"(attempt {attempt_idx + 1}/{max_attempts})..."
                )
                time.sleep(server_backoff)
                server_backoff = min(server_backoff * 2.0, 30.0)
                pinned = slot
                continue

            detail = redact_secrets(body_text, [secret])
            raise RuntimeError(f"HTTP {err.code} from {safe_url}: {detail}") from err
        except (json.JSONDecodeError, urllib.error.URLError, TimeoutError) as err:
            last_error = err
            pool._log(f"{slot.label} transport/parse error ({type(err).__name__}); retrying same slot...")
            time.sleep(1.0)
            pinned = slot

    detail_msg = ""
    if isinstance(last_error, ProviderHTTPError):
        raw_detail = (last_error.body or "").strip().replace("\n", " ")[:240]
        safe_detail = redact_secrets(raw_detail, [s.secret for s in pool.slots])
        detail_msg = f": HTTP {last_error.status_code}" + (f" - {safe_detail}" if safe_detail else "")
    elif isinstance(last_error, urllib.error.HTTPError):
        detail_msg = f": HTTP {last_error.code}"
    elif last_error is not None:
        safe_detail = redact_secrets(str(last_error).strip().replace("\n", " ")[:240], [s.secret for s in pool.slots])
        if safe_detail:
            detail_msg = f": {safe_detail}"

    raise KeyPoolExhaustedError(
        f"All {pool.provider} credential attempts failed "
        f"({type(last_error).__name__ if last_error else 'no error recorded'}{detail_msg})."
    )

