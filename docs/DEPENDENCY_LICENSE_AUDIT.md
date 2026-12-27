# Dependency license audit

Phase 10, 27 December 2026. This is a technical inventory made from package metadata, with notes for the owner. **It is not legal advice, and no legal assurance is given.**

## Result

| Question | Finding |
|---|---|
| Can the project's own code carry the MIT License? | Nothing found that prevents it. No third-party source code is copied into the repository, and every package is installed by the user from its own source |
| What about the GPL packages in R? | 26 of 77 locked R packages use a GPL or LGPL license, among them `lme4` and `nlme`, which the models need. The project's R code calls them and does not contain them. The MIT License is compatible with the GPL, so a user may combine both. **Anyone who distributes a bundle that contains these packages, such as a container image, has to follow the GPL for that bundle.** This project distributes no such bundle |
| Is the deployed website free of copyleft code? | Its 33 packages are under MIT, ISC, Unlicense or OFL. MPL packages are build and test tools and are not in the site |
| Are license texts delivered where needed? | Yes: `dashboard/public/licenses.txt` ships with the site and holds the full texts, including the Open Font License |
| Datasets | Not redistributed, and not relicensed. See [DATA_SOURCES.md](DATA_SOURCES.md) |

## Points to know

1. **Frozen metadata of the R package.** `r/ophthastat/DESCRIPTION` belongs to the files fixed for the protected evaluation, so it keeps the placeholder author "OphthaStat contributors" and `License: file LICENSE`. The file `r/ophthastat/LICENSE` now holds the MIT License.
2. **Programs that are called, not included.** R (GPL-2 or GPL-3), CmdStan and Stan (BSD-3-Clause), Quarto (MIT), Pandoc (GPL-2 or later) and Typst (Apache-2.0) are installed by the user.
3. **Output of the document tools.** The PDF files embed Libertinus Serif, New Computer Modern Math (both SIL Open Font License or GUST Font License) and DejaVu Sans Mono (Bitstream Vera terms). The HTML reports embed Bootstrap, Bootstrap Icons and small scripts that Quarto adds. See [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
4. **Metadata can be wrong.** The tables below repeat what each package declares. The texts of the R and Python packages were not read one by one.

## Python: 32 packages in `uv.lock`

Read from the installed packages.

| License | Packages | Names and versions |
|---|---|---|
| MIT | 10 | et-xmlfile 2.0.0, fonttools 4.69.1, iniconfig 2.3.1, narwhals 2.31.0, openpyxl 3.1.5, pluggy 1.7.0, pyparsing 3.3.4, pytest 9.2.0, pyyaml 6.0.5, ruff 0.17.8 |
| BSD-3-Clause | 9 | cloudpickle 3.1.3, contourpy 1.3.3, contourpy 1.4.0, joblib 1.6.0, pandas 3.1.2, python-dateutil 4.0.0, scikit-learn 1.10.0, scikit-learn 1.9.1, threadpoolctl 3.8.0 |
| BSD | 4 | cycler 0.12.1, kiwisolver 1.5.1, scipy 1.17.1, scipy 1.18.1 |
| BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | 2 | numpy 2.4.6, numpy 2.5.5 |
| Apache-2.0 | 2 | pyarrow 27.0.0, tzdata 2026.6 |
| BSD (from its page on PyPI; used on Windows only) | 1 | colorama 0.4.6 |
| PSF | 1 | matplotlib 3.11.2 |
| Apache-2.0 OR BSD-2-Clause | 1 | packaging 26.4 |
| MIT-CMU | 1 | pillow 13.0.0 |
| BSD-2-Clause | 1 | pygments 2.21.1 |

## R: 77 packages in `renv.lock`

Read from the lock file.

| License | Packages | Names and versions |
|---|---|---|
| MIT | 42 | abind 1.4-8, brio 1.1.5, bslib 0.12.0, cachem 1.1.0, callr 3.7.6, cli 3.6.6, cpp11 0.5.5, crayon 1.5.3, desc 1.4.3, evaluate 1.0.5, fastmap 1.2.0, fontawesome 0.5.3, fs 2.1.0, generics 0.1.4, glue 1.8.1, jquerylib 0.1.4, jsonlite 2.0.0, lifecycle 1.0.5, magrittr 2.0.5, memoise 2.0.1, pillar 1.11.1, pkgbuild 1.4.8, pkgconfig 2.0.3, pkgload 1.5.3, praise 1.0.0, processx 3.10.0, ps 1.9.3, purrr 1.2.2, R6 2.6.1, rappdirs 0.3.4, rlang 1.3.0, rmarkdown 2.32, rprojroot 2.1.2, sass 0.5.0, testthat 3.3.2, tibble 3.3.1, tidyselect 1.2.1, tinytex 0.60, vctrs 0.7.3, waldo 0.6.2, withr 3.0.3, xfun 0.61 |
| GPL (>= 2) | 8 | digest 0.6.39, htmltools 0.5.9, lattice 0.23-1, lme4 2.1-0, nlme 3.1-173, Rcpp 1.1.2, Rdpack 2.6.6, tensorA 0.36.2.1 |
| GPL-2 or GPL-3 | 6 | backports 1.5.1, base64enc 0.1-6, bit 4.6.0, bit64 4.8.6, diffobj 0.3.10, MASS 7.3-66 |
| BSD_3_clause | 4 | checkmate 2.3.4, cmdstanr 1.0.0, posterior 1.8.1, yaml 2.3.12 |
| GPL-3 | 3 | assertthat 0.2.1, distributional 0.9.0, reformulas 0.4.4 |
| GPL | 3 | highr 0.12, knitr 1.52, mime 0.13 |
| GPL-2 | 3 | minqa 1.2.8, numDeriv 2016.8-1.1, rbibutils 2.4.1 |
| GPL (>= 2) | 1 | Matrix 1.7-8 |
| GPL (>= 2) | 1 | RcppEigen 0.5.0.1-1 |
| Apache License (>= 2.0) | 1 | arrow 26.0.1 |
| Unlimited | 1 | boot 1.3-32 |
| MPL-2.0 | 1 | data.table 1.18.6.1 |
| Artistic-2.0 | 1 | matrixStats 1.6.0 |
| LGPL (>= 3) | 1 | nloptr 2.2.1 |
| Apache License (== 2.0) | 1 | utf8 1.2.6 |

## Website: 33 packages in the built site

From `dashboard/package-lock.json`. Type definitions leave no trace in the site and are counted with the tools.

| License | Packages | Names and versions |
|---|---|---|
| MIT | 16 | @visx/axis 4.0.0, @visx/curve 4.0.0, @visx/group 4.0.0, @visx/point 4.0.0, @visx/scale 4.0.0, @visx/shape 4.0.0, @visx/text 4.0.0, balanced-match 0.4.2, balanced-match 1.0.2, classnames 2.5.1, math-expression-evaluator 1.4.0, react 19.3.1, react-dom 19.3.1, reduce-css-calc 1.3.0, reduce-function-call 1.0.3, scheduler 0.28.0 |
| ISC | 13 | d3-array 3.2.1, d3-color 3.1.0, d3-delaunay 6.0.2, d3-format 3.1.0, d3-geo 3.1.0, d3-interpolate 3.0.1, d3-path 3.1.0, d3-scale 4.0.2, d3-shape 3.2.0, d3-time 3.1.0, d3-time-format 4.1.0, delaunator 5.1.0, internmap 2.0.3 |
| OFL-1.1 | 2 | @fontsource-variable/atkinson-hyperlegible-mono 6.0.0, @fontsource-variable/atkinson-hyperlegible-next 6.0.0 |
| MIT and ISC | 1 | @visx/vendor 4.0.0 |
| Unlicense | 1 | robust-predicates 3.0.3 |

## Website: 152 packages used only to build and test

| License | Packages |
|---|---|
| MIT | 102 |
| Apache-2.0 | 29 |
| MPL-2.0 | 14 |
| BSD-2-Clause | 2 |
| ISC | 2 |
| BSD-3-Clause | 2 |
| BlueOak-1.0.0 | 1 |

Regenerate the texts for the site with `npm run licenses` in `dashboard/`.
