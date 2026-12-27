"""Phase 9: numbers, figures, register and consistency checks of the final documents.

``build`` reads committed aggregate tables only and writes ``results/final``. The Quarto files and the
README template then take every number from ``results/final/claims.csv``. ``finish`` writes the README
and the claim register after rendering. ``check`` computes every claim again and compares the finished
documents with it. Nothing here fits a model or opens patient data.
"""

from __future__ import annotations

import json
import re

import pandas as pd

from . import evidence, final_claims, final_figures
from .access import _git, choose_output
from .config import Project

DOCUMENTS = {
    "final_report.qmd": ("docs/FINAL_RESEARCH_REPORT.md", "docs/FINAL_RESEARCH_REPORT.html"),
    "final_supplement.qmd": ("docs/SCIENTIFIC_SUPPLEMENT.md",),
    "final_brief.qmd": ("docs/FINAL_RESEARCH_BRIEF.md",),
    "final_portfolio.qmd": ("docs/FINAL_PORTFOLIO_SUMMARY.md",),
    "README.template.md": ("README.md",),
}
REGISTER = "docs/CLAIM_EVIDENCE_REGISTER.md"
CHUNK = re.compile(r"(?s)```\{r\}(.*?)```")
IN_CHUNK = re.compile(r"\bv\(\"(\w+)\"\)")
TABLE_FILE = re.compile(r"\bread\(\"([\w/]+)\"\)")
FIGURE = re.compile(r"results/final/figures/(\w+)\.png")


def folder(project: Project):
    return project.results / "final"


def template(project: Project, name: str) -> str:
    return (project.root / "report" / name).read_text(encoding="utf-8")


def _short(finished: str) -> str:
    return finished.removeprefix("docs/")


def usage(project: Project) -> dict[str, list[str]]:
    """Which finished documents quote each claim."""
    used: dict[str, list[str]] = {}
    for name, finished in DOCUMENTS.items():
        text = template(project, name)
        chunks = "".join(CHUNK.findall(text))
        for claim in {*evidence.INLINE.findall(text), *IN_CHUNK.findall(chunks)}:
            used.setdefault(claim, []).append(_short(finished[0]))
    return used


def tables(project: Project) -> pd.DataFrame:
    """Result files that a document prints as a table, and result files behind each figure."""
    manifest = json.loads((folder(project) / "manifest.json").read_text(encoding="utf-8"))
    rows = []
    for name, finished in DOCUMENTS.items():
        text = template(project, name)
        for chunk in CHUNK.findall(text):
            label = re.search(r"#\| label: ([\w-]+)", chunk)
            for source in TABLE_FILE.findall(chunk):
                rows.append((_short(finished[0]), label[1] if label else "table", f"results/{source}.csv"))
        for figure in dict.fromkeys(FIGURE.findall(text)):
            for source in manifest["figure_sources"][figure]:
                rows.append((_short(finished[0]), f"figure {figure}", f"results/{source}"))
    return pd.DataFrame(rows, columns=["document", "item", "source"]).drop_duplicates()


def manifest(project: Project, figure_sources: dict[str, list[str]]) -> dict:
    """Code version and the checksum of every result file behind the final documents."""
    files = {c.source for c in final_claims.CLAIMS} | {f for s in figure_sources.values() for f in s}
    for name in DOCUMENTS:
        for chunk in CHUNK.findall(template(project, name)):
            files |= {f"{f}.csv" for f in TABLE_FILE.findall(chunk)}
    files = {f for f in files if not f.startswith("final/")}
    data = json.loads((project.production_results / "provenance.json").read_text(encoding="utf-8"))
    keep = ("title", "version", "commit", "data_license", "is_synthetic")
    return {
        "report_code_commit": _git(project, "rev-parse", "HEAD"),
        "datasets": {k: {f: v.get(f) for f in keep} for k, v in data.items()},
        "figure_sources": {k: sorted(v) for k, v in figure_sources.items()},
        "result_files": {
            f"results/{f}": evidence.checksum(project.production_results / f) for f in sorted(files)
        },
    }


def build(project: Project, output: str | None = None) -> None:
    """Write the claims, the figures and the manifest that the Quarto documents read."""
    project = choose_output(project, False, output)
    out = folder(project)
    out.mkdir(parents=True, exist_ok=True)
    claims = final_claims.table(project)
    claims.to_csv(out / "claims.csv", index=False, lineterminator="\n")
    sources = final_figures.draw(project)
    text = json.dumps(manifest(project, sources), indent=2, sort_keys=True, ensure_ascii=False)
    (out / "manifest.json").write_text(text + "\n", encoding="utf-8")


def readme(project: Project, claims: pd.DataFrame) -> str:
    """The README template with its claims filled in."""
    values = dict(zip(claims.id, claims.value, strict=True))
    text = template(project, "README.template.md")
    if unknown := sorted(set(evidence.INLINE.findall(text)) - set(values)):
        raise evidence.EvidenceError(f"README template: unknown claims {unknown}")
    return evidence.INLINE.sub(lambda m: values[m[1]], text)


def _cell(value) -> str:
    return "" if pd.isna(value) else str(value).replace("|", "\\|").replace("*", "\\*").replace("\n", " ")


def register(project: Project, claims: pd.DataFrame) -> str:
    """The claim-to-evidence register as Markdown: every claim that a final document quotes."""
    used, sources = usage(project), tables(project)
    quoted = claims[claims.id.isin(used)]
    lines = [
        "# Claim-to-evidence register",
        "",
        "<!-- Written by `ophthastat final --finish`. Do not edit by hand. -->",
        "",
        f"Every result in the final report, supplement, research brief, portfolio summary and README: "
        f"**{len(quoted)} claims**, each read by code from one committed result file. "
        "The documents hold no typed results. `ophthastat final --check` computes each claim again, "
        "tests its rounding and looks for it in the finished documents.",
        "",
        "- **Where:** the row filter or JSON path and the column in the source file.",
        "- **Stored value:** the number as saved, at its original precision.",
        "- **Shown:** the number as printed. All were checked to be the correct rounding of the stored "
        'value. A dash in a range or a word such as "of" joins several stored numbers.',
        "- **Quoted in:** R report, S supplement, B brief, P portfolio, M README.",
        "- The same table, with its full wording, is in "
        "[`results/final/claims.csv`](../results/final/claims.csv). Some claims there are not quoted.",
        "",
        "Numbers that are **not** results are typed in the text: settings of the plan and the "
        "simulations, nominal levels, and values quoted from a cited paper.",
        "",
    ]
    letters = dict(zip((_short(f[0]) for f in DOCUMENTS.values()), "RSBPM", strict=True))
    for kind, group in quoted.groupby("evidence", sort=False):
        lines += [f"## {kind}", ""]
        lines += [
            "| ID | Claim | Cohort | Shown | Stored value | Units | Source | Where | Reading | Quoted in |"
        ]
        lines += ["|---|---|---|---|---|---|---|---|---|---|"]
        for r in group.itertuples():
            where = "; ".join(x for x in (_cell(r.selection), _cell(r.columns)) if x)
            cells = [f"`{r.id}`", _cell(r.statement), _cell(r.cohort), _cell(r.value), _cell(r.original),
                     _cell(r.units), f"[{r.source.removeprefix('results/')}](../{r.source})", where,
                     _cell(r.interpretation), " ".join(letters[d] for d in used[r.id])]  # fmt: skip
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    lines += [
        "## Tables and figures",
        "",
        "These items print or draw whole result files. The files are read when the document is built.",
        "",
        "| Document | Item | Source |",
        "|---|---|---|",
    ]
    for (document, item), group in sources.groupby(["document", "item"], sort=False):
        links = ", ".join(f"[{s.removeprefix('results/')}](../{s})" for s in group.source)
        lines.append(f"| {document} | {item} | {links} |")
    return "\n".join(lines) + "\n"


def finish(project: Project) -> None:
    """Write the README and the claim register from the saved claims."""
    claims = pd.read_csv(folder(project) / "claims.csv", dtype=str)
    (project.root / "README.md").write_text(readme(project, claims), encoding="utf-8")
    (project.root / REGISTER).write_text(register(project, claims), encoding="utf-8")


def _chunk_problems(text: str, finished: str, claims: pd.DataFrame) -> list[str]:
    """Claims placed in tables by code must also appear in the finished document."""
    values = dict(zip(claims.id, claims.value, strict=True))
    plain = evidence._plain(re.sub(r"(?s)<(script|style).*?</\1>", "", finished))
    problems = []
    for claim in sorted({c for chunk in CHUNK.findall(text) for c in IN_CHUNK.findall(chunk)}):
        if claim not in values:
            problems.append(f"unknown claim {claim} in a table")
        elif not re.search(rf"(?<![\d.,]){re.escape(values[claim])}(?![\d])", plain):
            problems.append(f"table value {claim} = {values[claim]} not found")
    return problems


def check(project: Project) -> list[str]:
    """Problems found when every number is computed again. Empty means that all agree."""
    out, problems = folder(project), []
    fresh = final_claims.table(project)
    saved = pd.read_csv(out / "claims.csv", dtype=str)
    both = fresh.merge(saved, on="id", how="outer", suffixes=("", "_saved"), indicator="found")
    for r in both.itertuples():
        if r.found != "both":
            problems.append(f"{r.id}: only in the {'code' if r.found == 'left_only' else 'saved table'}")
        elif r.value != r.value_saved or r.original != r.original_saved:
            problems.append(f"{r.id}: saved {r.value_saved}, but {r.source} gives {r.value}")
    saved_manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    for name, saved_sum in saved_manifest["result_files"].items():
        if evidence.checksum(project.root / name) != saved_sum:
            problems.append(f"{name} changed after the documents were made")
    for name, finished in DOCUMENTS.items():
        text = template(project, name)
        for path in finished:
            made = (project.root / path).read_text(encoding="utf-8")
            found = evidence.check_document(text, made, fresh) + _chunk_problems(text, made, fresh)
            problems += [f"{path}: {p}" for p in found]
    if (project.root / REGISTER).read_text(encoding="utf-8") != register(project, fresh.astype(str)):
        problems.append(f"{REGISTER} is out of date")
    return problems
