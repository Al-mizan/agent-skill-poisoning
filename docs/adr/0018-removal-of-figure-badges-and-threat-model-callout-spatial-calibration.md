# 0018. Removal of Figure Badges and Threat Model Spatial Calibration

Date: 2026-11-01

## Status

Accepted

## Context

Visual inspection of the rendered master poster canvas (`poster/research_poster_27x36_300dpi.png` and `poster/research_poster_27x36.png`) identified two presentation defects:
1. **Redundant Figure Badges in Section Headers**: In Tier 2, the figure panel headers contained right-aligned `<span class="figure-badge">Figure 1</span>` and `<span class="figure-badge">Figure 2</span>` badges. These badges cluttered the header typography and constricted the left panel title (`"Threat Model · Exploit Progression & Seam Interception"`), forcing `"Interception"` onto an unnecessary second line.
2. **Vertical Boundary Clipping in Section 3 (Threat Model)**: In Tier 1, Section 3's Adversary Model callout box (`"Adversary Model: Post-Install Rug-Pull"`) experienced boundary clipping at the bottom border. The cumulative vertical heights of the 2×2 `.trust-grid` (with 29.5px titles and 29px descriptions) and the `.callout-box` (with 27.5px title and 29.5px description) exceeded the 675px height ceiling of `.tier-1`, cutting off the final line (`"execution with ambient privileges."`) and the card's bottom border.

## Decision

1. **Excise Figure Badges from Tier 2 Headers**:
   - Removed `<span class="figure-badge">Figure 1</span>` from the Threat Model figure header.
   - Removed `<span class="figure-badge">Figure 2</span>` from the Methodology & Authorization Scheme figure header.
   - With the badge removed, `"Threat Model · Exploit Progression & Seam Interception"` expands across the full header width on a single, continuous line, restoring visual balance and symmetry with Section 4.

2. **Spatial Calibration of Section 3 Typography and Padding**:
   - Calibrated `.trust-card` font size to 25.5px (`line-height: 1.34`), strong tag to 26px (`margin-bottom: 2px`), and padding to `6px 12px`.
   - Tightened `.trust-grid` gap to 8px and top margin to 2px.
   - Refined Section 3 `.panel-body` padding to `8px 14px` (`gap: 6px`).
   - Adjusted the Adversary Model callout box: top margin 8px, padding `8px 12px`, title font size 25px, description font size 26px (`line-height: 1.38`).
   - These adjustments reduce the total vertical footprint of Section 3 content by ~60px, ensuring the entire Adversary Model card sits comfortably inside the panel boundary with generous, balanced whitespace.

3. **Asset Compilation & Synchronization**:
   - Re-rendered master print deliverables (`research_poster_27x36_300dpi.png`, `research_poster_27x36.png`, and `research_poster_27x36.pdf`) using Headless Google Chrome (`156.0.8078.47`).
   - Synchronized all changes bidirectionally between `poster/` and `poster_v2/`.

## Consequences

- All text, borders, and rounded corners in Section 3 are fully visible without clipping.
- Tier 2 headers present clean, uninterrupted titles without redundant badge artifacts.
- Visual QA verified across cropped high-resolution sections and full-scale print outputs.
