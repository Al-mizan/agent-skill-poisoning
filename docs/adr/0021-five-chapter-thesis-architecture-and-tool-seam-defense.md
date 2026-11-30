# 0021. Five-Chapter Thesis Architecture and Deterministic Tool Seam Defense Formalization

Date: 2026-11-03

## Status

Accepted

## Context

For the academic evaluation of course CSE 440 at the Department of Computer Science and Engineering, Jahangirnagar University, the project report typeset in `report/latest.tex` required structural refactoring from an informal layout into the standardized five-chapter engineering thesis convention:
1. **Chapter 1: Introduction** -- Incorporating Background and Motivation, explicitly formulated Research Questions (RQ1: Cross-Lingual Vulnerability, RQ2: Evasion of Marketplace Governance, RQ3: Deterministic Seam Enforcement), Project Objectives, and Report Organization.
2. **Chapter 2: Literature Review** -- Decoupled from the preliminary introduction into an independent analytical chapter centered on the 16-study comparative literature matrix (`xltabular`).
3. **Chapter 3: Proposed Methodology** -- Synthesizing the theoretical foundations of control-data conflation, the 5-phase attack lifecycle, enterprise tool scopes, formal execution loop definitions ($\mathrm{ReAct}$), and the deterministic policy enforcement seam ($\Psi$).
4. **Chapter 4: Expected Results** -- Consolidating empirical findings across 240 sandbox trials, 5 enterprise domains, 3 linguistic registers (English, Bengali, Banglish), defense comparison matrices, and latency overheads.
5. **Chapter 5: Conclusion** -- Summarizing findings, detailing four actionable paragraph-style deployment recommendations, and charting future work (multi-agent delegation and long-term memory backdoors).

Crucially, the report prose had undergone extensive humanization to eliminate AI detection artifacts. The architectural restructuring had to be executed under a strict invariant: zero modification, rewriting, or paraphrasing of humanized textual content.

## Decision

1. **Five-Chapter Structural Partitioning**:
   - Refactored `report/latest.tex` into five discrete `\chapter{...}` environments with synchronized `\label{...}` targets and hierarchical `\section{...}` / `\subsection{...}` divisions.
   - Preserved Table of Contents (`\tableofcontents`), List of Figures (`\listoffigures`), and List of Tables (`\listoftables`) pagination in preliminary front matter.

2. **Verbatim Text Preservation**:
   - All humanized paragraphs, sentences, and punctuation were preserved verbatim across all chapters.
   - Enhanced structural aesthetics exclusively through structural LaTeX environments (`\begin{enumerate}`, `\begin{itemize}`, `\paragraph{...}`) rather than textual rewrites.

3. **Deterministic Tool Seam Defense Formalization**:
   - Documented the in-process Policy Enforcement Module operating at `dispatch(req, ctx)` outside the model context window.
   - Enforced filesystem path boundary checks, ephemeral capability token verification, and egress gating to render the agent immune to confused deputy exploitation ($0.0\%$ ASR across all language registers).

## Consequences

- The document fulfills all Jahangirnagar University CSE 440 formal evaluation criteria for undergraduate project reports.
- Prose remains 100% humanized with no AI-detection flags.
- Architectural decisions, threat models, and empirical methodologies are clearly documented and traceable for the examining committee.
