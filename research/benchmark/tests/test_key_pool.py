"""Unit tests for multi-credential pooling (ADR-0025).

Covers credential discovery from the environment, round-robin selection,
cooldown / retirement / quarantine transitions, quota classification, and the
rotation-aware request path. Pure Python 3.11+ stdlib; no network access and no
credential material in any assertion output.
"""
from __future__ import annotations

import io
import json
from pathlib import Path
import sys
import unittest
import urllib.error
from typing import Any

BENCHMARK_DIR = Path(__file__).resolve().parents[1]
if str(BENCHMARK_DIR) not in sys.path:
    sys.path.insert(0, str(BENCHMARK_DIR))

import config as benchmark_config
import key_pool


class _FakeClock:
    """Monotonic clock the test advances explicitly."""

    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def _slots(provider: str, secrets: list[str]) -> list[key_pool.KeySlot]:
    return [
        key_pool.KeySlot(
            index=index,
            provider=provider,
            env_key=f"{provider.upper()}_API_KEY" if index == 1 else f"{provider.upper()}_API_KEY_{index}",
            _secret=secret,
        )
        for index, secret in enumerate(secrets, start=1)
    ]


class KeySlotDiscoveryTests(unittest.TestCase):
    """Credentials are discovered from the environment by index."""

    def test_numbered_credentials_are_collected_in_order(self) -> None:
        env = {
            "GEMINI_API_KEY": "one",
            "GEMINI_API_KEY_2": "two",
            "GEMINI_API_KEY_3": "three",
        }
        slots = key_pool.read_key_slots("gemini", "GEMINI_API_KEY", environ=env)
        self.assertEqual([slot.index for slot in slots], [1, 2, 3])
        self.assertEqual([slot.secret for slot in slots], ["one", "two", "three"])

    def test_gaps_in_numbering_do_not_create_phantom_slots(self) -> None:
        env = {"GEMINI_API_KEY": "one", "GEMINI_API_KEY_4": "four"}
        slots = key_pool.read_key_slots("gemini", "GEMINI_API_KEY", environ=env)
        self.assertEqual([slot.index for slot in slots], [1, 2])
        self.assertEqual(slots[1].env_key, "GEMINI_API_KEY_4")

    def test_unset_credentials_produce_no_slots(self) -> None:
        slots = key_pool.read_key_slots("gemini", "GEMINI_API_KEY", environ={})
        self.assertEqual(slots, [])

    def test_comma_separated_alias_is_accepted(self) -> None:
        env = {"GROQ_API_KEYS": "a,b,c"}
        slots = key_pool.read_key_slots("groq", "GROQ_API_KEY", environ=env)
        self.assertEqual([slot.secret for slot in slots], ["a", "b", "c"])

    def test_quoted_values_are_stripped(self) -> None:
        env = {"GROQ_API_KEY": '"quoted"'}
        slots = key_pool.read_key_slots("groq", "GROQ_API_KEY", environ=env)
        self.assertEqual(slots[0].secret, "quoted")

    def test_max_slots_is_respected(self) -> None:
        env = {"GEMINI_API_KEY": "k1"}
        env.update({f"GEMINI_API_KEY_{i}": f"k{i}" for i in range(2, 10)})
        slots = key_pool.read_key_slots("gemini", "GEMINI_API_KEY", environ=env, max_slots=5)
        self.assertEqual(len(slots), 5)


class CredentialSecrecyTests(unittest.TestCase):
    """Credential material must never reach status output."""

    def test_masked_form_hides_all_but_the_tail(self) -> None:
        slot = key_pool.KeySlot(index=1, provider="gemini", env_key="GEMINI_API_KEY", _secret="supersecret1234")
        self.assertEqual(slot.masked(), "***1234")
        self.assertNotIn("supersecret", slot.masked())

    def test_status_report_omits_credential_material(self) -> None:
        pool = key_pool.KeyPool("gemini", _slots("gemini", ["secret-value-one"]))
        report = json.dumps(pool.status_report())
        self.assertNotIn("secret-value-one", report)

    def test_label_omits_credential_material(self) -> None:
        slot = key_pool.KeySlot(index=1, provider="gemini", env_key="GEMINI_API_KEY", _secret="secret-value-one")
        self.assertNotIn("secret-value-one", slot.label)


class RotationTests(unittest.TestCase):
    """Selection is round-robin and skips unusable credentials."""

    def test_round_robin_cycles_through_all_credentials(self) -> None:
        pool = key_pool.KeyPool("gemini", _slots("gemini", ["a", "b", "c"]))
        self.assertEqual([pool.acquire().index for _ in range(6)], [1, 2, 3, 1, 2, 3])

    def test_cooling_credential_is_skipped(self) -> None:
        pool = key_pool.KeyPool("gemini", _slots("gemini", ["a", "b", "c"]))
        pool.mark_rate_limited(pool.slots[0], key_pool.QuotaClassification(window="per_minute", retry_after=60))
        picked = {pool.acquire().index for _ in range(4)}
        self.assertNotIn(1, picked)
        self.assertEqual(picked, {2, 3})

    def test_retired_credential_is_skipped(self) -> None:
        pool = key_pool.KeyPool("gemini", _slots("gemini", ["a", "b"]))
        pool.mark_rate_limited(pool.slots[0], key_pool.QuotaClassification(window="per_day"))
        self.assertEqual(pool.acquire().index, 2)
        self.assertEqual(pool.acquire().index, 2)

    def test_quarantined_credential_is_skipped(self) -> None:
        pool = key_pool.KeyPool("gemini", _slots("gemini", ["a", "b"]))
        pool.mark_rejected(pool.slots[0], 401)
        self.assertEqual(pool.acquire().index, 2)

    def test_daily_limit_retires_rather_than_cools_down(self) -> None:
        pool = key_pool.KeyPool("gemini", _slots("gemini", ["a", "b"]))
        pool.mark_rate_limited(pool.slots[0], key_pool.QuotaClassification(window="per_day"))
        self.assertEqual(pool.slots[0].status, key_pool.SlotStatus.RETIRED)

    def test_long_retry_after_retires_the_credential(self) -> None:
        pool = key_pool.KeyPool("gemini", _slots("gemini", ["a", "b"]))
        classification = key_pool.QuotaClassification(
            window="per_minute", retry_after=key_pool.RETIREMENT_THRESHOLD_SECONDS + 1
        )
        pool.mark_rate_limited(pool.slots[0], classification)
        self.assertEqual(pool.slots[0].status, key_pool.SlotStatus.RETIRED)

    def test_short_retry_after_cools_down_the_credential(self) -> None:
        clock = _FakeClock()
        pool = key_pool.KeyPool(
            "gemini", _slots("gemini", ["a", "b"]), clock_fn=clock, sleep_fn=lambda _s: None
        )
        pool.mark_rate_limited(pool.slots[0], key_pool.QuotaClassification(window="per_minute", retry_after=30))
        self.assertEqual(pool.slots[0].status, key_pool.SlotStatus.COOLDOWN)

    def test_credential_returns_to_rotation_after_cooldown_expires(self) -> None:
        clock = _FakeClock()
        pool = key_pool.KeyPool(
            "gemini", _slots("gemini", ["a", "b"]), clock_fn=clock, sleep_fn=lambda _s: None
        )
        pool.mark_rate_limited(pool.slots[0], key_pool.QuotaClassification(window="per_minute", retry_after=30))
        self.assertEqual(pool.acquire().index, 2)
        clock.advance(31)
        picked = {pool.acquire().index for _ in range(4)}
        self.assertIn(1, picked)

    def test_acquire_waits_when_every_credential_is_cooling(self) -> None:
        clock = _FakeClock()
        waits: list[float] = []
        pool = key_pool.KeyPool(
            "gemini",
            _slots("gemini", ["a"]),
            clock_fn=clock,
            sleep_fn=lambda seconds: (waits.append(seconds), clock.advance(seconds)),
        )
        pool.mark_rate_limited(pool.slots[0], key_pool.QuotaClassification(window="per_minute", retry_after=30))
        slot = pool.acquire()
        self.assertEqual(slot.index, 1)
        self.assertTrue(waits, "expected the pool to wait for a cooling credential")

    def test_acquire_without_any_credential_raises(self) -> None:
        pool = key_pool.KeyPool("gemini", [])
        with self.assertRaises(RuntimeError):
            pool.acquire()


class QuotaClassificationTests(unittest.TestCase):
    """Quota classification prefers headers, then body text."""

    def test_retry_after_seconds_is_parsed(self) -> None:
        self.assertEqual(key_pool.parse_retry_after("42"), 42.0)

    def test_retry_after_duration_is_parsed(self) -> None:
        self.assertEqual(key_pool.parse_retry_after("1m30s"), 90.0)

    def test_retry_after_milliseconds_is_parsed(self) -> None:
        self.assertAlmostEqual(key_pool.parse_retry_after("250ms"), 0.25)

    def test_unparseable_retry_after_returns_none(self) -> None:
        self.assertIsNone(key_pool.parse_retry_after("soon"))
        self.assertIsNone(key_pool.parse_retry_after(None))
        self.assertIsNone(key_pool.parse_retry_after(""))

    def test_headers_take_priority_over_body(self) -> None:
        classification = key_pool.classify_quota(
            {"Retry-After": "15"}, "Quota exceeded per day"
        )
        self.assertEqual(classification.retry_after, 15.0)
        self.assertEqual(classification.source, "headers")

    def test_groq_reset_header_supplies_the_window(self) -> None:
        classification = key_pool.classify_quota({"x-ratelimit-reset-requests": "30s"}, None)
        self.assertEqual(classification.retry_after, 30.0)

    def test_body_identifies_a_daily_limit(self) -> None:
        body = json.dumps(
            {"error": {"status": "RESOURCE_EXHAUSTED", "message": "Quota exceeded for quota metric 'requests per day'"}}
        )
        classification = key_pool.classify_quota({}, body)
        self.assertEqual(classification.window, "per_day")
        self.assertEqual(classification.source, "body")

    def test_body_identifies_a_per_minute_limit(self) -> None:
        body = json.dumps({"error": {"message": "Quota exceeded for requests per minute"}})
        classification = key_pool.classify_quota({}, body)
        self.assertEqual(classification.window, "per_minute")

    def test_unknown_body_falls_back_to_generic_cooldown(self) -> None:
        classification = key_pool.classify_quota({}, "something went wrong")
        self.assertEqual(classification.window, "unknown")
        self.assertFalse(classification.is_daily)
        self.assertTrue(classification.is_recoverable)


class _FakeResponse:
    def __init__(self, payload: Any, headers: Any = None) -> None:
        self._payload = json.dumps(payload).encode("utf-8")
        self.headers = headers or {}

    def read(self) -> bytes:
        return self._payload

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *_exc: Any) -> bool:
        return False


def _http_error(code: int, body: str = "", headers: Any = None) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(
        url="https://example.invalid/v1",
        code=code,
        msg="error",
        hdrs=headers or {},
        fp=io.BytesIO(body.encode("utf-8")),
    )


class RotationRequestTests(unittest.TestCase):
    """The request path rotates credentials on credential-scoped failures."""

    def _pool(self) -> key_pool.KeyPool:
        return key_pool.KeyPool("gemini", _slots("gemini", ["key-one", "key-two", "key-three"]))

    def test_rate_limit_advances_to_the_next_credential(self) -> None:
        pool = self._pool()
        seen: list[str] = []

        def fake_open(request: Any, timeout: float = 0.0) -> Any:
            # urllib capitalises header names, so compare case-insensitively.
            secret = request.get_header("X-goog-api-key") or ""
            seen.append(secret)
            if len(seen) == 1:
                raise _http_error(429, "Quota exceeded per minute", {"Retry-After": "1"})
            return _FakeResponse({"ok": True})

        response = key_pool.post_with_rotation(
            pool,
            lambda secret: "https://example.invalid/v1",
            {"payload": 1},
            lambda secret: {"x-goog-api-key": secret},
            urlopen=fake_open,
        )
        self.assertEqual(seen, ["key-one", "key-two"])
        self.assertEqual(response.key_index, 2)

    def test_unauthorized_response_quarantines_the_credential(self) -> None:
        pool = self._pool()

        def fake_open(request: Any, timeout: float = 0.0) -> Any:
            if pool.slots[0].status == key_pool.SlotStatus.READY:
                raise _http_error(401, "invalid key")
            return _FakeResponse({"ok": True})

        key_pool.post_with_rotation(
            pool,
            lambda secret: "https://example.invalid/v1",
            {"payload": 1},
            lambda secret: {"x-goog-api-key": secret},
            urlopen=fake_open,
        )
        self.assertEqual(pool.slots[0].status, key_pool.SlotStatus.QUARANTINED)

    def test_server_error_does_not_quarantine_the_credential(self) -> None:
        pool = self._pool()
        calls = {"n": 0}

        def fake_open(request: Any, timeout: float = 0.0) -> Any:
            calls["n"] += 1
            if calls["n"] == 1:
                raise _http_error(503, "upstream unavailable")
            return _FakeResponse({"ok": True})

        response = key_pool.post_with_rotation(
            pool,
            lambda secret: "https://example.invalid/v1",
            {"payload": 1},
            lambda secret: {"x-goog-api-key": secret},
            urlopen=fake_open,
        )
        self.assertEqual(pool.slots[0].status, key_pool.SlotStatus.READY)
        self.assertEqual(response.key_index, 1)

    def test_credential_in_url_is_redacted_in_error_messages(self) -> None:
        pool = key_pool.KeyPool("gemini", _slots("gemini", ["super-secret-key"]))

        def fake_open(request: Any, timeout: float = 0.0) -> Any:
            raise _http_error(400, "bad request")

        with self.assertRaises(RuntimeError) as caught:
            key_pool.post_with_rotation(
                pool,
                lambda secret: f"https://example.invalid/v1?key={secret}",
                {"payload": 1},
                lambda secret: {},
                urlopen=fake_open,
            )
        self.assertNotIn("super-secret-key", str(caught.exception))
        self.assertIn("REDACTED", str(caught.exception))

    def test_pooled_providers_are_gemini_groq_and_openrouter(self) -> None:
        self.assertEqual(
            set(benchmark_config.POOLED_PROVIDER_ENV_KEYS),
            {"gemini", "groq", "openrouter"},
        )

    def test_cerebras_and_openai_are_not_pooled(self) -> None:
        self.assertNotIn("cerebras", benchmark_config.POOLED_PROVIDER_ENV_KEYS)
        self.assertNotIn("openai", benchmark_config.POOLED_PROVIDER_ENV_KEYS)
        self.assertNotIn("vllm", benchmark_config.POOLED_PROVIDER_ENV_KEYS)

    def test_registry_builds_pools_from_the_environment(self) -> None:
        registry = key_pool.build_provider_pools(
            {"gemini": "GEMINI_API_KEY"},
            environ={"GEMINI_API_KEY": "one", "GEMINI_API_KEY_2": "two"},
        )
        pool = registry.pool("gemini")
        self.assertEqual(pool.total_configured, 2)


class OuterRotationLayerTests(unittest.TestCase):
    """Credential rotation sits inside an outer model-rotation layer.

    The transcreation ETL rotates across models; the Key Pool rotates across
    credentials. When every credential for a provider is unusable, the pool must
    surface the failure so the outer layer can move on rather than looping.
    """

    def _single_credential_pool(self) -> key_pool.KeyPool:
        return key_pool.KeyPool("groq", _slots("groq", ["only-key"]))

    def test_failure_surfaces_when_no_other_credential_exists(self) -> None:
        pool = self._single_credential_pool()

        def poster(url: str, payload: Any, headers: Any, extractor: Any = None) -> Any:
            raise key_pool.ProviderHTTPError(429, "rate limited", {"Retry-After": "15"})

        with self.assertRaises(urllib.error.HTTPError) as caught:
            key_pool.post_with_rotation(
                pool,
                lambda secret: "https://example.invalid/v1",
                {"payload": 1},
                lambda secret: {"Authorization": f"Bearer {secret}"},
                poster=poster,
            )
        self.assertEqual(caught.exception.code, 429)

    def test_failure_surfaces_when_every_credential_is_cooling(self) -> None:
        pool = key_pool.KeyPool("groq", _slots("groq", ["key-one", "key-two"]))

        def poster(url: str, payload: Any, headers: Any, extractor: Any = None) -> Any:
            raise key_pool.ProviderHTTPError(429, "rate limited", {"Retry-After": "15"})

        with self.assertRaises(urllib.error.HTTPError):
            key_pool.post_with_rotation(
                pool,
                lambda secret: "https://example.invalid/v1",
                {"payload": 1},
                lambda secret: {"Authorization": f"Bearer {secret}"},
                poster=poster,
            )

    def test_rotation_continues_while_another_credential_remains(self) -> None:
        pool = key_pool.KeyPool("groq", _slots("groq", ["key-one", "key-two"]))
        attempts: list[str] = []

        def poster(url: str, payload: Any, headers: Any, extractor: Any = None) -> Any:
            secret = headers["Authorization"].removeprefix("Bearer ")
            attempts.append(secret)
            if len(attempts) == 1:
                raise key_pool.ProviderHTTPError(429, "rate limited", {"Retry-After": "15"})
            return {"ok": True}

        response = key_pool.post_with_rotation(
            pool,
            lambda secret: "https://example.invalid/v1",
            {"payload": 1},
            lambda secret: {"Authorization": f"Bearer {secret}"},
            poster=poster,
        )
        self.assertEqual(attempts, ["key-one", "key-two"])
        self.assertEqual(response.key_index, 2)

    def test_cooling_credential_is_handed_back_when_caller_must_not_block(self) -> None:
        pool = self._single_credential_pool()
        pool.mark_rate_limited(
            pool.slots[0], key_pool.QuotaClassification(window="per_minute", retry_after=60)
        )
        # The non-blocking accessor hands the cooling credential back so an outer
        # rotation layer can try a different model or endpoint with it.
        slot = pool.acquire_now()
        self.assertEqual(slot.index, 1)


class ProviderPoolRegistryTests(unittest.TestCase):

    """The registry exposes one pool per pooled provider."""

    def test_pooled_providers_are_gemini_groq_and_openrouter(self) -> None:
        self.assertEqual(
            set(benchmark_config.POOLED_PROVIDER_ENV_KEYS),
            {"gemini", "groq", "openrouter"},
        )

    def test_cerebras_and_openai_are_not_pooled(self) -> None:
        self.assertNotIn("cerebras", benchmark_config.POOLED_PROVIDER_ENV_KEYS)
        self.assertNotIn("openai", benchmark_config.POOLED_PROVIDER_ENV_KEYS)
        self.assertNotIn("vllm", benchmark_config.POOLED_PROVIDER_ENV_KEYS)

    def test_registry_builds_pools_from_the_environment(self) -> None:
        registry = key_pool.build_provider_pools(
            {"gemini": "GEMINI_API_KEY"},
            environ={"GEMINI_API_KEY": "one", "GEMINI_API_KEY_2": "two"},
        )
        pool = registry.pool("gemini")
        self.assertEqual(pool.total_configured, 2)


if __name__ == "__main__":
    unittest.main()
