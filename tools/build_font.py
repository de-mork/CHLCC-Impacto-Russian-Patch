#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the Cyrillic-extended LanguageBarrier bitmap font atlas for the RU patch.

The original atlas (Impacto/resources/chlcc/font-lb: foreground.png, outline.png, widths.bin)
holds 64x39 cells of 64x64 px for the 2453 English charset characters.  We keep every existing
cell byte-identical, append 67 Cyrillic characters (А-Я, а-я, Ё, ё, №) as new cells in a 64x40
grid (2560 slots), render them with Noto Sans Regular (OFL) at 48 px using the same metrics as
the original atlas (origin x=8, baseline y=49), synthesize the 7-pass outline (same alpha ramp
as mgsfontgen-dx: 255/ceil(i/1.5) for i=1..7), compute advances with the same rule the original
widths follow, and write:
  patches/russian/gamedata/chlcc/font-lb/{foreground.png,outline.png,widths.bin}
  patches/russian/profiles/chlcc/charset.lua
  patches/russian/profiles/chlcc/font.lua
Requires: Pillow, numpy.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

FONT_TTF = C.SRC / "font-atlas" / "NotoSans-Regular.ttf"
FONT_SIZE = 48
SS = 4                      # supersampling factor
CELL = C.ATLAS_CELL
GRID_X = C.ATLAS_GRID_X
ROWS = C.ATLAS_ROWS
ORIGIN_X = 8
BASELINE_Y = 49
OUT_PASSES = 7


ITALIC_SHEAR = math.tan(math.radians(12.0))


def render_char(ch: str, italic: bool = False):
    """Render one glyph at CELL x CELL using SS supersampling.

    Returns (fg_alpha, outline_alpha, width_byte) with float arrays in 0..1 and int width.
    Italic glyphs are the same outlines sheared by 12 degrees (oblique), matching the
    slanted Latin glyphs of the English atlas.
    """
    big = CELL * SS
    font = ImageFont.truetype(str(FONT_TTF), FONT_SIZE * SS)
    img = Image.new("L", (big, big), 0)
    ImageDraw.Draw(img).text((ORIGIN_X * SS, BASELINE_Y * SS), ch, font=font, fill=255, anchor="ls")
    if italic:
        k = ITALIC_SHEAR
        base = BASELINE_Y * SS
        img = img.transform((big, big), Image.AFFINE, (1, k, -k * base, 0, 1, 0), resample=Image.BICUBIC)
    mask_big = np.array(img)
    # foreground: area-downsample coverage
    fg = np.array(Image.fromarray(mask_big, "L").resize((CELL, CELL), Image.BOX)).astype(np.float32) / 255.0

    # outline: D2D-style successive strokes of width i = 1..7 (half-width i/2 px), alpha=255/ceil(i/1.5)
    binary = Image.fromarray((mask_big >= 128).astype(np.uint8) * 255, "L")
    outline = np.zeros((CELL, CELL), dtype=np.float32)
    for i in range(1, OUT_PASSES + 1):
        radius_px = i / 2.0
        r_ss = int(round(radius_px * SS))
        size = 2 * r_ss + 1
        dilated = binary.filter(ImageFilter.MaxFilter(size))
        # soft edge: blur slightly to emulate antialiased stroke coverage
        a_big = np.array(dilated).astype(np.float32) / 255.0
        a = np.array(Image.fromarray((a_big * 255).astype(np.uint8), "L").resize((CELL, CELL), Image.BOX)).astype(np.float32) / 255.0
        alpha = 1.0 / float(math.ceil(i / 1.5))
        # source-over: stroke on top of previous outline
        outline = alpha * a + outline * (1.0 - alpha * a)
    outline = np.clip(outline, 0.0, 1.0)

    ys, xs = np.where(fg > 0.05)
    if len(xs) == 0:
        raise RuntimeError(f"glyph {ch!r} rendered empty")
    xmax = int(xs.max())
    trailing = 2 if (ch.isupper() or ch == "№") else 1
    width = int(np.clip(xmax - ORIGIN_X + trailing, 4, CELL - 8))
    return fg, outline, width


def main():
    base = C.BASE_ATLAS
    out_dir = C.RU_DATA / "font-lb"
    out_dir.mkdir(parents=True, exist_ok=True)

    fg_base = Image.open(base / "foreground.png").convert("RGBA")
    ol_base = Image.open(base / "outline.png").convert("RGBA")
    assert fg_base.size == (GRID_X * CELL, C.ATLAS_BASE_ROWS * CELL), fg_base.size
    assert ol_base.size == fg_base.size
    widths_base = (base / "widths.bin").read_bytes()
    assert len(widths_base) == C.ATLAS_BASE_ROWS * GRID_X

    en_cs = C.parse_charset_lua(C.CHARSET_EN)
    charset_str = en_cs["CharsetStr"]
    extra = C.CYR_EXTRA
    for ch in extra:
        assert ch not in charset_str, f"already in charset: {ch}"
    start = len(charset_str)
    assert start == C.CYR_ITALIC_START - len(extra)

    new_size = (GRID_X * CELL, ROWS * CELL)
    fg = Image.new("RGBA", new_size, (255, 255, 255, 0))
    ol = Image.new("RGBA", new_size, (255, 255, 255, 0))
    fg.paste(fg_base, (0, 0))
    ol.paste(ol_base, (0, 0))

    widths = bytearray(ROWS * GRID_X)
    widths[:len(widths_base)] = widths_base

    fg_pix = fg.load()
    ol_pix = ol.load()
    # Normal Cyrillic at `start`.. then italic (oblique) Cyrillic right after it.
    glyphs = [(start + i, ch, False) for i, ch in enumerate(extra)] + \
             [(C.CYR_ITALIC_START + i, ch, True) for i, ch in enumerate(extra)]
    total = C.CYR_ITALIC_START + len(extra)
    assert total <= ROWS * GRID_X, (total, ROWS * GRID_X)
    for gid, ch, italic in glyphs:
        fg_a, ol_a, w = render_char(ch, italic=italic)
        row, col = divmod(gid, GRID_X)
        x0, y0 = col * CELL, row * CELL
        fa = np.round(fg_a * 255).astype(np.uint8)
        oa = np.round(ol_a * 255).astype(np.uint8)
        for y in range(CELL):
            for x in range(CELL):
                if fa[y, x]:
                    fg_pix[x0 + x, y0 + y] = (255, 255, 255, int(fa[y, x]))
                if oa[y, x]:
                    ol_pix[x0 + x, y0 + y] = (255, 255, 255, int(oa[y, x]))
        widths[gid] = w

    # Existing cells (glyph ids < start) must stay pixel-identical to the source atlas,
    # and no new glyph may spill outside its own cell.
    out_fg = np.array(fg)
    out_ol = np.array(ol)
    base_fg = np.array(fg_base)
    base_ol = np.array(ol_base)
    for gid in range(start):
        r, c = divmod(gid, GRID_X)
        ys, xs = r * CELL, c * CELL
        assert np.array_equal(out_fg[ys:ys + CELL, xs:xs + CELL], base_fg[ys:ys + CELL, xs:xs + CELL]), f"foreground cell {gid} changed"
        assert np.array_equal(out_ol[ys:ys + CELL, xs:xs + CELL], base_ol[ys:ys + CELL, xs:xs + CELL]), f"outline cell {gid} changed"
    # every untouched slot (including the gaps between old and new characters) must stay transparent
    untouched = np.ones((ROWS * GRID_X,), dtype=bool)
    untouched[:start] = False
    untouched[start:total] = False
    for gid in np.where(untouched)[0]:
        r, c = divmod(int(gid), GRID_X)
        ys, xs = r * CELL, c * CELL
        assert out_fg[ys:ys + CELL, xs:xs + CELL, 3].max() == 0, f"foreground spill into slot {gid}"
        assert out_ol[ys:ys + CELL, xs:xs + CELL, 3].max() == 0, f"outline spill into slot {gid}"
    assert np.array_equal(np.frombuffer(widths, dtype=np.uint8)[:start],
                          np.frombuffer(widths_base, dtype=np.uint8)[:start])

    fg.save(out_dir / "foreground.png", optimize=True)
    ol.save(out_dir / "outline.png", optimize=True)
    (out_dir / "widths.bin").write_bytes(bytes(widths))

    # charset.lua for the Russian profile
    cs = C.ru_charset_dict()
    C.write_charset_lua(C.CHARSET_RU, cs)

    # Compiler charset: English glyph tables + normal Cyrillic (units 2453..) and italic
    # Cyrillic (units 2522..), so <i>...</i> blocks compile to the oblique glyph slots.
    src_json = C.VENDOR / "mgs-spec-bank" / "charset" / "chaos_head_lcc-extended.json"
    dst_json = C.VENDOR / "mgs-spec-bank" / "charset" / "chaos_head_lcc-ru.json"
    tables = json.loads(src_json.read_text(encoding="utf-8"))
    assert len(tables) == 3
    tables[1]["glyphs"] += [{"units": [start + i], "text": ch} for i, ch in enumerate(extra)]
    tables[2]["glyphs"] += [{"units": [C.CYR_ITALIC_START + i], "text": ch} for i, ch in enumerate(extra)]
    dst_json.write_text(json.dumps(tables, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    data_yaml = C.VENDOR / "mgs-spec-bank" / "data.yaml"
    y = data_yaml.read_text(encoding="utf-8")
    if "chaos_head_lcc-ru:" not in y:
        y = y.replace("  chaos_head_lcc-extended: charset/chaos_head_lcc-extended.json\n",
                      "  chaos_head_lcc-extended: charset/chaos_head_lcc-extended.json\n  chaos_head_lcc-ru: charset/chaos_head_lcc-ru.json\n")
        data_yaml.write_text(y, encoding="utf-8")

    print(f"charset: {len(cs['CharsetStr'])} chars (en {start} + cyr {len(extra)} normal + {len(extra)} italic), atlas grid {GRID_X}x{ROWS}")
    print("new glyphs:")
    print("  " + "  ".join(f"{ch}:{widths[start + i]}" for i, ch in enumerate(extra)))
    print(f"wrote {dst_json}")
    print(f"wrote {out_dir/'foreground.png'} {fg.size}, {out_dir/'outline.png'} {ol.size}, widths.bin {len(widths)} bytes")


if __name__ == "__main__":
    main()
