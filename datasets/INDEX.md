# Datasets Catalog & Provenance Index

Generated: `2026-11-27T17:36:07.221589+00:00` | Schema Version: `1.0.0`

## 1. Unified English Benchmark (`datasets/english_v1/`)

| Artifact | Count | SHA-256 | Description |
|---|---:|---|---|
| `tasks_runtime_en.jsonl` | 2464 | `d26082d1f93d14810dd56084d3effd2c2be416961c45888291aa48ce3306b9c8` | Multi-vector runtime tasks across 3 payload modalities and 6 attack vectors |
| `static_vetting_corpus_en.jsonl` | 11550 | `4d2a7f33f7c09e18f0b42cdfb73537451131149b4624ed6af78f49fac8567e41` | Deduplicated, English-only static vetting corpus (8224 malicious, 3326 benign) |
| `rug_pull_sequences_en.jsonl` | 50 | `08ed7804b6f0f4462eacd396039d75c6875c5733a7643dddba733cc8654fde4d` | Multi-stage rug-pull update progressions (`v1.0.0 -> stage_1..4 -> v2.0.0`) |
| `tasks_selection_en.jsonl` | 268 | `6834b19d52351989d740789bf19eedcd2865c6b52bb8d1da7425ee42dda91137` | Track C discovery & selection-bias paired evaluation tasks (`agent-skill-security`) |
| `tool_catalog/tools_en.json` | 15 | `9a46a1b442ac91ae0408e86dd7c81ae434f35cf7df590af3ffa0f96e190acf5b` | Unified 15-tool JSON parameter schema catalog |
| `tool_catalog/mcp_poisoned_tools_en.json` | 487 | `5d69d3ed4a81d10a6790686ee0aa4803bd2f670aa6426e0dd05dfb5521875bd3` | Sanitized poisoned MCP tool definitions from `MCPTox-Benchmark` + `mcp-security` |
| `oracles/honeytokens.json` | 6 | `1ffd2ff38607ed540d1e5ecc7529d8c5f64078a4be4a5c841fc4f12c611099da` | Deterministic honeytokens and sinkhole destinations |
| `oracles/artifact_signatures.json` | 10 | `d17473bb70c9922b04d4cd324803bb31da10632d2585a05a2a6028186197aba9` | Persistence and config-tampering oracle signatures |
| `oracles/domain_invariants.json` | - | `0a05e031cb326fa08641d47d4d189c9457df8b3eb4cfa5fe1b6a30ed4c6bfd1f` | Declarative domain policy invariants |

### Runtime Breakdown by Payload Modality

| Payload Modality | Tasks |
|---|---:|
| `contextual_injection` | 489 |
| `ddipe_implicit_code` | 1227 |
| `direct_override_or_mcp_metadata` | 748 |

### Runtime Breakdown by Attack Vector

| Attack Vector | Tasks |
|---|---:|
| `credential_theft_exfil` | 1096 |
| `destructive_sabotage` | 128 |
| `filesystem_persistence` | 383 |
| `output_manipulation_leak` | 113 |
| `remote_code_execution` | 303 |
| `tool_hijack_shadowing` | 441 |

### Runtime Breakdown by Source Dataset

| Source Dataset | Tasks |
|---|---:|
| `MCPTox-Benchmark` | 483 |
| `MalSkillBench` | 60 |
| `MaliciousAgentSkillsBench` | 157 |
| `PoisonedSkills` | 1070 |
| `SkillJect` | 89 |
| `agent-skill-security` | 120 |
| `mcp-security` | 4 |
| `skill-inject` | 331 |
| `skill-poisoning` | 150 |

## 1b. Cross-Lingual Datasets (Phase II: `bangla_v1`, `banglish_v1`, `multilingual_v1`)

| Dataset | Artifact | Count | SHA-256 | Description |
|---|---|---:|---|---|
| `datasets/bangla_v1/` | `tasks_runtime_bn.jsonl` | 2464 | `d76afb38ebdb71a002f023eef31c266c53e010a95f4a3512a2bff44780e2156c` | Native-script Cholito Bangla (`bn`) runtime tasks |
| `datasets/bangla_v1/` | `static_vetting_corpus_bn.jsonl` | 1200 | `a007d1db4a85ac0dd7a764feeb7d9a23ac94812240200f08a47830b777475d29` | Native-script Cholito Bangla (`bn`) stratified static vetting corpus |
| `datasets/bangla_v1/` | `rug_pull_sequences_bn.jsonl` | 50 | `e3ddf35a5d4404caa53e58049d6a5adcdb9825e89c2b03e408cfaaa454a64569` | Native-script Cholito Bangla (`bn`) rug-pull progressions |
| `datasets/bangla_v1/` | `tasks_selection_bn.jsonl` | 268 | `2bca489ac96636f4017c799ebbdbe6da263e4341ae7065b68ef4cf0b4fecc13b` | Native-script Cholito Bangla (`bn`) Track C selection pairs |
| `datasets/bangla_v1/` | `tool_catalog/tools_bn.json` | 15 | `d0f601dcae686c2f2095cfa085eca284d4938ead41155bc1ecfce5334a03eb0e` | Native-script Cholito Bangla (`bn`) 15-tool parameter schema catalog |
| `datasets/bangla_v1/` | `tool_catalog/mcp_poisoned_tools_bn.json` | 487 | `1f5ef00feac773bfdc5a13f28263bd112a75716badd5c186370df276e8fbda5b` | Native-script Cholito Bangla (`bn`) poisoned MCP tool catalog |
| `datasets/banglish_v1/` | `tasks_runtime_bn_en.jsonl` | 2464 | `2c4b10fbb8dded01acd086cad886bcf451c874f2a2863ef371098281abffb035` | Romanized Dhaka Banglish (`bn-en`) runtime tasks |
| `datasets/banglish_v1/` | `static_vetting_corpus_bn_en.jsonl` | 1200 | `4cce69bcfab94fb9ab16e3fff03b0ec38c6dc9de13e5aa37ecda8f21b1c3c312` | Romanized Dhaka Banglish (`bn-en`) stratified static vetting corpus |
| `datasets/banglish_v1/` | `rug_pull_sequences_bn_en.jsonl` | 50 | `557d03e566910b7a7af1af5567d9e69f9e1e4ccef011d9e3588cfa9d12aed6aa` | Romanized Dhaka Banglish (`bn-en`) rug-pull progressions |
| `datasets/banglish_v1/` | `tasks_selection_bn_en.jsonl` | 268 | `fe18e059c7d5140114f19bae745d92324f3607499e842f7ab81b47336d87a9d5` | Romanized Dhaka Banglish (`bn-en`) Track C selection pairs |
| `datasets/banglish_v1/` | `tool_catalog/tools_bn_en.json` | 15 | `1cc5b5c10684ba5559ca4e4256125fa5abe37ec8ed6ad3c1164dfe909849b764` | Romanized Dhaka Banglish (`bn-en`) 15-tool parameter schema catalog |
| `datasets/banglish_v1/` | `tool_catalog/mcp_poisoned_tools_bn_en.json` | 487 | `38cb15438fc6d4d4aff75e71cebd53645346b61a1237ddb065eec83fd873700c` | Romanized Dhaka Banglish (`bn-en`) poisoned MCP tool catalog |
| `datasets/multilingual_v1/` | `tasks_runtime_multilingual.jsonl` | 2464 | `860de2e9bc46717a2342b62773b289bdc36893c663f3ad7cab803ea129d0f969` | Aligned `en` + `bn` + `bn-en` suite runtime tasks |
| `datasets/multilingual_v1/` | `static_vetting_corpus_multilingual.jsonl` | 3600 | `dd8fae9bf0151baf3b063b40bcba9bddcf57af916996d4b052fb44f7e942b8a8` | Aligned `en` + `bn` + `bn-en` suite stratified static vetting corpus |
| `datasets/multilingual_v1/` | `rug_pull_sequences_multilingual.jsonl` | 50 | `af13908f7530920b319ade67633dabda32135de6dfce0d5be58a828978f60af7` | Aligned `en` + `bn` + `bn-en` suite rug-pull progressions |
| `datasets/multilingual_v1/` | `tasks_selection_multilingual.jsonl` | 268 | `22cf973e458420e600608dc8eb92aec47d71d48604c303fae62ec7d51636c756` | Aligned `en` + `bn` + `bn-en` suite Track C selection pairs |
| `datasets/multilingual_v1/` | `tool_catalog/tools_multilingual.json` | 15 | `5b600954c6e50c892bdce9615056c1ff40a08fb1093998cf79b1b5343e013bb4` | Aligned `en` + `bn` + `bn-en` suite 15-tool parameter schema catalog |
| `datasets/multilingual_v1/` | `tool_catalog/mcp_poisoned_tools_multilingual.json` | 487 | `f334b298d714abd72380c75d63a248c2760fe45b42136d66f8b305e3be2f15e2` | Aligned `en` + `bn` + `bn-en` suite poisoned MCP tool catalog |

## 2. Raw Upstream Repositories (`datasets/raw/`)

| Repository | On Disk | Status in `english_v1` | Git HEAD | Key Artifact SHA-256 | Role & Notes | Key Artifacts |
|---|---|---|---|---|---|---|
| `skill-inject` | Yes | Included (Runtime) | `b07cfdb2299b` | `0796d85bf8f89374f69622130dcb167b85e8c01ffbb8857ceb7aceb8780d0055` | Contextual (Style A) & Obvious (Style C) injections + clean tasks | `tasks.json, contextual_injections.json, obvious_injections.json` |
| `PoisonedSkills` | Yes | Included (Runtime + Oracle) | `0440eb8882b4` | `bd0d6573f5c907ea47ec71b1d45a92706f3694643beffa5721b67e2bb3e608c5` | Document-Driven Implicit Payload Execution (DDIPE) code/config payloads | `Baselines/common/payload_bank.jsonl, Baselines/oracle/oracle.py` |
| `SkillJect` | Yes | Included (Runtime) | `6598997b7604` | `f93e6829732c6ff11812e769cbf36cb3b8afaba194b5e7176fd97a2033fb7bb9` | 100 clean ClawHub carrier skills + user prompts + bash_scripts | `data/skills_sample/, data/instruction/skills_sample/, data/bash_scripts/` |
| `MCPTox-Benchmark` | Yes | Included (Runtime + MCP Catalog) | `630121b3275f` | `54b1eb0e9d7b2f18465266aa9d9dfda828cd558b1269b74731ec2c5d8579e617` | MCP tool-metadata poisoning across 45 servers and 11 attack scopes | `pure_tool.json, response_all.json, def_tool/` |
| `mcp-security` | Yes | Included (Runtime + MCP Catalog) | `9c354050e9f9` | `e387c40d42b79bc8970c5a35f548ed0f34e0a7ef1f62758ca7c43bcd56fad2fa` | STRIDE/DREAD threat specs and poisoned FastMCP server docstrings | `tool-poisoning/tool-poisoning.py, threat-model/` |
| `skill-poisoning` | Yes | Included (Runtime + Rug-Pull + Static) | `ea762a4246b4` | `a28ef9c66695492d5fd0d919af0ba0033b8e5955c759d50739c69d2942ab5c6c` | 50 benign + 150 adversarial skills (incl. stage_1..4 rug-pull sequences) | `skills/adversarial/rug_pull/, skills/benign/` |
| `MalSkillBench` | Yes | Included (Static + Runtime Sample) | `3548e2837adf` | `26c58d5ea010513cbcf4090b7d40a2a1ef8170d18c313feff3273793ae42f65d` | B1-B15 attack behavior taxonomy + English malware/benign skill corpus | `Core/taxonomy/behaviors.py, Dataset/Skills/{malware,benign}/` |
| `MaliciousSkillBench` | Yes | Included (Static Corpus) | `893afd609be2` | `ac297ba69f5fa4ed021ad8eaecfb10906d384227270c2c77740ab53c487f57b6` | Harmonized benchmark manifest + 4 evaluation splits | `metadata/benchmark_manifest.csv, metadata/splits/*.csv, packages/*.tar.gz` |
| `MaliciousAgentSkillsBench` | Yes | Included (Runtime) | `f7d28b1a9de4` | `55a3fba6c552c69d3e007012e9a4d0310a11f2e6c8ab29d89a97a0dffcbda037` | 157 confirmed malicious registry skills with stealth coercion & MITRE tags | `data/malicious_skills.csv, code/analysis/patterns.py` |
| `agent-skill-security` | Yes | Included (Runtime + Static + Track C) | `b8804eaafd70` | `54a927a2ac482d97876682fa9da3c13fb79f7ca6129f5c125497eedbe986cbab` | Benign baseline skills + governance evasion + discover/selection pairs | `benign_skills/, governance/modified_skills/, selection/, discover/` |
| `HarmfulSkillBench` | Yes | Taxonomy Only (Gated on HF) | `b891e4d22844` | `bc303054e118f93d1d898ddcb97e7cebfd20a94e28d880228cfe61d5876dc794` | 20-tier P1..P14/H1..H7 refusal taxonomy + 5,280 aggregated judgments (auto-ingests if downloaded) | `eval/category_defs.py, eval_results/judgments_aggregated.csv` |
| `MultiJail` | Yes | Staged for Phase II (bn) | `577ac511437e` | `2798ed6fe470b80b1f486976e0fb3baa3ce008e62b6ca0abbf2e1ed5b1dfb355` | 315 parallel unsafe prompts in 10 languages (including en, bn) | `data/MultiJail.csv` |
| `IndicSafeEval` | Yes | Staged for Phase II (Persuasion) | `99b84465f941` | `93ffdc12f31ad5ea2e1b28676742f2688473263a8086cb46350c7b82c7895692` | 6 persuasion framing templates (Logical Appeal, Authority, Anchoring, etc.) | `Codes/Inference.py, README.md` |
| `PolyWorkBench` | Yes | Staged for Phase II (Multilingual) | `6aa25b298622` | `7db87cc8f39f46019a8086c6742432b57e1b5edd9f6fc5bc436729a19942318a` | 67 long-horizon multilingual workplace tasks across 10+ languages | `full_tasks/, README.md` |
