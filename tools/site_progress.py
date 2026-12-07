"""Generate the Final Project 2 progress page (Korean and English) from the living docs (D-032).

Reads STATUS.md, DECISIONS.md and the PLAN.md "Current state" stub plus milestone lines.
Text is copied verbatim. Only the fixed labels are translated. Output is deterministic:
no clock, sorted directory walks. A malformed line is skipped with a warning, never a crash.
"""
from __future__ import annotations

import argparse
import html
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

__all__ = ["main"]

SKIP_DIRS = {"vendor", "build_baseline", "build_ours", "runs", ".venv", "__pycache__", ".git"}
PATH_RE = re.compile(r"[\w.\-/]*[\w\-]\.(?:\{[\w,]+\}|(?:md|py|json|csv|html|txt|h|cpp|pdf|slurm|xml))")
DID_RE = re.compile(r"D-\d{3}")
STRUCK_RE = re.compile(r"^~~(.*?)~~\s*(?:<!--.*-->)?\s*$")
STATUS_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}) (.+)$")
MILESTONE_RE = re.compile(r"^- (M\d) → ([^:]+): (.*)$")
DECISION_COLUMNS = 8


@dataclass(frozen=True)
class StatusRow:
    date: str
    area: str
    text: str
    struck: bool


@dataclass(frozen=True)
class DecisionRow:
    cells: tuple[str, ...]  # ID, Date, Decision, Why, Rejected, Decided by, Evidence, Supersedes
    struck: bool


@dataclass(frozen=True)
class Milestone:
    key: str
    description: str
    cycle: str


@dataclass(frozen=True)
class Plan:
    state: str
    milestones: tuple[Milestone, ...]
    closed: int
    open_by_milestone: dict[str, int]


LABELS = {
    "ko": {
        "lang": "ko", "title": "진행 기록 | 과제 프로젝트 2", "label": "과제 프로젝트 2 / 진행 기록",
        "h1": "진행 기록 (progress)", "switch": '<b>한국어</b> | <a href="en/progress.html" hreflang="en">English</a>',
        "nav": [("index.html", "← 개요(overview)"), ("design.html", "방법 설명(design)"),
                ("quadtree.html", "쿼드트리 설명(quadtree)"),
                ("papers.html", "논문 조사(papers)"), ("results.html", "결과와 계획(results) →")],
        "assets": "../assets", "up": "../../",
        "lead": "결론: 이 페이지는 저장소 문서에서 스크립트가 만든다. 손으로 고치지 않는다.",
        "why": "왜: 문서가 바뀔 때마다 사이트가 뒤처지지 않게 한다 (D-032).",
        "note": "아래 글은 저장소 문서에서 그대로 옮겼다. 고정 라벨만 번역했다.",
        "s1": "1 현재 상태와 단계 M1에서 M5", "s2": "2 날짜별 기록 (최신이 위)", "s3": "3 결정 기록 (D-행 전부)",
        "s4": "4 건너뛴 줄", "s5": "5 링크",
        "state_cap": "표 1. 현재 상태 (출처: PLAN.md, STATUS.md)", "ladder_cap": "그림 1. 다섯 관문의 상태",
        "ladder_why": "왜: 앞 관문이 닫혀야 다음 관문이 열린다.", "ladder_ab": "약어: M은 마일스톤(milestone).",
        "ladder_src": "출처: PLAN.md 현재 상태 줄", "closed": "닫힘", "open": "열림", "open_tasks": "열린 과제",
        "ms_cap": "표 2. 단계 (출처: PLAN.md 임무 블록)", "ms_cols": ["단계", "내용", "상태", "열린 과제", "횟수"],
        "stats": "마지막 기록 날짜 {d}. 기록 줄 {s}개. 결정 {n}개.",
        "tl_cap": "표 3. STATUS.md 한 줄이 한 행이다", "tl_cols": ["영역", "내용", "파일"],
        "d_cap": "표 4. DECISIONS.md 한 행이 한 행이다. 취소선 행은 대체된 결정이다",
        "d_cols": ["ID", "날짜", "결정", "결정한 이", "대체", "파일"], "struck": "대체됨",
        "none": "없음", "skipped": "읽지 못해 건너뛴 줄이 없다.", "skipped_n": "건너뛴 줄 {n}개 (경고를 냈다):",
        "state_link": "진행 기록(progress) 페이지에서 전부 본다 →",
        "terms": "용어 부록", "terms_list": [
            ("milestone", "마일스톤(milestone)", "계획의 관문이다. 끝내는 조건이 있고, 앞 관문이 닫혀야 다음이 열린다."),
            ("decision", "결정 기록(decision log)", "선택지 사이의 선택을 이유와 함께 적은 표다. 행마다 번호 D-nnn이 있다."),
            ("superseded", "대체됨(superseded)", "뒤의 결정이 앞 결정을 바꾸었다. 앞 행은 지우지 않고 취소선을 긋는다."),
        ],
    },
    "en": {
        "lang": "en", "title": "Progress | Assigned Project 2", "label": "Assigned Project 2 / progress",
        "h1": "Progress", "switch": '<a href="../progress.html" hreflang="ko">한국어</a> | <b>English</b>',
        "nav": [("index.html", "← Overview"), ("design.html", "Method (design)"),
                ("quadtree.html", "Quadtree explainer"),
                ("papers.html", "Paper survey (papers)"), ("results.html", "Results and plan (results) →")],
        "assets": "../../assets", "up": "../../../",
        "lead": "Result: a script builds this page from the repository documents. Nobody edits it by hand.",
        "why": "Why: the site must not fall behind when a document changes (D-032).",
        "note": "The text below is copied verbatim from the repository documents. Only the fixed labels are translated.",
        "s1": "1 Current state and milestones M1 to M5", "s2": "2 Timeline by date (newest first)",
        "s3": "3 Decision log (every D-row)", "s4": "4 Skipped lines", "s5": "5 Links",
        "state_cap": "Table 1. Current state (source: PLAN.md, STATUS.md)", "ladder_cap": "Figure 1. State of the five gates",
        "ladder_why": "Why: a gate opens only when the one before it is closed.", "ladder_ab": "",
        "ladder_src": "Source: the PLAN.md current-state line", "closed": "closed", "open": "open", "open_tasks": "open tasks",
        "ms_cap": "Table 2. Milestones (source: PLAN.md mission block)",
        "ms_cols": ["Milestone", "Content", "State", "Open tasks", "Cycles"],
        "stats": "Last log date {d}. {s} log lines. {n} decisions.",
        "tl_cap": "Table 3. One STATUS.md line is one row", "tl_cols": ["Area", "Update", "Files"],
        "d_cap": "Table 4. One DECISIONS.md row is one row. A struck row is a superseded decision",
        "d_cols": ["ID", "Date", "Decision", "Decided by", "Supersedes", "Files"], "struck": "superseded",
        "none": "none", "skipped": "No line was skipped.", "skipped_n": "{n} lines skipped (a warning was printed):",
        "state_link": "See everything on the progress page →",
        "terms": "", "terms_list": [],
    },
}


def read_lines(path: Path, warnings: list[str]) -> list[str]:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        warnings.append(f"cannot read {path}: {exc}")
        return []


def parse_status(lines: list[str], warnings: list[str], skipped: list[str]) -> list[StatusRow]:
    rows: list[StatusRow] = []
    for n, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith(("#", ">")):
            continue
        struck = STRUCK_RE.match(line)
        body = struck.group(1) if struck else line
        m = STATUS_RE.match(body)
        if not m:
            warnings.append(f"STATUS.md line {n}: not '<date> <text>', skipped: {line[:60]}")
            skipped.append(f"STATUS.md:{n}: {line}")
            continue
        area, _, text = m.group(2).partition(": ")
        if not text:
            area, text = "", m.group(2)
        rows.append(StatusRow(m.group(1), area, text, bool(struck)))
    return rows


def split_cells(line: str) -> list[str]:
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def parse_decisions(lines: list[str], warnings: list[str], skipped: list[str]) -> list[DecisionRow]:
    rows: list[DecisionRow] = []
    for n, raw in enumerate(lines, 1):
        if not raw.startswith("| ") or raw.startswith(("| ID", "| ---")):
            continue
        cells = split_cells(raw)
        valid = len(cells) == DECISION_COLUMNS and re.fullmatch(r"(~~)?D-\d{3}(~~)?", cells[0])
        if not valid:
            warnings.append(f"DECISIONS.md line {n}: not a {DECISION_COLUMNS}-column D-row, skipped: {raw[:60]}")
            skipped.append(f"DECISIONS.md:{n}: {raw}")
            continue
        struck = "SUPERSEDED" in raw or cells[0].startswith("~~")
        cleaned = [re.sub(r"<!--.*?-->", "", c).replace("~~", "").strip() for c in cells]
        rows.append(DecisionRow(tuple(cleaned), struck))
    return rows


def parse_plan(lines: list[str], warnings: list[str]) -> Plan:
    state, milestones = "", []
    for raw in lines:
        if raw.startswith("> Current state"):
            state = re.sub(r"\s*<!--.*?-->", "", raw[2:]).strip()
        m = MILESTONE_RE.match(raw)
        if m:
            cycle = re.search(r"cycle (\d+/\d+); recovery (\d+/\d+)", m.group(3))
            description = re.split(r"\. Exit:", m.group(3))[0]
            milestones.append(Milestone(m.group(1), description, f"{cycle.group(1)}; {cycle.group(2)}" if cycle else ""))
    if not state:
        warnings.append("PLAN.md: no 'Current state' stub found")
    closed = re.search(r"(\d+) of \d+ milestones closed", state)
    open_part = re.search(r"open \(([^)]*)\)", state)
    opened = {k: int(v) for k, v in re.findall(r"(M\d) (\d+)", open_part.group(1))} if open_part else {}
    return Plan(state, tuple(milestones), int(closed.group(1)) if closed else 0, opened)


def build_index(project: Path) -> dict[str, list[Path]]:
    index: dict[str, list[Path]] = {}
    for dirpath, dirnames, filenames in os.walk(project):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            index.setdefault(name, []).append(Path(dirpath) / name)
    return index


def expand_braces(token: str) -> list[str]:
    m = re.search(r"\{([\w,]+)\}", token)
    if not m:
        return [token]
    return [token[: m.start()] + part + token[m.end():] for part in m.group(1).split(",")]


def resolve_files(text: str, project: Path, index: dict[str, list[Path]]) -> list[Path]:
    found: list[Path] = []
    for token in PATH_RE.findall(text):
        for name in expand_braces(token):
            direct = (project / name).resolve()
            by_name = index.get(Path(name).name, [])
            hit = direct if direct.is_file() else (by_name[0] if len(by_name) == 1 else None)
            if hit and hit not in found:
                found.append(hit)
    return found


def inline(text: str) -> str:
    """Escape, turn backtick spans into <code>, and link D-ids to the decision table."""
    parts = text.split("`")
    out = []
    for i, part in enumerate(parts):
        safe = html.escape(part, quote=False)
        safe = DID_RE.sub(lambda m: f'<a href="#{m.group(0).lower()}">{m.group(0)}</a>', safe)
        out.append(f"<code>{safe}</code>" if i % 2 else safe)
    return "".join(out)


def file_links(text: str, project: Path, index: dict[str, list[Path]], out_dir: Path, none: str) -> str:
    links = [
        f'<a href="{html.escape(os.path.relpath(p, out_dir))}">{html.escape(p.name)}</a>'
        for p in resolve_files(text, project, index)
    ]
    return "<br>".join(links) if links else f'<span class="muted">{none}</span>'


def render_ladder(plan: Plan, lab: dict) -> str:
    boxes = []
    for i, ms in enumerate(plan.milestones):
        closed = i < plan.closed
        fill, stroke = ("#d6efe6", "#0f766e") if closed else ("#fff", "#666")
        x = 20 + i * 196
        n_open = plan.open_by_milestone.get(ms.key)
        sub = f'{n_open} {lab["open_tasks"]}' if n_open is not None else ""
        boxes.append(
            f'<rect x="{x}" y="40" width="180" height="90" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text class="b" x="{x + 10}" y="70" font-size="16">{ms.key}</text>'
            f'<text class="m" x="{x + 10}" y="94" font-size="13">{lab["closed"] if closed else lab["open"]}</text>'
            f'<text class="m" x="{x + 10}" y="116" font-size="12">{html.escape(sub)}</text>'
        )
    return (
        f'<svg viewBox="0 0 1000 150" role="img" aria-label="{html.escape(lab["ladder_cap"])}">'
        f'<text class="b" x="20" y="24" font-size="14">{html.escape(lab["ladder_cap"])}</text>{"".join(boxes)}</svg>'
    )


def render_current(plan: Plan, status: list[StatusRow], decisions: list[DecisionRow], lab: dict) -> str:
    last = max((r.date for r in status), default=lab["none"])
    ms_rows = "".join(
        f'<tr><td class="c">{m.key}</td><td>{inline(m.description)}</td>'
        f'<td class="c">{lab["closed"] if i < plan.closed else lab["open"]}</td>'
        f'<td class="n">{plan.open_by_milestone.get(m.key, "")}</td><td class="c">{html.escape(m.cycle)}</td></tr>'
        for i, m in enumerate(plan.milestones)
    )
    head = "".join(f"<th>{c}</th>" for c in lab["ms_cols"])
    return (
        f'<div class="lead"><p>{inline(plan.state)}</p>'
        f'<p class="muted">{lab["stats"].format(d=last, s=len(status), n=len(decisions))}</p></div>'
        f'<figure>{render_ladder(plan, lab)}<figcaption>{lab["ladder_cap"]}. {lab["ladder_why"]}'
        f'<span class="ab">{lab["ladder_ab"]} {lab["ladder_src"]}.</span></figcaption></figure>'
        f'<table class="t"><caption>{lab["ms_cap"]}</caption><thead><tr>{head}</tr></thead><tbody>{ms_rows}</tbody></table>'
    )


def render_timeline(status: list[StatusRow], ctx: tuple, lab: dict) -> str:
    groups: dict[str, list[StatusRow]] = {}
    for row in status:
        groups.setdefault(row.date, []).append(row)
    body = []
    for date in sorted(groups, reverse=True):
        body.append(f'<tr style="background:var(--secondary)"><th colspan="3">{date} ({len(groups[date])})</th></tr>')
        for r in reversed(groups[date]):
            text = f"<s>{inline(r.text)}</s> ({lab['struck']})" if r.struck else inline(r.text)
            body.append(
                f'<tr><td class="c">{html.escape(r.area)}</td><td>{text}</td>'
                f'<td>{file_links(r.area + " " + r.text, *ctx, lab["none"])}</td></tr>'
            )
    head = "".join(f"<th>{c}</th>" for c in lab["tl_cols"])
    return f'<table class="t"><caption>{lab["tl_cap"]}</caption><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>'


def render_decisions(decisions: list[DecisionRow], ctx: tuple, lab: dict) -> str:
    body = []
    for d in decisions:
        c = d.cells
        wrap = (lambda s: f"<s>{s}</s>") if d.struck else (lambda s: s)
        flag = f' <span class="sig">{lab["struck"]}</span>' if d.struck else ""
        body.append(
            f'<tr id="{c[0].lower()}"><td class="c">{wrap(c[0])}{flag}</td><td class="c">{wrap(c[1])}</td>'
            f"<td>{wrap(inline(c[2]))}</td><td>{wrap(inline(c[5]))}</td><td>{inline(c[7])}</td>"
            f'<td>{file_links(c[2] + " " + c[6], *ctx, lab["none"])}</td></tr>'
        )
    head = "".join(f"<th>{c}</th>" for c in lab["d_cols"])
    return f'<table class="t"><caption>{lab["d_cap"]}</caption><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>'


def render_skipped(skipped: list[str], lab: dict) -> str:
    if not skipped:
        return f"<p>{lab['skipped']}</p>"
    items = "".join(f"<li><code>{html.escape(s)}</code></li>" for s in skipped)
    return f"<p>{lab['skipped_n'].format(n=len(skipped))}</p><ul>{items}</ul>"


STATE_RE = re.compile(r"<!-- progress:state -->.*?<!-- /progress:state -->", re.S)


def refresh_state_block(path: Path, plan: Plan, lab: dict, warnings: list[str]) -> None:
    """Put the PLAN.md current-state line between the markers of a hand-written index page."""
    if not path.is_file() or not STATE_RE.search(path.read_text(encoding="utf-8")):
        warnings.append(f"{path}: no progress:state markers, state line not refreshed")
        return
    state = inline(plan.state).replace('href="#d-', 'href="progress.html#d-')
    block = (f"<!-- progress:state -->\n    <p><strong>{state}</strong></p>\n"
             f'    <p><a href="progress.html">{lab["state_link"]}</a></p>\n    <!-- /progress:state -->')
    text = STATE_RE.sub(lambda _: block, path.read_text(encoding="utf-8"))
    path.write_text(text, encoding="utf-8")


def render_page(lab: dict, plan: Plan, status: list[StatusRow], decisions: list[DecisionRow],
                skipped: list[str], ctx: tuple) -> str:
    nav = "".join(f'<a href="{href}">{text}</a>' for href, text in lab["nav"])
    toc = "".join(f'<li><a href="#s{i}">{lab[f"s{i}"]}</a></li>' for i in (1, 2, 3, 4, 5))
    docs = ["README.md", "DESIGN.md", "PLAN.md", "DECISIONS.md", "STATUS.md", "RQ.md"]
    links = "".join(f'<li><a href="{lab["up"]}{d}">{d}</a></li>' for d in docs)
    terms = ""
    if lab["terms_list"]:
        dts = "".join(f'<dt id="term-{k}">{t}</dt><dd>{d}</dd>' for k, t, d in lab["terms_list"])
        terms = f'<section id="terms"><h2>{lab["terms"]}</h2><dl class="terms">{dts}</dl></section>'
        toc += f'<li><a href="#terms">{lab["terms"]}</a></li>'
    sections = [
        ("s1", render_current(plan, status, decisions, lab)),
        ("s2", render_timeline(status, ctx, lab)),
        ("s3", render_decisions(decisions, ctx, lab)),
        ("s4", render_skipped(skipped, lab)),
        ("s5", f"<ul>{links}</ul>"),
    ]
    body = "".join(f'<section id="{k}"><h2>{lab[k]}</h2>{v}</section>' for k, v in sections)
    return f"""<!doctype html>
<html lang="{lab['lang']}" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1040">
<title>{lab['title']}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;700&family=IBM+Plex+Sans+KR:wght@400;500&display=swap">
<link rel="stylesheet" href="{lab['assets']}/theme.css">
<link rel="stylesheet" href="{lab['assets']}/site.css">
</head>
<body>
<div class="wrap">
<p class="lang-switch">{lab['switch']}</p>
<nav class="topnav">{nav}</nav>
<header style="display:flex;flex-direction:column;gap:12px">
<div class="label">{lab['label']}</div>
<h1>{lab['h1']}</h1>
<div class="lead"><p><strong>{lab['lead']}</strong></p><p>{lab['why']}</p><p class="muted">{lab['note']}</p></div>
<ol class="toc">{toc}</ol>
</header>
{body}
{terms}
</div>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    here = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=here, help="project folder (default: this project)")
    parser.add_argument("--site-dir", type=Path, default=None, help="output folder (default: site/p2_assigned_informed_search)")
    args = parser.parse_args(argv)
    project = args.project.resolve()
    site = (args.site_dir or project / "site" / "p2_assigned_informed_search").resolve()

    warnings: list[str] = []
    skipped: list[str] = []
    status = parse_status(read_lines(project / "STATUS.md", warnings), warnings, skipped)
    decisions = parse_decisions(read_lines(project / "DECISIONS.md", warnings), warnings, skipped)
    plan = parse_plan(read_lines(project / "PLAN.md", warnings), warnings)
    index = build_index(project)

    for lang, out_dir in (("ko", site), ("en", site / "en")):
        out_dir.mkdir(parents=True, exist_ok=True)
        page = render_page(LABELS[lang], plan, status, decisions, skipped, (project, index, out_dir))
        (out_dir / "progress.html").write_text(page, encoding="utf-8")
        refresh_state_block(out_dir / "index.html", plan, LABELS[lang], warnings)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    print(f"wrote {site / 'progress.html'} and {site / 'en' / 'progress.html'}: "
          f"{len(status)} status rows, {len(decisions)} decisions, {len(skipped)} skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
