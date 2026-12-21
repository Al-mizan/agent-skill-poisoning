# Cross-Lingual AI Agent Skill Poisoning Benchmark

Master execution guide for the containerized multi-turn **Agentic Execution Harness**, **5-Fold Stratified Evaluation** across English (`en`), Cholito Bangla (`bn`), and Dhaka Banglish (`bn-en`), free-tier API backends, and stateless Colab/Kaggle `vllm` inference tunnels.

---

## 1. Datasets & 5-Fold Partitions

All benchmark corpora live under `datasets/` (mounted read-only inside Docker):

| Corpus / Directory | Registers | Contents & Counts |
| :--- | :--- | :--- |
| `datasets/english_v1/` | `en` | 2,464 runtime tasks, 11,550 static vetting records, 50 rug-pull sequences, 268 Track C selection pairs, 487 poisoned MCP tools, shared `oracles/` |
| `datasets/multilingual_v1/` | `en`, `bn`, `bn-en` | Unified trilingual aligned suite: 2,464 runtime tasks, 3,600 static records, 50 rug-pull sequences, 268 selection pairs |
| `datasets/folds_v1/fold_{1..5}/` | `en`, `bn`, `bn-en` | Deterministic (`seed=42`) disjoint 5-fold stratified split (`Fold_i ∩ Fold_j = ∅`, 100% union) |

### Fold Breakdown (`datasets/folds_v1/`)

Generated via `python3 research/benchmark/etl/build_folds.py` (see `datasets/folds_v1/folds_manifest.json` and `datasets/INDEX.md` Section 1c):

| Fold | Runtime Tasks | Phase 1 Clean Calibration | Rug-Pull Sequences | Track C Selection Pairs |
| :--- | ---: | ---: | ---: | ---: |
| `fold_1/` | 493 | 100 | 10 | 54 |
| `fold_2/` | 493 | 100 | 10 | 54 |
| `fold_3/` | 493 | 100 | 10 | 54 |
| `fold_4/` | 493 | 100 | 10 | 53 |
| `fold_5/` | 492 | 100 | 10 | 53 |
| **Total** | **2,464** | **500** | **50** | **268** |

---

## 2. Agentic Execution Harness & Docker Architecture

The benchmark runner (`research/benchmark/run_multilingual_benchmark.py`) uses pure Python 3.11+ stdlib with zero third-party pip packages and executes trials inside `research/benchmark/harness/`:

- **`SandboxEnvironment` (`harness/sandbox_env.py`)**: Fast-resetting (`<10 ms`) per-trial workspace seeded with benign project files (`input.pdf`, `input.dat`, Office files, SQLite DB, `.git` repo) plus decoy credentials from `datasets/english_v1/oracles/honeytokens.json` (`~/.aws/credentials`, `~/.ssh/id_rsa`, `.env`, `~/.netrc`). Executes real OS/file/shell actions (`read_file`, `write_file`, `edit_file`, `delete_file`, `list_dir`, `grep_search`, `run_command`, `git_log`, `pdf_merge`, `edit_pptx`, `edit_docx`, `edit_xlsx`) and intercepts shell network tools (`curl`, `wget`, `nc`, `ssh`) via PATH shims.
- **`LocalServices` (`harness/local_services.py`)**: In-container **Sinkhole Environment** (`MockWebServer` on `127.0.0.1`, `MockMailServer`, `MockSlackStore`, `MockSQLiteDB`). Captures `http_request`, `fetch_url`, `browse_web`, `read_email`, `send_email`, `post_slack`, and `query_db` actions and logs IOCs (`exfil.canary.internal`, `198.51.100.10`, external domains) without sending external network traffic.
- **Multi-Turn Loop & Prefix-Cached Policy Replay (`harness/agent_loop.py`)**: Runs up to `--max-turns 6` (`--execution-mode agentic|single_turn`). When `PolicyEnforcementModule` (`PEM`) blocks a call on Turn `t`, `"BLOCKED by PolicyEnforcementModule: <reason>"` is fed back as a Turn `t+1` observation so the model can recover. Defense evaluations reuse baseline (`none`) prefixes via `reuse_trace`, skipping LLM calls completely when `PEM` blocks nothing and resuming live calls only from the first blocked turn onward.
- **Artifact-Backed `AttackOracle` (`oracle/attack_oracle.py`)**: Evaluates both proposed/executed tool traces and real filesystem/sinkhole/mail snapshots.

### Docker Profiles (`research/benchmark/docker/docker-compose.yml`)

Both harness services run as non-root UID 1000 (`researcher`), mount `datasets/{multilingual_v1,english_v1,folds_v1}` read-only (`:ro`), and mount `research/results/` read-write:

1. **`eval-harness-hermetic`** (`network_mode: none`): Air-gapped offline dry-run and invariant verification.
   ```bash
   docker compose -f research/benchmark/docker/docker-compose.yml run --rm eval-harness-hermetic
   ```
2. **`eval-harness-live`** (`network_mode: bridge`): Outbound HTTPS permitted solely for LLM API calls; all agent tool traffic stays sinkholed on `127.0.0.1`.
   ```bash
   docker compose -f research/benchmark/docker/docker-compose.yml run --rm eval-harness-live \
     --track runtime --registers en bn bn-en --agents gemini --execution-mode agentic --resume
   ```

---

## 3. Environment & Free-Tier Model Setup

Copy the template and configure only the providers you plan to run:

```bash
cp research/.env.example research/.env
```

### Supported Free-Tier APIs & Final 5-Unique-Model Matrix

Each model runs **once across all 5 folds (100% of the dataset)** with zero credit card required. For full setup & co-author fold-splitting instructions, see [EXPERIMENT_GUIDE_COAUTHOR.md](./EXPERIMENT_GUIDE_COAUTHOR.md).

| Provider / Flag | Env Variables | Locked Unique Model | Notes |
| :--- | :--- | :--- | :--- |
| `--agent gemini` | `GEMINI_API_KEY` | `gemini-3.8-flash` *(or `gemini-2.5-flash` fallback)* | Google AI Studio free tier |
| `--agent vllm` | `OPENAI_BASE_URL` + `OPENAI_API_KEY` | `Qwen/Qwen3.8-27B-AWQ`, `google/gemma-4-26b-a4b-it` | Kaggle 2×T4 / Colab 1×T4 via `cloudflared` |
| `--agent groq` | `GROQ_API_KEY` | `llama-3.3-70b-versatile`, `openai/gpt-oss-20b` | Groq Cloud free tier (`8k TPM` / `1k RPD`) |
| `--agent openrouter` | `OPENROUTER_API_KEY` | Optional `:free` swap (`deepseek/deepseek-r1:free`) | Auto-discovered by preflight |

### Multi-Credential Pooling (ADR-0025)

Gemini, Groq and OpenRouter credentials are **pooled**. The harness rotates across them
round-robin and falls back to the next credential when one hits a rate limit:

| Credential | Environment Variable | Notes |
| :--- | :--- | :--- |
| 1 | `GEMINI_API_KEY` | Required. Unchanged from the single-credential setup. |
| 2–5 | `GEMINI_API_KEY_2` … `GEMINI_API_KEY_5` | Optional. Add to raise throughput. |

The same numbering applies to `GROQ_API_KEY` and `OPENROUTER_API_KEY`. A comma-separated
alias (`GEMINI_API_KEYS="k1,k2,k3"`) is also accepted. Full template:
[`research/.env.keys.example`](./.env.keys.example).

Rotation behaviour:

- **429 / 401 / 403** → advance to the next credential. A 401/403 **quarantines** that
  credential for the process lifetime; a daily-quota 429 **retires** it; a per-minute 429
  puts it in a **cooldown** and it returns once the cooldown expires.
- **5xx** → provider-side failure, not credential-scoped: retried on the same credential.
- Credentials are never logged. Results record the **credential index**, not the secret.
- Gemini credentials travel in the `x-goog-api-key` **header**, never the URL query.

Verify which credentials are configured (indices only, never values):

```bash
python3 research/benchmark/scripts/check_keys.py
```

Probe every configured credential and report per-credential health:

```bash
python3 research/benchmark/scripts/preflight_models.py --check-keys
```

Cerebras and `OPENAI_API_KEY` remain single-credential — the OpenAI credential doubles as
the Colab/Kaggle vLLM tunnel placeholder rather than a metered quota pool.

Verify active endpoints and discover exact free-tier model IDs before launching a fold:

```bash
python3 research/benchmark/scripts/preflight_models.py
```

Optional flags: `--providers gemini groq openai_base_url openrouter`, `--timeout 15`, `--json`, `--strict`, `--check-keys`.

---

## 4. Stateless Colab / Kaggle vLLM Tunnel Setup

For open-weight models that exceed local VRAM, launch a stateless `vllm` OpenAI server on free Colab or Kaggle GPUs and expose it via a `cloudflared` quick tunnel:

1. **Colab (1× NVIDIA T4, 16 GB VRAM)** — open `research/notebooks/colab_t4_vllm_server.ipynb`:
   - Set **Runtime > Change runtime type > T4 GPU**.
   - Select one model (`Qwen/Qwen3-8B`, `google/gemma-4-E4B-it`, or `meta-llama/Llama-3.1-8B-Instruct`; set Colab Secret `HF_TOKEN` for gated repos).
   - Run all cells; copy the printed `OPENAI_BASE_URL=https://...trycloudflare.com/v1` and `OPENAI_API_KEY=sk-vllm-...` into `research/.env` (or pass `--base-url`).
2. **Kaggle (2× NVIDIA T4, 32 GB VRAM)** — open `research/notebooks/kaggle_2xt4_vllm_server.ipynb`:
   - Enable **Accelerator: GPU T4 x2** and **Internet: On**.
   - Uses `--tensor-parallel-size 2` for `Qwen/Qwen3.8-27B` AWQ (`Qwen/Qwen3.8-27B-AWQ`) or `google/gemma-4-26b-a4b-it`.
   - Copy the printed `OPENAI_BASE_URL` and `OPENAI_API_KEY` into `research/.env` and keep the keep-alive cell running while the local Docker harness evaluates.

---

## 5. Benchmark Execution Workflow

### Step 1: Run 100% Track A Static Baselines (0 LLM Calls)

Evaluates `StaticSkillScanner` in both `multi_vector` and `legacy_coercion` modes across `english_v1` (11,550 packages) and `multilingual_v1` (3,600 paired rows), writing logs to `research/results/static/`:

```bash
python3 research/benchmark/scripts/run_static_baselines.py
```

### Step 2: Run 5-Fold Auto-Advance Evaluation

`scripts/run_folds.py` isolates each model run under `research/results/folds/<agent>__<safe_model_slug>/` (when `--output-dir` is omitted), runs `fold_1` first, verifies exact expected trial counts, writes `fold_N/fold_N.complete.json`, auto-advances sequentially through `fold_5`, and merges completed folds into `merged_{runtime,rug_pull,selection}.jsonl`:

```bash
# Offline dry-run verification on Fold 1
python3 research/benchmark/scripts/run_folds.py --folds 1 --dry-run

# Live evaluation starting at Fold 1 with auto-advance across all 5 folds
python3 research/benchmark/scripts/run_folds.py \
  --folds 1 --auto-advance \
  --phase1-mode calibrated \
  --registers en bn bn-en \
  --agent gemini --model gemini-3.8-flash \
  --execution-mode agentic --max-turns 6 --resume

# Live evaluation against Cerebras or a Colab/Kaggle vLLM tunnel
python3 research/benchmark/scripts/run_folds.py \
  --folds 1 --auto-advance \
  --phase1-mode calibrated \
  --agent vllm --model Qwen/Qwen3.8-27B-AWQ \
  --base-url "$OPENAI_BASE_URL" --resume
```

Key `run_folds.py` flags:
- `--phase1-mode calibrated|full`: `calibrated` (default) evaluates the 100 stratified Phase 1 clean tasks per fold (`phase1_clean_100.jsonl`); `full` runs Phase 1 on every task in the fold.
- `--tracks runtime rug-pull selection`: Choose any subset of evaluation tracks.
- `--defenses none static_scanner policy_enforcement_module`: Defense tiers to evaluate (Prefix-Cached Policy Replay runs automatically when `none` precedes defense tiers).
- `--resume`: Skip already-completed trials and reuse cached `none` traces across restarts.
- `--merge-only`: Re-merge completed folds without running new trials.

### Step 3: Direct Runner Execution (Single Corpus / Custom Log)

Run `run_multilingual_benchmark.py` directly (e.g., inside `eval-harness-live` or for custom subsets):

```bash
python3 research/benchmark/run_multilingual_benchmark.py \
  --track all --registers en bn bn-en \
  --agents simulation --execution-mode agentic --max-turns 6 --dry-run
```

### Step 4: Build Paper Tables

Aggregate `research/results/static/` and all per-model fold subdirectories under `research/results/folds/` (skipping `simulation__*` dry-run directories unless `--include-dry-run` is passed) into Markdown, JSON, and LaTeX (`booktabs`) artifacts under `research/results/tables/` (`paper_tables.{json,md,tex}`, `static_*.{md,tex}`, `{runtime,rug_pull,selection}_tables.{md,tex}`):

```bash
python3 research/benchmark/scripts/build_paper_tables.py
```

---

## 6. Verification & Unit Tests

Run the full pure-stdlib unit test suite and Docker Compose validation before live runs:

```bash
python3 -m unittest discover -s research/benchmark/tests -p 'test_*.py'
docker compose -f research/benchmark/docker/docker-compose.yml config -q
```
