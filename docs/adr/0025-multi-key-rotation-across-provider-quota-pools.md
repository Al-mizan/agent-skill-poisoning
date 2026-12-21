# ADR 0025: Multi-Key Rotation Across Provider Quota Pools

## Status

accepted

Amends ADR-0003, replacing its "Exponential Backoff and Jitter" control with the multi-key
rotation controls described below. ADR-0003's adaptive pacing, resumable checkpointing, and
zero-configuration dry-run fallback controls remain in force.

## Context

ADR-0003 established cost-free benchmark execution against free-tier provider APIs. Its
backoff control was designed for a single credential per provider: on HTTP 429 the harness
parses `Retry-After`, sleeps, and retries the *same* credential with an expanding delay.

Two properties of that design became limiting as the benchmark scaled across three
linguistic registers and five folds.

First, a single credential caps aggregate throughput at that credential's own rate limit.
Gemini, Groq, and OpenRouter each meter requests and tokens per credential, so holding
several credentials allows the harness to draw on several independent quota windows rather
than idling inside a single one. The evaluation budget was being spent waiting on
throttled credentials rather than on model calls.

Second, the single-credential retry loop cannot distinguish *which* quota window was
exhausted. A per-minute throttle recovers in seconds and the credential is worth reusing;
a daily allowance does not recover within a run, and repeatedly probing it wastes requests
and delays the run. The only signal distinguishing them is the provider's response — rate-limit
headers where present, and the quota-metric name embedded in the response body otherwise.
The prior code branched on the HTTP status code alone and therefore could not act on that
distinction.

A related defect surfaced while examining the two call sites. The agentic harness
authenticated to Gemini by placing the credential in the URL query string, while the
transcreation ETL authenticated via the `x-goog-api-key` request header. The query-string
form embeds the credential in the URL, which is then interpolated into exception messages
and into any log that echoes the failing request. Multi-key operation would have multiplied
that exposure across every configured credential.

## Decision

We introduce a shared **Key Pool** (`research/benchmark/key_pool.py`, pure stdlib) that owns
credential selection for the Gemini, Groq, and OpenRouter providers. The pool is consulted by
both the agentic harness and the transcreation ETL, so credential handling has one
implementation rather than two.

1. **Round-robin selection with cooldown skip.** Each request draws the next eligible
   credential in rotation, skipping any slot currently in Cooldown. Selection is per-request,
   not pinned per trial: the agentic loop resubmits the full message history on every turn,
   so switching credentials mid-trial forfeits no conversational state, and per-request
   rotation maximises the spread of load across quota windows.
2. **Rotation on credential-scoped failures.** A 429, 401, or 403 moves the request to the
   next eligible credential. Server-side 5xx responses are *not* credential-scoped and are
   retried against the same credential with backoff, since the provider is unhealthy rather
   than the credential.
3. **Quota Classification from headers, then body.** Response headers (`Retry-After`,
   `x-ratelimit-reset-requests`, `x-ratelimit-reset-tokens`) are preferred where present.
   Where they are absent, the response body is inspected for the provider's quota-metric
   name to distinguish per-minute from per-day exhaustion. A response that yields no signal
   falls back to a generic cooldown.
4. **Cooldown, retirement, and quarantine.** A rate-limited credential enters a Cooldown
   bounded by the provider's own reset hint. A daily-window exhaustion *retires* the
   credential for the lifetime of the process, as does a credential rejected as invalid or
   unauthorized (quarantine) — these are recorded as distinct outcomes so a credential
   failure is never mistaken for a quota failure.
5. **No blocking on cooling credentials.** A credential in Cooldown is skipped rather than
   waited upon while other credentials remain eligible. When every credential is cooling
   down, the pool waits for the earliest to recover rather than failing the trial, so
   momentary exhaustion never costs a trial. Combined with ADR-0003's resumable
   checkpointing, an exhausted pool defers work instead of losing it.
6. **Credentials named by index.** Environment variables follow a numbered convention —
   `GEMINI_API_KEY` is credential 1 and `GEMINI_API_KEY_2` … `_5` follow, with the same
   convention for `GROQ_API_KEY` and `OPENROUTER_API_KEY`. Keeping the unsuffixed variable
   as credential 1 leaves every existing `.env`, script, and CI invocation working
   unchanged. Completed requests record the Key Slot index, never credential material.
7. **Header-based Gemini authentication.** Both call sites authenticate to Gemini with the
   `x-goog-api-key` request header, and exception messages redact credential-bearing URLs.

Cerebras and OpenAI-compatible endpoints retain single-credential handling: Cerebras
shares the OpenAI-compatible call path, but the OpenAI credential doubles as the Colab and
Kaggle vLLM tunnel placeholder rather than a metered quota to be pooled.

## Consequences

- Aggregate throughput scales with the number of configured credentials per provider instead
  of being bounded by any single credential's rate limit.
- The harness distinguishes quota exhaustion from credential rejection, so a revoked
  credential fails fast rather than consuming the retry budget on every request.
- Rotation order becomes part of run reproducibility. Each recorded request carries the Key
  Slot index that served it, so a fold served predominantly by one credential is visible
  in the results and can be reported as a reproducibility caveat.
- The retry behaviour of the harness no longer matches ADR-0003's original backoff
  description. That description is amended by this record; the adaptive pacing,
  checkpointing, and dry-run controls it introduced are unchanged.
- Preflight must probe every configured credential to report per-credential health, since
  a healthy first credential says nothing about the credentials the pool will rotate onto.
