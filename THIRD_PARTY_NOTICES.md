# Third-party notices

The [MIT License](LICENSE) of this repository covers the project's own code, and [CC BY 4.0](LICENSE-DOCUMENTS.md) its own documents and figures. Everything named here belongs to others and keeps its own license.

## Datasets

None is included. The repository holds aggregate results calculated from them.

| Dataset | License | Copyright or source | Please cite |
|---|---|---|---|
| UWHVF | BSD 3-Clause | [uw-biomedical-ml/uwhvf](https://github.com/uw-biomedical-ml/uwhvf) | Montesano et al. 2022, [doi:10.1167/tvst.11.1.1](https://doi.org/10.1167/tvst.11.1.1) |
| GRAPE | CC0 1.0 | [figshare collection 6406319](https://doi.org/10.6084/m9.figshare.c.6406319.v1) | Huang et al. 2023, [doi:10.1038/s41597-023-02424-4](https://doi.org/10.1038/s41597-023-02424-4) |
| LEI-SFD (synthetic) | BSD 3-Clause | see [data sources](docs/DATA_SOURCES.md) | Turpin et al. 2026, [doi:10.1167/tvst.15.2.28](https://doi.org/10.1167/tvst.15.2.28) |

Use of these datasets does not mean that their authors or institutions endorse this project.

## Contained in the website

React, visx, D3 modules and other small packages (MIT, ISC, Unlicense), and the fonts Atkinson Hyperlegible Next and Atkinson Hyperlegible Mono (SIL Open Font License 1.1, Braille Institute of America). Full texts: [dashboard/public/licenses.txt](dashboard/public/licenses.txt), which is published with the site.

## Contained in the finished documents

| Where | What | License |
|---|---|---|
| PDF files in `docs/` | Libertinus Serif | SIL Open Font License 1.1 |
| | New Computer Modern Math | GUST Font License |
| | DejaVu Sans Mono | Bitstream Vera and Arev font licenses |
| HTML files in `docs/` | Bootstrap, Bootstrap Icons, Popper, Tippy, clipboard.js, AnchorJS and scripts of Quarto | MIT |
| Figures | Text drawn with DejaVu Sans (Matplotlib) | Bitstream Vera and Arev font licenses |

## Installed by the user, not contained

Python packages in `uv.lock`, R packages in `renv.lock` and the build tools in `dashboard/package-lock.json`. Several R packages, among them lme4 and nlme, are under the GNU GPL. The list with licenses is in the [dependency license audit](docs/DEPENDENCY_LICENSE_AUDIT.md).
