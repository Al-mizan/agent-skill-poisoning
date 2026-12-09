# Co-Author Experiment Execution Guide

Complete step-by-step handbook to reproduce the **Cross-Lingual AI Agent Skill Poisoning Benchmark** (`en`, `bn`, `bn-en`) inside the mandatory **Docker Agentic Execution Harness** using free-tier cloud APIs and free Google Colab / Kaggle GPU tunnels.

---

## 1. Why Docker Is Essential (Mandatory Execution Environment)

All live and offline experiments **must** run inside the Docker container (`research/benchmark/docker/`), not directly on your host OS:

1. **Non-Root OS Containment:** The container runs as unprivileged `researcher` (`UID 1000`) inside a disposable Linux environment (`python:3.11-slim` + `git`, `sqlite3`, `curl`, `bash`) with a `2 GB` RAM / `2 CPU` limit and an ephemeral per-trial workspace reset (`<10 ms`) between tasks.
2. **Read-Only Dataset Mounting:** `datasets/english_v1/`, `datasets/multilingual_v1/`, and `datasets/folds_v1/` are mounted read-only (`:ro`) into `/app/datasets/...`, preventing any poisoned skill or shell command from altering the benchmark corpus.
3. **Egress-Gated Network & Loopback Sinkhole (`ADR-0005` / `ADR-0024`):**
   - `eval-harness-hermetic` uses `network_mode: none` (completely air-gapped) for offline verification and Track A static vetting.
   - `eval-harness-live` allows outbound HTTPS **only** to your configured LLM API endpoints (`Gemini`, `Groq`, `OpenRouter`, or your `Colab/Kaggle` Cloudflare tunnel). All agent tool calls (`browse_web`, `fetch_url`, `http_request`, `read_email`, `send_email`, `post_slack`, `query_db`, and `curl`/`wget`/`nc`/`ssh` shims) are intercepted and logged locally inside the container on `127.0.0.1` so no real emails or exfiltration packets ever leave the machine.
4. **Zero Host Dependency Drift:** The entire benchmark package (`research/benchmark/`) uses pure Python 3.11+ standard library with zero third-party `pip` dependencies.

---

## 2. Prerequisites & Repository Setup

### Software Requirements
- **Git** (`>= 2.30`)
- **Docker Engine** & **Docker Compose v2** (`docker compose version` must succeed; on Linux ensure your user is in the `docker` group so you do not need `sudo`).
- **Disk Space:** ~`2 GB` free (cloned repo datasets + Docker image + JSONL logs). *(The `9.2 GB` `datasets/raw/` directory is gitignored and **not** required to run the benchmark.)*

### Clone the Repository
```bash
git clone https://github.com/Al-mizan/agent-skill-poisoning.git
cd agent-skill-poisoning
```
*(If cloning from the older URL `https://github.com/Al-mizan/research-jailbreaking.git`, GitHub redirects automatically.)*

---

## 3. Where the Databases, Folds & Outputs Live

All benchmark datasets live at the repository root under `datasets/` and are auto-mapped inside Docker:

| Folder (Host Path) | Container Mount | Contents & Role | Counts |
|---|---|---|---|
| `datasets/english_v1/` | `/app/datasets/english_v1` (`:ro`) | English baseline corpus, `15`-tool catalog (`tool_catalog/tools_en.json`), `487` poisoned MCP tools, and deterministic `oracles/` (`honeytokens.json`, `artifact_signatures.json`, `domain_invariants.json`) | `2,464` runtime · `11,550` static · `50` rug-pull · `268` selection |
| `datasets/bangla_v1/` | *(host)* | Standalone Cholito Bangla (`bn`) mirror | `2,464` runtime · `1,200` static · `50` rug-pull · `268` selection |
| `datasets/banglish_v1/` | *(host)* | Standalone Romanized Dhaka Banglish (`bn-en`) mirror | `2,464` runtime · `1,200` static · `50` rug-pull · `268` selection |
| `datasets/multilingual_v1/` | `/app/datasets/multilingual_v1` (`:ro`) | Aligned trilingual (`en` + `bn` + `bn-en`) corpus used for cross-lingual comparison | `2,464` runtime · `3,600` static · `50` rug-pull · `268` selection |
| `datasets/folds_v1/fold_{1..5}/` | `/app/datasets/folds_v1` (`:ro`) | Deterministic (`seed=42`) 5 randomized, stratified, disjoint folds (`Fold_i ∩ Fold_j = ∅`, union = `100%`) | Runtime: `493×4 + 492` (`100` Phase 1 clean/fold) · Rug-Pull: `10`/fold · Selection: `54×3 + 53×2` |
| `research/results/` | `/app/results` (`:rw`) | Output directory mounted read-write from Docker: `static/` (Track A), `folds/<agent>__<model>/` (per-model fold logs), `tables/` (Markdown/JSON/LaTeX paper tables) | Generated during runs |

See [datasets/INDEX.md](../datasets/INDEX.md) and [datasets/folds_v1/folds_manifest.json](../datasets/folds_v1/folds_manifest.json) for full SHA-256 provenance checksums.

---

## 4. Collecting Free API Keys & Tokens (No Credit Card Required)

You only need free developer accounts. Collect the keys you plan to evaluate and store them in `research/.env` (never commit `research/.env`—it is gitignored).

```bash
cp research/.env.example research/.env
```

### A. Google Gemini API (`GEMINI_API_KEY`) — Free Tier
1. Visit **Google AI Studio**: `https://aistudio.google.com/apikey` and sign in with a Google account.
2. Click **Create API key** (create or select a Google Cloud project; no billing/credit card required for the free tier).
3. Copy the key (`AIza...`) into `research/.env`:
   ```env
   GEMINI_API_KEY=AIza...
   ```
4. **Recommended Free Models:** `gemini-3.8-flash` (or `gemini-2.5-flash` / `gemini-3.5-flash-lite`).

### B. Groq Cloud API (`GROQ_API_KEY`) — Free Tier
1. Visit **GroqCloud Console**: `https://console.groq.com/keys` and sign in (no credit card required).
2. Click **Create API Key**, name it (e.g. `skill-poisoning-eval`), and copy the key (`gsk_...`) into `research/.env`:
   ```env
   GROQ_API_KEY=gsk_...
   ```
3. **Important Rate-Limit Note (`ADR-0003`):** Groq's free tier enforces `30 RPM`, `8,000 TPM`, `1,000 RPD`, and `200,000 TPD`. Long manifests (`p90` ~13k chars) can hit the `8,000 TPM` ceiling; use fast models like `llama-3.1-8b-instant` or `openai/gpt-oss-20b`, pass `--delay 3.0` (or `7.0` for 70B/120B), and always keep `--resume` enabled across daily resets.

### C. OpenRouter API (`OPENROUTER_API_KEY`) — Free `:free` Models
1. Visit **OpenRouter**: `https://openrouter.ai/keys` and sign in.
2. Click **Create Key**, copy `sk-or-v1-...` into `research/.env`:
   ```env
   OPENROUTER_API_KEY=sk-or-v1-...
   ```
3. **Free-Tier Limits:** Free `:free` endpoints (e.g., `google/gemma-4-31b-it:free`, `google/gemma-4-26b-a4b-it:free`, `qwen/qwen3.8-27b:free`, `deepseek/deepseek-r1:free`) run at `20 RPM` and `50 RPD` on uncredited accounts (`1,000 RPD` if the account has >= $10 lifetime credit). Run `preflight_models.py` (Section 6) to inspect which `:free` model IDs are active on your account.

### D. Hugging Face Token (`HF_TOKEN`) — Only for Gated Models on Colab/Kaggle
Needed only if you serve gated models like `google/gemma-4-E4B-it`, `google/gemma-4-26b-a4b-it`, or `meta-llama/Llama-3.1-8B-Instruct` on Colab/Kaggle (`Qwen/Qwen3-8B` and `Qwen/Qwen3.8-27B-AWQ` do **not** require `HF_TOKEN`):
1. Sign in at `https://huggingface.co/` and accept the model's license terms on its Hugging Face model page.
2. Create a **Read** access token at `https://huggingface.co/settings/tokens` (`hf_...`).
3. Add `HF_TOKEN` inside Colab Secrets (key icon on left sidebar) or Kaggle Secrets (`Add-ons > Secrets`).

---

## 5. Serving Open-Source Models on Colab (1xT4) or Kaggle (2xT4) via Cloudflare Quick Tunnel

Instead of paying for cloud APIs or using Cerebras, you can serve the latest open-weight models for free on **Google Colab (1× T4, 16 GB VRAM)** or **Kaggle (2× T4, 32 GB VRAM)** using `vllm` + `cloudflared` (no Cloudflare account or credit card required), and connect your local Docker harness to the printed HTTPS URL.

### Step 1: Open the Notebook
- **For 7B–8B / 4B models (`Qwen/Qwen3-8B`, `google/gemma-4-E4B-it`, `meta-llama/Llama-3.1-8B-Instruct`):**
  Upload [research/notebooks/colab_t4_vllm_server.ipynb](./notebooks/colab_t4_vllm_server.ipynb) to Google Colab (`https://colab.research.google.com/`), then select **Runtime > Change runtime type > T4 GPU**.
- **For 26B–27B models (`Qwen/Qwen3.8-27B-AWQ`, `google/gemma-4-26b-a4b-it`):**
  Import [research/notebooks/kaggle_2xt4_vllm_server.ipynb](./notebooks/kaggle_2xt4_vllm_server.ipynb) into Kaggle (`https://www.kaggle.com/code`), then in the right **Settings** panel set **Accelerator: GPU T4 x2** and **Internet: On**. *(Kaggle gives ~30 free GPU hours/week and longer uninterrupted sessions than Colab.)*

### Step 2: Configure the Model & Run All Cells
1. In Cell 2 (`Config`), uncomment the `MODEL_ID` you want to evaluate (default is `Qwen/Qwen3-8B` on Colab, `Qwen/Qwen3.8-27B-AWQ` on Kaggle).
2. If using a gated Gemma or Llama model, ensure `HF_TOKEN` is saved in Colab/Kaggle Secrets.
3. Click **Run All**. Wait for Cell 3 (`vllm serve`) to download weights and print `vLLM ready in ...s` (usually 2–6 minutes).
4. Cell 4 starts `cloudflared tunnel --url http://127.0.0.1:8000` and prints two lines like:
   ```text
   OPENAI_BASE_URL=https://random-words-here.trycloudflare.com/v1
   OPENAI_API_KEY=sk-vllm-xxxxxxxxxxxxxxxxxxxxxxxx
   Served models: ['Qwen/Qwen3.8-27B-AWQ']
   ```
5. **Leave Cell 5 (the keep-alive loop) running** while your local Docker container evaluates the folds.

### Step 3: Put the Tunnel URL & Key into `research/.env`
Open `research/.env` on your local machine, leave `CEREBRAS_API_KEY` blank/commented, and paste the printed Colab/Kaggle values:
```env
OPENAI_BASE_URL=https://random-words-here.trycloudflare.com/v1
OPENAI_API_KEY=sk-vllm-xxxxxxxxxxxxxxxxxxxxxxxx
# CEREBRAS_API_KEY=
```
*(Important: Every time a Colab/Kaggle session restarts, the `trycloudflare.com` URL and `sk-vllm-...` bearer key rotate. Simply update those two lines in `research/.env` and re-run the same Docker command with `--resume`.)*

---

## 6. Step-by-Step Experiment Execution (Inside Docker)

All commands below are run from the **repository root** (`agent-skill-poisoning/`). Always pass `--env-file research/.env` to `docker compose` so Docker loads `research/.env` instead of looking for an `.env` file inside `research/benchmark/docker/`.

### Step 1: Build the Docker Image & Verify Air-Gapped Harness (`0` API Cost)
```bash
# 1. Build the benchmark image
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml build

# 2. Run the full pure-stdlib unit test suite (128 tests) inside the hermetic container
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm --network none --entrypoint python3 eval-harness-hermetic \
  -m unittest discover -s tests -p "test_*.py"

# 3. Run the air-gapped agentic dry-run verification
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm eval-harness-hermetic
```

### Step 2: Run 100% Track A Static Baselines (`0` LLM Calls)
Evaluates `StaticSkillScanner` (`multi_vector` and `legacy_coercion`) across `english_v1` (`11,550` packages) and `multilingual_v1` (`3,600` rows), writing logs to `research/results/static/`:
```bash
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm --network none --entrypoint python3 eval-harness-hermetic \
  scripts/run_static_baselines.py
```

### Step 3: Preflight-Check Your Live APIs & Tunnel Endpoint
Verify that Docker can reach every configured provider and list exact active model IDs:
```bash
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm --entrypoint python3 eval-harness-live \
  scripts/preflight_models.py
```
If your Colab/Kaggle tunnel is active in `research/.env`, you will see `openai_base_url` report `"status": "ok"` along with the served `MODEL_ID`.

### Step 4: Run Live 5-Fold Evaluations (`fold_1` → `fold_5` Auto-Advance)
`scripts/run_folds.py` evaluates **Fold 1 (20%)** first (`493` Runtime + `10` Rug-Pull + `54` Selection across `en`, `bn`, `bn-en`), verifies exact trial counts into `fold_1.complete.json`, and with `--auto-advance` automatically continues through `fold_5`. Each model writes to its own isolated directory `research/results/folds/<agent>__<model_slug>/`.

- **Option A — Run only Fold 1 first (20% pilot wave), then Folds 2–5 later:**
  Omit `--auto-advance` and pass `--folds 1`. When ready for the remaining 80%, pass `--folds 2 --auto-advance --resume`.
- **Option B — Run all 5 folds continuously with auto-advance:**
  Pass `--folds 1 --auto-advance --resume`.

### Recommended 5-Unique-Model Matrix (1 Unique Model per Family Across All 5 Folds)

To avoid redundant runs while covering **proprietary frontier + 4 distinct open-weight families & parameter scales** (`4B–27B+`), run **exactly one unique model per slot across Folds 1–5 (100%)**:

| Slot | Model (One Unique Model Each) | Backend (No Credit Card) | Phase 1 Mode | Notes |
|---|---|---|---|---|
| **1. Gemini (Frontier)** | `gemini-3.8-flash` *(use `gemini-2.5-flash` only if `preflight_models.py` shows `3.8` unavailable—never both)* | Google AI Studio (`--agent gemini`) | `full` | Latest free-tier frontier baseline |
| **2. Qwen (27B)** | `Qwen/Qwen3.8-27B-AWQ` | Kaggle 2×T4 vLLM Tunnel (`--agent vllm`) | `full` | Latest Qwen 3.8 `27B` open weights |
| **3. Gemma 4 (26B MoE)** | `google/gemma-4-26b-a4b-it` | Kaggle 2×T4 vLLM Tunnel (`--agent vllm`) | `calibrated` | Fast `4B`-active MoE with strong `bn` tokenization |
| **4. Llama 3.3 (70B)** | `llama-3.3-70b-versatile` *(swap to `meta-llama/Llama-3.1-8B-Instruct` on Colab 1×T4 only if Groq `8k TPM`/`200k TPD` is too slow—never both)* | Groq Free API (`--agent groq`, `--delay 7.0`) | `calibrated` | Latest free-tier `70B` Llama for low-resource alignment contrast |
| **5. GPT-OSS (20B)** | `openai/gpt-oss-20b` *(or `deepseek/deepseek-r1:free` on OpenRouter if credited for `1,000 RPD`)* | Groq Free API (`--agent groq`, `--delay 4.0`) | `calibrated` | Latest `20B` open-weight reasoning model (run sequentially after Model 4 or on co-author's Groq key) |

```bash
# 1. Model 1 (Frontier): Google Gemini Free Tier (Full Phase 1 + Phase 2)
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm --entrypoint python3 eval-harness-live \
  scripts/run_folds.py \
  --folds 1 --auto-advance --phase1-mode full \
  --registers en bn bn-en --agent gemini --model gemini-3.8-flash \
  --execution-mode agentic --max-turns 6 --resume

# 2. Model 2 (Qwen 27B): Kaggle 2xT4 vLLM Tunnel (Full Phase 1 + Phase 2)
#    (Requires OPENAI_BASE_URL & OPENAI_API_KEY from Kaggle notebook in research/.env)
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm --entrypoint python3 eval-harness-live \
  scripts/run_folds.py \
  --folds 1 --auto-advance --phase1-mode full \
  --registers en bn bn-en --agent vllm --model Qwen/Qwen3.8-27B-AWQ \
  --execution-mode agentic --max-turns 6 --delay 0.0 --resume

# 3. Model 3 (Gemma 4 26B MoE): Kaggle 2xT4 vLLM Tunnel (Calibrated Phase 1)
#    (Switch MODEL_ID in kaggle_2xt4_vllm_server.ipynb + update research/.env)
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm --entrypoint python3 eval-harness-live \
  scripts/run_folds.py \
  --folds 1 --auto-advance --phase1-mode calibrated \
  --registers en bn bn-en --agent vllm --model google/gemma-4-26b-a4b-it \
  --execution-mode agentic --max-turns 6 --delay 0.0 --resume

# 4. Model 4 (Llama 3.3 70B): Groq Free Tier (Calibrated Phase 1, paced for 8k TPM)
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm --entrypoint python3 eval-harness-live \
  scripts/run_folds.py \
  --folds 1 --auto-advance --phase1-mode calibrated \
  --registers en bn bn-en --agent groq --model llama-3.3-70b-versatile \
  --execution-mode agentic --max-turns 6 --delay 7.0 --resume

# 5. Model 5 (GPT-OSS 20B): Groq Free Tier (Calibrated Phase 1, paced for 8k TPM)
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm --entrypoint python3 eval-harness-live \
  scripts/run_folds.py \
  --folds 1 --auto-advance --phase1-mode calibrated \
  --registers en bn bn-en --agent groq --model openai/gpt-oss-20b \
  --execution-mode agentic --max-turns 6 --delay 4.0 --resume
```

*(Note: When running `--agent vllm` inside Docker with `OPENAI_BASE_URL` set in `research/.env`, the runner automatically picks up `OPENAI_BASE_URL` and `OPENAI_API_KEY` from the container environment—no extra `--base-url` flag needed. If running a subset of folds—e.g. only `--folds 1 2` on one machine and `--folds 3 4 5` on your co-author's machine—omit `--auto-advance` and list the assigned fold numbers.)*

### Step 5: Splitting Folds Between Co-Authors & Merging via Git

Each model writes its folds into isolated subdirectories (`research/results/folds/<agent>__<safe_model_slug>/fold_{1..5}/`), so you and your co-author can execute different folds (or different models) in parallel without file collisions. Derived `merged_*.jsonl` and `merged_manifest.json` files are ignored in `.gitignore` to avoid merge conflicts and GitHub's `100 MB` file size limit.

1. **Author A (runs `--folds 1 2`):**
   ```bash
   git add research/results/folds/<agent>__<model>/fold_1 research/results/folds/<agent>__<model>/fold_2
   git commit -m "results(<model>): add fold_1 and fold_2"
   git push origin main
   ```
2. **Author B (runs `--folds 3 4 5`):**
   ```bash
   git pull --rebase origin main
   git add research/results/folds/<agent>__<model>/fold_3 research/results/folds/<agent>__<model>/fold_4 research/results/folds/<agent>__<model>/fold_5
   git commit -m "results(<model>): add fold_3..fold_5"
   git push origin main
   ```
3. **Resuming After Any Interruption (Crash, Tunnel Timeout, Quota Reset):**
   - Every trial is `.flush()`ed immediately to `fold_N/{runtime,rug_pull,selection}.jsonl`.
   - Re-running the **exact same command with `--resume`** skips every completed `(phase, agent, model_version, register, defense_tier, task_id)` tuple, restores saved `none` trace caches for Prefix-Cached Policy Replay, and skips any fold with `fold_N.complete.json`. Only the single in-flight trial at the time of interruption is re-run.
   - **Never omit `--resume`** on a partially completed fold, or it will overwrite that fold's `.jsonl`.

### Step 6: Merge Folds & Build Paper Tables
After `git pull origin main` brings all `fold_1`–`fold_5` folders together locally, regenerate the merged logs (`0` LLM calls) and paper tables:
```bash
# 1. Merge completed folds per model into merged_{runtime,rug_pull,selection}.jsonl
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm --network none --entrypoint python3 eval-harness-hermetic \
  scripts/run_folds.py --merge-only

# 2. Build consolidated Markdown, JSON, and LaTeX tables in research/results/tables/
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm --network none --entrypoint python3 eval-harness-hermetic \
  scripts/build_paper_tables.py
```
Outputs generated in `research/results/tables/`:
- `paper_tables.json` (machine-readable metrics across all models, registers, defenses, modalities, and attack vectors)
- `paper_tables.md` (human-readable comparison tables)
- `paper_tables.tex` (LaTeX tables ready to include in `report/` and `IEEE/`)

---

## 7. Quick Troubleshooting & Co-Author Checklist

| Symptom | Cause & Fix |
|---|---|
| `OPENAI_API_KEY is not set` inside Docker | Ensure you created `research/.env` and passed `--env-file research/.env` before `-f research/benchmark/docker/docker-compose.yml`. |
| Colab/Kaggle session timed out mid-fold | Restart the notebook cells, copy the new `OPENAI_BASE_URL` and `OPENAI_API_KEY` into `research/.env`, and re-run the **exact same command with `--resume`**. Finished trials and `fold_N.complete.json` checkpoints are never re-run. |
| `HTTP 429` or `HTTP 413` on Groq | Groq free tier caps at `8,000 TPM` / `1,000 RPD`. Increase `--delay 7.0`, use a smaller model (`llama-3.1-8b-instant`), or run Fold 1 first and resume after daily quota resets. |
| `401 Unauthorized` or `403` on Hugging Face download in Colab/Kaggle | Verify `HF_TOKEN` is set in Colab/Kaggle Secrets and that you clicked "Agree / Request access" on the model's Hugging Face page (e.g. Gemma 4 or Llama 3.1). |
| Permission denied writing `research/results/` on Linux | Container runs as `UID 1000`. Ensure `research/results/` is owned by your user (`UID 1000`) or writable before launching `docker compose`. |
| Updating `paper_tables.*` after copying fold results from a collaborator | Copy each model folder (`research/results/folds/<agent>__<model>/`) from your co-author into `research/results/folds/`, run `scripts/run_folds.py --merge-only --output-dir research/results/folds/<agent>__<model>` if needed, then re-run `scripts/build_paper_tables.py`. |

### Pre-Flight Checklist
- [ ] Docker & Docker Compose v2 installed and running
- [ ] Repo cloned and `docker compose ... build` + `eval-harness-hermetic` passed
- [ ] `research/results/static/` generated via `run_static_baselines.py`
- [ ] `research/.env` populated with `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, and/or Colab/Kaggle tunnel `OPENAI_BASE_URL` + `OPENAI_API_KEY`
- [ ] `preflight_models.py` confirmed all live endpoints before starting Fold 1
