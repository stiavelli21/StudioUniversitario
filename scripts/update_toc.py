#!/usr/bin/env python3
"""Generate or check compact section TOCs (AUTO-TOC) in ai/**/*.md transcripts."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

BEGIN_MARKER = "<!-- BEGIN AUTO-TOC -->"
END_MARKER = "<!-- END AUTO-TOC -->"
PAGE_RE = re.compile(r"^\s*<!--\s*Pagina\s+(\d+)\s*-->\s*$")
HEADING_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$")
FENCE_OPEN_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")
YAML_KEY_RE = re.compile(r"^[A-Za-z0-9_\-]+\s*:")
DEFAULT_ROOT_IGNORED = {".git", ".agents", ".claude", ".cursor", ".study-state", "skills", "shared", "scripts"}

MAX_TOC_ENTRIES = 90

GENERIC_TITLES = {
    "esempio",
    "esempi",
    "esercizio",
    "esercizi",
    "esercizio (da fare a casa)",
    "esercizi (da fare a casa)",
    "esercizi (per casa)",
    "esercizio (per casa)",
    "dimostrazione",
    "osservazione",
    "osservazioni",
    "nota",
    "note",
    "soluzione",
    "soluzioni",
    "modello",
    "modello matematico",
    "struttura del modello matematico",
    "formulazione",
    "rilassamento",
    "rilassamenti",
    "rilassamento continuo",
    "metodi euristici",
    'metodi euristici "greedy"',
    "algoritmo",
    "caso particolare",
    "casi particolari",
    "proprietà",
    "definizione",
    "definizioni",
    "teorema",
    "proposizione",
    "lemma",
    "corollario",
    "riepilogo",
    "sommario",
    "indice",
    "riferimenti",
    "opzione",
    "opzioni",
    "continua",
    "seguito",
    "raccolta dati",
    "conoscenze richieste",
    "materiale per il corso",
}

GENERIC_NUMBERED_PREFIX_RE = re.compile(
    r"^(iterazione|esempio|esercizio|passo|step|caso|domanda|quesito|punto|slide|parte\s+operativa)\s+\d+\b",
    re.IGNORECASE,
)

STRUCTURAL_NUM_RE = re.compile(
    r"^(?:(\d+(?:\.\d+){0,2})[\.\)]?|[IVXLCDM]+[\.\)])\s+[A-Za-zÀ-ÖØ-öø-ÿ\*\"«“]",
)
STRUCTURAL_WORD_RE = re.compile(
    r"^(?:capitolo|parte|modulo|sezione|lezione|unità|unita|appendice|titolo|capo|articolo|art\.)\s+\w",
    re.IGNORECASE,
)


@dataclass
class Heading:
    level: int
    title: str
    line_idx: int
    page: int


def atomic_write_text(path: Path, content: str) -> None:
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as fh:
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
            tmp_path = Path(fh.name)

        last_err: OSError | None = None
        for attempt in range(4):
            try:
                os.replace(tmp_path, path)
                tmp_path = None
                return
            except PermissionError as exc:
                last_err = exc
                time.sleep(0.15 * (attempt + 1))
        if last_err is not None:
            raise last_err
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass


def find_workspace_root(explicit_root: str | None) -> tuple[Path, set[str]]:
    if explicit_root:
        base = Path(explicit_root).resolve()
    else:
        here = Path(__file__).resolve().parent
        base = here.parent
        for cand in [here, *here.parents]:
            if (cand / "workspace.config.json").is_file():
                base = cand
                break

    ignored_root_dirs = set(DEFAULT_ROOT_IGNORED)
    root = base
    cfg_path = base / "workspace.config.json"
    if cfg_path.is_file():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            ws_rel = cfg.get("workspace_root")
            if isinstance(ws_rel, str) and ws_rel and ws_rel != ".":
                sub = (base / ws_rel).resolve()
                if not sub.is_relative_to(base):
                    print(
                        f"WARN: ignoring unsafe workspace_root '{ws_rel}' outside '{base}'",
                        file=sys.stderr,
                    )
                elif sub.is_dir():
                    root = sub
            for key in ("skills_dir", "state_dir", "shared_dir", "scripts_dir"):
                val = cfg.get(key)
                if isinstance(val, str) and val:
                    parts = Path(val).parts
                    if parts:
                        ignored_root_dirs.add(parts[0])
        except Exception as exc:
            print(f"WARN: invalid JSON in {cfg_path}: {exc}", file=sys.stderr)
    return root, ignored_root_dirs


def normalize_title_key(title: str) -> str:
    t = title.strip().lower()
    t = re.sub(r"[\s\.:;,\-–—]+$", "", t)
    t = re.sub(r"\s+", " ", t)
    return t


def is_generic_slide_title(title: str) -> bool:
    key = normalize_title_key(title)
    if key in GENERIC_TITLES:
        return True
    if GENERIC_NUMBERED_PREFIX_RE.match(key):
        return True
    return False


def is_structural_heading(h: Heading) -> bool:
    if is_generic_slide_title(h.title):
        return False
    t = h.title.strip()
    if STRUCTURAL_WORD_RE.match(t):
        return True
    if STRUCTURAL_NUM_RE.match(t):
        return True
    return False


def strip_existing_toc(lines: list[str]) -> list[str]:
    out: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        if lines[i].strip() == BEGIN_MARKER:
            i += 1
            while i < n and lines[i].strip() != END_MARKER:
                i += 1
            if i < n and lines[i].strip() == END_MARKER:
                i += 1
            if i < n and lines[i].strip() == "":
                i += 1
            continue
        out.append(lines[i])
        i += 1
    return out


def find_insert_index(lines: list[str]) -> int:
    idx = 0
    n = len(lines)
    if n > 0 and lines[0].strip() == "---":
        close_idx: int | None = None
        has_yaml_key = False
        for probe in range(1, min(n, 60)):
            stripped = lines[probe].strip()
            if stripped == "---":
                close_idx = probe
                break
            if YAML_KEY_RE.match(stripped):
                has_yaml_key = True
        if close_idx is not None and has_yaml_key:
            idx = close_idx + 1
    while idx < n and lines[idx].strip() == "":
        idx += 1
    if idx < n and lines[idx].lstrip().startswith("> Trascrizione fedele"):
        idx += 1
        while idx < n and lines[idx].strip() == "":
            idx += 1
    return idx


def collect_headings(
    lines: list[str], start_idx: int, source_label: str = ""
) -> tuple[list[Heading], int, list[int]]:
    fence_char: str | None = None
    fence_len = 0
    fence_open_line = 0
    current_page = 1
    max_page = 1
    seen_pages: list[int] = []
    raw: list[Heading] = []
    page_at_line: list[int] = [1] * len(lines)

    for i in range(start_idx, len(lines)):
        line = lines[i]
        m_fence = FENCE_OPEN_RE.match(line)
        if m_fence:
            seq, rest = m_fence.group(1), m_fence.group(2)
            ch = seq[0]
            if fence_char is None:
                if not (ch == "`" and "`" in rest):
                    fence_char = ch
                    fence_len = len(seq)
                    fence_open_line = i + 1
                    page_at_line[i] = current_page
                    continue
            else:
                if ch == fence_char and len(seq) >= fence_len and rest.strip() == "":
                    fence_char = None
                    fence_len = 0
                    page_at_line[i] = current_page
                    continue

        m_page = PAGE_RE.match(line)
        if m_page:
            p_num = int(m_page.group(1))
            seen_pages.append(p_num)
            current_page = p_num
            if current_page > max_page:
                max_page = current_page
            page_at_line[i] = current_page
            continue

        page_at_line[i] = current_page

        if fence_char is not None:
            continue

        m_head = HEADING_RE.match(line)
        if m_head:
            level = len(m_head.group(1))
            title = re.sub(r"\s+", " ", m_head.group(2)).strip()
            raw.append(Heading(level=level, title=title, line_idx=i, page=current_page))

    if fence_char is not None and source_label:
        print(
            f"WARN [{source_label}]: unclosed code fence opened near body line {fence_open_line}",
            file=sys.stderr,
        )
    if seen_pages and source_label:
        expected = set(range(1, max_page + 1))
        missing = sorted(expected - set(seen_pages))
        if missing:
            preview = ", ".join(str(x) for x in missing[:10])
            extra = "..." if len(missing) > 10 else ""
            print(
                f"WARN [{source_label}]: missing page markers: {preview}{extra}",
                file=sys.stderr,
            )

    return raw, max_page, page_at_line


def dedup_consecutive(headings: list[Heading]) -> list[Heading]:
    out: list[Heading] = []
    for h in headings:
        if out:
            prev = out[-1]
            same_key = normalize_title_key(prev.title) == normalize_title_key(h.title)
            if same_key and (prev.level == h.level or (h.line_idx - prev.line_idx) <= 40):
                continue
        out.append(h)
    return out


def dedup_nearby_identical(headings: list[Heading], min_line_distance: int = 80) -> list[Heading]:
    out: list[Heading] = []
    last_seen_line: dict[tuple[int, str], int] = {}
    for h in headings:
        key = (h.level, normalize_title_key(h.title))
        prev_line = last_seen_line.get(key)
        if prev_line is not None and (h.line_idx - prev_line) < min_line_distance and not is_structural_heading(h):
            continue
        last_seen_line[key] = h.line_idx
        out.append(h)
    return out


def fill_by_largest_gap(
    mandatory: list[Heading],
    candidates: list[Heading],
    budget: int,
    total_body_lines: int,
) -> list[Heading]:
    if len(mandatory) >= budget:
        step = len(mandatory) / float(budget)
        return [mandatory[int(i * step)] for i in range(budget)]

    selected = list(mandatory)
    selected_ids = {h.line_idx for h in selected}
    pool = [c for c in candidates if c.line_idx not in selected_ids]

    while len(selected) < budget and pool:
        selected.sort(key=lambda h: h.line_idx)
        boundaries = [0] + [h.line_idx for h in selected] + [total_body_lines]

        best_cand: Heading | None = None
        best_score = -1.0

        for cand in pool:
            lo, hi = 0, total_body_lines
            for idx in range(len(boundaries) - 1):
                if boundaries[idx] <= cand.line_idx <= boundaries[idx + 1]:
                    lo, hi = boundaries[idx], boundaries[idx + 1]
                    break
            gap = hi - lo
            min_dist = min(cand.line_idx - lo, hi - cand.line_idx)
            score = gap + 0.5 * min_dist + (25.0 if cand.level == 1 else 0.0)
            if score > best_score:
                best_score = score
                best_cand = cand

        if best_cand is None:
            break
        selected.append(best_cand)
        selected_ids.add(best_cand.line_idx)
        pool = [c for c in pool if c.line_idx != best_cand.line_idx]

    selected.sort(key=lambda h: h.line_idx)
    return selected


def select_toc_headings(raw: list[Heading], total_body_lines: int) -> tuple[list[Heading], int]:
    dedup = dedup_consecutive(raw)
    total_dedup = len(dedup)
    if not dedup:
        return [], 0

    if len(dedup) <= MAX_TOC_ENTRIES:
        return dedup, total_dedup

    tier2 = [h for h in dedup if h.level in (1, 2) or not is_generic_slide_title(h.title)]
    tier2 = dedup_consecutive(tier2)
    if len(tier2) <= MAX_TOC_ENTRIES:
        return tier2, total_dedup

    tier3 = [h for h in dedup if h.level in (1, 2) or is_structural_heading(h)]
    tier3 = dedup_nearby_identical(dedup_consecutive(tier3))
    if len(tier3) <= MAX_TOC_ENTRIES:
        return tier3, total_dedup

    compact_h12 = dedup_nearby_identical([h for h in dedup if h.level in (1, 2)], min_line_distance=90)

    mandatory: list[Heading] = []
    thematic_rest: list[Heading] = []

    for idx, h in enumerate(compact_h12):
        if idx == 0:
            mandatory.append(h)
        elif is_structural_heading(h):
            mandatory.append(h)
        elif h.level == 1 and not is_generic_slide_title(h.title):
            mandatory.append(h)
        elif not is_generic_slide_title(h.title):
            thematic_rest.append(h)

    for h in dedup:
        if h.level == 3 and is_structural_heading(h):
            thematic_rest.append(h)

    if len(mandatory) + len(thematic_rest) <= MAX_TOC_ENTRIES:
        combined = sorted(mandatory + thematic_rest, key=lambda x: x.line_idx)
        return dedup_consecutive(combined), total_dedup

    return fill_by_largest_gap(mandatory, thematic_rest, MAX_TOC_ENTRIES, total_body_lines), total_dedup


def clean_title(title: str) -> str:
    t = title.replace("|", "\\|")
    if len(t) > 85:
        t = t[:82].rstrip() + "..."
    return t


def compute_section_end_page(
    start_line_idx: int,
    next_line_idx: int,
    start_page: int,
    stripped_lines: list[str],
    page_at_line: list[int],
) -> int:
    probe = next_line_idx - 1
    while probe > start_line_idx:
        s = stripped_lines[probe].strip()
        if s == "" or PAGE_RE.match(stripped_lines[probe]):
            probe -= 1
            continue
        break
    return max(start_page, page_at_line[probe])


def build_toc_lines(
    selected: list[Heading],
    total_dedup: int,
    total_lines_final: int,
    max_page: int,
    line_shift: int,
    stripped_lines: list[str],
    page_at_line: list[int],
) -> list[str]:
    raw_total_lines = len(stripped_lines)
    compacted_note = (
        f", indice compatto {len(selected)}/{total_dedup} titoli — usare `grep` per termini assenti"
        if len(selected) < total_dedup
        else ""
    )
    out = [
        BEGIN_MARKER,
        "<!-- Generato automaticamente da update_toc.py — leggere questo indice e poi usare StartLine/EndLine (usare grep se un termine specifico non compare nei titoli) -->",
        f"## Indice sezioni (`{total_lines_final}` righe, `{max_page}` pagine{compacted_note})",
        "",
        "| Sezione | Righe | Pagine |",
        "|---|---|---|",
    ]
    for i, h in enumerate(selected):
        start_1based = h.line_idx + 1 + line_shift
        if i + 1 < len(selected):
            end_1based = selected[i + 1].line_idx + line_shift
            end_page = compute_section_end_page(
                h.line_idx, selected[i + 1].line_idx, h.page, stripped_lines, page_at_line
            )
        else:
            end_1based = raw_total_lines + line_shift
            end_page = max_page
        indent = "↳ " if h.level == 2 else ("  · " if h.level == 3 else "")
        title = indent + clean_title(h.title)
        p_str = f"pag. {h.page}" if h.page == end_page else f"pag. {h.page}–{end_page}"
        out.append(f"| {title} | `L{start_1based}–L{end_1based}` | {p_str} |")
    out.append(END_MARKER)
    out.append("")
    return out


def process_file(path: Path, check_only: bool, label: str = "") -> bool:
    original = path.read_text(encoding="utf-8")
    norm = original.replace("\r\n", "\n").replace("\r", "\n")
    raw_lines = norm.split("\n")
    if norm.endswith("\n") and raw_lines and raw_lines[-1] == "":
        raw_lines = raw_lines[:-1]

    stripped = strip_existing_toc(raw_lines)
    insert_idx = find_insert_index(stripped)
    headings, max_page, page_at_line = collect_headings(
        stripped, insert_idx, source_label=label or path.name
    )
    if not headings:
        return False

    selected, total_dedup = select_toc_headings(headings, len(stripped))
    draft_toc = build_toc_lines(selected, total_dedup, len(stripped), max_page, 0, stripped, page_at_line)
    k = len(draft_toc)
    total_final = len(stripped) + k

    final_toc = build_toc_lines(selected, total_dedup, total_final, max_page, k, stripped, page_at_line)
    assert len(final_toc) == k, "TOC line count changed between passes"

    new_lines = stripped[:insert_idx] + final_toc + stripped[insert_idx:]
    new_text = "\n".join(new_lines) + "\n"

    changed = new_text != norm
    if changed and not check_only:
        atomic_write_text(path, new_text)
    return changed


def find_all_transcripts(root: Path, ignored_root_dirs: set[str]) -> list[Path]:
    files: list[Path] = []
    for p in sorted(root.rglob("*.md")):
        rel_parts = p.relative_to(root).parts
        if not rel_parts:
            continue
        if rel_parts[0] in ignored_root_dirs:
            continue
        if any(part.startswith(".") for part in rel_parts):
            continue
        if "ai" in rel_parts:
            files.append(p)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description="Update or check AUTO-TOC in ai/**/*.md files.")
    parser.add_argument("files", nargs="*", help="Specific .md files to process")
    parser.add_argument("--all", action="store_true", help="Process all ai/**/*.md files in workspace")
    parser.add_argument("--root", help="Explicit workspace root directory")
    parser.add_argument("--check", action="store_true", help="Exit 1 if any file is out of date")
    args = parser.parse_args()

    root, ignored_root_dirs = find_workspace_root(args.root)
    targets: list[Path] = []
    if args.all:
        targets = find_all_transcripts(root, ignored_root_dirs)
    elif args.files:
        for f in args.files:
            p = Path(f)
            if not p.is_absolute():
                p = (Path.cwd() / p).resolve()
            targets.append(p)
    else:
        parser.error("Specify --all or one or more file paths.")

    dirty = 0
    errors = 0
    for p in targets:
        if not p.exists():
            print(f"ERROR: file not found: {p}", file=sys.stderr)
            errors += 1
            continue
        rel = p.relative_to(root) if p.is_relative_to(root) else p
        try:
            changed = process_file(p, check_only=args.check, label=str(rel))
        except (OSError, UnicodeDecodeError) as exc:
            print(f"ERROR [{rel}]: {exc}", file=sys.stderr)
            errors += 1
            continue
        if changed:
            dirty += 1
            print(f"{'OUTDATED' if args.check else 'UPDATED'}: {rel}")
        else:
            print(f"OK: {rel}")

    if errors > 0:
        return 2
    return 1 if (args.check and dirty > 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())
