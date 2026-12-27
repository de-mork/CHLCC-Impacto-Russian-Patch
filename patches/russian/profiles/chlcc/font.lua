-- Russian patch: extended LanguageBarrier bitmap font (Cyrillic appended after the
-- original 2453 glyphs, so the glyph grid is 64x41 instead of 64x39 and the atlas
-- is 4096x2624). See tools/build_font.py.
root.Fonts["LanguageBarrier"].ForegroundGridSize = { X = 64, Y = 41 };
root.Fonts["LanguageBarrier"].OutlineGridSize = { X = 64, Y = 41 };
root.Fonts["LanguageBarrier"].AdvanceWidthsBinary.Path =
    root.BasePaths.RootPatchesDir .. "/russian/gamedata/chlcc/font-lb/widths.bin";

root.SpriteSheets["FontLBForeground"].Path =
    root.BasePaths.RootPatchesDir .. "/russian/gamedata/chlcc/font-lb/foreground.png";
root.SpriteSheets["FontLBForeground"].DesignHeight = 2624;

root.SpriteSheets["FontLBOutline"].Path =
    root.BasePaths.RootPatchesDir .. "/russian/gamedata/chlcc/font-lb/outline.png";
root.SpriteSheets["FontLBOutline"].DesignHeight = 2624;
