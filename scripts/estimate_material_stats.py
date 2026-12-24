#!/usr/bin/env python3
"""Read-only structural and complexity profiler for course materials.

Collects low-cost metadata (pages, words, density by thirds, PDF outlines,
DOCX headings, Markdown AUTO-TOC/sections, formula/code markers, exam counts
and sampled pages) so agents can estimate study hours accurately without
reading every page of every file.

Compatible with any workspace configured via `workspace.config.json` and any
folder hierarchy depth (flat `<Materia>`, 2-level `<Periodo>/<Materia>`, or
3-level `<Anno>/<Periodo>/<Materia>`).

Does NOT modify any file on disk and does NOT infer student progress from
folder or file names.
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

try:
    from pypdf import PdfReader  # type: ignore

    logging.getLogger("pypdf").setLevel(logging.ERROR)
except ImportError:
    PdfReader = None  # type: ignore

try:
    from docx import Document as DocxDocument  # type: ignore
except ImportError:
    DocxDocument = None  # type: ignore


IGNORED_FILES = {"desktop.ini", ".ds_store", "thumbs.db"}
IGNORED_EXTS = {".aux", ".log", ".out", ".toc", ".synctex.gz", ".fls", ".fdb_latexmk"}
DEFAULT_ROOT_IGNORED = {".git", ".agents", ".claude", ".cursor", ".study-state", "skills", "shared", "scripts"}
CANONICAL_SUBJECT_DIRS = {"Materiale", "Appunti", "Esami", "Orali", "Compitini", "ai"}

CODE_EXTS = {
    ".s", ".asm", ".v", ".sv", ".vhd", ".vhdl",
    ".c", ".h", ".cpp", ".hpp", ".java", ".py",
    ".js", ".ts", ".jsx", ".tsx", ".html", ".css",
    ".php", ".sql", ".m", ".r", ".sh", ".ps1",
}

MATH_SYMBOL_RE = re.compile(
    r"[∑∏∫∮∂∇√∞≤≥≠≈≡∝∈∉⊂⊆∪∩∀∃⇒⇔→←↔±×÷⋅⊗⊕∧∨¬λμσωαβγδεθφπρτΩΔΦΨΣΛ]"
)
LATEX_INLINE_RE = re.compile(r"(?<!\$)\$(?!\$)[^\n$]{1,200}(?<!\$)\$(?!\$)")
LATEX_DISPLAY_RE = re.compile(r"\$\$")
CODE_FENCE_RE = re.compile(r"^```", re.MULTILINE)
MD_HEADING_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$", re.MULTILINE)
YEAR_RE = re.compile(r"\b(20[0-3]\d)\b")
DATE_RE = re.compile(r"\b(20[0-3]\d)[-_](0[1-9]|1[0-2])[-_](0[1-9]|[12]\d|3[01])\b")
CODE_TOKEN_RE = re.compile(
    r"\b(always|module|endmodule|assign|mov[bwlq]?|call|ret|jmp|cmp|sub|add|int|"
    r"function|class|def|return|SELECT|FROM|WHERE|JOIN|for|while|if|else)\b"
)
EXCERPT_LIMIT = 360


def is_visible_file(path: Path) -> bool:
    return (
        path.is_file()
        and path.name.lower() not in IGNORED_FILES
        and not path.name.startswith(".")
        and path.suffix.lower() not in IGNORED_EXTS
    )


def is_visible_dir(path: Path) -> bool:
    return path.is_dir() and not path.name.startswith(".")


def clean_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def make_excerpt(text: str, limit: int = EXCERPT_LIMIT) -> str:
    cleaned = clean_ws(text)
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit].rstrip() + "..."


def sample_indices(total: int, max_samples: int) -> list[int]:
    """Return stratified indices covering start, middle and end."""
    if total <= 0:
        return []
    if total <= max_samples:
        return list(range(total))
    raw = [round(i * (total - 1) / (max_samples - 1)) for i in range(max_samples)]
    return sorted(set(raw))


def bucket_name(idx: int, total: int) -> str:
    if total <= 3:
        return ["inizio", "meta", "fine"][min(idx, 2)]
    ratio = idx / max(1, total - 1)
    if ratio < 1 / 3:
        return "inizio"
    if ratio < 2 / 3:
        return "meta"
    return "fine"


def load_workspace_context(explicit_root: str | None) -> tuple[Path, str, set[str], list[str]]:
    here = Path(__file__).resolve().parent
    base = Path(explicit_root).resolve() if explicit_root else here.parent
    if not explicit_root:
        for cand in [here, *here.parents]:
            if (cand / "workspace.config.json").is_file():
                base = cand
                break

    agent_doc_filename = "AGENTS.md"
    ignored_root_dirs = set(DEFAULT_ROOT_IGNORED)
    subject_folders: list[str] = ["Materiale", "Appunti", "Esami"]
    root = base

    cfg_path = base / "workspace.config.json"
    if cfg_path.is_file():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            if isinstance(cfg.get("agent_doc_filename"), str) and cfg["agent_doc_filename"]:
                agent_doc_filename = Path(cfg["agent_doc_filename"]).name
            ws_rel = cfg.get("workspace_root")
            if isinstance(ws_rel, str) and ws_rel and ws_rel != ".":
                sub = (base / ws_rel).resolve()
                if sub.is_relative_to(base) and sub.is_dir():
                    root = sub
            for key in ("skills_dir", "state_dir", "shared_dir", "scripts_dir"):
                val = cfg.get(key)
                if isinstance(val, str) and val:
                    parts = Path(val).parts
                    if parts:
                        ignored_root_dirs.add(parts[0])
            hier = cfg.get("hierarchy")
            if isinstance(hier, dict) and isinstance(hier.get("subject_folders"), list):
                custom = [s for s in hier["subject_folders"] if isinstance(s, str) and s.strip()]
                if custom:
                    subject_folders = custom
        except Exception as exc:
            print(f"WARN: invalid JSON in {cfg_path}: {exc}", file=sys.stderr)
    elif (base / "GEMINI.md").is_file() and not (base / "AGENTS.md").is_file():
        agent_doc_filename = "GEMINI.md"
    elif (base / "CLAUDE.md").is_file() and not (base / "AGENTS.md").is_file():
        agent_doc_filename = "CLAUDE.md"

    return root, agent_doc_filename, ignored_root_dirs, subject_folders


def extract_pdf_outline(reader: Any, max_items: int = 24) -> list[str]:
    titles: list[str] = []

    def walk(items: Any, depth: int = 0) -> None:
        if len(titles) >= max_items:
            return
        for item in items:
            if len(titles) >= max_items:
                return
            if isinstance(item, list):
                walk(item, depth + 1)
            else:
                title = getattr(item, "title", None)
                if title:
                    clean = clean_ws(str(title))
                    if clean:
                        prefix = "  " * min(depth, 2)
                        titles.append(f"{prefix}{clean[:90]}")

    try:
        outline = reader.outline
        if outline:
            walk(outline)
    except Exception:
        pass
    return titles


def profile_pdf(
    path: Path,
    max_samples: int = 12,
    include_outline: bool = True,
    include_excerpts: bool = False,
) -> dict[str, Any]:
    info: dict[str, Any] = {
        "name": path.name,
        "size_kb": round(path.stat().st_size / 1024, 1),
        "type": "pdf",
    }
    if PdfReader is None:
        info["error"] = "pypdf non installato"
        return info

    try:
        reader = PdfReader(str(path))
        if getattr(reader, "is_encrypted", False):
            try:
                reader.decrypt("")
            except Exception:
                info["encrypted"] = True
                return info

        pages = reader.pages
        total_pages = len(pages)
        info["pages"] = total_pages
        if total_pages == 0:
            return info

        idxs = sample_indices(total_pages, max_samples)
        word_counts: list[int] = []
        math_hits = 0
        code_hits = 0
        buckets: dict[str, dict[str, int]] = {
            "inizio": {"pages": 0, "words": 0, "math": 0, "code": 0},
            "meta": {"pages": 0, "words": 0, "math": 0, "code": 0},
            "fine": {"pages": 0, "words": 0, "math": 0, "code": 0},
        }
        excerpts: list[dict[str, Any]] = []

        for idx in idxs:
            try:
                text = pages[idx].extract_text() or ""
            except Exception:
                text = ""
            words = len(text.split())
            m = len(MATH_SYMBOL_RE.findall(text))
            c = len(CODE_TOKEN_RE.findall(text))
            word_counts.append(words)
            math_hits += m
            code_hits += c

            b = bucket_name(idx, total_pages)
            buckets[b]["pages"] += 1
            buckets[b]["words"] += words
            buckets[b]["math"] += m
            buckets[b]["code"] += c

            if include_excerpts and idx in {idxs[0], idxs[len(idxs) // 2], idxs[-1]}:
                if text.strip():
                    excerpts.append({
                        "page": idx + 1,
                        "zone": b,
                        "text": make_excerpt(text),
                    })

        n_sampled = max(1, len(idxs))
        avg_words = sum(word_counts) / n_sampled
        info["sampled_pages"] = len(idxs)
        info["avg_words_per_page"] = round(avg_words, 1)
        info["est_total_words"] = int(round(avg_words * total_pages))
        info["avg_math_symbols_per_page"] = round(math_hits / n_sampled, 1)
        info["avg_code_tokens_per_page"] = round(code_hits / n_sampled, 1)
        info["likely_scanned"] = total_pages >= 2 and avg_words < 15.0

        info["density_by_zone"] = {
            k: {
                "avg_words": round(v["words"] / v["pages"], 1),
                "avg_math": round(v["math"] / v["pages"], 1),
                "avg_code": round(v["code"] / v["pages"], 1),
            }
            for k, v in buckets.items()
            if v["pages"] > 0
        }

        if include_outline:
            outline = extract_pdf_outline(reader)
            if outline:
                info["outline"] = outline

        if include_excerpts and excerpts:
            info["excerpts"] = excerpts

    except Exception as exc:
        info["error"] = f"{type(exc).__name__}: {exc}"

    return info


def profile_docx(
    path: Path,
    include_headings: bool = True,
    include_excerpts: bool = False,
) -> dict[str, Any]:
    info: dict[str, Any] = {
        "name": path.name,
        "size_kb": round(path.stat().st_size / 1024, 1),
        "type": "docx",
    }
    if DocxDocument is None:
        info["error"] = "python-docx non installato"
        return info

    try:
        doc = DocxDocument(str(path))
        paragraphs = [p for p in doc.paragraphs if p.text and p.text.strip()]
        total_words = sum(len(p.text.split()) for p in paragraphs)
        info["paragraphs"] = len(paragraphs)
        info["words"] = total_words
        info["tables"] = len(doc.tables)
        info["est_pages_300w"] = max(1, math.ceil(total_words / 300)) if total_words else 0

        if include_headings:
            headings: list[str] = []
            for p in paragraphs:
                style_name = (p.style.name or "").lower() if p.style else ""
                if "heading" in style_name or "titolo" in style_name:
                    headings.append(clean_ws(p.text)[:90])
                    if len(headings) >= 24:
                        break
            if headings:
                info["headings"] = headings

        if include_excerpts and paragraphs:
            idxs = sample_indices(len(paragraphs), 3)
            info["excerpts"] = [
                {
                    "paragraph": idx + 1,
                    "zone": bucket_name(idx, len(paragraphs)),
                    "text": make_excerpt(paragraphs[idx].text),
                }
                for idx in idxs
            ]

    except Exception as exc:
        info["error"] = f"{type(exc).__name__}: {exc}"

    return info


def profile_markdown(
    path: Path,
    include_headings: bool = True,
    max_headings: int = 24,
) -> dict[str, Any]:
    info: dict[str, Any] = {
        "name": path.name,
        "size_kb": round(path.stat().st_size / 1024, 1),
        "type": "md",
    }
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        info["error"] = str(exc)
        return info

    lines = text.splitlines()
    headings_all = MD_HEADING_RE.findall(text)
    h2_h3 = [
        f"{'  ' if len(lvl) == 3 else ''}{clean_ws(title)[:90]}"
        for lvl, title in headings_all
        if len(lvl) in (2, 3)
        and "auto-toc" not in title.lower()
        and not title.lower().startswith("indice sezioni")
    ]
    code_fences = len(CODE_FENCE_RE.findall(text)) // 2
    display_math = len(LATEX_DISPLAY_RE.findall(text)) // 2
    inline_math = len(LATEX_INLINE_RE.findall(text))
    figures = text.count("[FIGURA")
    illegible = text.count("[ILLEGIBILE]")

    info["lines"] = len(lines)
    info["words"] = len(text.split())
    info["sections_h2_h3"] = len(h2_h3)
    info["code_blocks"] = code_fences
    info["display_math_blocks"] = display_math
    info["inline_math_count"] = inline_math
    if figures:
        info["figura_markers"] = figures
    if illegible:
        info["illegible_markers"] = illegible
    if include_headings and h2_h3:
        idxs = sample_indices(len(h2_h3), max_headings)
        info["headings_sample"] = [h2_h3[i] for i in idxs]
        if len(h2_h3) > max_headings:
            info["headings_truncated_from"] = len(h2_h3)

    return info


def collect_years(names: list[str]) -> list[int]:
    years: list[int] = []
    for name in names:
        for m in DATE_RE.finditer(name):
            years.append(int(m.group(1)))
        for m in YEAR_RE.finditer(name):
            years.append(int(m.group(1)))
    return sorted(set(y for y in years if 2000 <= y <= 2035))


def profile_exam_group(
    group_name: str,
    group_dir: Path,
    detail: str,
    max_exam_pdf_samples: int = 5,
) -> dict[str, Any]:
    all_files = sorted(f for f in group_dir.rglob("*") if is_visible_file(f))
    ext_counts = Counter(f.suffix.lower() or "(noext)" for f in all_files)
    pdfs = [f for f in all_files if f.suffix.lower() == ".pdf"]
    docxs = [f for f in all_files if f.suffix.lower() == ".docx"]
    code_files = [f for f in all_files if f.suffix.lower() in CODE_EXTS]

    top_subdirs = sorted(d for d in group_dir.iterdir() if is_visible_dir(d))
    nested_breakdown: dict[str, int] = {}
    session_names: list[str] = [f.name for f in all_files]
    for sd in top_subdirs:
        sub_subdirs = [d for d in sd.iterdir() if is_visible_dir(d)]
        if sub_subdirs and not any(is_visible_file(x) for x in sd.iterdir()):
            nested_breakdown[sd.name] = len(sub_subdirs)
            session_names.extend(d.name for d in sub_subdirs)
        else:
            session_names.append(sd.name)

    years = collect_years(session_names)
    data: dict[str, Any] = {
        "name": group_name,
        "total_files": len(all_files),
        "ext_counts": dict(ext_counts.most_common()),
        "pdf_count": len(pdfs),
        "docx_count": len(docxs),
        "code_file_count": len(code_files),
    }
    if top_subdirs:
        data["top_subdirs_count"] = len(top_subdirs)
    if nested_breakdown:
        data["subtracks_sessions"] = nested_breakdown
    if years:
        data["year_span"] = f"{years[0]}-{years[-1]}" if years[0] != years[-1] else str(years[0])

    if pdfs:
        sample_n = 2 if detail == "compact" else max_exam_pdf_samples
        idxs = sample_indices(len(pdfs), min(sample_n, len(pdfs)))
        samples = [
            profile_pdf(
                pdfs[i],
                max_samples=4 if detail == "compact" else 6,
                include_outline=False,
                include_excerpts=(detail == "deep" and i in {idxs[0], idxs[-1]}),
            )
            for i in idxs
        ]
        pages_list = [s["pages"] for s in samples if "pages" in s]
        words_list = [s["avg_words_per_page"] for s in samples if "avg_words_per_page" in s]
        scanned_count = sum(1 for s in samples if s.get("likely_scanned"))
        if pages_list:
            data["sampled_pdf_avg_pages"] = round(sum(pages_list) / len(pages_list), 1)
            data["sampled_pdf_max_pages"] = max(pages_list)
        if words_list:
            data["sampled_pdf_avg_words_per_page"] = round(sum(words_list) / len(words_list), 1)
        if scanned_count:
            data["sampled_pdf_likely_scanned"] = f"{scanned_count}/{len(samples)}"
        if detail == "deep":
            data["pdf_samples"] = samples
        else:
            data["pdf_sample_names"] = [pdfs[i].name for i in idxs]

    return data


def list_riassunti_levels(subject_dir: Path) -> dict[str, list[str]]:
    base = subject_dir / "Appunti" / "Riassunti"
    levels: dict[str, list[str]] = {}
    if not base.is_dir():
        return levels
    for lvl in ("L1_Mappa", "L2_Struttura", "L3_Completo"):
        d = base / lvl
        if d.is_dir():
            files = sorted(f.name for f in d.iterdir() if is_visible_file(f) and f.suffix.lower() in {".pdf", ".docx"})
            if files:
                levels[lvl] = files
    return levels


def list_generated_docs(directory: Path) -> list[str]:
    if not directory.is_dir():
        return []
    return sorted(
        f.name for f in directory.iterdir()
        if is_visible_file(f) and f.suffix.lower() in {".pdf", ".docx"}
    )


def analyze_subject(subject_dir: Path, root: Path, agent_doc_filename: str, detail: str) -> dict[str, Any]:
    rel = subject_dir.relative_to(root).as_posix()
    info_mds = sorted(
        f.relative_to(subject_dir).as_posix()
        for f in subject_dir.rglob("INFO*.md")
        if is_visible_file(f) and "ai/" not in f.relative_to(subject_dir).as_posix()
    )
    has_agent_doc = (subject_dir / agent_doc_filename).is_file()
    has_esami_doc = (subject_dir / "Esami" / agent_doc_filename).is_file()
    has_report = (subject_dir / "Esami" / "report_esami.md").is_file()
    has_info = (subject_dir / "INFO.md").is_file()
    gdocs = sorted(
        f.relative_to(subject_dir).as_posix()
        for f in subject_dir.rglob("*.gdoc")
        if is_visible_file(f)
    )

    result: dict[str, Any] = {
        "subject": subject_dir.name,
        "path": rel,
        "agent_doc_filename": agent_doc_filename,
        "flags": {
            "agent_doc": has_agent_doc,
            "INFO.md": has_info,
            "esami_agent_doc": has_esami_doc,
            "Esami/report_esami.md": has_report,
            "info_md_files": info_mds,
        },
        "existing_study_aids": {
            "riassunti": list_riassunti_levels(subject_dir),
            "formulari": list_generated_docs(subject_dir / "Appunti" / "Formulari"),
            "guide": list_generated_docs(subject_dir / "Appunti" / "Guide"),
            "eserciziari": list_generated_docs(subject_dir / "Appunti" / "Eserciziari"),
            "simulazioni_count": sum(
                1 for f in (subject_dir / "Esami" / "Simulazioni").rglob("*")
                if is_visible_file(f)
                and f.suffix.lower() in {".pdf", ".docx"}
                and "Sorgenti" not in f.relative_to(subject_dir / "Esami" / "Simulazioni").parts
            ) if (subject_dir / "Esami" / "Simulazioni").is_dir() else 0,
        },
    }
    if gdocs:
        result["gdoc_shortcuts"] = gdocs

    ai_mat_names: set[str] = set()
    ai_mat_dir = subject_dir / "ai" / "Materiale"
    if ai_mat_dir.is_dir():
        ai_mat_names = {f.stem.lower() for f in ai_mat_dir.rglob("*.md") if is_visible_file(f)}

    materiale_items: list[dict[str, Any]] = []
    materiale_dir = subject_dir / "Materiale"
    if materiale_dir.is_dir():
        for f in sorted(x for x in materiale_dir.rglob("*") if is_visible_file(x)):
            ext = f.suffix.lower()
            has_md = f.stem.lower() in ai_mat_names
            if ext == ".pdf":
                item = profile_pdf(
                    f,
                    max_samples=6 if detail == "compact" else 12,
                    include_outline=(detail != "compact"),
                    include_excerpts=(detail == "deep" and not has_md),
                )
            elif ext == ".docx":
                item = profile_docx(
                    f,
                    include_headings=(detail != "compact"),
                    include_excerpts=(detail == "deep" and not has_md),
                )
            else:
                item = {
                    "name": f.relative_to(materiale_dir).as_posix(),
                    "size_kb": round(f.stat().st_size / 1024, 1),
                    "type": ext or "(noext)",
                }
            item["has_ai_md"] = has_md
            materiale_items.append(item)

    appunti_items: list[dict[str, Any]] = []
    appunti_dir = subject_dir / "Appunti"
    if appunti_dir.is_dir():
        for f in sorted(x for x in appunti_dir.rglob("*") if is_visible_file(x)):
            rel_app = f.relative_to(appunti_dir)
            if rel_app.parts and rel_app.parts[0] in {"Riassunti", "Formulari", "Guide", "Eserciziari", "Interattivi"}:
                continue
            ext = f.suffix.lower()
            if ext == ".pdf":
                item = profile_pdf(
                    f,
                    max_samples=6 if detail == "compact" else 9,
                    include_outline=(detail != "compact"),
                    include_excerpts=(detail == "deep"),
                )
            elif ext == ".docx":
                item = profile_docx(
                    f,
                    include_headings=(detail != "compact"),
                    include_excerpts=(detail == "deep"),
                )
            else:
                item = {
                    "name": rel_app.as_posix(),
                    "size_kb": round(f.stat().st_size / 1024, 1),
                    "type": ext or "(noext)",
                }
            appunti_items.append(item)

    ai_dir = subject_dir / "ai"
    ai_md_items: list[dict[str, Any]] = []
    if ai_dir.is_dir():
        for f in sorted(x for x in ai_dir.rglob("*.md") if is_visible_file(x)):
            rel_ai = f.relative_to(ai_dir)
            if rel_ai.parts and rel_ai.parts[0] == "Eserciziari":
                continue
            item = profile_markdown(
                f,
                include_headings=(detail != "compact"),
                max_headings=24 if detail == "deep" else 16,
            )
            item["rel_path"] = rel_ai.as_posix()
            ai_md_items.append(item)

    exam_groups: list[dict[str, Any]] = []
    esami_dir = subject_dir / "Esami"
    if esami_dir.is_dir():
        direct_files = [
            f for f in esami_dir.iterdir()
            if is_visible_file(f) and f.name not in {agent_doc_filename, "report_esami.md"} and not f.name.startswith("INFO")
        ]
        if direct_files:
            exam_groups.append({
                "name": "Esami/(radice)",
                "total_files": len(direct_files),
                "ext_counts": dict(Counter(f.suffix.lower() or "(noext)" for f in direct_files).most_common()),
                "files": [f.name for f in direct_files[:15]],
            })
        for sub in sorted(d for d in esami_dir.iterdir() if is_visible_dir(d)):
            if sub.name == "Simulazioni":
                continue
            exam_groups.append(profile_exam_group(f"Esami/{sub.name}", sub, detail))

    for legacy in ("Orali", "Compitini"):
        leg_dir = subject_dir / legacy
        if leg_dir.is_dir():
            exam_groups.append(profile_exam_group(f"{legacy}/ (legacy)", leg_dir, detail))

    extra_dirs: dict[str, int] = {}
    for d in sorted(x for x in subject_dir.iterdir() if is_visible_dir(x)):
        if d.name not in CANONICAL_SUBJECT_DIRS:
            extra_dirs[d.name] = sum(1 for f in d.rglob("*") if is_visible_file(f))

    raw_items = materiale_items + appunti_items
    total_pdf_pages = sum(i.get("pages", 0) for i in raw_items if i.get("type") == "pdf")
    total_docx_words = sum(i.get("words", 0) for i in raw_items if i.get("type") == "docx")
    total_ai_lines = sum(i.get("lines", 0) for i in ai_md_items)
    scanned_pdfs = sum(1 for i in raw_items if i.get("likely_scanned"))

    result["summary"] = {
        "materiale_files": len(materiale_items),
        "appunti_raw_files": len(appunti_items),
        "raw_pdf_pages_total": total_pdf_pages,
        "raw_docx_words_total": total_docx_words,
        "raw_scanned_pdfs": scanned_pdfs,
        "ai_md_files": len(ai_md_items),
        "ai_md_lines_total": total_ai_lines,
        "exam_groups_count": len(exam_groups),
    }
    result["materiale"] = materiale_items
    if appunti_items:
        result["appunti_raw"] = appunti_items
    if ai_md_items:
        result["ai_transcripts"] = ai_md_items
    result["exam_groups"] = exam_groups
    if extra_dirs:
        result["extra_top_dirs"] = extra_dirs

    return result


def is_subject_dir(path: Path, agent_doc_filename: str, expected_folders: set[str]) -> bool:
    if (path / agent_doc_filename).is_file():
        return True
    children = {d.name for d in path.iterdir() if is_visible_dir(d)}
    return bool(children & expected_folders)


def discover_subject_dirs(
    root: Path,
    agent_doc_filename: str,
    ignored_root_dirs: set[str],
    subject_folders: list[str],
    subjects: list[str] | None,
    period: str | None,
) -> list[Path]:
    expected = set(subject_folders) | {"Materiale", "Appunti", "Esami"}
    found: list[Path] = []

    def walk(cur: Path, depth: int) -> None:
        if depth > 4:
            return
        for d in sorted(x for x in cur.iterdir() if is_visible_dir(x)):
            if depth == 0 and d.name in ignored_root_dirs:
                continue
            if d.name in CANONICAL_SUBJECT_DIRS and depth > 0:
                continue
            if is_subject_dir(d, agent_doc_filename, expected):
                found.append(d)
                continue
            walk(d, depth + 1)

    walk(root, 0)

    if period:
        needle = period.lower().replace("\\", "/")
        return [d for d in found if needle in d.parent.relative_to(root).as_posix().lower()]

    if subjects:
        selected: list[Path] = []
        for req in subjects:
            req_path = Path(req)
            if req_path.is_dir():
                selected.append(req_path.resolve())
                continue
            needle = req.lower().strip()
            exact = [d for d in found if d.name.lower() == needle]
            if exact:
                selected.extend(exact)
                continue
            partial = [
                d for d in found
                if needle in d.name.lower() or needle in d.relative_to(root).as_posix().lower()
            ]
            if partial:
                selected.extend(partial)
            else:
                print(f"WARN: materia non trovata: '{req}'", file=sys.stderr)
        seen: set[Path] = set()
        unique: list[Path] = []
        for d in selected:
            if d not in seen:
                seen.add(d)
                unique.append(d)
        return unique

    return found


def render_markdown(reports: list[dict[str, Any]], detail: str) -> str:
    out: list[str] = [
        f"# Profilo Strutturale Materiali (`detail={detail}`)",
        "",
        f"- Librerie: `pypdf={'ok' if PdfReader else 'mancante'}`, `python-docx={'ok' if DocxDocument else 'mancante'}`",
        "",
    ]
    for r in reports:
        f = r["flags"]
        s = r["summary"]
        aids = r["existing_study_aids"]
        doc_name = r["agent_doc_filename"]
        out.append(f"## {r['subject']} (`{r['path']}`)")
        out.append(
            f"- **Flag**: `{doc_name}`={'sì' if f['agent_doc'] else 'NO'}, "
            f"`INFO.md`={'sì' if f['INFO.md'] else 'NO'}, "
            f"`report_esami.md`={'sì' if f['Esami/report_esami.md'] else 'NO'}, "
            f"`Esami/{doc_name}`={'sì' if f['esami_agent_doc'] else 'NO'}"
        )
        if f["info_md_files"]:
            out.append(f"- **File `INFO*.md`**: {', '.join(f'`{x}`' for x in f['info_md_files'])}")
        if r.get("gdoc_shortcuts"):
            out.append(f"- **Scorciatoie `.gdoc`**: {', '.join(f'`{x}`' for x in r['gdoc_shortcuts'])}")
        out.append(
            f"- **Totali grezzi**: {s['materiale_files']} file in `Materiale/`, {s['appunti_raw_files']} appunti, "
            f"{s['raw_pdf_pages_total']} pag PDF ({s['raw_scanned_pdfs']} scansionati), "
            f"{s['raw_docx_words_total']} parole DOCX, "
            f"{s['ai_md_files']} `.md` in `ai/` ({s['ai_md_lines_total']} righe)"
        )

        aid_parts: list[str] = []
        for lvl, files in aids["riassunti"].items():
            aid_parts.append(f"{lvl}: {len(files)}")
        if aids["formulari"]:
            aid_parts.append(f"Formulari: {len(aids['formulari'])}")
        if aids["guide"]:
            aid_parts.append(f"Guide: {len(aids['guide'])}")
        if aids.get("eserciziari"):
            aid_parts.append(f"Eserciziari: {len(aids['eserciziari'])}")
        if aids["simulazioni_count"]:
            aid_parts.append(f"Simulazioni: {aids['simulazioni_count']}")
        if aid_parts:
            out.append(f"- **Supporti già pronti**: {', '.join(aid_parts)}")
        if r.get("extra_top_dirs"):
            extras = ", ".join(f"`{k}/` ({v} file)" for k, v in r["extra_top_dirs"].items())
            out.append(f"- **Altre cartelle alla radice**: {extras}")

        if r["materiale"]:
            out.append("")
            out.append("### Materiale")
            out.append("| File | Pagine/Parole | Densità (inizio / metà / fine) | Note |")
            out.append("|---|---:|---|---|")
            for it in r["materiale"]:
                if it.get("type") == "pdf" and "pages" in it:
                    size_col = f"{it['pages']} pag"
                    z = it.get("density_by_zone", {})
                    zone_parts = []
                    for zn in ("inizio", "meta", "fine"):
                        if zn in z:
                            zv = z[zn]
                            zone_parts.append(
                                f"{zn}: {zv['avg_words']:.0f}w/{zv['avg_math']:.0f}m/{zv['avg_code']:.0f}c"
                            )
                    zone_col = "; ".join(zone_parts) or "—"
                    notes = []
                    if it.get("likely_scanned"):
                        notes.append("SCANSIONATO")
                    if it.get("has_ai_md"):
                        notes.append("`.md` presente")
                    if it.get("error"):
                        notes.append(f"err: {it['error']}")
                    out.append(f"| `{it['name']}` | {size_col} | {zone_col} | {', '.join(notes) or '—'} |")
                elif it.get("type") == "docx" and "words" in it:
                    size_col = f"{it['words']}w (~{it['est_pages_300w']}p)"
                    notes = ["`.md` presente"] if it.get("has_ai_md") else []
                    out.append(f"| `{it['name']}` | {size_col} | {it['paragraphs']} paragrafi, {it['tables']} tabelle | {', '.join(notes) or '—'} |")
                else:
                    out.append(f"| `{it['name']}` | {it.get('size_kb', '?')} KB | {it.get('type', '?')} | — |")

            if detail != "compact":
                for it in r["materiale"]:
                    if it.get("outline"):
                        out.append(f"- Outline `{it['name']}`: " + " | ".join(it["outline"][:16]))
                    if it.get("headings"):
                        out.append(f"- Titoli `{it['name']}`: " + " | ".join(it["headings"][:16]))
                    if detail == "deep" and it.get("excerpts"):
                        for ex in it["excerpts"]:
                            out.append(f"  - Estratto `{it['name']}` (p.{ex.get('page', ex.get('paragraph'))}, {ex['zone']}): {ex['text']}")

        if r.get("appunti_raw"):
            out.append("")
            out.append("### Appunti grezzi")
            for it in r["appunti_raw"]:
                if it.get("type") == "pdf" and "pages" in it:
                    scan = " [SCANSIONATO]" if it.get("likely_scanned") else ""
                    out.append(
                        f"- `{it['name']}`: {it['pages']} pag, ~{it.get('avg_words_per_page', 0):.0f} w/p, "
                        f"math={it.get('avg_math_symbols_per_page', 0):.1f}/p, code={it.get('avg_code_tokens_per_page', 0):.1f}/p{scan}"
                    )
                elif it.get("type") == "docx" and "words" in it:
                    out.append(f"- `{it['name']}`: {it['words']} parole (~{it['est_pages_300w']} pag)")
                else:
                    out.append(f"- `{it['name']}`: {it.get('size_kb', '?')} KB ({it.get('type', '?')})")

        if r.get("ai_transcripts"):
            out.append("")
            out.append("### Trascrizioni `ai/`")
            out.append("| File | Righe | Sezioni | Blocchi codice | Math (`$$` / `$`) | Marker |")
            out.append("|---|---:|---:|---:|---|---|")
            for it in r["ai_transcripts"]:
                markers = []
                if it.get("figura_markers"):
                    markers.append(f"fig:{it['figura_markers']}")
                if it.get("illegible_markers"):
                    markers.append(f"ill:{it['illegible_markers']}")
                out.append(
                    f"| `{it['rel_path']}` | {it.get('lines', '?')} | {it.get('sections_h2_h3', '?')} | "
                    f"{it.get('code_blocks', '?')} | {it.get('display_math_blocks', '?')} / {it.get('inline_math_count', '?')} | "
                    f"{', '.join(markers) or '—'} |"
                )
            if detail != "compact":
                for it in r["ai_transcripts"]:
                    if it.get("headings_sample"):
                        suffix = f" (campionati da {it['headings_truncated_from']})" if it.get("headings_truncated_from") else ""
                        out.append(f"- Sezioni `{it['rel_path']}`{suffix}: " + " | ".join(it["headings_sample"][:14]))

        if r["exam_groups"]:
            out.append("")
            out.append("### Esami e prove")
            for g in r["exam_groups"]:
                parts = [f"{g['total_files']} file"]
                if g.get("pdf_count"):
                    parts.append(f"{g['pdf_count']} PDF")
                if g.get("docx_count"):
                    parts.append(f"{g['docx_count']} DOCX")
                if g.get("code_file_count"):
                    parts.append(f"{g['code_file_count']} sorgenti codice")
                if g.get("subtracks_sessions"):
                    st = ", ".join(f"{k}: {v} cartelle" for k, v in g["subtracks_sessions"].items())
                    parts.append(st)
                elif g.get("top_subdirs_count"):
                    parts.append(f"{g['top_subdirs_count']} sottocartelle")
                if g.get("year_span"):
                    parts.append(f"anni {g['year_span']}")
                if g.get("sampled_pdf_avg_pages") is not None:
                    parts.append(f"media ~{g['sampled_pdf_avg_pages']} pag/PDF (max {g['sampled_pdf_max_pages']})")
                if g.get("sampled_pdf_likely_scanned"):
                    parts.append(f"scansionati {g['sampled_pdf_likely_scanned']}")
                out.append(f"- **{g['name']}**: " + " · ".join(parts))
                if detail == "deep" and g.get("pdf_samples"):
                    for sp in g["pdf_samples"]:
                        for ex in sp.get("excerpts", []):
                            out.append(f"  - Estratto `{sp['name']}` (p.{ex['page']}, {ex['zone']}): {ex['text']}")
        else:
            out.append("")
            out.append("### Esami e prove")
            out.append("- Nessuna prova trovata localmente.")

        out.append("")
    return "\n".join(out)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Profilazione read-only dei materiali di una o più materie per stimare il carico di studio."
    )
    parser.add_argument(
        "--root",
        help="Radice del workspace (default: auto-rilevata da workspace.config.json).",
    )
    parser.add_argument(
        "--subject",
        action="append",
        help="Nome o percorso relativo/assoluto della materia (ripetibile).",
    )
    parser.add_argument(
        "--period",
        "--semester",
        dest="period",
        help="Filtra tutte le materie dentro un periodo/semestre (es. '2° Anno/2° Semestre').",
    )
    parser.add_argument(
        "--detail",
        choices=("compact", "standard", "deep"),
        default="standard",
        help="Livello di dettaglio: compact (multi-materia), standard (singola materia), deep (include brevi estratti).",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Formato output.",
    )
    args = parser.parse_args()

    root, agent_doc_filename, ignored_root_dirs, subject_folders = load_workspace_context(args.root)
    dirs = discover_subject_dirs(root, agent_doc_filename, ignored_root_dirs, subject_folders, args.subject, args.period)
    if not dirs:
        print("Nessuna materia trovata con i filtri specificati.", file=sys.stderr)
        return 1

    reports = [analyze_subject(d, root, agent_doc_filename, args.detail) for d in dirs]
    if args.format == "json":
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(reports, args.detail))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
