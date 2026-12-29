#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the distributable Russian patch archive CHLCC_RuPatch_v<version>.zip.

Layout of the archive (unpack anywhere and run `python install.py`):
    install.py
    README_RU.txt
    gamedefinitions.lua
    patches/russian/profiles/chlcc/*.lua
    patches/russian/gamedata/chlcc/...

Usage:
    python tools/build_release.py [--version 0.3] [--out dist] [--run-pack]
        [--strict] [--no-pack]

--run-pack runs tools/pack.py first (so patches/russian is rebuilt from
extracted/*.json).  --strict passes --strict to pack.py (release quality:
every non-skip line must be translated).
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

TOOLS = Path(__file__).resolve().parent
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".bak", ".tmp", ".log"}
EXCLUDED_DIRS = {"__pycache__", ".git"}


def iter_patch_files(root: Path):
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if p.suffix.lower() in EXCLUDED_SUFFIXES:
            continue
        if any(part in EXCLUDED_DIRS for part in p.parts):
            continue
        yield p


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", default="0.3", help="release version (default 0.3)")
    ap.add_argument("--out", type=Path, default=C.ROOT / "dist", help="output directory for the zip")
    ap.add_argument("--run-pack", action="store_true", help="run tools/pack.py before packaging")
    ap.add_argument("--strict", action="store_true", help="pass --strict to tools/pack.py")
    ap.add_argument("--no-pack", action="store_true", help="never run pack.py (even with --run-pack)")
    ap.add_argument("--name", default="CHLCC_RuPatch_v{version}.zip", help="zip file name pattern")
    args = ap.parse_args()

    python = sys.executable

    if args.run_pack and not args.no_pack:
        cmd = [python, str(TOOLS / "pack.py")]
        if args.strict:
            cmd.append("--strict")
        print("== running pack.py ==\n  " + " ".join(cmd))
        r = subprocess.run(cmd, cwd=str(C.ROOT))
        if r.returncode != 0:
            print("error: pack.py failed; archive not built")
            return 1
    elif args.strict and not args.no_pack:
        print("note: --strict has no effect without --run-pack")

    # sanity: required files must exist
    required = [
        C.RU_DIR / "profiles" / "chlcc" / "patch.lua",
        C.RU_DIR / "profiles" / "chlcc" / "game.lua",
        C.RU_DIR / "profiles" / "chlcc" / "charset.lua",
        C.RU_DIR / "profiles" / "chlcc" / "font.lua",
        C.RU_DIR / "gamedata" / "chlcc" / "c0script.cpk",
        C.RU_DIR / "gamedata" / "chlcc" / "font-lb" / "foreground.png",
        C.RU_DIR / "gamedata" / "chlcc" / "font-lb" / "outline.png",
        C.RU_DIR / "gamedata" / "chlcc" / "font-lb" / "widths.bin",
        C.RU_DIR / "gamedata" / "chlcc" / "system.mlp",
        C.RU_DIR / "gamedata" / "chlcc" / "system" / "ID00026.png",
        C.RU_DIR / "gamedata" / "chlcc" / "system" / "ID00027.png",
        TOOLS / "install.py",
        C.ROOT / "templates" / "README_RU.txt",
    ]
    missing = [str(p.relative_to(C.ROOT)) for p in required if not p.exists()]
    if missing:
        print("error: missing required files:")
        for m in missing:
            print("  " + m)
        return 1

    out_dir = args.out.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / args.name.format(version=args.version)
    if zip_path.exists():
        zip_path.unlink()

    entries: list[tuple[Path, str]] = []
    entries.append((TOOLS / "install.py", "install.py"))
    entries.append((C.ROOT / "templates" / "README_RU.txt", "README_RU.txt"))
    # Full Impacto gamedefinitions.lua with the Russian profile already registered
    # (also used by install.py as the template when the config file is missing).
    tpl = C.ROOT / "templates" / "gamedefinitions_base.lua"
    if tpl.exists():
        entries.append((tpl, "gamedefinitions.lua"))
    for p in iter_patch_files(C.RU_DIR):
        entries.append((p, p.relative_to(C.ROOT).as_posix()))

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for src, arcname in entries:
            zi = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
            zi.external_attr = (0o755 if src.suffix == ".py" else 0o644) << 16
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, src.read_bytes())

    n = len(entries)
    size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"== built {zip_path} ({n} files, {size_mb:.2f} MB)")
    print("   contents: install.py, README_RU.txt, gamedefinitions.lua, patches/russian/...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
