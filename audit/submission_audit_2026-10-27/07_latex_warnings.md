# 07 LaTeX warnings (from `paper/build/ieee_access_manuscript.log`, build of 27 Oct 08:55)

| Class | Count | Interpretation |
|---|---|---|
| Overfull `\hbox` 505.12 pt, "while \output is active" | 41 | double-column floats in the output routine; no visible clipping seen in rendered pages; pre-existing in earlier builds |
| Overfull `\hbox` 9.27 pt in paragraph (abstract, lines 144) | 2 | cosmetic; check the abstract line break |
| Underfull `\hbox` / `\vbox` | 54 | mostly float-page output routine; one `\vbox` badness 5022 |
| Overfull `\vbox` 5.4 pt (output) | 2 | cosmetic |
| "Text page 15 contains only floats" | 1 | expected with three large floats |
| `Package caption Warning: Unknown document class` | 1 | known with `ieeeaccess` |
| `T1/lmtt` shape undefined | 1 | typewriter font substitution (URL font) |
| Undefined references / citations | 0 | all labels resolve |
Not run in this pass: a clean rebuild from an empty build directory (to avoid touching `paper/build`), `chktex`, and a check for duplicate labels.
