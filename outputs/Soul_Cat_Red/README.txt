RED SOUL CAT - MOUTH FIRE-BREATH VARIANT

Soul_Cat_Red.blend is the separate red character model. All 193
source mesh geometries, UVs and world poses match the original Soul Cat. Skin,
ears and crown are red, with brighter fissures; bone and cuffs retain the
original design. The character remains unrigged for Claude.

Soul_Cat_Red.glb contains 16 logical anatomical meshes with materials,
UVs and eye vertex colors embedded. Lower jaw is parented to the head.
The Blender source preserves individual teeth, claws, cuffs and other details.

FIRE BREATH
Socket_FireBreath_Mouth is a launch marker attached to Head_Assembly in the
source, and to the head mesh in the export. Its local +Z is the firing axis.
The marker sits at Blender world (0.0000, -0.9850, 0.6788) m,
and points forward -Y at rest. It follows the head and is independent of jaw
opening. Reattach it to the final head bone during skeleton setup.

Soul_Cat_Red_FireBreath.glb is a separate modeled flame-stream effect with
embedded emissive vertex colors. Origin is at the nozzle; its own forward is
local -Y. Align that -Y with the marker's +Z, at the marker's world position.
The stream extends about 1.2 m at scale 1. Engine bloom controls final glow.

Soul_Cat_Red_Attack_Preview.blend demonstrates charging, breathing and stopping
over frames 1-60 at 30 fps. Frame 28 is the fire render. Press Play to inspect
the pulsing flame. Only the effect is animated; character pose is unchanged.
The main model file hides the reusable flame library in a separate collection.

This is a visual asset and Blender demonstration. Claude still needs to connect
attack AI, aiming, cooldowns, hit detection, damage, sound and engine effects.

JAW
Head_LowerJaw moves separately; tongue, lining and lower teeth follow it.
Rotate local X +15 degrees to open farther; Alt+R restores the rest pose.
Head_Assembly moves the complete head. SoulCat_Model_Root moves the character.

GEOMETRY AND SCALE
Meters, Blender Z up, front -Y, feet at Z=0. Standard glTF coordinate conversion
is applied in GLB. Character: 371,844 source triangles,
371,844 export triangles. Fire effect: 10,440 triangles.
No external textures, skeleton, weights, LODs or collision meshes are included.
Final engine performance tuning and skeleton work remain downstream tasks.

Validation checks unchanged geometry/UVs/pose, independent jaw motion, head
marker movement, launch direction, GLB import, dimensions, triangle counts,
UVs, finite non-degenerate geometry and exported colors. See the report.
