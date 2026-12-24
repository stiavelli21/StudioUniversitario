#!/usr/bin/env python3
"""
Scaffolding deterministico del workspace di studio.

Esegue in modo affidabile la Fase 4 del wizard `init-workspace`:
- scrive `workspace.config.json`;
- sposta `skills/`, `shared/`, `scripts/` nelle directory del target harness;
- compila `<AGENT_DOC>` radice (e `.cursor/rules/workspace.mdc` per Cursor);
- rimuove stub bootstrap inutilizzati (e `README.md`/`LICENSE` se richiesto);
- crea la gerarchia Anno / Periodo / Materia e i relativi `<AGENT_DOC>` e `INFO.md`;
- popola gli inventari con `update_inventory.py --all`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True


HARNESS_DEFAULTS: dict[str, dict[str, str]] = {
    "antigravity": {
        "agent_doc_filename": "GEMINI.md",
        "skills_dir": ".agents/skills",
        "shared_dir": ".agents/shared",
        "scripts_dir": ".agents/scripts",
        "state_dir": ".agents/state",
    },
    "claude-code": {
        "agent_doc_filename": "CLAUDE.md",
        "skills_dir": ".claude/skills",
        "shared_dir": ".claude/shared",
        "scripts_dir": ".claude/scripts",
        "state_dir": ".claude/state",
    },
    "cursor": {
        "agent_doc_filename": "AGENTS.md",
        "skills_dir": ".cursor/skills",
        "shared_dir": ".cursor/shared",
        "scripts_dir": ".cursor/scripts",
        "state_dir": ".cursor/state",
    },
    "codex": {
        "agent_doc_filename": "AGENTS.md",
        "skills_dir": ".agents/skills",
        "shared_dir": ".agents/shared",
        "scripts_dir": ".agents/scripts",
        "state_dir": ".agents/state",
    },
    "other": {
        "agent_doc_filename": "AGENTS.md",
        "skills_dir": "skills",
        "shared_dir": "shared",
        "scripts_dir": "scripts",
        "state_dir": ".study-state",
    },
}

BOOTSTRAP_STUBS = ("GEMINI.md", "CLAUDE.md", "AGENTS.md")


def render_template(text: str, mapping: dict[str, str]) -> str:
    for key, val in mapping.items():
        text = text.replace(f"{{{{{key}}}}}", val)
    return text


def detect_os() -> str:
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def move_dir_contents(src: Path, dst: Path, dry_run: bool) -> None:
    if src.resolve() == dst.resolve() or not src.exists():
        return
    if dry_run:
        print(f"[DRY-RUN] Sposterebbe {src} -> {dst}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        for item in src.iterdir():
            if item.name == "__pycache__":
                continue
            target = dst / item.name
            if item.is_dir():
                shutil.copytree(item, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            else:
                shutil.copy2(item, target)
        shutil.rmtree(src, ignore_errors=True)
    else:
        shutil.move(str(src), str(dst))
        pycache = dst / "__pycache__"
        if pycache.exists():
            shutil.rmtree(pycache, ignore_errors=True)


def build_hierarchy_labels(hierarchy: dict[str, Any]) -> tuple[str, str]:
    has_years = bool(hierarchy.get("has_years", True))
    period_type = hierarchy.get("period_type", "semester")
    period_names = {
        "semester": "Semestre",
        "trimester": "Trimestre",
        "quadrimester": "Quadrimestre",
        "module": "Modulo",
        "none": "",
    }
    p_label = period_names.get(period_type, "Periodo")
    if has_years and p_label:
        return f"Anno / {p_label}", f"<N>° Anno/<N>° {p_label}/<Materia>/"
    if has_years:
        return "Anno", "<N>° Anno/<Materia>/"
    if p_label:
        return p_label, f"<N>° {p_label}/<Materia>/"
    return "Percorso", "<Materia>/"


def subject_rel_path(subj: dict[str, Any], hierarchy: dict[str, Any]) -> Path:
    parts: list[str] = []
    if hierarchy.get("has_years", True) and subj.get("year"):
        parts.append(str(subj["year"]).strip())
    if hierarchy.get("period_type", "semester") != "none" and subj.get("period"):
        parts.append(str(subj["period"]).strip())
    parts.append(str(subj["name"]).strip())
    return Path(*parts)


def is_bootstrap_stub(path: Path) -> bool:
    if not path.is_file():
        return True
    head = "\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[:10])
    return "Bootstrap" in head or "Leggi prima [AGENTS.md]" in head


def merge_subjects_into_root_doc(existing_text: str, new_rows: list[str]) -> str:
    if not new_rows:
        return existing_text
    lines = existing_text.splitlines()
    existing_paths = set(re.findall(r"\|\s*`([^`|]+/)`\s*\|", existing_text))
    filtered_rows = []
    for row in new_rows:
        m = re.search(r"\|\s*`([^`|]+/)`\s*\|", row)
        if m and m.group(1) in existing_paths:
            continue
        filtered_rows.append(row)
    if not filtered_rows:
        return existing_text

    # Individua la fine della tabella dentro "## Mappa delle materie"
    in_map = False
    last_table_idx: int | None = None
    placeholder_idx: int | None = None
    for i, line in enumerate(lines):
        if line.startswith("## Mappa delle materie"):
            in_map = True
            continue
        if in_map and line.startswith("## "):
            break
        if in_map and line.lstrip().startswith("|"):
            if "*(Nessuna materia iniziale)*" in line:
                placeholder_idx = i
            last_table_idx = i

    if placeholder_idx is not None:
        lines[placeholder_idx : placeholder_idx + 1] = filtered_rows
    elif last_table_idx is not None:
        lines[last_table_idx + 1 : last_table_idx + 1] = filtered_rows
    else:
        return existing_text

    return "\n".join(lines) + "\n"


def resolve_subjects_root(root: Path, workspace_root_rel: str) -> Path:
    if not workspace_root_rel or workspace_root_rel == ".":
        return root
    cand = (root / workspace_root_rel).resolve()
    if not cand.is_relative_to(root):
        raise ValueError(f"workspace_root non sicuro (fuori dalla radice): {workspace_root_rel}")
    return cand


def run_init(root: Path, spec: dict[str, Any], dry_run: bool) -> None:
    cfg_path = root / "workspace.config.json"
    is_reinit = cfg_path.is_file()
    harness = spec.get("harness", "antigravity")
    if harness not in HARNESS_DEFAULTS:
        raise ValueError(f"Harness non supportato: {harness}")

    defaults = HARNESS_DEFAULTS[harness]
    agent_doc_filename = spec.get("agent_doc_filename") or defaults["agent_doc_filename"]
    skills_dir = spec.get("skills_dir") or defaults["skills_dir"]
    shared_dir = spec.get("shared_dir") or defaults["shared_dir"]
    scripts_dir = spec.get("scripts_dir") or defaults["scripts_dir"]
    state_dir = spec.get("state_dir") or defaults["state_dir"]

    course = spec["course"]
    raw_output = spec.get("output") or {}
    output = {
        "format": "latex-pdf",
        "latex_compiler": raw_output.get("latex_compiler", "auto"),
    }
    hierarchy = spec["hierarchy"]
    integrations = spec.get("integrations", {"google_drive_cli": False, "notebooklm_mcp": False})

    workspace_root_rel = str(spec.get("workspace_root", ".") or ".").strip()
    subjects_root = resolve_subjects_root(root, workspace_root_rel)

    config = {
        "version": spec.get("version", "1.0.0"),
        "workspace_root": workspace_root_rel,
        "harness": harness,
        "agent_doc_filename": agent_doc_filename,
        "skills_dir": skills_dir,
        "shared_dir": shared_dir,
        "scripts_dir": scripts_dir,
        "state_dir": state_dir,
        "os": spec.get("os") or detect_os(),
        "storage": spec.get("storage", "local"),
        "course": course,
        "output": output,
        "hierarchy": hierarchy,
        "integrations": integrations,
    }

    # Individua la posizione corrente dei template prima di eventuali spostamenti
    current_skills = root / "skills"
    if not current_skills.exists():
        current_skills = root / skills_dir
    templates_dir = current_skills / "init-workspace" / "templates"
    root_tmpl = (templates_dir / "root-agent-doc.md.tmpl").read_text(encoding="utf-8")
    subj_tmpl = (templates_dir / "subject-agent-doc.md.tmpl").read_text(encoding="utf-8")
    info_tmpl_path = templates_dir / "info-materia.md.tmpl"
    info_tmpl = info_tmpl_path.read_text(encoding="utf-8") if info_tmpl_path.exists() else ""

    # 1. Scrittura workspace.config.json
    if dry_run:
        print(f"[DRY-RUN] Scriverebbe {cfg_path}")
    else:
        cfg_path.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 2. Spostamento skills/, shared/, scripts/
    for src_name, dst_rel in (("skills", skills_dir), ("shared", shared_dir), ("scripts", scripts_dir)):
        move_dir_contents(root / src_name, root / dst_rel, dry_run)

    # 3. Creazione materie e relativi <AGENT_DOC> + INFO.md
    subjects = spec.get("subjects", [])
    subject_folders = hierarchy.get("subject_folders") or ["Materiale", "Appunti", "Esami"]
    create_info_md = bool(spec.get("create_info_md", True))
    table_rows: list[str] = []

    for subj in subjects:
        rel = subject_rel_path(subj, hierarchy)
        subj_dir = subjects_root / rel
        alias = subj.get("alias") or subj["name"]
        period_col = " / ".join(p for p in (subj.get("year", ""), subj.get("period", "")) if p) or "—"
        rel_posix = rel.as_posix() + "/"

        table_rows.append(
            f"| {period_col} | {subj['name']} | `{alias}` | `{rel_posix}` | `{agent_doc_filename}` presente |"
        )

        if dry_run:
            print(f"[DRY-RUN] Creerebbe materia {subj_dir}")
            continue

        for sub in subject_folders:
            (subj_dir / sub).mkdir(parents=True, exist_ok=True)

        subj_doc_path = subj_dir / agent_doc_filename
        if not subj_doc_path.exists():
            rendered_subj = render_template(
                subj_tmpl,
                {
                    "SUBJECT_NAME": subj["name"],
                    "SUBJECT_ALIAS": alias,
                    "SUBJECT_LOCATION": period_col,
                    "SUBJECT_PATH": rel_posix,
                },
            )
            subj_doc_path.write_text(rendered_subj, encoding="utf-8")

        if create_info_md and info_tmpl:
            info_path = subj_dir / "INFO.md"
            if not info_path.exists():
                inst = str(course.get("institution", "")).strip()
                inst_suffix = f" ({inst})" if inst else ""
                rendered_info = render_template(
                    info_tmpl,
                    {
                        "SUBJECT_NAME": subj["name"],
                        "COURSE_NAME": course["name"],
                        "PERIOD_LABEL": period_col,
                        "INSTITUTION_SUFFIX": inst_suffix,
                    },
                )
                info_path.write_text(rendered_info, encoding="utf-8")

    # 4. Compilazione o merge conservativo di <AGENT_DOC> radice
    map_col_header, hierarchy_pattern = build_hierarchy_labels(hierarchy)
    inst_or_level = " — ".join(p for p in (course.get("level", ""), course.get("institution", "")) if p) or "Workspace di Studio"
    opt_rules: list[str] = []
    next_rule_num = 8
    if integrations.get("google_drive_cli"):
        opt_rules.append(f"{next_rule_num}. **Google Drive / Docs**: per eventuali `.gdoc`, risolvere l'ID via `gdrive` e leggerli via `gdocs`.")
        next_rule_num += 1
    if integrations.get("notebooklm_mcp"):
        opt_rules.append(f"{next_rule_num}. **NotebookLM**: consultare i notebook configurati nelle singole materie solo quando pertinente.")
        next_rule_num += 1

    rendered_root = render_template(
        root_tmpl,
        {
            "COURSE_NAME": course["name"],
            "INSTITUTION_OR_LEVEL": inst_or_level,
            "AGENT_DOC_FILENAME": agent_doc_filename,
            "SKILLS_DIR": skills_dir,
            "SHARED_DIR": shared_dir,
            "SCRIPTS_DIR": scripts_dir,
            "STATE_DIR": state_dir,
            "MAP_COLUMNS_HEADER": map_col_header,
            "SUBJECTS_TABLE_ROWS": "\n".join(table_rows) if table_rows else "| — | *(Nessuna materia iniziale)* | — | — | — |",
            "HIERARCHY_PATTERN": hierarchy_pattern,
            "SUBJECT_FOLDERS_LIST": ", ".join(f"`{f}/`" for f in subject_folders),
            "OPTIONAL_INTEGRATIONS_RULES": ("\n" + "\n".join(opt_rules)) if opt_rules else "",
            "GRADING_SCALE": str(course.get("grading_scale", "30")),
        },
    )

    root_doc_path = root / agent_doc_filename
    preserve_existing_root = is_reinit and root_doc_path.is_file() and not is_bootstrap_stub(root_doc_path)

    if dry_run:
        if preserve_existing_root:
            print(f"[DRY-RUN] Aggiornerebbe in modo conservativo la tabella materie in {root_doc_path}")
        else:
            print(f"[DRY-RUN] Compilerebbe {root_doc_path}")
        if harness == "cursor":
            print("[DRY-RUN] Scriverebbe puntatore .cursor/rules/workspace.mdc -> AGENTS.md")
    else:
        if preserve_existing_root:
            existing_text = root_doc_path.read_text(encoding="utf-8")
            root_doc_path.write_text(merge_subjects_into_root_doc(existing_text, table_rows), encoding="utf-8")
        else:
            root_doc_path.write_text(rendered_root, encoding="utf-8")
        if harness == "cursor":
            mdc_dir = root / ".cursor" / "rules"
            mdc_dir.mkdir(parents=True, exist_ok=True)
            mdc_content = (
                "---\n"
                "alwaysApply: true\n"
                "---\n\n"
                f"# Regole Workspace di Studio\n\n"
                f"Leggi e segui integralmente [{agent_doc_filename}](../../{agent_doc_filename}) alla radice del workspace e `workspace.config.json`.\n"
            )
            (mdc_dir / "workspace.mdc").write_text(mdc_content, encoding="utf-8")

    # 5. Pulizia stub bootstrap inutilizzati e opzionale README/LICENSE
    if harness != "other":
        for stub in BOOTSTRAP_STUBS:
            if stub != agent_doc_filename:
                stub_path = root / stub
                if stub_path.exists():
                    if dry_run:
                        print(f"[DRY-RUN] Rimuoverebbe stub {stub}")
                    else:
                        stub_path.unlink()

    if spec.get("remove_template_docs"):
        for doc in ("README.md", "LICENSE"):
            doc_path = root / doc
            if doc_path.exists():
                if dry_run:
                    print(f"[DRY-RUN] Rimuoverebbe {doc}")
                else:
                    doc_path.unlink()

    # 6. Popolamento AUTO-INVENTORY
    inv_script = root / scripts_dir / "update_inventory.py"
    if dry_run:
        print(f"[DRY-RUN] Eseguirebbe {inv_script} --all")
    elif inv_script.exists() and subjects:
        subprocess.run([sys.executable, "-B", str(inv_script), "--all"], cwd=str(root), check=True)

    # 7. Snapshot baseline originale del template per futuri three-way merge (solo se non esiste già)
    upd_script = root / scripts_dir / "update_template.py"
    base_manifest = root / state_dir / "template-base" / "manifest.json"
    if dry_run:
        if base_manifest.exists():
            print(f"[DRY-RUN] Preserverebbe baseline esistente in {base_manifest.parent}")
        else:
            print(f"[DRY-RUN] Eseguirebbe {upd_script} --init-base --if-missing")
    elif upd_script.exists() and not base_manifest.exists():
        subprocess.run([sys.executable, "-B", str(upd_script), "--init-base", "--if-missing", "--root", str(root)], cwd=str(root), check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Inizializza il workspace di studio da un file spec JSON.")
    parser.add_argument("--spec", required=True, help="Percorso al file JSON con la configurazione dedotta.")
    parser.add_argument("--root", default=".", help="Directory radice del workspace (default: .).")
    parser.add_argument("--dry-run", action="store_true", help="Mostra le operazioni senza modificare il disco.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    run_init(root, spec, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
