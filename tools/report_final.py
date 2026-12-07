"""Final report page of `report.py --phase final` (M5-07): results/real/final/index.html.

Inputs, all under results/real/: S3 and S4 (verdict.json, improvement.csv, figures, root-cause memos),
bench/fig_cost_vs_arena.png, final/method.md. A missing input makes its section say so, and the page
goes on. No number is typed here: every number is read from a saved file at render time.
"""
from __future__ import annotations

import csv
import json
import re
from html import escape
from pathlib import Path

import report_html as H
import schema as S
from report_common import Paths, num, rel

__all__ = ["render"]

MEMOS = ("S3/root_cause.md", "S3/root_cause_clustered.md", "S4/root_cause_random.md", "S4/root_cause_powerlaw.md")
S3_FIGURES = (("fig_boxplot_3dist.png", "Items collected per distribution, CPFA against our method, with improvement "
                                        "and 95 % interval above each pair. Why: the verdict rule reads this interval."),
              ("fig_paired_diff.png", "Mean paired difference per distribution. Why: the verdict reads the paired difference."),
              ("fig_branch_shares.png", "Share of nest departures per search branch. Why: it shows which branch gives the gain."))
GAIN_LINE = re.compile(r"the whole gain is fewer `cpfa` collapses[^\n]*")
BOLD, CODE = re.compile(r"\*\*(.+?)\*\*"), re.compile(r"`([^`]+)`")


def _note(text: str) -> str:
    return f'<p class="muted">{escape(text)}</p>'


def _inline(text: str) -> str:
    return BOLD.sub(r"<b>\1</b>", CODE.sub(r"<code>\1</code>", escape(text)))


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def markdown(text: str) -> str:
    """Minimal renderer for method.md: headings, fenced code, bullets (nested by indent), tables, paragraphs."""
    out: list[str] = []
    depth, lines, i = 0, text.splitlines(), 0

    def close(to: int = 0) -> None:
        nonlocal depth
        while depth > to:
            out.append("</ul>")
            depth -= 1
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            close()
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append('<pre style="overflow-x:auto">' + escape("\n".join(lines[i + 1:j])) + "</pre>")
            i = j
        elif line.startswith("|"):
            close()
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            head, *rest = [_cells(ln) for ln in lines[i:j] if not re.fullmatch(r"[|\s:-]+", ln)]
            out.append(H.table([CODE.sub(r"\1", h) for h in head], [[_inline(c) for c in r] for r in rest], "",
                               raw_cols=tuple(range(len(head)))))
            i = j - 1
        elif m := re.match(r"(#+) (.*)", line):
            close()
            level = min(len(m[1]) + 2, 6)
            out.append(f"<h{level}>{_inline(m[2])}</h{level}>")
        elif m := re.match(r"( *)[-*] (.*)", line):
            want = len(m[1]) // 2 + 1
            while depth < want:
                out.append("<ul>")
                depth += 1
            close(want)
            out.append(f"<li>{_inline(m[2])}</li>")
        elif line.strip():
            close()
            out.append(f"<p>{_inline(line)}</p>")
        i += 1
    close()
    return "\n".join(out)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh))


def _verdicts(path: Path) -> dict[str, str]:
    return {c["distribution"]: c["verdict"] for c in json.loads(path.read_text())["comparisons"]}


def _verdict_table(set_dir: Path, caption: str) -> str:
    imp, ver = set_dir / "improvement.csv", set_dir / "verdict.json"
    absent = [rel(f) for f in (imp, ver) if not f.is_file()]
    if absent:
        return _note(f"Skipped: {', '.join(absent)} is absent.")
    words = _verdicts(ver)
    rows = [[r[S.C.distribution], num(r, "mean_control", ".2f"), num(r, "mean_treatment", ".2f"),
             f"{num(r, 'improvement_pct', '+.1f')} %", f"[{num(r, 'ci_low', '+.1f')}, {num(r, 'ci_high', '+.1f')}] %",
             words[r[S.C.distribution]]] for r in _read_csv(imp)]
    return H.table(["distribution", "CPFA (Central-Place Foraging Algorithm) mean", "our method mean",
                    "improvement", "95 % interval", "verdict"], rows, caption + f" Source: {rel(ver)}, {rel(imp)}.",
                   text_cols=(1, 2, 4, 5), keep_cols=(3,))


def _narrow_pass_note(imp: Path) -> str:
    rows = [r for r in _read_csv(imp) if r[S.C.distribution] == "random"] if imp.is_file() else []
    if not rows:
        return _note(f"Skipped: {rel(imp)} is absent or has no random row.")
    r = rows[0]
    return _note(f"S3 random is a narrow pass: interval low end {num(r, 'ci_low', '+.2f')} %, "
                 f"Wilcoxon p {num(r, 'wilcoxon_p', '.2f')} (report-only). Source: {rel(imp)}")


def _figures(p: Paths) -> str:
    items = [(p.results / "S3" / name, cap, f"../S3/{name}") for name, cap in S3_FIGURES]
    items.append((p.results / "bench" / "fig_cost_vs_arena.png",
                  "Query cost against arena side. Why: goal G1 asks that the server cost stays small as arenas grow.",
                  "../bench/fig_cost_vs_arena.png"))
    return "\n".join(H.figure(src, f"{cap} Source: {rel(f.parent)}", f.name) if f.is_file()
                     else _note(f"Skipped: {rel(f)} is absent.") for f, cap, src in items)


def _honest_reading(p: Paths) -> str:
    path = p.results / "S3" / "root_cause.md"
    m = GAIN_LINE.search(path.read_text()) if path.is_file() else None
    if m is None:
        return _note(f"Skipped: {rel(path)} is absent or has no gain line.")
    # The memo says "6.6 items lower". With its paired sd the rough 95 % range includes 0
    # (project_end_analyst.md 1.4 item 1), so the page says "not better" and points there.
    quote = m[0].replace("is 6.6 items lower", "is 6.6 items lower. Only 'not better' is supported: the rough 95 % range includes 0 (results/reviews/project_end_analyst.md 1.4)")
    return ("<p><b>In S3 clustered and powerlaw, the gain comes from seeds where CPFA (Central-Place Foraging Algorithm) collapses and our method does not. On seeds with no collapse, our method is not better. The collapse split is post hoc.</b> "
            f"Memo wording, S3 clustered (last clause reworded after the data-analyst review): {_inline(quote)} Source: {escape(rel(path))}</p>")


def render(p: Paths, theme: str) -> str:
    method = p.out / "method.md"
    links = "".join(f'<li><a href="../{m}">{escape(m)}</a></li>' for m in MEMOS)
    sens = p.results / "S4" / "sensitivity_note.md"
    body = [
        "<h2>1. Result: S3 verdicts</h2>",
        _verdict_table(p.results / "S3", "Evaluation set S3, 3 distributions, one verdict each (paired by seed)."),
        _narrow_pass_note(p.results / "S3" / "improvement.csv"),
        "<h2>2. Honest reading</h2>", _honest_reading(p),
        "<h2>3. Figures</h2>", _figures(p),
        "<h2>4. S4 sensitivity</h2>",
        _verdict_table(p.results / "S4", "Sensitivity set S4, same 3 distributions. Reported as sensitivity, not as the verdict."),
        f'<p><a href="../S4/{sens.name}">S4 sensitivity note</a></p>',
        "<h2>5. Method</h2>",
        markdown(method.read_text()) if method.is_file() else _note(f"Skipped: {rel(method)} is absent."),
        "<h2>6. Root-cause memos</h2>", f"<ul>{links}</ul>",
    ]
    return H.page("Final report: assigned informed search", theme, "\n".join(body), False)
