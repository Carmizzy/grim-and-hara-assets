# Grim & Hara — Death's Bungalow

Open **`source/deaths-bungalow.blend`** in Blender 4.4 or newer. This is a complete static hub model based on your concept, with five areas: rest bungalow, soul restoration nook, vendor, memory board and a portal dock.

The approximately 54 m-wide island has a furnished timber bungalow, thatched roofs, palms, hibiscus, stone paths, a violet soul brazier, a cyan forge, rope railings, lanterns, beach chairs, a parasol and tropical props. Ocean and the distant skull volcano are separate presentation collections.

`Camera_Hub_Overview`, `Camera_Bungalow`, `Camera_Bungalow_Interior` and `Camera_Layout` provide four views. Hide `Bungalow_Roof` and `Porch_Roof` to inspect the furnished interior. Signs remain editable Blender text. The full roofs are retained in the source.

For Claude, start with **`docs/HANDOFF.md`** and **`exports/deaths-bungalow.glb`**. `deaths-bungalow-context.glb` contains optional ocean/backdrop geometry. No playable implementation is included.

Rebuild with:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --python source/build_hub.py
node source/verify_exports.mjs
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b source/deaths-bungalow.blend --python source/verify_hub.py
```

Four PNGs are in `renders/`, and geometry/source verification reports are in `exports/`.
