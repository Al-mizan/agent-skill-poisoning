# 0017. Author Exam Roll Metadata in Poster Masthead

Date: 2026-11-01

## Status

Accepted

## Context

For academic thesis and project evaluation at the Department of Computer Science & Engineering (CSE), Jahangirnagar University, conference research posters require clear attribution of student researchers with their official university examination roll numbers.

Previously, the header masthead presented the author names in a single inline line separated by a bullet:
```html
<div class="header-authors">
  Md. Al-mizan &nbsp;·&nbsp; Fateema Binti Taher Eva
</div>
```

To incorporate official examination roll numbers (`Md. Al-mizan: 220409` and `Fateema Binti Taher Eva: 220463`) without cluttering the title or breaking the vertical geometry of the 2,700px × 3,600px canvas, a formal layout decision was required.

## Decision

1. **Two-Column Author Layout (`.header-authors-wrap`)**:
   - Replaced the single inline row with a centered flex container (`display: flex; justify-content: center; align-items: center; gap: 64px; margin-bottom: 5px;`).
   - Each author is represented as an independent vertical card (`.header-author-card`):
     - **Author 1**: Name `Md. Al-mizan` (`font-size: 34px; font-weight: 800; color: #0a1e38;`) with `Exam Roll: 220409` positioned directly below (`font-size: 25px; font-weight: 600; color: #2563eb;`).
     - **Author 2**: Name `Fateema Binti Taher Eva` (`font-size: 34px; font-weight: 800; color: #0a1e38;`) with `Exam Roll: 220463` positioned directly below (`font-size: 25px; font-weight: 600; color: #2563eb;`).

2. **Affiliation Line Harmony**:
   - The shared institutional affiliation (*Department of Computer Science & Engineering, Jahangirnagar University, Savar, Dhaka, Bangladesh*) remains centered directly beneath both author columns at `font-size: 29px; color: #64748b; font-style: italic;`.

3. **Vertical Budget Preservation**:
   - Total header height remains under 250px, preserving perfect vertical alignment with the Jahangirnagar University crest (`175px × 175px`) and QR Code card (`215px` height).
   - Zero DOM overflow across the 3,600px print canvas.

4. **Repository Parity**:
   - Synchronized across `poster/research_poster_print.html` and `poster_v2/research_poster_print.html`.
   - Recompiled master vector PDF (`poster/research_poster_27x36.pdf`), 300 DPI master print raster (`poster/research_poster_27x36_300dpi.png`), and 150 DPI screen preview (`poster/research_poster_27x36.png`).

## Consequences

- Academic posters comply fully with Jahangirnagar University examination and conference attribution requirements.
- The two-column author layout provides balanced visual symmetry beneath the master title.
