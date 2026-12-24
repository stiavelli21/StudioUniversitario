#!/usr/bin/env python3
"""
Aggiorna skill, policy condivise e script dal template GitHub `StudioUniversitario`
con supporto a three-way merge tramite `<state_dir>/template-base/`.

Principi di sicurezza:
- Non tocca mai `workspace.config.json`, `<AGENT_DOC>`, `.gitignore`,
  `<state_dir>/customizations.md` né le cartelle delle materie e gli appunti.
- Salva una copia pulita dei file originali ricevuti dal template in
  `<state_dir>/template-base/` (+ `manifest.json` con hash SHA-256).
- Quando l'utente personalizza una skill, `template-base/` non viene modificato:
  agli aggiornamenti successivi lo script distingue automaticamente:
    * NEW               -> nuovo file su GitHub (aggiungibile in sicurezza)
    * AUTO_UPDATE       -> non modificato dall'utente, cambiato su GitHub (sostituibile)
    * PRESERVED         -> modificato dall'utente, invariato su GitHub (intatto)
    * MERGE_REQUIRED    -> modificato sia dall'utente sia su GitHub (merge intelligente AI)
    * CONVERGED         -> già identico a GitHub (aggiorna solo la baseline)
    * REMOVED_UPSTREAM  -> rimosso su GitHub (mai eliminato automaticamente)
    * DIFFERENT_NO_BASE -> prima esecuzione senza baseline (non sovrascrive alla cieca)
- `--apply` applica solo i casi sicuri (`NEW`, `AUTO_UPDATE`, `CONVERGED`).
- `--mark-merged` aggiorna solo `template-base/` dopo un merge AI, lasciando
  intatto il file locale personalizzato.
- `--init-base` salva lo snapshot iniziale in `<state_dir>/template-base/` dai file
  locali (usato da `init_workspace.py` senza richiedere rete).
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

DEFAULT_ZIP_URL = "https://github.com/stiavelli21/StudioUniversitario/archive/refs/heads/main.zip"
IGNORED_NAMES = {"__pycache__", ".DS_Store", "Thumbs.db"}
ROOT_DOC_TEMPLATE_KEY = "skills/init-workspace/templates/root-agent-doc.md.tmpl"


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


def load_config(root: Path) -> dict[str, Any]:
    cfg_path = root / "workspace.config.json"
    if not cfg_path.exists():
        raise FileNotFoundError("workspace.config.json non trovato. Esegui prima init-workspace.")
    return json.loads(cfg_path.read_text(encoding="utf-8"))


def section_mapping(cfg: dict[str, Any]) -> list[tuple[str, str]]:
    return [
        ("skills", cfg["skills_dir"]),
        ("shared", cfg["shared_dir"]),
        ("scripts", cfg["scripts_dir"]),
    ]


def key_to_local_path(root: Path, cfg: dict[str, Any], key: str) -> Path:
    section, rel = key.split("/", 1)
    dst_sub = dict(section_mapping(cfg))[section]
    return root / dst_sub / rel


def key_to_base_path(base_dir: Path, key: str) -> Path:
    return base_dir / key


def key_to_upstream_path(src_root: Path, key: str) -> Path:
    return src_root / key


def load_manifest(base_dir: Path) -> tuple[bool, dict[str, str]]:
    manifest_path = base_dir / "manifest.json"
    if not manifest_path.exists():
        return False, {}
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    hashes = data.get("hashes", {})
    if not isinstance(hashes, dict):
        return False, {}
    return True, {str(k): str(v) for k, v in hashes.items()}


def save_manifest(base_dir: Path, hashes: dict[str, str]) -> None:
    base_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = base_dir / "manifest.json"
    data = {"schema": 1, "hashes": dict(sorted(hashes.items()))}
    manifest_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def copy_to_base(src_file: Path, base_dir: Path, key: str, hashes: dict[str, str]) -> None:
    dst = key_to_base_path(base_dir, key)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_file, dst)
    hashes[key] = sha256_file(src_file)


def collect_keys(base_root: Path, section_to_rel_dir: dict[str, str]) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for section, rel_dir in section_to_rel_dir.items():
        d = base_root / rel_dir
        if not d.exists():
            continue
        for p in sorted(d.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(d)
            if is_ignored(rel):
                continue
            key = f"{section}/{rel.as_posix()}"
            found[key] = p
    return found


def unified_diff_text(a_path: Path, b_path: Path, a_label: str, b_label: str, max_lines: int = 200) -> str:
    try:
        a_lines = a_path.read_text(encoding="utf-8").splitlines()
        b_lines = b_path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return f"  (file binario: diff testuale non disponibile per {a_label} vs {b_label})"
    diff = list(difflib.unified_diff(a_lines, b_lines, fromfile=a_label, tofile=b_label, lineterm="", n=3))
    if not diff:
        return "  (nessuna differenza testuale)"
    if len(diff) > max_lines:
        return "\n".join(diff[:max_lines]) + f"\n  ... (troncato, {len(diff) - max_lines} righe omesse)"
    return "\n".join(diff)


def cmd_init_base(root: Path, cfg: dict[str, Any], if_missing: bool = False) -> int:
    state_dir = root / cfg.get("state_dir", ".agents/state")
    base_dir = state_dir / "template-base"
    if if_missing and (base_dir / "manifest.json").is_file():
        print(f"Baseline già presente in {base_dir}: preservata intatta.")
        return 0
    local_map = dict(section_mapping(cfg))
    local_files = collect_keys(root, local_map)

    if base_dir.exists():
        shutil.rmtree(base_dir)
    hashes: dict[str, str] = {}
    for key, src_file in sorted(local_files.items()):
        copy_to_base(src_file, base_dir, key, hashes)
    save_manifest(base_dir, hashes)
    print(f"Baseline salvata in {base_dir} ({len(hashes)} file).")
    return 0


def classify_all(
    root: Path,
    cfg: dict[str, Any],
    src_root: Path,
) -> tuple[bool, dict[str, list[str]], dict[str, str]]:
    state_dir = root / cfg.get("state_dir", ".agents/state")
    base_dir = state_dir / "template-base"
    has_base, base_hashes = load_manifest(base_dir)

    local_files = collect_keys(root, dict(section_mapping(cfg)))
    upstream_files = collect_keys(src_root, {"skills": "skills", "shared": "shared", "scripts": "scripts"})

    all_keys = sorted(set(upstream_files) | set(base_hashes))
    buckets: dict[str, list[str]] = {
        "NEW": [],
        "AUTO_UPDATE": [],
        "PRESERVED": [],
        "MERGE_REQUIRED": [],
        "CONVERGED": [],
        "REMOVED_UPSTREAM": [],
        "DIFFERENT_NO_BASE": [],
        "UNCHANGED": [],
    }

    for key in all_keys:
        in_up = key in upstream_files
        in_loc = key in local_files
        in_base = key in base_hashes

        if in_up and not in_loc:
            buckets["NEW"].append(key)
            continue
        if not in_up and in_base:
            if in_loc:
                buckets["REMOVED_UPSTREAM"].append(key)
            continue
        if not in_up:
            continue

        up_hash = sha256_file(upstream_files[key])
        loc_hash = sha256_file(local_files[key])

        if not has_base or not in_base:
            if loc_hash == up_hash:
                buckets["UNCHANGED"].append(key)
            else:
                buckets["DIFFERENT_NO_BASE"].append(key)
            continue

        base_hash = base_hashes[key]
        if loc_hash == up_hash:
            if base_hash != up_hash:
                buckets["CONVERGED"].append(key)
            else:
                buckets["UNCHANGED"].append(key)
        elif loc_hash == base_hash and up_hash != base_hash:
            buckets["AUTO_UPDATE"].append(key)
        elif loc_hash != base_hash and up_hash == base_hash:
            buckets["PRESERVED"].append(key)
        else:
            buckets["MERGE_REQUIRED"].append(key)

    return has_base, buckets, base_hashes


def print_report(
    root: Path,
    cfg: dict[str, Any],
    src_root: Path,
    has_base: bool,
    buckets: dict[str, list[str]],
    show_diffs: bool,
) -> None:
    state_dir = root / cfg.get("state_dir", ".agents/state")
    base_dir = state_dir / "template-base"
    custom_notes = state_dir / "customizations.md"

    if not has_base:
        print("NOTA: nessuna baseline precedente trovata (<state_dir>/template-base/).")
        print("I file diversi non verranno sovrascritti automaticamente da --apply.")

    summary = (
        f"Nuovi: {len(buckets['NEW'])} | "
        f"Aggiornabili (auto): {len(buckets['AUTO_UPDATE'])} | "
        f"Preservati (personalizzati): {len(buckets['PRESERVED'])} | "
        f"Merge AI richiesto: {len(buckets['MERGE_REQUIRED'])} | "
        f"Diversi senza baseline: {len(buckets['DIFFERENT_NO_BASE'])} | "
        f"Rimossi su GitHub: {len(buckets['REMOVED_UPSTREAM'])} | "
        f"Allineati: {len(buckets['UNCHANGED']) + len(buckets['CONVERGED'])}"
    )
    print(summary)

    for tag in ("NEW", "AUTO_UPDATE", "PRESERVED", "MERGE_REQUIRED", "DIFFERENT_NO_BASE", "REMOVED_UPSTREAM", "CONVERGED"):
        for key in buckets[tag]:
            print(f"  [{tag}] {key}")

    if ROOT_DOC_TEMPLATE_KEY in (
        buckets["AUTO_UPDATE"] + buckets["MERGE_REQUIRED"] + buckets["DIFFERENT_NO_BASE"]
    ):
        print(f"  [STRUTTURALE] {ROOT_DOC_TEMPLATE_KEY} è cambiato: verificare se aggiornare anche {cfg.get('agent_doc_filename', 'AGENTS.md')}.")

    if custom_notes.exists():
        print(f"\nNote personalizzazioni presenti in: {custom_notes}")

    if show_diffs:
        diff_keys = buckets["MERGE_REQUIRED"] + buckets["DIFFERENT_NO_BASE"]
        if ROOT_DOC_TEMPLATE_KEY in buckets["AUTO_UPDATE"] and ROOT_DOC_TEMPLATE_KEY not in diff_keys:
            diff_keys.append(ROOT_DOC_TEMPLATE_KEY)
        for key in diff_keys:
            print(f"\n--- DIFF: {key} ---")
            loc_path = key_to_local_path(root, cfg, key)
            up_path = key_to_upstream_path(src_root, key)
            base_path = key_to_base_path(base_dir, key)
            if has_base and base_path.exists():
                if key in buckets["MERGE_REQUIRED"]:
                    print("<< BASE -> LOCALE (personalizzazioni utente) >>")
                    print(unified_diff_text(base_path, loc_path, f"BASE/{key}", f"LOCALE/{key}"))
                print("<< BASE -> UPSTREAM (novità GitHub) >>")
                print(unified_diff_text(base_path, up_path, f"BASE/{key}", f"UPSTREAM/{key}"))
            else:
                print("<< LOCALE -> UPSTREAM (nessuna baseline) >>")
                print(unified_diff_text(loc_path, up_path, f"LOCALE/{key}", f"UPSTREAM/{key}"))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Controlla e applica aggiornamenti dal template StudioUniversitario (con three-way merge)."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Analizza le novità senza scrivere nulla.")
    mode.add_argument("--apply", action="store_true", help="Applica solo gli aggiornamenti sicuri senza sovrascrivere personalizzazioni.")
    mode.add_argument("--mark-merged", nargs="+", metavar="KEY", help="Aggiorna solo template-base/ da upstream per i file già uniti dall'IA.")
    mode.add_argument("--init-base", action="store_true", help="Salva lo snapshot iniziale in <state_dir>/template-base/ dai file locali.")
    parser.add_argument("--if-missing", action="store_true", help="Con --init-base, non sovrascrive una baseline già esistente.")
    parser.add_argument("--show-diffs", action="store_true", help="Stampa i diff unificati per conflitti/merge e modifiche strutturali.")
    parser.add_argument("--root", default=".", help="Radice del workspace (default: .).")
    parser.add_argument("--source-dir", default=None, help="Cartella locale del template (opzionale, per test/offline).")
    parser.add_argument("--url", default=DEFAULT_ZIP_URL, help="URL archivio zip del template.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        cfg = load_config(root)
    except FileNotFoundError as exc:
        print(f"ERRORE: {exc}")
        return 1

    if args.init_base:
        return cmd_init_base(root, cfg, if_missing=args.if_missing)

    state_dir = root / cfg.get("state_dir", ".agents/state")
    base_dir = state_dir / "template-base"

    with tempfile.TemporaryDirectory(prefix="study-template-update-") as tmp:
        src_root = resolve_source_dir(args.source_dir, args.url, Path(tmp))

        if args.mark_merged:
            _, base_hashes = load_manifest(base_dir)
            updated = 0
            for raw_key in args.mark_merged:
                key = raw_key.replace("\\", "/").strip()
                up_path = key_to_upstream_path(src_root, key)
                if not up_path.exists():
                    print(f"ATTENZIONE: file non trovato su upstream: {key}")
                    continue
                copy_to_base(up_path, base_dir, key, base_hashes)
                updated += 1
                print(f"  [BASE-AGGIORNATA] {key} (file locale personalizzato lasciato intatto)")
            save_manifest(base_dir, base_hashes)
            print(f"Baseline aggiornata per {updated} file.")
            return 0

        has_base, buckets, base_hashes = classify_all(root, cfg, src_root)
        print_report(root, cfg, src_root, has_base, buckets, show_diffs=args.show_diffs)

        if args.apply:
            applied = 0
            for key in buckets["NEW"] + buckets["AUTO_UPDATE"]:
                up_path = key_to_upstream_path(src_root, key)
                loc_path = key_to_local_path(root, cfg, key)
                loc_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(up_path, loc_path)
                copy_to_base(up_path, base_dir, key, base_hashes)
                applied += 1

            for key in buckets["CONVERGED"] + (buckets["UNCHANGED"] if not has_base else []):
                up_path = key_to_upstream_path(src_root, key)
                if up_path.exists():
                    copy_to_base(up_path, base_dir, key, base_hashes)

            # Assicura che i file preservati già presenti in base restino tracciati
            if applied > 0 or buckets["CONVERGED"] or (not has_base and buckets["UNCHANGED"]):
                save_manifest(base_dir, base_hashes)

            print(
                f"\nApplicati {applied} aggiornamenti sicuri "
                "(workspace.config.json, materie, appunti e personalizzazioni non toccati)."
            )
            pending = len(buckets["MERGE_REQUIRED"]) + len(buckets["DIFFERENT_NO_BASE"]) + len(buckets["REMOVED_UPSTREAM"])
            if pending:
                print(f"Restano {pending} file da gestire con revisione/merge guidato dall'IA.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
