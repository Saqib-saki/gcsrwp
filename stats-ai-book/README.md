# Statistics for the Age of AI: From Inference to Intelligent Systems

LaTeX source of a textbook that teaches statistics and artificial intelligence
as one subject, for BS students (core sections) and MPhil/PhD students
(starred sections and Research Frontier boxes).

## Build

    latexmk -pdf main.tex

Needs a TeX distribution with `biber` (TeX Live or MiKTeX). On Overleaf,
upload the folder and set the compiler to pdfLaTeX.

## Layout

| Path | Contents |
|---|---|
| `main.tex` | Master file: parts and chapter order |
| `preamble.tex` | Packages, page size (7 x 10 in), boxes, code style |
| `frontmatter/` | Title page, preface, how to use, notation |
| `chapters/chNN.tex` | One file per chapter |
| `references.bib` | Bibliography (biblatex, author-year) |
| `code/chNN/` | Python and R code for each chapter |
| `figures/` | Figures produced by the code |
| `tools/make_skeletons.py` | Creates outline files for unwritten chapters |

## Status

| Chapter | Status |
|---|---|
| 1 Statistics, Data Science and AI | First full draft |
| 2 Probability as the Language of Uncertainty | First full draft |
| 3 Exploratory Data Analysis and Data Quality | First full draft |
| 4-26 | Outline (objectives and section headings) |

## Custom environments

`bridgebox` (Classical View <-> AI View), `misconception`, `frontier`,
`objectives`, `keyideas`, `aitools`, `\exercise[...]`, and `\adv` for
starred (advanced) sections.
