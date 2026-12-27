#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Russian localization installer for CHAOS;HEAD Love Chu☆Chu! (Impacto / Committee of Zero).

Cross-platform (Linux, Windows, macOS). Standard library only.
Usage:
    python install.py [--data-dir DIR] [--config-dir DIR] [--dry-run] [--no-profile] [--uninstall]

What it does:
  1. Copies patches/russian/ into the Impacto data directory:
       Linux:   $XDG_DATA_HOME (or ~/.local/share)/Committee of Zero/Impacto/patches/russian
       Windows: %LOCALAPPDATA%\\Committee of Zero\\Impacto\\patches\\russian
       macOS:   ~/Library/Application Support/Committee of Zero/Impacto/patches/russian
  2. Registers the "Russian" patch profile in the config gamedefinitions.lua
     (keeping English and Japanese untouched). The config directory is:
       Linux:   $XDG_CONFIG_HOME (or ~/.config)/Committee of Zero/Impacto
       Windows: %APPDATA%\\Committee of Zero\\Impacto
       macOS:   ~/Library/Application Support/Committee of Zero/Impacto
  3. Sets PatchProfile = "Russian" and UsePatch = true in userconfig.toml under
     [GameSettings.chlcc] (so the game starts with the Russian patch; switch back
     to "English" or use --no-profile to skip this step).
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

APP_DIR = Path("Committee of Zero") / "Impacto"
SCRIPT_DIR = Path(__file__).resolve().parent

GAMEDEF_SNIPPET = (
    '      Russian = root.BasePaths.RootPatchesDir .. "/russian/profiles/chlcc/patch.lua",\n'
)


def default_dirs() -> tuple[Path, Path]:
    """Return (data_dir, config_dir) for the current platform."""
    if os.name == "nt":
        local = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        roaming = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(local) / APP_DIR, Path(roaming) / APP_DIR
    if sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
        return base / APP_DIR, base / APP_DIR
    data_home = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share"))
    config_home = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
    return data_home / APP_DIR, config_home / APP_DIR


def find_patch_source() -> Path:
    """Locate the patches/russian directory next to this script (or in the project tree)."""
    candidates = [
        SCRIPT_DIR / "patches" / "russian",
        SCRIPT_DIR.parent / "patches" / "russian",
    ]
    for c in candidates:
        if (c / "profiles" / "chlcc" / "patch.lua").is_file():
            return c
    raise SystemExit("error: cannot find patches/russian next to install.py (run it from the extracted archive)")


def chlcc_block_span(text: str) -> tuple[int, int] | None:
    """Return the (start, end) character span of the `chlcc = { ... }` table in gamedefinitions.lua."""
    m = re.search(r"(?m)^\s*chlcc\s*=\s*\{", text)
    if not m:
        return None
    depth = 0
    i = m.end() - 1  # position of '{'
    while i < len(text):
        c = text[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return m.start(), i + 1
        i += 1
    return None


def ensure_russian_entry(gamedefinitions: Path, dry_run: bool) -> None:
    existed = gamedefinitions.exists()
    if existed:
        raw = gamedefinitions.read_bytes()
        has_bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw[3:].decode("utf-8") if has_bom else raw.decode("utf-8")
    else:
        template = SCRIPT_DIR / "gamedefinitions.lua"
        if not template.exists():
            template = SCRIPT_DIR / "templates" / "gamedefinitions_default.lua"
        if not template.exists():
            template = SCRIPT_DIR / "templates" / "gamedefinitions_base.lua"
        if not template.exists():
            raise SystemExit(
                "error: %s does not exist; create it and add to the [chlcc] Patch table:\n%s"
                % (gamedefinitions, GAMEDEF_SNIPPET)
            )
        text = template.read_text(encoding="utf-8")
        has_bom = False

    span = chlcc_block_span(text)
    if span is None:
        raise SystemExit(
            "error: cannot find the chlcc entry in %s; add manually:\n%s" % (gamedefinitions, GAMEDEF_SNIPPET)
        )
    start, end = span
    block = text[start:end]
    if re.search(r'Russian\s*=\s*root\.BasePaths\.RootPatchesDir\s*\.\.\s*"/russian/profiles/chlcc/patch\.lua"', block):
        if existed:
            print(f"  gamedefinitions.lua: Russian entry already present ({gamedefinitions})")
            return
        if dry_run:
            print(f"  [dry-run] would create {gamedefinitions} from the bundled template")
            return
        gamedefinitions.parent.mkdir(parents=True, exist_ok=True)
        data = text.encode("utf-8")
        if has_bom:
            data = b"\xef\xbb\xbf" + data
        gamedefinitions.write_bytes(data)
        print(f"  gamedefinitions.lua: created from bundled template ({gamedefinitions})")
        return

    m = re.search(r"Patch\s*=\s*\{", block)
    if m:
        insert_at = start + m.end()
        addition = "\n" + GAMEDEF_SNIPPET.rstrip("\n")
        # keep the original newline/indentation style of the file
        if "\r\n" in text:
            addition = addition.replace("\n", "\r\n")
        new_text = text[:insert_at] + addition + text[insert_at:]
    else:
        # no Patch table in the chlcc block: add one right before its closing brace
        close = end - 1
        nl = "\r\n" if "\r\n" in text else "\n"
        snippet = GAMEDEF_SNIPPET.replace("\n", nl)
        new_text = text[:close] + f"{nl}    Patch = {{{nl}{snippet}    }},{nl}  " + text[close:]

    if dry_run:
        print(f"  [dry-run] would add Russian entry to {gamedefinitions}")
        return
    if existed:
        bak = gamedefinitions.with_name(gamedefinitions.name + ".bak")
        if not bak.exists():
            shutil.copy2(gamedefinitions, bak)
            print(f"  backup: {bak}")
    data = new_text.encode("utf-8")
    if has_bom:
        data = b"\xef\xbb\xbf" + data
    gamedefinitions.parent.mkdir(parents=True, exist_ok=True)
    gamedefinitions.write_bytes(data)
    print(f"  gamedefinitions.lua: added Russian entry ({gamedefinitions})")


def set_profile(userconfig: Path, profile: str, dry_run: bool) -> None:
    if not userconfig.exists():
        content = f'[GameSettings.chlcc]\nPatchProfile = "{profile}"\nUsePatch = true\n'
        if dry_run:
            print(f"  [dry-run] would create {userconfig} with PatchProfile = \"{profile}\"")
            return
        userconfig.parent.mkdir(parents=True, exist_ok=True)
        userconfig.write_text(content, encoding="utf-8")
        print(f"  userconfig.toml: created ({userconfig}) with PatchProfile = \"{profile}\"")
        return

    raw = userconfig.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw[3:].decode("utf-8") if has_bom else raw.decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)

    section = None
    chlcc_start = chlcc_end = None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith("[") and s.endswith("]"):
            section = s
            if s == "[GameSettings.chlcc]":
                chlcc_start = i
            elif chlcc_start is not None and chlcc_end is None:
                chlcc_end = i
    if chlcc_start is None:
        changed = False
        if text and not text.endswith(nl):
            text += nl
        text += f'{nl}[GameSettings.chlcc]{nl}PatchProfile = "{profile}"{nl}UsePatch = true{nl}'
        changed = True
        if dry_run:
            print(f"  [dry-run] would append [GameSettings.chlcc] to {userconfig}")
            return
        data = text.encode("utf-8")
        if has_bom:
            data = b"\xef\xbb\xbf" + data
        userconfig.write_bytes(data)
        print(f"  userconfig.toml: added [GameSettings.chlcc] with PatchProfile = \"{profile}\"")
        return

    if chlcc_end is None:
        chlcc_end = len(lines)
    found_profile = found_use = False
    for i in range(chlcc_start + 1, chlcc_end):
        ln = lines[i]
        if re.match(r'^\s*PatchProfile\s*=', ln):
            lines[i] = re.sub(r'=\s*.*$', f'= "{profile}"', ln, count=1)
            found_profile = True
        elif re.match(r'^\s*UsePatch\s*=', ln):
            lines[i] = re.sub(r'=\s*.*$', "= true", ln, count=1)
            found_use = True
    insert_at = chlcc_end
    if not found_use:
        lines.insert(insert_at, "UsePatch = true")
        insert_at += 1
    if not found_profile:
        lines.insert(insert_at, f'PatchProfile = "{profile}"')
    new_text = nl.join(lines)
    if new_text == text:
        print(f"  userconfig.toml: already set to {profile} ({userconfig})")
        return
    if dry_run:
        print(f'  [dry-run] would set PatchProfile = "{profile}" in {userconfig}')
        return
    bak = userconfig.with_name(userconfig.name + ".bak")
    if not bak.exists():
        shutil.copy2(userconfig, bak)
    data = new_text.encode("utf-8")
    if has_bom:
        data = b"\xef\xbb\xbf" + data
    userconfig.write_bytes(data)
    print(f'  userconfig.toml: PatchProfile = "{profile}" ({userconfig})')


def main() -> int:
    ap = argparse.ArgumentParser(description="Install the Russian patch for CHAOS;HEAD Love Chu☆Chu! (Impacto)")
    ap.add_argument("--data-dir", type=Path, help="Impacto data directory (contains gamedata/, patches/, profiles/)")
    ap.add_argument("--config-dir", type=Path, help="Impacto config directory (contains gamedefinitions.lua, userconfig.toml)")
    ap.add_argument("--dry-run", action="store_true", help="show what would be done without writing anything")
    ap.add_argument("--no-profile", action="store_true", help="do not change PatchProfile in userconfig.toml")
    ap.add_argument("--profile", default="Russian", help="patch profile name to select (default: Russian)")
    ap.add_argument("--uninstall", action="store_true", help="remove patches/russian and the gamedefinitions entry")
    args = ap.parse_args()

    d_data, d_cfg = default_dirs()
    data_dir = (args.data_dir or d_data).expanduser().resolve()
    config_dir = (args.config_dir or d_cfg).expanduser().resolve()
    print(f"Impacto data dir:   {data_dir}")
    print(f"Impacto config dir: {config_dir}")

    patch_src = find_patch_source()
    patch_dst = data_dir / "patches" / "russian"
    gamedef = config_dir / "gamedefinitions.lua"
    userconfig = config_dir / "userconfig.toml"

    if args.uninstall:
        if patch_dst.exists():
            if args.dry_run:
                print(f"  [dry-run] would remove {patch_dst}")
            else:
                shutil.rmtree(patch_dst)
                print(f"  removed {patch_dst}")
        else:
            print("  patches/russian is not installed")
        if gamedef.exists():
            raw = gamedef.read_bytes()
            text = raw.decode("utf-8-sig")
            span = chlcc_block_span(text)
            if span:
                s, e = span
                block = text[s:e]
                nb = re.sub(r'(?m)^[ \t]*Russian\s*=\s*root\.BasePaths\.RootPatchesDir\s*\.\.\s*"/russian/profiles/chlcc/patch\.lua",[ \t]*\r?\n', "", block)
                if nb != block:
                    if args.dry_run:
                        print(f"  [dry-run] would remove Russian entry from {gamedef}")
                    else:
                        new = text[:s] + nb + text[e:]
                        gamedef.write_bytes((b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b"") + new.encode("utf-8"))
                        print(f"  gamedefinitions.lua: Russian entry removed ({gamedef})")
        if not args.no_profile:
            set_profile(userconfig, "English", args.dry_run)
        print("Done. Russian patch uninstalled." if not args.dry_run else "Dry run complete.")
        return 0

    # 1. copy patch files
    if not patch_src.is_dir():
        raise SystemExit(f"error: patch source not found: {patch_src}")
    if args.dry_run:
        n = sum(1 for p in patch_src.rglob("*") if p.is_file())
        print(f"  [dry-run] would copy {n} files: {patch_src} -> {patch_dst}")
    else:
        if patch_dst.exists():
            shutil.rmtree(patch_dst)
        patch_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(patch_src, patch_dst)
        n = sum(1 for p in patch_dst.rglob("*") if p.is_file())
        print(f"  copied {n} files to {patch_dst}")

    # 2. register patch profile
    if gamedef.exists() or (SCRIPT_DIR / "gamedefinitions.lua").exists() or (SCRIPT_DIR / "templates" / "gamedefinitions_base.lua").exists():
        ensure_russian_entry(gamedef, args.dry_run)
    else:
        print(
            "warning: gamedefinitions.lua not found; after the first game launch add this line to the "
            "[chlcc] Patch table manually:\n" + GAMEDEF_SNIPPET
        )

    # 3. select the profile
    if not args.no_profile:
        set_profile(userconfig, args.profile, args.dry_run)

    print("Done." if not args.dry_run else "Dry run complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
