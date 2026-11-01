# 0020. Academic Report LaTeX Architecture, Layout Geometry, and Cover Page Design

Date: 2026-11-01

## Status

Accepted

## Context

For the final project submission of course CSE 440 at the Department of Computer Science and Engineering, Jahangirnagar University, the research findings documented in `report/CSE_440_Project_Report.md` must be typeset into an official, publication-quality LaTeX report (`report/main.tex`). 

The document layout and typography required addressing multiple physical page constraints:
1. Multi-page table truncation: The 16-row comparative literature matrix overflowed standard single-page float boxes.
2. Caption ordering: Conforming to departmental requirements where captions for both figures and tables appear directly beneath/after the visual element.
3. Overfull horizontal boxes: Wide formal invariant equations, long publication URLs, and algorithm code blocks exceeding print margins.
4. Float centering and whitespace gaps: Default LaTeX float fractions leaving large empty gaps above mid-page floats.
5. Image scaling: Standardizing all technical figures to 100% text width (`\textwidth`).
6. Front-matter ordering: Aligning preliminary page sequence (Abstract vs. Table of Contents).

## Decision

1. **Multi-Page Table Architecture (`xltabular`)**:
   - Replaced single-page `tabularx` float for Table 1.1 with `xltabular`, allowing the 16-row literature matrix to break naturally across pages with repeating continuation headers (`\endhead`) and page-transition footers (`\endfoot`).
   - Positioned table caption directly in `\endlastfoot`, ensuring the table title and reference label appear after the data rows.

2. **Unified Bottom-Caption Placement**:
   - Standardized all table captions (Table 1.1, Table 3.1, Table 4.1, Table 4.2) and all figure captions (Figure 2.1, 3.1, 3.2, 4.1, 4.2, 4.3) to appear directly **after** the table or image environment.

3. **Float Placement Optimization and Whitespace Elimination**:
   - Set float fraction parameters to allow up to 95% top-of-page occupancy (`\renewcommand{\topfraction}{0.95}`, `\renewcommand{\floatpagefraction}{0.75}`, `\renewcommand{\textfraction}{0.05}`).
   - Assigned `[!t]` positioning to all tables, figures, and algorithms to ensure they dock cleanly at the top of the page, eliminating awkward whitespace gaps above floats.

4. **100% Image Width Scaling & Asset Selection**:
   - Configured all publication figures to `width=\textwidth, keepaspectratio`, utilizing the complete printable text width without horizontal distortion or clipping.
   - Referenced standard diagrams (`threat_lifecycle.png`, `defense_seam_architecture.png`, `asr_chart.png`) directly from the report root.

5. **Proportional Column Invariants & Margin Clamping**:
   - Replaced fixed `p{...}` column definitions with proportional auto-wrapping `X` columns (`>{\hsize=...\raggedright\arraybackslash}X`) across all tables.
   - In Table 4.1, Table 4.2, and Table 3.1, restricted column widths mathematically so that total column width plus inter-column padding equals exactly `\textwidth`.
   - Broken long monospaced directory paths in Table 3.1 across lines to prevent unhyphenated overflow.

6. **Algorithm Indentation & Boundary Clamping**:
   - Streamlined parameter lists in `\Require` across Algorithms 1 and 2.
   - Replaced verbose nested strings with concise status codes (`ERR_DISALLOWED_TOOL`, `ERR_INVALID_CAPABILITY_TOKEN`, `ERR_PATH_TRAVERSAL`, `ERR_NETWORK_PIPE_FORBIDDEN`), ensuring lines at depth 4--5 of indentation remain well within page margins.

7. **Front-Matter Sequencing (Abstract before Contents)**:
   - Maintained the standard academic sequence: Title $\rightarrow$ Certificate $\rightarrow$ Declaration $\rightarrow$ Acknowledgements $\rightarrow$ **Abstract** $\rightarrow$ **Table of Contents** $\rightarrow$ List of Figures $\rightarrow$ List of Tables $\rightarrow$ Body.
   - This adheres to international standards (IEEE, ACM, Springer) where the executive abstract is evaluated before page-level navigation.

8. **Cover Page Double-Border Frame and Metadata Synchronization**:
   - Retained the academic TikZ double-border frame in `primaryblue` (`#1e3a8a`).
   - Synchronized candidate roll numbers (`Md. Al-mizan`, Exam Roll: 220409, Roll: 349; `Fateema Binti Taher Eva`, Exam Roll: 220463, Roll: 403) across all preliminary sheets.

## Consequences

- The report compiles with zero table cropping, zero overfull equation/code margins, and zero floating whitespace gaps.
- Captions and visual elements adhere strictly to departmental and academic publishing conventions.
