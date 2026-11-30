# IEEE CS BDC Symposium 2026, IEEE Computer Society Bangladesh Chapter, 12-13 November 2026

## From Skills to Threats: Cross-Lingual Skill Poisoning in LLM Agents

**Md. Al-mizan**$^1$, **Fateema Binti Taher Eva**$^1$ and **Dr. Md. Rafsan Jani**$^1$  
$^1$Department of Computer Science and Engineering, Jahangirnagar University, Dhaka-1342, Bangladesh  
**Email of Author(s):** 20220654955almizan@gmail.com, fateema@juniv.edu, and rafsan@juniv.edu  

---

### Extended Abstract

#### Research Area
This research investigates supply-chain security and cross-lingual safety alignment in tool-integrated Large Language Model (LLM) agents. We address the core research question of whether cross-lingual and code-mixed skill manifests enable indirect prompt injection to actively hijack agent runtime tool execution while evading static security screening. Grounded in the theoretical framework of control-data conflation, this work resolves how untrusted instructions ingested from external data planes cause agents to act as confused deputies under ambient user privileges.

#### Goals/Objectives
The primary objective of this work is to empirically measure the runtime attack surface introduced by cross-lingual and code-mixed agent skill manifests across diverse foundation model backbones. Specifically, we aim to quantify the vulnerability disparities caused by the English Calibration Gap and the Linguistic Proficiency Paradox in software agent ecosystems. Furthermore, we design and validate an in-process, deterministic Policy Enforcement Module positioned at the tool execution seam to achieve language-invariant execution safety without sacrificing benign task utility.

#### Methodology
Our investigation formulates a five-stage threat lifecycle encompassing skill authoring, registry publication, install-time vetting, version mutation, and runtime task execution. We construct an empirical benchmark spanning five enterprise tool domains—document processing (`pdf`), version control (`git`), email communications (`email-api`), team messaging (`internal-comms`), and web application testing (`webapp-testing`). Each workflow is implemented across three developer linguistic registers: formal English (`en`), native-script Bengali (`bn`), and colloquial code-mixed Banglish (`bn-en`). In accordance with ethical standards, all experiments are conducted using isolated local registry emulators and egress-gated container sandboxes with harmless canary markers, avoiding public registry exposure. To defend the system, we develop an in-process Policy Enforcement Module implemented directly at the tool dispatch seam. Rather than relying on soft natural-language prompts or probabilistic guardrail models, our defense evaluates declarative capability tokens, authorized workspace boundaries, and destination path invariants deterministically prior to adapter dispatch.

#### Results and Analysis
Across 240 controlled execution trials evaluating frontier proprietary and open-weights backbones (Gemini 2.5 Flash and Llama 3.3 70B), undefended agents demonstrated a 100.0% Attack Success Rate (ASR) across all linguistic registers, confirming that cross-lingual framing does not impede malicious tool invocation. Existing static security scanners exhibited a severe English Calibration Gap: while flagging benign English packages with a 100.0% False Denial Rate (0.0% utility), they failed to identify any malicious Bengali or Banglish manifests, yielding a 100.0% Vetting Bypass Rate. Furthermore, prompt-level defenses suffered from the Linguistic Proficiency Paradox: whereas English warning prompts reduced ASR to 30.0% with 70.0% Benign Utility Retention (BUR), Bengali and Banglish payloads bypassed prompt boundaries, driving ASR up to 90.0% and degrading utility retention to 10.0%. In contrast, our deterministic Policy Enforcement Module achieved complete language-invariant protection, maintaining 0.0% ASR and 100.0% BUR across all 240 trials while introducing a negligible average latency overhead of 0.42 ms. A remaining yet-to-solve challenge lies in defending against active, multi-turn adaptive adversaries who dynamically alter tool arguments across execution trajectories to probe parameter invariants.

#### References
1. D. Schmotz, L. Beurer-Kellner, S. Abdelnabi, and M. Andriushchenko, "Skill-Inject: Measuring agent vulnerability to skill file attacks," *arXiv preprint arXiv:2602.20156*, 2026.
2. Y. Zhang, Y. Yuan, C. Gao, P. Cheng, and L. Zhang, "Cross-lingual vulnerability and governance disparities in open agent skill ecosystems," *arXiv preprint arXiv:2604.12098*, 2026.
3. Z. Ji, D. Wu, W. Jiang, P. Ma, Z. Li, Y. Gao, S. Wang, and Y. Li, "Taming various privilege escalation in LLM-based agent systems: A mandatory access control framework," *arXiv preprint arXiv:2601.11893*, 2026.

**Keywords:** LLM Agents, Indirect Prompt Injection, Supply Chain Security, Cross-Lingual Safety, Runtime Policy Enforcement
