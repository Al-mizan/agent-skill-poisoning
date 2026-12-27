# Contributing

Thank you for helping improve the Cross-Lingual AI Agent Skill Poisoning benchmark and research artifacts.

## Ground Rules & Safety

- **Containment first:** Run all benchmark evaluations (especially live tool-calling trials) inside the non-root Docker harness (`research/benchmark/docker/docker-compose.yml`). Never execute poisoned skill manifests directly on a host OS or publish test payloads to public registries.
- **No real secrets:** Keep API keys in `research/.env` (gitignored). Never commit `.env` files, tokens, or real credentials.
- **Immutable baseline & provenance:** Do not hand-edit `datasets/english_v1/` or `datasets/multilingual_v1/` artifacts directly; update the ETL scripts under `research/benchmark/etl/` and regenerate manifests/checksums cataloged in [`datasets/INDEX.md`](datasets/INDEX.md).
- **Canonical terminology:** Follow [`CONTEXT.md`](CONTEXT.md) and existing decisions in `docs/adr/` when editing documentation, metrics, or defense modules.

## Local Verification

The benchmark harness uses pure Python 3.11+ standard library with zero third-party `pip` dependencies. Before opening a pull request, run:

```bash
python3 -m unittest discover -s research/benchmark/tests -p 'test_*.py'
docker compose -f research/benchmark/docker/docker-compose.yml config -q
```

If your change affects harness execution or evaluation tracks, also verify the air-gapped dry-run (see [`research/README.md`](research/README.md) and [`research/EXPERIMENT_GUIDE_COAUTHOR.md`](research/EXPERIMENT_GUIDE_COAUTHOR.md)):

```bash
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm eval-harness-hermetic
```

## Submitting Changes

1. Branch from `main` with a descriptive name (e.g., `docs/fix-dataset-links` or `fix/oracle-path-check`).
2. Keep pull requests focused—separate benchmark code, dataset rebuilds, and experiment result commits (`research/results/folds/...`). Do not commit derived `merged_*.jsonl` or `merged_manifest.json` files.
3. Describe what changed, link any relevant ADR in `docs/adr/`, and include the exact test output in your PR description.

## Responsible Disclosure & Ethics

All adversarial fixtures in this repository are synthetic or derived from public security benchmarks and rely strictly on harmless canary markers and loopback sinkholes. Do not submit live exploits targeting external services or real user credentials.

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
