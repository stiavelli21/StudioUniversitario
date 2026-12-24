#!/usr/bin/env python3
"""Generate or check AUTO-INVENTORY blocks in subject <AGENT_DOC> files."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from _common import atomic_write_text

BEGIN_MARKER = "<!-- BEGIN AUTO-INVENTORY -->"
END_MARKER = "<!-- END AUTO-INVENTORY -->"

CANONICAL_TOP_DIRS = ["Materiale", "Appunti", "Esami", "Orali", "Compitini", "ai"]
IGNORED_FILES = {"desktop.ini", ".ds_store", "thumbs.db"}
DEFAULT_ROOT_IGNORED = {".git", ".agents", ".claude", ".cursor", ".study-state", "skills", "shared", "scripts"}
HEAVY_THRESHOLD_BYTES = 20 * 1024 * 1024  # 20 MB
NON_CANONICAL_COMPACT_FILES = 30


def safe_read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"WARN: cannot read '{path}': {exc}", file=sys.stderr)
        return None


def md_code(text: str, in_table: bool = False) -> str:
    cleaned = text.replace("\r", " ").replace("\n", " ")
    if in_table:
        cleaned = cleaned.replace("|", "\\|")
    if "`" in cleaned:
        fence = "``"
        while fence in cleaned:
            fence += "`"
        pad = " " if cleaned.startswith("`") or cleaned.endswith("`") else ""
        return f"{fence}{pad}{cleaned}{pad}{fence}"
    return f"`{cleaned}`"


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
        raw_cfg = safe_read_text(cfg_path)
        if raw_cfg is not None:
            try:
                cfg = json.loads(raw_cfg)
                if isinstance(cfg.get("agent_doc_filename"), str) and cfg["agent_doc_filename"]:
                    agent_doc_filename = Path(cfg["agent_doc_filename"]).name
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


def find_subject_docs(root: Path, agent_doc_filename: str, ignored_root_dirs: set[str]) -> list[Path]:
    results: list[Path] = []
    for p in sorted(root.rglob(agent_doc_filename)):
        rel = p.relative_to(root)
        if len(rel.parts) <= 1:
            continue  # skip root <AGENT_DOC>
        if rel.parts[0] in ignored_root_dirs:
            continue
        if any(part.startswith(".") for part in rel.parts[:-1]):
            continue
        text = safe_read_text(p)
        if text is None:
            continue
        if BEGIN_MARKER in text and END_MARKER in text:
            results.append(p)
    return results


def is_anomalous_name(name: str) -> bool:
    return "!" in name or ".." in name or name.startswith("TESTO-") or " ." in name


def format_file_label(f: Path) -> str:
    tags: list[str] = []
    if f.suffix == "":
        tags.append("senza estensione")
    try:
        size = f.stat().st_size
        if size >= HEAVY_THRESHOLD_BYTES:
            mb = size / (1024 * 1024)
            tags.append(f"~{mb:.1f} MB — pesante: leggere per intervalli")
    except OSError as exc:
        print(f"WARN: cannot stat '{f}': {exc}", file=sys.stderr)
        tags.append("dimensione non leggibile")
    suffix = f" *({'; '.join(tags)})*" if tags else ""
    return f"{md_code(f.name)}{suffix}"


def count_visible_files_recursive(dir_path: Path) -> int:
    total = 0
    try:
        for p in dir_path.rglob("*"):
            if p.is_file() and p.name.lower() not in IGNORED_FILES and not any(
                part.startswith(".") for part in p.relative_to(dir_path).parts
            ):
                total += 1
    except OSError:
        return 0
    return total


def render_dir_tree(
    dir_path: Path,
    rel_display: str,
    indent: int,
    lines: list[str],
    is_canonical_branch: bool = True,
) -> None:
    try:
        entries = [
            e for e in dir_path.iterdir()
            if e.name.lower() not in IGNORED_FILES and not e.name.startswith(".")
        ]
    except OSError as exc:
        print(f"WARN: cannot list '{dir_path}': {exc}", file=sys.stderr)
        return

    files = sorted([e for e in entries if e.is_file()], key=lambda x: x.name.lower())
    subdirs = sorted([e for e in entries if e.is_dir()], key=lambda x: x.name.lower())
    pad = "  " * indent

    if not files and not subdirs:
        lines.append(f"{pad}- {md_code(f'{rel_display}/')}: *(vuota)*")
        return

    if not is_canonical_branch and indent >= 1 and subdirs:
        total_nested = count_visible_files_recursive(dir_path)
        if total_nested > NON_CANONICAL_COMPACT_FILES:
            top_files_note = (
                f"; file radice: {', '.join(format_file_label(f) for f in files)}"
                if files
                else ""
            )
            sub_preview = ", ".join(md_code(f"{sd.name}/") for sd in subdirs[:6])
            if len(subdirs) > 6:
                sub_preview += f", … (+{len(subdirs) - 6})"
            lines.append(
                f"{pad}- {md_code(f'{rel_display}/')} ({total_nested} file in {len(subdirs)} sottocartelle: {sub_preview}{top_files_note})"
            )
            return

    if not files and len(subdirs) > 15:
        lines.append(
            f"{pad}- {md_code(f'{rel_display}/')} ({len(subdirs)} cartelle: {md_code(subdirs[0].name + '/')} … {md_code(subdirs[-1].name + '/')})"
        )
        return

    if len(files) > 15:
        anomalies = [f.name for f in files if is_anomalous_name(f.name)]
        extra = f"; nomi particolari: {', '.join(md_code(a) for a in anomalies)}" if anomalies else ""
        colon = ":" if subdirs else ""
        lines.append(
            f"{pad}- {md_code(f'{rel_display}/')} ({len(files)} file: {md_code(files[0].name)} … {md_code(files[-1].name)}{extra}){colon}"
        )
    elif files and not subdirs:
        joined = ", ".join(format_file_label(f) for f in files)
        lines.append(f"{pad}- {md_code(f'{rel_display}/')} ({len(files)} file): {joined}")
        return
    elif files:
        lines.append(f"{pad}- {md_code(f'{rel_display}/')} ({len(files)} file):")
        for f in files:
            lines.append(f"{pad}  - {format_file_label(f)}")
    else:
        lines.append(f"{pad}- {md_code(f'{rel_display}/')}:")

    for sd in subdirs:
        render_dir_tree(sd, f"{rel_display}/{sd.name}", indent + 1, lines, is_canonical_branch=is_canonical_branch)


def iter_pdfs_case_insensitive(src_root: Path) -> list[Path]:
    pdfs: list[Path] = []
    try:
        for p in src_root.rglob("*"):
            if p.is_file() and p.suffix.lower() == ".pdf":
                pdfs.append(p)
    except OSError as exc:
        print(f"WARN: cannot scan '{src_root}': {exc}", file=sys.stderr)
    return sorted(pdfs, key=lambda p: p.as_posix().lower())


def resolve_transcript_md(
    src_root: Path,
    pdf: Path,
    ai_roots: list[Path],
) -> Path | None:
    rel_in_src = pdf.relative_to(src_root)
    for ai_root in ai_roots:
        cand = (ai_root / rel_in_src).with_suffix(".md")
        if cand.is_file():
            return cand
    return None


def render_pdf_vs_md_table(subject_dir: Path, subject_folders: list[str], lines: list[str]) -> None:
    lines.append("")
    lines.append("### Stato fonti PDF vs `.md` (`ai/`)")
    lines.append("")
    lines.append(
        "> Regola per gli agenti: se una fonte è marcata **Disponibile in `.md`**, leggere **sempre prima** l'`AUTO-TOC` del file `.md` in `ai/` e caricare solo le sezioni necessarie."
    )
    lines.append("")
    lines.append("| Fonte originale (`.pdf`) | Categoria | Trascrizione `.md` (`ai/`) | Stato |")
    lines.append("|---|---|---|---|")

    sources_roots: list[tuple[str, Path, list[Path]]] = []
    seen_dirs: set[str] = set()

    def add_source(category: str, folder_name: str, ai_roots: list[Path]) -> None:
        key = folder_name.lower()
        if key in seen_dirs:
            return
        folder = subject_dir / folder_name
        if folder.is_dir():
            seen_dirs.add(key)
            sources_roots.append((category, folder, ai_roots))

    add_source("Materiale", "Materiale", [subject_dir / "ai" / "Materiale"])
    add_source("Appunti", "Appunti", [subject_dir / "ai" / "Appunti"])
    add_source("Esami", "Esami", [subject_dir / "ai" / "Esami"])
    add_source("Esami", "Orali", [subject_dir / "ai" / "Esami" / "Orali", subject_dir / "ai" / "Esami"])
    add_source("Esami", "Compitini", [subject_dir / "ai" / "Esami" / "Compitini", subject_dir / "ai" / "Esami"])

    for folder_name in subject_folders:
        clean_name = folder_name.strip().strip("/\\")
        if clean_name and clean_name.lower() != "ai":
            add_source(clean_name, clean_name, [subject_dir / "ai" / clean_name])

    rows_added = 0
    for category, src_root, ai_roots in sources_roots:
        pdfs_by_dir: dict[Path, list[Path]] = {}
        for pdf in iter_pdfs_case_insensitive(src_root):
            rel_to_subject = pdf.relative_to(subject_dir).as_posix()
            if (
                rel_to_subject.startswith("Esami/Simulazioni/")
                or rel_to_subject.startswith("Appunti/Guide/")
                or rel_to_subject.startswith("Appunti/Eserciziari/")
                or rel_to_subject.startswith("Appunti/Riassunti/")
                or rel_to_subject.startswith("Appunti/Formulari/")
            ):
                continue
            pdfs_by_dir.setdefault(pdf.parent, []).append(pdf)

        by_grandparent: dict[Path, list[tuple[Path, list[Path], bool]]] = {}
        for parent_dir, pdfs in sorted(pdfs_by_dir.items(), key=lambda kv: kv[0].as_posix().lower()):
            any_md = any(resolve_transcript_md(src_root, pdf, ai_roots) is not None for pdf in pdfs)
            gp = parent_dir.parent
            by_grandparent.setdefault(gp, []).append((parent_dir, pdfs, any_md))

        grouped_gps = {
            gp for gp, items in by_grandparent.items()
            if len(items) > 15 and not any(item[2] for item in items)
        }
        emitted_gps: set[Path] = set()

        for parent_dir, pdfs in sorted(pdfs_by_dir.items(), key=lambda kv: kv[0].as_posix().lower()):
            gp = parent_dir.parent
            if gp in grouped_gps:
                if gp not in emitted_gps:
                    total_pdfs = sum(len(item[1]) for item in by_grandparent[gp])
                    rel_gp = gp.relative_to(subject_dir).as_posix()
                    lines.append(f"| {md_code(f'{rel_gp}/**/*.pdf', in_table=True)} ({total_pdfs} file) | {category} | — | Solo PDF |")
                    rows_added += 1
                    emitted_gps.add(gp)
                continue

            mapped: list[tuple[Path, Path | None]] = []
            any_md = False
            for pdf in pdfs:
                cand_md = resolve_transcript_md(src_root, pdf, ai_roots)
                if cand_md is not None:
                    any_md = True
                mapped.append((pdf, cand_md))

            if len(pdfs) > 15 and not any_md:
                rel_dir = parent_dir.relative_to(subject_dir).as_posix()
                lines.append(f"| {md_code(f'{rel_dir}/*.pdf', in_table=True)} ({len(pdfs)} file) | {category} | — | Solo PDF |")
                rows_added += 1
                continue

            for pdf, md_path in mapped:
                rel_pdf = pdf.relative_to(subject_dir).as_posix()
                if md_path is not None:
                    rel_md = md_path.relative_to(subject_dir).as_posix()
                    text = safe_read_text(md_path)
                    if text is not None:
                        n_lines = text.count("\n") + (0 if text.endswith("\n") or text == "" else 1)
                        try:
                            kb = round(md_path.stat().st_size / 1024)
                        except OSError:
                            kb = 0
                        status = f"Disponibile in `.md` ({n_lines} righe, {kb} KB — leggere via indice sezioni)"
                    else:
                        status = "Disponibile in `.md` *(errore lettura — verificare encoding)*"
                    lines.append(
                        f"| {md_code(rel_pdf, in_table=True)} | {category} | {md_code(rel_md, in_table=True)} | {status} |"
                    )
                else:
                    lines.append(f"| {md_code(rel_pdf, in_table=True)} | {category} | — | Solo PDF |")
                rows_added += 1

    if rows_added == 0:
        lines.append("| *(nessun PDF nelle cartelle fonti)* | — | — | — |")


def build_inventory_block(subject_dir: Path, agent_doc_filename: str, subject_folders: list[str]) -> str:
    lines: list[str] = [
        BEGIN_MARKER,
        "<!-- Generato automaticamente da update_inventory.py — non modificare a mano questo blocco -->",
        "",
    ]

    root_files = sorted(
        [
            e for e in subject_dir.iterdir()
            if e.is_file()
            and e.name != agent_doc_filename
            and e.name.lower() not in IGNORED_FILES
            and not e.name.startswith(".")
        ],
        key=lambda x: x.name.lower(),
    )
    if root_files:
        joined = ", ".join(format_file_label(f) for f in root_files)
        lines.append(f"- **Radice**: {joined}")

    dirs = [e for e in subject_dir.iterdir() if e.is_dir() and not e.name.startswith(".")]
    order_map = {name.lower(): i for i, name in enumerate(CANONICAL_TOP_DIRS)}
    dirs.sort(key=lambda d: (order_map.get(d.name.lower(), 100), d.name.lower()))

    canonical_names = {name.lower() for name in CANONICAL_TOP_DIRS} | {name.strip().lower() for name in subject_folders}
    for d in dirs:
        render_dir_tree(d, d.name, 0, lines, is_canonical_branch=(d.name.lower() in canonical_names))

    render_pdf_vs_md_table(subject_dir, subject_folders, lines)
    lines.append("")
    lines.append(END_MARKER)
    return "\n".join(lines)


def update_doc(doc_path: Path, agent_doc_filename: str, subject_folders: list[str], check_only: bool) -> bool:
    original = safe_read_text(doc_path)
    if original is None:
        raise ValueError(f"Could not read {doc_path}")
    norm = original.replace("\r\n", "\n").replace("\r", "\n")

    pattern = re.compile(re.escape(BEGIN_MARKER) + r".*?" + re.escape(END_MARKER), re.DOTALL)
    if not pattern.search(norm):
        raise ValueError(f"Markers {BEGIN_MARKER} / {END_MARKER} not found in {doc_path}")

    new_block = build_inventory_block(doc_path.parent, agent_doc_filename, subject_folders)
    updated = pattern.sub(lambda _: new_block, norm, count=1)

    changed = updated != norm
    if changed and not check_only:
        atomic_write_text(doc_path, updated)
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description="Update or check AUTO-INVENTORY in subject docs.")
    parser.add_argument("--all", action="store_true", help="Process all configured subject docs")
    parser.add_argument("--subject", help="Subject folder name or relative path (case-insensitive)")
    parser.add_argument("--root", help="Explicit workspace root directory")
    parser.add_argument("--check", action="store_true", help="Exit 1 if any inventory is out of date")
    args = parser.parse_args()

    root, agent_doc_filename, ignored_root_dirs, subject_folders = load_workspace_context(args.root)
    all_docs = find_subject_docs(root, agent_doc_filename, ignored_root_dirs)

    if args.all:
        targets = all_docs
    elif args.subject:
        needle = args.subject.strip().lower().replace("\\", "/")
        targets = [
            d for d in all_docs
            if d.parent.name.lower() == needle
            or d.parent.relative_to(root).as_posix().lower() == needle
        ]
        if not targets:
            print(f"ERROR: no subject {agent_doc_filename} matching '{args.subject}'", file=sys.stderr)
            return 2
    else:
        parser.error("Specify --all or --subject <name>.")

    dirty = 0
    errors = 0
    for d in targets:
        rel = d.relative_to(root)
        try:
            changed = update_doc(d, agent_doc_filename, subject_folders, check_only=args.check)
        except (ValueError, OSError) as exc:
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
