SOUL GOBLIN — BLENDER CHARACTER MODEL

Open Soul_Goblin.blend in Blender 4.4 or newer. The approved reference and its
full-resolution concept are included. The PNG inspection views are actual
renders of the model.

The rest pose matches the approved crouched concept: lowered right hand,
raised left claw hand, bent knees, large cupped ears and backward-swept bone
crown. It has an ivory skull face, recessed glowing eyes, an open snarling
mouth, purple muscles, fiery cracks, bandaged forearms, a sculpted skull belt
buckle, layered ragged loincloth and six toe claws.

HANDS: Three long clawed fingers and an opposed thumb on each hand, matching
the concept. Fingers, thumbs, palms and claws are individually named source
components. Their long-finger lengths and thumb attachment are deliberate.

SOURCE: 132 named editable mesh components organized into anatomical
collections. No armature, weights or character animation are included; Claude
will rig the character. This is the concept pose, rather than a T-pose.

JAW: Head_LowerJaw moves separately. Lower teeth, tongue and mouth lining are
parented to it. Rotate LOCAL X +15 degrees to open farther; Alt+R restores
the open rest pose. Head_Assembly moves the head, ears, crown and complete jaw.
SoulGoblin_Model_Root moves the whole character.

DETAILS: Wraps and cuffs are actual fitted cloth strips with thickness. The
loincloth consists of several torn panels with folds and modeled thickness,
including a back panel. Ears have separate purple backs, crimson interiors,
rims and cartilage. Lava markings are fitted emissive mesh ribbons; bind
them to the same bones as the skin beneath during rigging. Eyes use vertex
colors. No external texture images are needed.

EXPORT: Soul_Goblin.glb contains 16 logical anatomical meshes, with
the jaw parented to the head. Body, pelvis/clothing, upper arms, forearms,
hands, thighs, shins and feet remain independently addressable. Materials,
UVs and eye colors are embedded. The Blender source has finer component
granularity for editing and animation work.

SCALE: meters, Blender Z up and front -Y; grounded at Z=0. Width 1.282 m,
depth 0.609 m, height 1.461 m. GLB converts to glTF coordinates and
back when imported into Blender.

GEOMETRY: 235,526 source triangles and 235,524 export triangles.
Every mesh has UVs. Closed solids were checked for manifold edges and outward
orientation; forehead crest and fitted lava markings are intentionally open
surface details. Source and exported jaw movement, dimensions, counts, UVs,
eye colors, ground contact and a fresh GLB import were verified. Results are
in validation_report.json.

This is the detailed model. Final skeleton, skin weights, LODs, collision
meshes and engine-specific performance tuning are downstream production work.
