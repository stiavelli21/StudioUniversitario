#!/usr/bin/env python3
"""
Aggiorna skill, policy condivise e script del workspace dal template GitHub `StudioUniversitario`.

Non tocca mai `workspace.config.json`, `<AGENT_DOC>`, `<state_dir>/`, `.gitignore`
né le cartelle delle materie e i materiali personali dell'utente.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

DEFAULT_ZIP_URL = "https://github.com/stiavelli21/StudioUniversitario/archive/refs/heads/main.zip"
IGNORED_NAMES = {"__pycache__", ".DS_Store", "Thumbs.db"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def is_ignored(rel_path: Path) -> bool:
    return any(part in IGNORED_NAMES or part.endswith(".pyc") for part in rel_path.parts)


def resolve_source_dir(source_dir: str | None, zip_url: str, tmp_dir: Path) -> Path:
    if source_dir:
        src = Path(source_dir).resolve()
        if not src.exists():
            raise FileNotFoundError(f"Cartella sorgente non trovata: {src}")
        return src

    zip_path = tmp_dir / "template.zip"
    urllib.request.urlretrieve(zip_url, zip_path)
    extract_dir = tmp_dir / "extracted"
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_dir)

    subdirs = [p for p in extract_dir.iterdir() if p.is_dir()]
    if len(subdirs) == 1:
        return subdirs[0]
    return extract_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Controlla e applica aggiornamenti dal template StudioUniversitario.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Mostra i file nuovi o aggiornabili senza scrivere nulla.")
    mode.add_argument("--apply", action="store_true", help="Applica gli aggiornamenti alle cartelle skills/shared/scripts.")
    parser.add_argument("--root", default=".", help="Radice del workspace (default: .).")
    parser.add_argument("--source-dir", default=None, help="Cartella locale del template (opzionale, per test/offline).")
    parser.add_argument("--url", default=DEFAULT_ZIP_URL, help="URL archivio zip del template.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    cfg_path = root / "workspace.config.json"
    if not cfg_path.exists():
        print("ERRORE: workspace.config.json non trovato. Esegui prima init-workspace.")
        return 1

    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    mapping = [
        ("skills", cfg["skills_dir"]),
        ("shared", cfg["shared_dir"]),
        ("scripts", cfg["scripts_dir"]),
    ]

    with tempfile.TemporaryDirectory(prefix="study-template-update-") as tmp:
        src_root = resolve_source_dir(args.source_dir, args.url, Path(tmp))

        new_files: list[tuple[Path, Path, str]] = []
        updated_files: list[tuple[Path, Path, str]] = []
        unchanged_count = 0

        for src_sub, dst_sub in mapping:
            src_base = src_root / src_sub
            dst_base = root / dst_sub
            if not src_base.exists():
                continue
            for src_file in sorted(src_base.rglob("*")):
                if not src_file.is_file():
                    continue
                rel = src_file.relative_to(src_base)
                if is_ignored(rel):
                    continue
                dst_file = dst_base / rel
                label = f"{dst_sub}/{rel.as_posix()}"
                if not dst_file.exists():
                    new_files.append((src_file, dst_file, label))
                elif sha256_file(src_file) != sha256_file(dst_file):
                    updated_files.append((src_file, dst_file, label))
                else:
                    unchanged_count += 1

        print(f"Nuovi file: {len(new_files)} | Aggiornabili: {len(updated_files)} | Già allineati: {unchanged_count}")
        for _, _, label in new_files:
            print(f"  [NUOVO] {label}")
        for _, _, label in updated_files:
            print(f"  [AGGIORNATO] {label}")

        if args.apply:
            for src_file, dst_file, _ in new_files + updated_files:
                dst_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, dst_file)
            print("Aggiornamento completato (workspace.config.json, materie e materiali personali non toccati).")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
