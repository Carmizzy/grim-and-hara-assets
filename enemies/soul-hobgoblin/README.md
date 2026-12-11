# Soul Hobgoblin — Grim & Hara

Open **`source/soul-hobgoblin.blend`** in Blender 4.4 or newer. This character follows the supplied crouched concept: plum skin, angular bone mask, orange soul eyes/cracks, swept ivory horns, crimson mane, long curved claws, wrapped forearms and torn leather loincloth.

The reference crouch is the rest/bind pose. Select `Soul_Hobgoblin_Rig` in Pose Mode for basic posing. The named 28-bone rig has deformation weights; there are no animation clips or IK controls. Body, mask, mane, horns, claws, wraps and cloth remain separately editable. Three cameras and renders show the front, three-quarter and back.

For the other chat, use `docs/HANDOFF.md` with either **`exports/soul-hobgoblin-rigged.glb`** or **`exports/soul-hobgoblin-static.glb`**. Both contain the same character geometry; the static version has no skin or skeleton. Studio floor, lighting and cameras are excluded from both exports.

Rebuild from the package root:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --python source/build_hobgoblin.py
node source/verify_exports.mjs
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b source/soul-hobgoblin.blend --python source/verify_character.py
```

See `exports/build-report.json` for dimensions and geometry counts, and the verification reports for source, weights and export checks.
