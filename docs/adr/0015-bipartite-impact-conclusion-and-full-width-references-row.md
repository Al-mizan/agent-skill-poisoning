# 0015. Bipartite Impact & Conclusion Row, Full-Width References, and Title Evolution

Date: 2026-11-01

## Status

Accepted

## Context

Following empirical presentation milestones and initial conference poster feedback, three structural and qualitative improvements were identified:
1. **Header Title Streamlining**: The previous header title (*"Cross-Lingual Agent Skill Poisoning: Active Runtime Exploitation and Deterministic Authorization in Tool-Using LLM Agents"*, 117 characters) was overly verbose. A punchy, authoritative title—*"From Skills to Threats: Cross-Lingual Poisoning in LLM Agents"*—better captures the fundamental thesis and threat vector while allowing increased whitespace around the institutional crest and QR badge.
2. **Qualitative Concluding Consolidation**: Section 6 (*Security Impact*), Section 7 (*Conclusion*), and Section 8 (*Future Work*) previously occupied three separate columns in Tier 4. However, Conclusion and Future Work represent the dual facets of synthesis and roadmap. Consolidating them into a unified section (*"7. Conclusion & Future Work"*) paired side-by-side with *"6. Security Impact"* produces a balanced two-column qualitative row (Tier 4) with generous horizontal width (~1,295px per column).
3. **Academic Reference Integration**: Standard academic conference presentation mandates explicit attribution of landmark prior art. Grounding the research in foundational indirect prompt injection, dynamic agent benchmarks, multilingual agent security, and skill supply-chain vulnerabilities requires dedicated citation real estate.

## Decision

1. **Header Title Evolution**:
   - Updated the primary poster title to:
     ```html
     <h1 class="header-title">
       From Skills to Threats: <br>
       <span class="highlight-blue">Cross-Lingual Poisoning in LLM Agents</span>
     </h1>
     ```
   - Maintained two-line vertical hierarchy with brand cyan-blue styling on the active exploitation clause, harmonizing with the 2,632px masthead.

2. **Bipartite Qualitative Tier (Tier 4)**:
   - Configured Tier 4 as a two-column grid (`grid-template-columns: 1fr 1fr; height: 310px;`):
     - **Column 1 (`6. Security Impact`)**: Retains the 3 foundational security takeaways: Supply-Chain Exposure (100% VBR), Self-Policing Impossibility (15.4%–23.1% utility loss), and Deterministic Seam Paradigm (0.0% ASR, 0.037 ms overhead).
     - **Column 2 (`7. Conclusion & Future Work`)**: Integrates 2 core empirical conclusions (universal cross-lingual blindspot + deterministic seam defense proof) and 1 priority roadmap direction (MCP standardization & swarm delegation).

3. **Full-Width Academic References Row (Tier 5)**:
   - Added Tier 5 as a dedicated full-width panel (`grid-template-columns: 1fr; height: 200px;`) at the base of `.poster-body`.
   - Populated the panel with 4 landmark reference cards in a 4-column horizontal grid (`grid-template-columns: repeat(4, 1fr); gap: 12px;`):
     1. **Li et al. (2026)**: *PolyWorkBench: Benchmarking LLM Agents for Cross-Lingual Long-Horizon Workflows* (`arXiv:2607.06008`).
     2. **Saha, Faghih, & Feizi (2026)**: *Under the Hood of SKILL.md: Semantic Supply-chain Attacks on AI Agent Skill Registry* (`arXiv:2605.11418`).
     3. **Schmotz et al. (2026)**: *SKILL-INJECT: Measuring Agent Vulnerability to Skill File Attacks* (`arXiv:2602.20156`).
     4. **Hofman et al. (2026)**: *MAPS: A Multilingual Benchmark for Agent Performance and Security* (*Findings of EACL 2026*).
   - Styled cards with custom monospace badge chips, bold lead authors, italicized paper titles, and conference/journal venue metadata.

4. **Vertical Geometry Rebalancing**:
   - Rebalanced tier heights to preserve the exact 3,600px canvas budget:
     - Tier 1: `665px`
     - Tier 2: `825px`
     - Tier 3: `905px`
     - Tier 4: `310px`
     - Tier 5: `200px`
     - Sum of tiers: $665 + 825 + 905 + 310 + 200 = 2,905\text{ px}$.
   - Verified that all five tiers report zero scroll overflow (`scrollHeight <= clientHeight`).

5. **Bidirectional Repository Parity**:
   - Synchronized all HTML markup, vector PDF assets, and 150/300 DPI rasters across both `poster/` and `poster_v2/`.

## Consequences

- The poster now features a complete scholarly bibliography adhering to formal academic conference standards.
- Tier 4 columns enjoy 53% greater width, eliminating line crowding and allowing effortless reading from standing distance.
- The new header title delivers punchy, immediate clarity for conference attendees walking past the poster board.
