# 0019. Local TrueType Vector Font Embedding and Prepress PDF Generation

Date: 2026-11-01

## Status

Accepted

## Context

Prior iterations of the 27" × 36" research poster PDF (`poster/research_poster_27x36.pdf`) exhibited quality degradation when zoomed or processed by print-house RIP (Raster Image Processor) software. Diagnostic inspection via `pdffonts` and `pdftoppm` revealed the following root causes:
1. **Type 3 Rasterized Bitmap Glyph Degradation**: The poster HTML previously loaded typography (`Inter` and `JetBrains Mono`) from Google Fonts via external CSS `<link>` tags. On Linux headless Chromium/Skia, variable webfonts (WOFF2) are not converted into scalable TrueType font tables during PDF print export; instead, Skia falls back to embedding low-resolution Type 3 rasterized bitmap glyphs, generating hundreds of `Syntax Warning: Bad bounding box in Type 3 glyph` warnings and causing blurry text upon zooming.
2. **Variable Font Table Incompatibility**: Attempts to load a single unified `Inter-VariableFont_opsz,wght.ttf` into Skia still resulted in Type 3 fallback because Linux Skia does not synthesize OpenType variable axis coordinates into standard CID TrueType subsets during headless printing.
3. **Print-Shop Compatibility Requirements**: Commercial poster printers (e.g., conference print desks, large-format offset and plotter services) frequently require either a pure vector PDF with all fonts embedded as scalable CID TrueType OR a flattened 300 DPI prepress raster PDF to eliminate font substitution or clipping on legacy RIP engines.
4. **Minor Typography Typo**: Takeaway card 4 in Section 5 contained unrendered LaTeX dollar markers: `"Single residual ($1/26$) stemmed from parameter alias..."`.

## Decision

1. **Static TrueType Font Extraction and Local Embedding**:
   - Downloaded and installed individual static TrueType files into `poster/fonts/` and `poster_v2/fonts/`:
     - `Inter-Regular.ttf`, `Inter-Medium.ttf`, `Inter-SemiBold.ttf`, `Inter-Bold.ttf`, `Inter-ExtraBold.ttf`, `Inter-Black.ttf`, `Inter-Italic.ttf`.
     - `JetBrainsMono-Regular.ttf`, `JetBrainsMono-Bold.ttf`.
   - Replaced external Google Fonts stylesheet links in `research_poster_print.html` with explicit `@font-face` declarations pointing directly to local `fonts/*.ttf` TrueType files with `format('truetype')`.
   - Result: Google Chrome Headless Skia now embeds 100% vector `CID TrueType` (Identity-H) fonts for all weights of Inter and JetBrains Mono. All Type 3 syntax warnings and raster artifacts are completely eliminated.

2. **Typo Correction**:
   - Updated Takeaway Card 4 in Section 5: replaced `($1/26$)` with `(1/26)`.

3. **Dual-Format Master Deliverables**:
   - **Vector Master PDF (`research_poster_27x36.pdf`)**:
     - Dimensions: Exact 27.0" × 36.0" (1944 × 2592 pt).
     - Typography: 100% scalable vector `CID TrueType` fonts. Text remains razor-sharp at arbitrary zoom levels (100%, 500%, 2000%).
     - Embedded imagery: All charts, diagrams, and author photos preserved at 300+ PPI.
     - File size: ~2.82 MB.
   - **Prepress 300 DPI Flattened PDF (`research_poster_27x36_press_ready_300dpi.pdf`)**:
     - Dimensions: Exact 27.0" × 36.0" (1944 × 2592 pt) housing an 8100 × 10800 px uncompressed raster canvas.
     - Resolution: Exactly 300 x-ppi and 300 y-ppi.
     - Use Case: Commercial printing houses with legacy RIP firmware that mandate flattened raster artwork to prevent font substitution.
     - File size: ~6.56 MB.
   - **Master High-Resolution PNGs**:
     - `research_poster_27x36_300dpi.png`: 8100 × 10800 px (300 DPI print master).
     - `research_poster_27x36.png`: 4050 × 5400 px (150 DPI preview master).

4. **Bidirectional Synchronization**:
   - Synchronized all HTML, font assets, PDFs, and PNGs between `poster/` and `poster_v2/`.

## Consequences

- Full vector fidelity achieved: headings, text, figures, tables, callouts, and mathematical notations scale infinitely without pixelation.
- Zero PDF syntax warnings during poppler/pdftoppm parsing.
- Print readiness verified for both vector and rasterized commercial workflows.
