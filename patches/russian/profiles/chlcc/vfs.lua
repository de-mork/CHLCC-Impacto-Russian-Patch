-- Phase 1: the script archive is replaced; background/movie image overrides
-- (bg.mlp, movie.mlp) are deferred to the polish stage.
root.Vfs.Mounts["script"] = { root.BasePaths.RootPatchesDir .. "/russian/gamedata/chlcc/c0script.cpk" };

-- The English profile's sprites.lua references two sprite sheets that do not
-- exist in the base game's SYSTEM.CPK: DelusionHeart (id 26) and
-- GuideSpritesNoIcons (id 27).  Mount them from the Russian patch itself.
-- (system.mlp only maps those ids; the base English system images stay in use.)
table.insert(root.Vfs.Mounts["system"], root.BasePaths.RootPatchesDir .. "/russian/gamedata/chlcc/system.mlp");
