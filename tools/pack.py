#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate translations and build the Russian patch assets.

Reads:
  extracted/scripts/*.json      (script lines, ru field)
  extracted/ui_lua.json         (achievement + help menu strings)
  extracted/subtitles.json      (translated ASS lines)

Writes:
  build/scripts_work/, build/scripts_comp/   intermediates
  patches/russian/gamedata/chlcc/c0script.cpk
  patches/russian/gamedata/chlcc/subtitles/*.ass
  patches/russian/profiles/chlcc/achievementsystem.lua
  patches/russian/profiles/chlcc/hud/helpmenu.lua

Usage:
  python tools/pack.py [--strict] [--show-warnings N] [--no-compile]

  --strict          untranslated non-empty lines are errors (release mode).
                    Without it, empty ru falls back to the original English text.
  --show-warnings N how many width warnings to print (default 40; all are counted).
  --no-compile      skip MagesScriptTool + CPK packing (only validate + subtitles/lua).

Exit code 0 on success, 1 if there were validation errors.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

# --------------------------------------------------------------------------- layout rules

DIALOGUE_FONT_SIZE = 32
DIALOGUE_MAX_WIDTH = 960  # px; English lines all fit <= 4 wrapped lines at this width
DIALOGUE_MAX_LINES = 4

UI_FONT_SIZE = 32
UI_MAX_WIDTH = 920  # single-line UI prompts / menu labels

TIPS_FONT_SIZE = 24
TIPS_MAX_WIDTH = 760
TIPS_MAX_LINES = 10
TIPS_LABEL_LINES = 13  # ids 0..12 are the Tips menu UI labels

SUB_MAX_CHARS = 70  # soft limit for one translated subtitle line

# Fonts without Cyrillic are replaced in translated subtitles (see README).
SUBTITLE_FONT_MAP = {
    "Lilita One": "Russo One",
    "Sour Gummy SemiBold": "Pangolin",
    "Swanky and Moo Moo": "Pacifico",
}

# The Cyrillic-capable replacement fonts have tighter Latin advances than the
# original Lilita One / Sour Gummy / Swanky fonts.  Add tracking to the romaji
# karaoke styles (proportional to font size) so Latin letters do not stick
# together, while translated (Cyrillic) styles keep their original spacing.
ROMAJI_SPACING_RATIO = 0.03
ROMAJI_SPACING_MIN = 0.75


# --------------------------------------------------------------------------- helpers

def ru_charset() -> dict:
    if C.CHARSET_RU.exists():
        return C.parse_charset_lua(C.CHARSET_RU)
    return C.ru_charset_dict()


def load_ru_widths(charset: str):
    p = C.RU_DATA / "font-lb" / "widths.bin"
    if not p.exists():
        p = C.BASE_ATLAS / "widths.bin"
    return C.WidthTable(p.read_bytes(), charset)


_TIPS_SORT_IDS: set[int] | None = None


def tips_sort_ids() -> set[int]:
    """String ids of the Tips sort keys (3rd data string of every tip in _tips.scx)."""
    global _TIPS_SORT_IDS
    if _TIPS_SORT_IDS is None:
        _TIPS_SORT_IDS = {t["sort"] for t in C.parse_tips_structure()}
    return _TIPS_SORT_IDS


def needs_translation(rec: dict) -> bool:
    if rec.get("skip"):
        return False
    return C.strip_markup(rec.get("en", "")).strip() != ""


def rendered_for_width(rec: dict) -> str:
    """Restore ru text with real SC3 codes for width estimation (no italic expansion)."""
    raw = C.restore_text(rec["ru"], rec["tags"], expand_i=False)
    raw = raw.replace("\\n;", "\n")
    raw = C.SC3_CODE_RE.sub("", raw)
    return raw.replace("<i_block>", "").replace("</i_block>", "")


class Report:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.stats = {
            "script_lines": 0, "script_translated": 0, "script_fallback": 0, "script_skip": 0,
            "ui_total": 0, "ui_translated": 0, "ui_fallback": 0,
            "subs_total": 0, "subs_translated": 0, "subs_fallback": 0,
        }

    def error(self, rid: str, msg: str):
        self.errors.append(f"{rid}: {msg}")

    def warn(self, rid: str, msg: str):
        self.warnings.append(f"{rid}: {msg}")


# --------------------------------------------------------------------------- validation

def check_record(rec: dict, charset: set[str], rep: Report, kind: str):
    """Template/charset validation shared by all record kinds. Returns True if ru usable."""
    rid = rec.get("id", "?")
    ru = rec.get("ru", "")
    if not ru.strip():
        if needs_translation(rec):
            if STRICT:
                rep.error(rid, "missing translation (ru is empty)")
            return False
        return False
    errors, _ = C.validate_template(ru, rec.get("tags", {}), charset)
    for e in errors:
        rep.error(rid, e)
    if kind == "ui" and ("\n" in ru or "\r" in ru):
        rep.error(rid, "newline is not allowed in Lua UI strings")
    return not errors


def check_script_widths(stem: str, rec: dict, wt: C.WidthTable, rep: Report):
    rid = rec["id"]
    if stem in ("mstart", "zz"):
        return
    text = rendered_for_width(rec)
    if not text.strip():
        return
    if stem == C.TIPS_SCRIPT:
        if rec["line"] in tips_sort_ids():
            return  # sort keys are not displayed
        if rec["line"] < TIPS_LABEL_LINES:
            for para in text.split("\n"):
                w = wt.text_width(para, UI_FONT_SIZE)
                if w > UI_MAX_WIDTH:
                    rep.warn(rid, f"tips label too wide: ~{w:.0f}px at {UI_FONT_SIZE}px > {UI_MAX_WIDTH}px")
            return
        lines = 0
        for para in text.split("\n"):
            wrapped = wt.wrap_lines(para, TIPS_FONT_SIZE, TIPS_MAX_WIDTH)
            lines += len(wrapped)
            for wl in wrapped:
                if wt.text_width(wl, TIPS_FONT_SIZE) > TIPS_MAX_WIDTH + 1:
                    rep.warn(rid, f"tips word cannot fit in {TIPS_MAX_WIDTH}px: {wl[:40]!r}")
        if lines > TIPS_MAX_LINES:
            rep.warn(rid, f"tips definition too long: ~{lines} lines at {TIPS_FONT_SIZE}px/{TIPS_MAX_WIDTH}px > {TIPS_MAX_LINES}")
        return
    if stem in C.UI_SCRIPTS:
        for para in text.split("\n"):
            w = wt.text_width(para, UI_FONT_SIZE)
            if w > UI_MAX_WIDTH:
                rep.warn(rid, f"UI line too wide: ~{w:.0f}px at {UI_FONT_SIZE}px > {UI_MAX_WIDTH}px")
        return
    if stem == C.ZZZ_SCRIPT:
        return
    # regular dialogue
    total = 0
    for para in text.split("\n"):
        total += len(wt.wrap_lines(para, DIALOGUE_FONT_SIZE, DIALOGUE_MAX_WIDTH))
    if total > DIALOGUE_MAX_LINES:
        rep.warn(rid, f"dialogue too long: ~{total} lines at {DIALOGUE_FONT_SIZE}px/{DIALOGUE_MAX_WIDTH}px > {DIALOGUE_MAX_LINES}")


# --------------------------------------------------------------------------- Lua UI strings

UI_FIELD_RE = {
    "achievement_name": ("Name", re.compile(r'(?P<pre>\bName = ")(?P<val>(?:\\.|[^"\\])*)(?P<post>")')),
    "achievement_desc": ("Description", re.compile(r'(?P<pre>\bDescription = ")(?P<val>(?:\\.|[^"\\])*)(?P<post>")')),
    "help_section": ("title", re.compile(r'(?P<pre>\[")(?P<val>(?:\\.|[^"\\])*)(?P<post>"\] = \{)')),
    "help_action": ("Action", re.compile(r'(?P<pre>\bAction = ")(?P<val>(?:\\.|[^"\\])*)(?P<post>")')),
    "help_keyboardmouse": ("KeyboardMouse", re.compile(r'(?P<pre>\bKeyboardMouse = ")(?P<val>(?:\\.|[^"\\])*)(?P<post>")')),
    "help_controller": ("Controller", re.compile(r'(?P<pre>\bController = ")(?P<val>(?:\\.|[^"\\])*)(?P<post>")')),
    "help_touch": ("Touch", re.compile(r'(?P<pre>\bTouch = ")(?P<val>(?:\\.|[^"\\])*)(?P<post>")')),
}


def rewrite_ui(ui_records: list[dict], rep: Report, charset: set[str]):
    by_file: dict[str, list[dict]] = {}
    for rec in ui_records:
        rep.stats["ui_total"] += 1
        ok = check_record(rec, charset, rep, "ui")
        use_ru = bool(rec["ru"].strip()) and ok
        if use_ru:
            rep.stats["ui_translated"] += 1
        elif not rec["ru"].strip() and needs_translation(rec):
            rep.stats["ui_fallback"] += 1
        if use_ru or not rec["ru"].strip():
            by_file.setdefault(rec["file"], []).append((rec, use_ru))

    for relfile, recs in sorted(by_file.items()):
        path = C.RU_PROFILE / Path(relfile).relative_to("profiles/chlcc")
        if not path.exists():
            rep.error(relfile, f"Lua file not found: {path}")
            continue
        raw = path.read_bytes()
        has_bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw[3:].decode("utf-8") if has_bom else raw.decode("utf-8")
        newline = "\r\n" if "\r\n" in text else "\n"
        lines = text.split("\n")
        changed = 0
        for rec, use_ru in recs:
            idx = rec["line"] - 1
            if idx < 0 or idx >= len(lines):
                rep.error(rec["id"], f"line {rec['line']} out of range in {relfile}")
                continue
            line = lines[idx]
            cr = line.endswith("\r")
            body = line[:-1] if cr else line
            kind = rec["kind"]
            if kind not in UI_FIELD_RE:
                rep.error(rec["id"], f"unsupported ui kind {kind!r}")
                continue
            _field, rx = UI_FIELD_RE[kind]
            matches = list(rx.finditer(body))
            if len(matches) != 1:
                rep.error(rec["id"], f"expected 1 literal on line {rec['line']} of {relfile}, found {len(matches)}")
                continue
            m = matches[0]
            old_raw = C.lua_unescape(m.group("val"))
            expected = C.restore_text(rec["en"], rec["tags"], expand_i=True)
            expected_ru = C.restore_text(rec["ru"], rec["tags"], expand_i=True) if rec["ru"].strip() else None
            # Idempotent: the file may already contain the English text or our earlier Russian text.
            if old_raw != expected and old_raw != expected_ru:
                rep.error(rec["id"], f"source Lua text matches neither extracted en nor ru on line {rec['line']}")
                continue
            new_raw = expected_ru if use_ru else expected
            if old_raw == new_raw:
                continue
            new_lit = C.lua_escape(new_raw)
            body = body[: m.start("val")] + new_lit + body[m.end("val"):]
            lines[idx] = body + ("\r" if cr else "")
            changed += 1
        out = "\n".join(lines)
        data = out.encode("utf-8")
        if has_bom:
            data = b"\xef\xbb\xbf" + data
        path.write_bytes(data)
        print(f"  lua: {relfile}: {changed} strings updated")


# --------------------------------------------------------------------------- subtitles

def ass_files() -> list[str]:
    names = sorted(p.name for p in (C.SRC / "subtitles_en").glob("*.ass"))
    return names


def rewrite_subtitles(records: list[dict], rep: Report, charset: set[str]):
    by_file: dict[str, dict[int, dict]] = {}
    for rec in records:
        rep.stats["subs_total"] += 1
        ok = check_record(rec, charset, rep, "sub")
        if rec["ru"].strip():
            if ok:
                rep.stats["subs_translated"] += 1
            bare = C.PLACEHOLDER_RE.sub("", rec["ru"])
            if len(bare) > SUB_MAX_CHARS:
                rep.warn(rec["id"], f"subtitle line is long: {len(bare)} chars > {SUB_MAX_CHARS}")
            if ok:
                by_file.setdefault(rec["file"], {})[rec["line"]] = rec
        else:
            rep.stats["subs_fallback"] += 1

    out_dir = C.RU_DATA / "subtitles"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ass_files():
        src = C.SRC / "subtitles_en" / name
        raw = src.read_bytes()
        has_bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw[3:].decode("utf-8") if has_bom else raw.decode("utf-8")
        eol = "\r\n" if "\r\n" in text else "\n"
        lines = text.split("\n")
        recs = by_file.get(name, {})
        changed = 0
        for i, ln in enumerate(lines):
            cr = ln.endswith("\r")
            line = ln[:-1] if cr else ln
            if line.startswith("Style:"):
                body = line[len("Style:"):]
                lead = body[: len(body) - len(body.lstrip())]
                fields = body.strip().split(",")
                if len(fields) >= 2 and fields[1].strip() in SUBTITLE_FONT_MAP:
                    fields[1] = SUBTITLE_FONT_MAP[fields[1].strip()]
                    if (len(fields) >= 14 and
                            fields[0].strip().lower().startswith("romaji")):
                        try:
                            size = float(fields[2])
                            spacing = float(fields[13])
                        except ValueError:
                            size = spacing = None
                        if spacing is not None:
                            delta = max(ROMAJI_SPACING_MIN,
                                        size * ROMAJI_SPACING_RATIO)
                            fields[13] = f"{spacing + delta:.2f}"
                    line = "Style:" + lead + ",".join(fields)
                    lines[i] = line + ("\r" if cr else "")
                continue
            if not line.startswith("Dialogue:"):
                continue
            rec = recs.get(i + 1)
            if rec is None:
                continue
            body = line[len("Dialogue:"):]
            lead = body[: len(body) - len(body.lstrip(" "))]
            parts = body.strip().lstrip(" ").split(",", 9)
            if len(parts) < 10:
                rep.error(rec["id"], f"cannot parse Dialogue line in {name}")
                continue
            parts[9] = C.restore_text(rec["ru"], rec["tags"], expand_i=False)
            line = "Dialogue:" + lead + ",".join(parts)
            lines[i] = line + ("\r" if cr else "")
            changed += 1
        data = "\n".join(lines).encode("utf-8")
        if has_bom:
            data = b"\xef\xbb\xbf" + data
        (out_dir / name).write_bytes(data)
        if changed or name in REC_TRANSLATED_FILES:
            print(f"  subtitles: {name}: {changed} lines updated")


# --------------------------------------------------------------------------- scripts

def build_scripts(rep: Report, charset: set[str], wt: C.WidthTable, compile_: bool):
    cls = C.load_cls()
    work = C.BUILD / "scripts_work"
    comp = C.BUILD / "scripts_comp"
    for d in (work, comp):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    for cid, fname in sorted(cls.items()):
        stem = fname.rsplit(".", 1)[0]
        json_path = C.SCRIPTS_JSON / f"{stem}.json"
        if not json_path.exists():
            rep.error(stem, f"missing {json_path}")
            continue
        recs = C.load_json(json_path)
        en_rows = dict(C.parse_sct(C.ENG_DECOMP / f"{stem}.sct"))
        scs_src = C.ENG_DECOMP / f"{stem}.scs"
        if not scs_src.exists():
            rep.error(stem, f"missing {scs_src}")
            continue
        shutil.copyfile(scs_src, work / f"{stem}.scs")

        tips_ext_sort = None
        tips_allowed: set[str] = set()
        tips_key_ids: set[int] = set()
        if stem == C.TIPS_SCRIPT:
            # Russian Tips menu: the sort string (string 10) is extended with the Cyrillic
            # alphabet, and each tip's sort key (string [3] of the tip record) must start
            # with a glyph present in that sort string, otherwise TipsSystem::DataInit
            # looks up a missing key and crashes. See PROFILE tips menu / C++ tipssystem.cpp.
            tips_ext_sort, tips_ext_cat, _ = C.ru_tips_sort()
            tips_allowed = set(tips_ext_sort)
            tips_key_ids = tips_sort_ids()

        rows: list[tuple[int, str]] = []
        for rec in recs:
            rep.stats["script_lines"] += 1
            idx = rec["line"]
            if idx not in en_rows:
                rep.error(rec["id"], f"line {idx} not present in source {stem}.sct")
                continue
            raw_en = en_rows[idx]
            if stem == C.TIPS_SCRIPT and idx == C.TIPS_SORT_LINE:
                # structural string: English sort alphabet + appended Cyrillic pairs
                rep.stats["script_skip"] += 1
                rows.append((idx, tips_ext_sort))
                continue
            if stem == C.TIPS_SCRIPT and idx == C.TIPS_CATEGORY_LINE:
                # structural string: English category-header alphabet + uppercase Cyrillic;
                # SortCategoryMapping indexes THIS string (shown as 【А】…【Я】)
                rep.stats["script_skip"] += 1
                rows.append((idx, tips_ext_cat))
                continue
            if idx in tips_key_ids and rec["ru"].strip():
                # Sort keys are hidden lookup strings; models sometimes translate the
                # Japanese definition into them.  Keep only short, usable keys.
                ru_key = rec["ru"].strip()
                reason = None
                if rec.get("tags"):
                    reason = "contains control tags"
                elif "\n" in ru_key or "\r" in ru_key or "{{" in ru_key:
                    reason = "contains line breaks/tags"
                elif len(ru_key) > C.TIPS_SORT_MAX_LEN:
                    reason = f"too long ({len(ru_key)} chars, looks like a definition)"
                elif ru_key[0] not in tips_allowed:
                    reason = f"first char {ru_key[0]!r} is not in the sort string"
                elif any(ch not in tips_allowed for ch in ru_key):
                    bad = sorted({ch for ch in ru_key if ch not in tips_allowed})
                    reason = f"chars not in the sort string: {bad!r}"
                if reason:
                    rep.warn(rec["id"], f"tips sort key replaced with English key: {reason}")
                    rep.stats["script_fallback"] += 1
                    rows.append((idx, raw_en))
                    continue
            if rec.get("skip"):
                rep.stats["script_skip"] += 1
                rows.append((idx, raw_en))
                continue
            ok = check_record(rec, charset, rep, "script")
            if rec["ru"].strip():
                if ok:
                    rep.stats["script_translated"] += 1
                    check_script_widths(stem, rec, wt, rep)
                    raw = C.restore_text(rec["ru"], rec["tags"], expand_i=True)
                    rows.append((idx, raw))
                    continue
                # validation error: keep English so the archive stays loadable
                rep.stats["script_fallback"] += 1
                rows.append((idx, raw_en))
                continue
            if needs_translation(rec):
                rep.stats["script_fallback"] += 1
            rows.append((idx, raw_en))
        C.write_sct(work / f"{stem}.sct", rows)

    if not compile_:
        print("  (--no-compile: skipping MagesScriptTool and CPK packing)")
        return

    compile_scripts(work, comp)
    pack_cpk(comp, cls)


def find_dotnet() -> str:
    cand = []
    if os.environ.get("DOTNET"):
        cand.append(os.environ["DOTNET"])
    w = shutil.which("dotnet")
    if w:
        cand.append(w)
    home = Path.home()
    for name in ("dotnet", "dotnet.exe"):
        cand.append(str(home / "dotnet" / name))
    for c in cand:
        if c and Path(c).exists():
            return c
    raise RuntimeError("dotnet not found: install .NET 8+ runtime or set DOTNET env var")


def compile_scripts(work: Path, comp: Path):
    dotnet = find_dotnet()
    dll = C.VENDOR / "MagesScriptTool" / "MagesScriptTool.dll"
    env = dict(os.environ)
    env.setdefault("DOTNET_ROLL_FORWARD", "LatestMajor")
    env.setdefault("DOTNET_CLI_TELEMETRY_OPTOUT", "1")
    env.setdefault("DOTNET_NOLOGO", "1")
    cmd = [
        dotnet, str(dll),
        "--mode", "Compile",
        "--bank-directory", str(C.VENDOR / "mgs-spec-bank"),
        "--flag-set", "chaos_head_lcc_ps3",
        "--charset", "chaos_head_lcc-ru",
        "--uncompiled-directory", str(work),
        "--compiled-directory", str(comp),
    ]
    print("  compiling scripts: " + " ".join(cmd))
    r = subprocess.run(cmd, cwd=str(C.ROOT), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        print(r.stdout)
        raise RuntimeError(f"MagesScriptTool failed with code {r.returncode}")


def pack_cpk(comp: Path, cls: dict[int, str]):
    C.ensure_sys_path()
    from lib.cri.cpk.writer import Config, Writer  # type: ignore

    dst = C.RU_DATA / "c0script.cpk"
    dst.parent.mkdir(parents=True, exist_ok=True)
    missing = []
    tmp = dst.with_suffix(".cpk.tmp")
    with open(tmp, "wb") as fp:
        w = Writer(fp, Config(alignment=2048, encrypt_tables=False, randomize_padding=False))
        for cid, name in sorted(cls.items()):
            p = comp / name
            if not p.exists():
                missing.append(name)
                continue
            w.write_file(cid, name, p.read_bytes())
        w.close()
    if missing:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"compiled scripts missing: {missing}")
    os.replace(tmp, dst)
    print(f"  packed CPK: {dst.relative_to(C.ROOT)} ({dst.stat().st_size} bytes, {len(cls)} scripts)")


# --------------------------------------------------------------------------- main

STRICT = False
REC_TRANSLATED_FILES: set[str] = set()


def main():
    global STRICT
    ap = argparse.ArgumentParser(description="Validate + pack the CHLCC Russian patch")
    ap.add_argument("--strict", action="store_true", help="untranslated lines are errors")
    ap.add_argument("--show-warnings", type=int, default=40)
    ap.add_argument("--no-compile", action="store_true")
    args = ap.parse_args()
    STRICT = args.strict

    cs = ru_charset()
    charset = set(cs["CharsetStr"])
    wt = load_ru_widths(cs["CharsetStr"])
    rep = Report()

    subs = C.load_json(C.EXTRACTED / "subtitles.json")
    global REC_TRANSLATED_FILES
    REC_TRANSLATED_FILES = {r["file"] for r in subs}
    ui = C.load_json(C.EXTRACTED / "ui_lua.json")

    print("[1/4] validating script lines ...")
    build_scripts(rep, charset, wt, compile_=not args.no_compile)
    print("[2/4] updating UI Lua strings ...")
    _ts, _tc, _tm = C.ru_tips_sort()
    C.write_tips_lua()
    print(f"  lua: profiles/chlcc/tipssystem.lua: extended SortCategoryMapping written ({len(_tm)} entries)")
    rewrite_ui(ui, rep, charset)
    print("[3/4] updating subtitles ...")
    rewrite_subtitles(subs, rep, charset)

    st = rep.stats
    print("\n[4/4] report")
    print(f"  scripts: {st['script_translated']} translated, {st['script_fallback']} fallback EN, "
          f"{st['script_skip']} skipped, {st['script_lines']} total")
    print(f"  ui_lua:  {st['ui_translated']} translated, {st['ui_fallback']} fallback EN, {st['ui_total']} total")
    print(f"  subs:    {st['subs_translated']} translated, {st['subs_fallback']} fallback EN, {st['subs_total']} total")
    print(f"  errors: {len(rep.errors)}, width/other warnings: {len(rep.warnings)}")
    if rep.errors:
        print("\nERRORS (first 200):")
        for e in rep.errors[:200]:
            print("  " + e)
        if len(rep.errors) > 200:
            print(f"  ... and {len(rep.errors) - 200} more")
    if rep.warnings and args.show_warnings:
        print(f"\nWARNINGS (first {min(args.show_warnings, len(rep.warnings))} of {len(rep.warnings)}):")
        for w in rep.warnings[: args.show_warnings]:
            print("  " + w)
    if rep.errors:
        print("\nFAILED: fix the errors above and run pack.py again.")
        return 1
    if args.strict and st["script_fallback"] + st["ui_fallback"] + st["subs_fallback"] == 0:
        print("\nOK (strict): everything is translated.")
    else:
        print("\nOK: patch assets built" + ("" if args.strict else " (empty ru fields fall back to English)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
