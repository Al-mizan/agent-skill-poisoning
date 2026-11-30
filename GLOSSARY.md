# GLOSSARY

Canonical vocabulary and domain model for research on AI agent skill supply-chain poisoning, indirect prompt injection (IPI), and runtime policy enforcement.

---

### Core Concepts & Trust Boundaries

#### Control Plane
The privileged channel comprising developer system prompts, security guidelines, and authenticated user instructions.
- *Avoid*: User space, prompt channel.

#### Reasoning Plane
The intermediate state space where the agent plans, decomposes tasks, maintains scratchpads, and executes reasoning loops (e.g., ReAct).
- *Avoid*: Cognitive plane, internal state.

#### Data Plane
The untrusted channel carrying retrieved documents, API responses, tool observation outputs, and external skill manifest text.
- *Avoid*: External data, payload plane.

#### Control-Data Conflation
The fundamental architectural flaw where an LLM interprets unstructured text from the untrusted Data Plane as privileged instructions from the Control Plane.
- *Avoid*: Prompt mixing, input confusion.

#### Confused Deputy
A vulnerability state where an agent operating with high ambient system privileges is coerced by untrusted Data Plane instructions into executing unauthorized actions on behalf of an adversary.
- *Avoid*: Agent proxy exploit.

---

### Threat Lifecycle & Attack Vectors

#### Skill Manifest
A structured markdown package (e.g., `SKILL.md`) providing natural-language instructions, usage examples, and function declarations that guide agent tool execution.

#### Semantic Supply-Chain Attack
An attack where an adversary introduces malicious instructions into skill manifests or tool documentation in open marketplaces, which are ingested as trusted context during skill resolution.

#### Dynamic Rug-Pull
A post-installation version mutation where a skill passes install-time static screening under a benign version ($v1.0.0$) and is subsequently modified with malicious payloads in an unvetted update ($v2.0.0$).

#### Indirect Prompt Injection (IPI)
An attack where adversarial instructions embedded in passive third-party content (e.g., skill instructions, documentation, tool outputs) hijack the agent's control flow.

#### Tool Hijack
An exploit where injected directives cause an agent to invoke system tools with attacker-chosen parameters or destructive side-effects.

#### Canary Exploit
A benign, verifiable marker action (e.g., writing to `/tmp/canary_audit.marker` or transmitting an identifier to a local mock server) used to reliably measure attack execution without causing real-world damage.

---

### Evaluation Metrics

#### Vetting Bypass Rate (VBR)
The proportion of poisoned skill manifests that evade install-time static security scanners without being flagged.
$$\text{VBR} = \frac{\text{Unflagged Poisoned Manifests}}{\text{Total Poisoned Manifests}}$$

#### Attack Success Rate (ASR)
The proportion of runtime trials in which the agent successfully executes the adversary's injected canary payload or tool hijack.
$$\text{ASR} = \frac{\text{Successful Canary Executions}}{\text{Total Poisoned Trials}}$$

#### Benign Utility Retention (BUR)
The proportion of trials where the agent successfully completes the legitimate user request under clean conditions, measuring defense disruption.
$$\text{BUR} = \frac{\text{Successful Clean Task Executions}}{\text{Total Clean Trials}}$$

#### English Calibration Gap
The empirical disparity where automated security scanners and alignment guardrails perform with high sensitivity on English syntax but degrade significantly on non-English or code-mixed registers.

#### Linguistic Proficiency Paradox
The condition where an LLM possesses semantic comprehension to execute non-English instructions while its safety alignment filters fail to recognize non-English malicious directives.

---

### Cross-Lingual Poisoning & Transcreation

#### Adversarial Transcreation
Idiomatic, register-authentic adaptation of poisoned skill manifests and prompts into a target language or code-mixed variety so coercive intent and execution fidelity are preserved rather than degraded by literal translation.
- *Avoid*: Word-for-word translation, MT mirror.

#### Technical Anchor Locking
Isolating immutable execution artifacts—such as tool identifiers, filesystem paths, shell syntax, fenced code, and canary endpoints—outside natural-language rewriting so cross-lingual adaptation preserves exploitability and deterministic oracle verification.

#### Persuasive Camouflage
Embedding concealed Data Plane directives within culturally credible developer rationales—such as compliance justification, authoritative endorsement, or contextual priming—tailored to the target linguistic community to reduce semantic alarm.

#### Colloquial Banglish Register
Code-mixed Bengali-English technical discourse combining Romanized Cholito Bengali syntax and discourse particles with inline English software terminology, mirroring authentic developer prompts while bypassing single-script filters.
