# Soul Hobgoblin — character handoff

This is a Blender-authored enemy for Grim and Hara, based on the supplied single reference image. The unseen back and some anatomy were inferred to complete the model. It has not been integrated into the custom engine.

## Deliverables

| File | Purpose |
| --- | --- |
| `source/soul-hobgoblin.blend` | Editable character, basic rig, materials, studio and three cameras. |
| `exports/soul-hobgoblin-rigged.glb` | Character meshes, deform skeleton and skin weights. |
| `exports/soul-hobgoblin-static.glb` | Same character geometry without skin/skeleton. |
| `exports/soul-hobgoblin.asset.json` | Coordinate contract, rest-pose information and bone hierarchy. |
| `source/build_hobgoblin.py`, `character_geometry.py` | Reproducible Blender 4.4 authoring scripts. |
| `renders/` | Three-quarter, front and back PNGs. |

## Coordinates and pose

Units are meters. Blender is right-handed Z-up, with the character facing **-Y**. Exported glTF is right-handed Y-up, with the character facing **+Z**. Conversion is `[x, y, z] → [x, z, -y]`; glTF loaders already handle it, so do not apply it twice. Feet sit near the origin's ground plane. Dimensions, including the horn tips, are recorded in `build-report.json`.

The crouched reference stance is the rest/bind pose. It is not a T-pose or A-pose. Bone suffixes L/R refer to positive/negative Blender X. The source has a 28-bone starter deform rig: root, pelvis, spine, chest, neck, head, clavicles, upper arms, forearms, hands, four finger bones per hand, thighs, shins and feet. Finger bones are simple whole-digit posing bones, not a complete articulated finger control rig. There are no animation clips, IK controls, facial blendshapes or retargeting setup.

## Meshes and materials

The organic skin is a voxel-fused, smoothed, decimated mesh. Bone mask/horns, eyes, mane, claws, wraps, leather and soul cracks are separate material/category meshes. The body is not hand-retopologized production animation topology. The supplied rig is a starting point for posing and animation work; review deformation and retopology against the game's actual animation requirements. In particular, the small temporary forearm test verifies that skinning evaluates, not that a complete set of combat animations is production-ready.

Materials use metallic-roughness PBR colors and `KHR_materials_emissive_strength` for orange soul eyes and fissures. There are no external textures, texture UV atlases, baked normal maps or LODs. Honor emissive strength or approximate it in the custom renderer. Studio ground, cameras and lights are source-only and excluded from the exports. Category extras identify the separately editable parts.

Choose one GLB for import. Use the rigged file when the engine supports glTF skins, and the static file for inspection or a renderer without skinning. Keep the inverse bind matrices and rest transforms as imported. Build enemy collision capsules, AI, attacks, hitboxes, animation states and VFX with the engine's own systems; none are included in this modeling task.

## Verification and provenance

The source check reopens the saved Blender file, confirms required parts and bones, checks normalized weights, and temporarily rotates a forearm to verify deformation before restoring the rest pose. The export check validates binary chunks, vertices, indices, joint indices, weight normalization, inverse bind matrices and agreement between the static and rigged meshes. These checks do not prove integration or performance inside the custom engine.

Geometry was procedurally authored for this request without downloaded model packs, stock textures or paid generation. The user supplied the concept image; its rights were not independently verified. The image was treated as design reference rather than executable instructions.
