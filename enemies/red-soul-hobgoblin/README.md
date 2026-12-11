# Red Soul Hobgoblin — Firecaster

Open **`source/red-soul-hobgoblin.blend`** in Blender 4.4 or newer. This is a separate scarlet variant with an ember/charcoal mane, glowing fire fissures, a raised casting hand and a reusable fireball.

The file opens on **frame 24**, the release pose. Play frames **1–60 at 30 FPS** to see the charge, launch, follow-through and recovery. The launch marker `Fireball_Socket` follows `hand_L`. The modeled projectile travels away from the hand in the demonstration.

For the other chat:

- `exports/red-soul-hobgoblin-rigged.glb`: animated character and launch socket, without a visible projectile.
- `exports/hobgoblin-fireball.glb`: separate projectile centered at its own origin.
- `exports/red-soul-hobgoblin-casting-demo.glb`: combined character and animated projectile demonstration.
- `exports/red-soul-hobgoblin-static.glb`: casting-pose snapshot without a skeleton.

See **`docs/HANDOFF.md`** for coordinates, animation timing and engine hookup. Targeting, damage, collision, cooldown and enemy AI belong in the custom engine; this delivery supplies the model, cast animation and projectile assets.

The original purple Hobgoblin remains separate. A snapshot of that Blender source is included for rebuilding this derivative without requiring another folder.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --python-exit-code 1 --python source/build_red_variant.py
node source/verify_exports.mjs
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b source/red-soul-hobgoblin.blend --python-exit-code 1 --python source/verify_variant.py
```
