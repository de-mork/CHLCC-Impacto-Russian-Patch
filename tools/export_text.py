#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Export all translatable text of the English CHLCC patch into strict JSON.

Outputs:
  extracted/scripts/<NAME>.json   94 files (one per .scx), with en/jp aligned by line id
  extracted/ui_lua.json           achievements + help menu strings from Lua profiles
  extracted/subtitles.json        translation subtitle lines (.ass) for OP/ED songs
  extracted/README.md             format description (written by this script)

The export is deterministic and its output is the single source of truth for pack.py.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

SPEAKER_RE = re.compile(r"^〔([^〕]*)〕")
ASS_TAG_RE = re.compile(r"\{[^}]*\}|\\[Nnh]")

SUB_TRANSLATION_FILES = None  # filled in main()


def extract_scripts():
    cls = C.load_cls()
    C.SCRIPTS_JSON.mkdir(parents=True, exist_ok=True)

    # first pass: collect speaker name pairs en->jp for fallback
    jp_by_file = {}
    for cid, fname in cls.items():
        stem = fname.rsplit(".", 1)[0]
        jp_path = C.JP_DECOMP / f"{stem}.sct"
        jp_by_file[stem] = dict(C.parse_sct(jp_path)) if jp_path.exists() else {}

    name_pairs = {}
    for cid, fname in cls.items():
        stem = fname.rsplit(".", 1)[0]
        en_rows = dict(C.parse_sct(C.ENG_DECOMP / f"{stem}.sct"))
        jp_rows = jp_by_file[stem]
        for i, en in en_rows.items():
            jp = jp_rows.get(i, "")
            me, mj = SPEAKER_RE.match(en), SPEAKER_RE.match(jp)
            if me and mj:
                key = (me.group(1), mj.group(1))
                name_pairs[key] = name_pairs.get(key, 0) + 1
    en2jp = {}
    for (en_name, jp_name), cnt in sorted(name_pairs.items(), key=lambda kv: -kv[1]):
        en2jp.setdefault(en_name, {})
        en2jp[en_name][jp_name] = en2jp[en_name].get(jp_name, 0) + cnt
    en2jp = {k: max(v.items(), key=lambda kv: kv[1])[0] for k, v in en2jp.items()}

    total = 0
    out = {}
    for cid, fname in sorted(cls.items()):
        stem = fname.rsplit(".", 1)[0]
        en_rows = C.parse_sct(C.ENG_DECOMP / f"{stem}.sct")
        jp_rows = jp_by_file[stem]
        records = []
        for idx, en_raw in en_rows:
            jp_raw = jp_rows.get(idx, "")
            skip = (stem, idx) in C.SKIP_LINES
            speaker_en = ""
            speaker_jp = ""
            if not skip:
                en_t, tags = C.protect_en(en_raw)
                me = SPEAKER_RE.match(en_raw)
                if me:
                    speaker_en = me.group(1)
                mj = SPEAKER_RE.match(jp_raw)
                if mj:
                    speaker_jp = mj.group(1)
                elif speaker_en and speaker_en in en2jp:
                    speaker_jp = en2jp[speaker_en]
            else:
                en_t, tags = en_raw, {}
            rec = {
                "id": f"script_{cid:03d}:{idx:04d}",
                "file": fname,
                "speaker_en": speaker_en,
                "speaker_jp": speaker_jp,
                "en": en_t,
                "jp": jp_raw,
                "ru": "",
                "tags": tags,
                "line": idx,
            }
            if skip:
                rec["skip"] = True
            records.append(rec)
        C.dump_json(C.SCRIPTS_JSON / f"{stem}.json", records)
        out[stem] = records
        total += len(records)
    return out, total


def extract_ui():
    records = []

    # --- achievementsystem.lua
    ach_src = C.SRC / "achievementsystem_en.lua"
    lines = ach_src.read_text(encoding="utf-8").splitlines()
    ach_re = re.compile(r'^\s*\{ Name = "((?:\\.|[^"\\])*)", Description = "((?:\\.|[^"\\])*)", Hidden = (?:true|false), Rarity = ')
    idx = 0
    for lineno, ln in enumerate(lines, 1):
        m = ach_re.match(ln)
        if not m:
            continue
        for field, group in (("Name", 1), ("Description", 2)):
            raw = C.lua_unescape(m.group(group))
            templ, tags = C.protect_en(raw)
            records.append({
                "id": f"ui:achievementsystem.lua:ach{idx:02d}.{field}",
                "file": "profiles/chlcc/achievementsystem.lua",
                "speaker_en": "",
                "speaker_jp": "",
                "en": templ,
                "jp": "",
                "ru": "",
                "tags": tags,
                "line": lineno,
                "kind": "achievement_name" if field == "Name" else "achievement_desc",
                "key": f"ach[{idx}].{field}",
            })
        idx += 1

    # --- helpmenu.lua
    help_src = C.SRC / "helpmenu_en.lua"
    lines = help_src.read_text(encoding="utf-8").splitlines()
    sec_re = re.compile(r'^\s*\{ \["((?:\\.|[^"\\])*)"\] = \{\s*$')
    ent_re = re.compile(r'^\s*\{ Action = "((?:\\.|[^"\\])*)", KeyboardMouse = "((?:\\.|[^"\\])*)", Controller = "((?:\\.|[^"\\])*)", Touch = "((?:\\.|[^"\\])*)" \},?\s*$')
    sec_i = -1
    ent_i = -1
    for lineno, ln in enumerate(lines, 1):
        m = sec_re.match(ln)
        if m:
            sec_i += 1
            ent_i = -1
            raw = C.lua_unescape(m.group(1))
            templ, tags = C.protect_en(raw)
            records.append({
                "id": f"ui:helpmenu.lua:sec{sec_i:02d}.title",
                "file": "profiles/chlcc/hud/helpmenu.lua",
                "speaker_en": "",
                "speaker_jp": "",
                "en": templ,
                "jp": "",
                "ru": "",
                "tags": tags,
                "line": lineno,
                "kind": "help_section",
                "key": f"section[{sec_i}].title",
            })
            continue
        m = ent_re.match(ln)
        if m:
            ent_i += 1
            for fi, field in enumerate(("Action", "KeyboardMouse", "Controller", "Touch")):
                raw = C.lua_unescape(m.group(fi + 1))
                templ, tags = C.protect_en(raw)
                records.append({
                    "id": f"ui:helpmenu.lua:sec{sec_i:02d}.ent{ent_i:02d}.{field}",
                    "file": "profiles/chlcc/hud/helpmenu.lua",
                    "speaker_en": "",
                    "speaker_jp": "",
                    "en": templ,
                    "jp": "",
                    "ru": "",
                    "tags": tags,
                    "line": lineno,
                    "kind": "help_" + field.lower(),
                    "key": f"section[{sec_i}].entry[{ent_i}].{field}",
                })

    C.dump_json(C.EXTRACTED / "ui_lua.json", records)
    return records


def extract_subtitles():
    sub_dir = C.SRC / "subtitles_en"
    files = sorted(p for p in sub_dir.glob("*_tlonly.ass"))
    files += [sub_dir / "contract.ass", sub_dir / "violet_prayer.ass"]
    records = []
    for path in files:
        if not path.exists():
            continue
        raw_bytes = path.read_bytes()
        bom = raw_bytes.startswith(b"\xef\xbb\xbf")
        text = raw_bytes[3:].decode("utf-8") if bom else raw_bytes.decode("utf-8")
        has_crlf = "\r\n" in text
        lines = text.split("\n")
        for lineno, ln in enumerate(lines, 1):
            line = ln[:-1] if ln.endswith("\r") else ln
            if not line.startswith("Dialogue:"):
                continue
            body = line[len("Dialogue:"):]
            if body.startswith(" "):
                body = body[1:]
            parts = body.split(",", 9)
            if len(parts) < 10:
                raise ValueError(f"{path.name}:{lineno}: cannot parse Dialogue line")
            style = parts[3]
            raw = parts[9]
            templ, tags = C.protect_en_ass(raw)
            records.append({
                "id": f"sub:{path.name}:{lineno:04d}",
                "file": path.name,
                "speaker_en": "",
                "speaker_jp": "",
                "en": templ,
                "jp": "",
                "ru": "",
                "tags": tags,
                "line": lineno,
                "style": style,
            })
    records.sort(key=lambda r: (r["file"], r["line"]))
    C.dump_json(C.EXTRACTED / "subtitles.json", records)
    return records


EXPORT_README = """# extracted/ — формат данных для перевода

Все файлы — JSON-массивы записей. Кодировка UTF-8, без BOM, переводы пишутся в поле `ru`.

## Файлы

- `scripts/<NAME>.json` — 94 файла, по одному на каждый скрипт `NAME.scx` из `c0script.cpk`.
  `id` = `script_<id CPK>:<номер строки в .sct>` (например `script_001:0042`).
- `ui_lua.json` — строки интерфейса из Lua-профиля (достижения, справка).
- `subtitles.json` — строки переводных субтитров (OP/ED, contract, violet_prayer).

## Запись

```json
{
  "id": "script_001:0042",
  "file": "_system.scx",
  "speaker_en": "Takumi",
  "speaker_jp": "拓巳",
  "en": "〔Takumi〕“Hello.{{TAG_01}}”",
  "jp": "〔拓巳〕「こんにちは。\\\\p;」",
  "ru": "",
  "tags": {"{{TAG_01}}": "\\\\p;"},
  "line": 42
}
```

- `en` — английский текст, где управляющие коды SC3 заменены на плейсхолдеры `{{TAG_01}}`, `{{TAG_02}}`…
  Каждый плейсхолдер обязан встретиться в `ru` ровно один раз (порядок можно менять), сам плейсхолдер
  вырезать/дописывать нельзя. Карта соответствия плейсхолдеров исходным кодам — в `tags`.
- `<i>...</i>` (посимвольное выделение курсивом в английском) схлопнуто в `<i_block>...</i_block>`.
  В переводе можно обернуть в `<i_block>...</i_block>` любую часть фразы; при сборке каждый
  непробельный символ внутри блока снова станет `<i>символ</i>`. Теги должны быть парными.
- `jp` — строка японского оригинала с тем же `line` (уникальный ID строки), для сверки имён и игры слов.
  Пустая строка, если в японском оригинале строки с таким ID нет (доп. строки английской версии).
- `speaker_en` / `speaker_jp` — имя говорящего в 〔скобках〕 в начале строки (подсказка переводчику;
  саму строку переводим целиком, включая 〔Имя〕).
- `skip: true` — служебная строка, переводить не нужно (остаётся английская).
- В `ui_lua.json` и `subtitles.json` есть доп. поля `line` (номер строки в исходном файле), `kind`/`key`
  или `style`; для субтитров в плейсхолдеры также попадают блоки `{...}` (теги ASS) и `\\N`, `\\n`, `\\h`.
- `ru`: пустая строка = оставить английский текст (для сборки релиза используйте `--strict`,
  чтобы убедиться, что непереведённых строк не осталось).
- Допустимые символы: ASCII, знаки из английского шарсета (включая `«»—…☆` и японские),
  а также `А-Я`, `а-я`, `Ё`, `ё`, `№`. Латинские буквы и цифры внутри русского текста разрешены.
- Ширина строк проверяется приблизительно по `widths.bin` (предупреждения, не ошибки).
"""


def main():
    scripts, total = extract_scripts()
    ui = extract_ui()
    subs = extract_subtitles()
    (C.EXTRACTED / "README.md").write_text(EXPORT_README, encoding="utf-8")
    print(f"scripts: {len(scripts)} files, {total} records")
    print(f"ui_lua.json: {len(ui)} records "
          f"({sum(1 for r in ui if r['file'].endswith('achievementsystem.lua'))} achievements, "
          f"{sum(1 for r in ui if r['file'].endswith('helpmenu.lua'))} help)")
    print(f"subtitles.json: {len(subs)} records in {len(set(r['file'] for r in subs))} files")


if __name__ == "__main__":
    main()
