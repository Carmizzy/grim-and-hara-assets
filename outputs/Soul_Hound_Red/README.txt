RED SOUL HOUND — FIREBALL VARIANT

Open Soul_Hound_Red.blend in Blender 4.4 or newer. It uses the approved Soul
Hound's exact geometry, UVs, pose, parenting and movable jaw, verified across
all 161 source mesh components. Its plum body, crown and muscles are now
crimson red, with brighter ember fissures. Ivory skull, bone spines and claws
retain the same design. No skeleton or weights have been added.

Soul_Hound_Red.glb is the grouped static character export: 16 anatomical meshes,
embedded materials/UVs/eye colors, head-parented movable jaw, and a new mouth
launch marker. No external image textures are required.

FIREBALL HANDOFF FOR CLAUDE
Socket_Fireball_Muzzle follows the HEAD, rather than the lower jaw. Its local
+Z points forward. In Blender its position is (0.000, -1.020, 0.865) meters.
Soul_Hound_Red_Fireball.glb reuses the established red Soul Bat fireball so
the game's fire projectiles match. Its own forward axis is LOCAL -Y. Align
that -Y with the marker's +Z. Suggested grown projectile scale: 1.5.

Soul_Hound_Red_Attack_Preview.blend demonstrates the fireball leaving the
mouth over frames 1–60 at 30 fps. Frame 18 is shown in the attack PNG. The
preview animates only the projectile, leaving the character unrigged for
Claude. The base Blender file hides the reusable projectile library in its
own collection, keeping the character's original silhouette unobstructed.

The animation is a Blender demonstration. Claude still needs to connect the
attack to the game: aiming, cooldown, movement speed, collision, damage,
impact effects and lifetime. Engine bloom controls the final emissive glow.

JAW: Select Head_LowerJaw and rotate local X +15 degrees to open farther;
Alt+R restores rest. Lower teeth, tongue and lining follow it. Head_Assembly
moves the complete head. SoulHound_Model_Root moves the whole character.

SCALE: meters, Blender Z up and front -Y. Dimensions: 0.899 m wide,
2.375 m long including tail, 1.586 m tall. GLB uses glTF's
coordinate convention and converts back when imported into Blender.

GEOMETRY: 502,476 source triangles, 502,476 character export triangles,
6,264 fireball triangles. This is the detailed model; final skeleton,
weights, collision meshes, LODs and performance optimization are downstream.

Checks: unchanged source geometry and UVs, jaw motion, launch position/direction,
eye colors, UVs, finite non-degenerate faces, clean GLB import, exported counts
and dimensions, projectile integrity, and launch preview movement. Results
are in validation_report.json; provenance is in model_manifest.json.
