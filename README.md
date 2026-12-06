# Bachelor Thesis – LaTeX project

*When Does Data Drift Signal Model Deterioration? A Simulation Study on the Capabilities and
Limitations of Unsupervised Drift Detection* (Fleur Dolmetsch, Frankfurt School of Finance &
Management).

**Main file:** `Bachelor_Thesis.tex` · **Compiler:** pdfLaTeX · **Bibliography:** biblatex + biber (APA)

The code, data generation and all results are in the separate code repository
(`03_Submission_Repo`). This project only holds the text.

## Structure

| Folder / file | Content |
|---|---|
| `Bachelor_Thesis.tex` | preamble (FS formatting rules), order of all parts |
| `Chapters/00_*` | title page, abstract, abbreviations |
| `Chapters/01–07` | chapters 1–7 |
| `Chapters/08–11` | appendix: detector specifications, further tables and figures, statement of contribution, AI statement |
| `Chapters/12_Declaration.tex` | declaration of authorship |
| `Abbildungen/` | one file per figure (caption, label); `abb_stile.tex` = shared colours |
| `Tabellen/` | one file per table (caption, label, note) |
| `Tabellen/generated/` | table bodies with the numbers, written by the script below |
| `Figures/` | image files; `Figures/results/` written by the script below |
| `references.bib` | Zotero export (Better BibLaTeX), not edited by hand |

## Updating the results

After a new run in the code repository:

```bash
python3 scripts/update_results.py      # reads ../03_Submission_Repo/results/
```

The script rewrites `Tabellen/generated/` and `Figures/results/`; captions and notes are untouched.
Check the notes for numbers that are quoted in the text.

## Conventions

- Mark open points with `\todo{...}` (red in the PDF). None may remain at submission.
- Labels: `sec:` sections, `fig:` figures, `tab:` tables, `app:` appendix.
