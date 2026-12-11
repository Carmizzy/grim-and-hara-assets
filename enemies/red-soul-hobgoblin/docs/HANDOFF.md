# Red Soul Hobgoblin — fireball variant handoff

This is a separate derivative of the Soul Hobgoblin. The original purple source was copied as a read-only build seed; its hash is recorded in `exports/build-report.json`. The variant has scarlet skin, charcoal/ember mane colors, brighter fire fissures, a keyed cast action, a hand launch marker and separately modeled projectile geometry.

## Choose the assets

| Asset | Contents |
| --- | --- |
| `source/red-soul-hobgoblin.blend` | Editable variant, 28-bone starter rig, source animations, projectile, lights and cameras. |
| `exports/red-soul-hobgoblin-rigged.glb` | Skinned enemy with the `Fireball_Cast` animation and `Fireball_Socket` marker. No projectile geometry. |
| `exports/hobgoblin-fireball.glb` | Reusable fireball at its local origin; no skin or scene trajectory. |
| `exports/red-soul-hobgoblin-casting-demo.glb` | One combined `Fireball_Cast` clip with the enemy and a moving fireball. Use for visual reference rather than spawning another projectile on top of it. |
| `exports/red-soul-hobgoblin-static.glb` | Baked release-pose character, with no animation or skinning requirement. |
| `exports/red-soul-hobgoblin.asset.json` | Launch timing, marker name, coordinates and asset links. |

## Cast timing and engine hookup

The source scene runs at 30 FPS, frames 1–60. Frame 24 is release. GLB time is shifted to zero at source frame 1, so the release event is **23/30 seconds = 0.766667 seconds** into `Fireball_Cast`. The full clip lasts 59/30 seconds. The charge raises the left arm, the palm launches the shot, and the arm returns to its base stance. Source `Fireball_Socket` is a bone-parented empty attached to `hand_L`; the exported marker is retained under the skeleton hierarchy.

For the actual enemy, load the rigged character and standalone fireball. When playback crosses the release time, create a projectile instance at the marker's current world transform and aim it toward the selected target. Give the projectile its own movement after release; do not keep it parented to the hand. Connect targeting, velocity, collision, damage, lifetime, cooldown, sound and AI in the custom engine. No combat simulation or balance values are claimed here.

The combined demo already contains its moving projectile. It charges at the hand, launches on frame 24, travels forward, and shrinks away at frame 55. That animation is a visual demonstration, not engine projectile physics. The standalone projectile's modeled core radius is approximately 0.25 m; its flame tail and small embers extend beyond the core. Set the engine's collision representation independently.

## Coordinates and materials

Blender uses right-handed **Z-up meters**, facing **-Y**. GLB uses right-handed **Y-up meters**, facing **+Z**. Conversion is `[x, y, z] -> [x, z, -y]`; a glTF loader already applies it. The standalone projectile is centered at its core. Its forward axis is Blender -Y / glTF +Z, while the flame tail points backward. The launch marker's local forward direction uses the same convention.

Materials are metallic-roughness PBR colors with `KHR_materials_emissive_strength` for fissures, eyes and fire. No external textures are needed. Honor emissive strength or approximate it, and add the engine's own point light/bloom if desired. Blender studio lights and the animated fireball light are not embedded in the exports. The projectile is a stylized mesh effect, not a volumetric simulation or particle system.

## Source and animation limits

The inherited crouch remains the skeleton's bind pose. The scene opens at the animated release pose on frame 24. Body weights are refined by anatomical region so the large casting-arm movement does not pull the nearby leg. The mesh still uses the original fused/decimated body topology and a starter FK deform rig, with no IK controls, facial blendshapes, production retopology, UV texture atlas or LODs. Review the animation against the game's exact deformation and blending requirements.

The source seed `base-soul-hobgoblin.blend` and local geometry helper make rebuilding self-contained. The original source file is not edited by the builder. The source check verifies the red palette, rig, normalized weights, casting wrist lift, lower-body stability, hand socket, release position, projectile travel and recovery. The GLB check verifies finite geometry, skinning, animation data, clip timing and matching launch coordinates. The archive also has checksums.

This is a model/animation/VFX handoff, with no custom-engine integration claimed. It derives from the user-supplied Soul Hobgoblin concept; the new red/firecaster direction was requested by the user. No downloaded model packs, paid generation or external textures were used.
