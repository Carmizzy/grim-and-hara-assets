# Grim & Hara — The Cell (large model)

**Hub model:** Death's Bungalow is a separate Blender scene in `hub/source/deaths-bungalow.blend`; see `hub/README.md` and `hub/docs/HANDOFF.md`.

**Enemy model:** The Soul Hobgoblin is in `enemies/soul-hobgoblin/source/soul-hobgoblin.blend`, with static/rigged GLBs and handoff notes in that enemy's folder.

**Firecaster variant:** The separate red version is in `enemies/red-soul-hobgoblin/source/red-soul-hobgoblin.blend`, with a casting clip, hand launch marker, separate fireball and combined firing demo.

**The latest version is the larger Blender environment, per your revised request.** The arena is 72 meters across, with an approximately 16.9-meter-high vaulted ceiling. It has about 6.6 times the floor area of the original 28-meter version. Doors, cages, crates and torches remain near human scale.

Open **`source/the-cell.blend`** in Blender 4.4 or newer. It contains the complete room, organized collections, materials, lights and two cameras. `Camera_Interior` looks across the enlarged dungeon. `Camera_Layout` shows the full overhead plan; hide `Vault` to see the floor. `Collision_Export` is optional simplified geometry, hidden from the working view and rendering.

`exports/the-cell.glb` is a portable copy for Claude's custom engine. See `docs/ENGINE_HANDOFF.md` for import details. `renders/` contains the interior and overhead images. The Blender file is the primary deliverable; gameplay is outside the revised scope.

Rebuild with Blender:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --python source/build_map.py
```

`exports/build-report.json` records dimensions and geometry counts. `node tests/verify-assets.mjs` checks the exports. Earlier browser prototype files remain in the working directory as prior work, but are excluded from the final model package and are not the deliverable for this revision.

## Related applications

The career tracker and Pokemon companion have their own repositories: [Northstar Career Atlas](https://github.com/Carmizzy/northstar-career-atlas) and [Pokemon Champions Companion](https://github.com/Carmizzy/pokemon-champions-companion). The game engine is in [Grim](https://github.com/Carmizzy/Grim).

Large model files use Git LFS. After cloning, run `git lfs pull` if the models are pointer files.
