root.SaveData.SaveFilePath = root.BasePaths.RootSavesDir .. "/chlcc/rus/SYSTEM.DAT";
root.SaveData.ThumbnailFilePath = root.BasePaths.RootSavesDir .. "/chlcc/rus/THUMNAIL.DAT";

root.SaveData.AddedLinesData = {
    BitFieldOffset = 0x5500;
    AddedLinesPerScript = 500;
};

include(root.BasePaths.RootPatchesDir .. "/russian/profiles/chlcc/equivalentlines.lua");
