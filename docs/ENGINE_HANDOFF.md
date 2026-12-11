# The Cell — large Blender model for Claude

## Primary files

| File | Contents |
| --- | --- |
| `source/the-cell.blend` | Complete editable Blender 4.4 scene, organized collections, materials, lighting and two cameras. |
| `source/build_map.py` | Deterministic Blender authoring/export script. |
| `source/concept-reference.png` | User-supplied visual reference. |
| `exports/the-cell.glb` | Static glTF 2.0 model for importing into the custom engine. |
| `exports/the-cell.map.json` | Optional dimension, light and marker information. |
| `exports/the-cell-collision.glb` | Optional simplified geometry retained from the initial prototype, not a certified engine collision/navmesh setup. |
| `renders/the-cell-interior.png` | Interior presentation render. |
| `renders/the-cell-layout.png` | Full overhead render with the roof hidden. |

## Revised scope and dimensions

The user revised the request to **the Blender model only, substantially larger**, with no playable implementation required. This model has a 36 m interior radius (72 m across), about 4,071.5 square meters of floor, 8.68 m walls and an approximately 16.9 m-high vaulted ceiling. That is 2.57 times the original diameter and 6.61 times the floor area. The skull compass inlay is approximately 11.2 m across. Barred doorways, torches, crates and cages retain near-human dimensions, rather than scaling up all details together.

The room includes eight arched barred alcoves, eight skull banners, 48 wall torches, 16 stone buttresses/vault ribs, 20 wooden crates in perimeter clusters, eight hanging cages with chains, individual stone paving with fractures and damp patches, an exterior approach stair, and a complete dome with an iron oculus grate. The enlarged floor has additional paving courses and blocks instead of stretching the original stones.

## Blender viewing and editing

Open `source/the-cell.blend`. It saves with the complete architecture and the interior camera active. Collections are grouped by category, with material-specific objects inside. Hide `Vault` to work on the floor. Use `Camera_Layout` for an overhead view; the layout render was made with only the roof hidden. The source retains the full roof. `Collision_Export` is hidden and does not render. Render setup uses Cycles, AgX, 24 samples and denoising. Lights and cameras are editable and are not baked into textures.

## Coordinate and material contract

**Blender:** Z up, meters. **GLB and JSON:** right-handed, Y up, meters, north = -Z. Center of the skull seal is the origin; the floor is Y=0 in the export. Convert native Blender `[x, y, z]` to `[x, z, -y]` only when handling Blender coordinates yourself. A glTF loader already performs this conversion. Do not apply it twice.

The GLB contains static meshes and material colors, with no external images, buffers, rigs or animations. It uses metallic-roughness PBR plus `KHR_materials_emissive_strength` for flame meshes and small seal accents. Honor the emissive multiplier or approximate it in the engine. Flame emission alone will not light a room in most real-time renderers; the JSON has optional torch light positions. Blender lighting is not embedded in the GLB.

The graphic inlays are thin raised meshes. Render banners and flat inlay surfaces double-sided if needed. Stone surfaces use separate material tones and bevels; no texture UV atlas, lightmap UV set, baked lighting or LODs is provided. The GLB preserves category names and `extras.category`, `extras.roof` and `extras.camera_cutaway` for later camera control. The optional cutaway metadata was created for the initial prototype; a custom engine should set its own camera occlusion rules for this larger scene.

Optional gameplay metadata and simplified collision remain available as a starting point only. The large version has not been integrated or playtested in the custom engine. Door gates are static and closed. The exterior staircase is visual approach geometry. If the engine needs traversal, animated gates, collision or navigation, implement those using its own systems.

## Rebuild and verification

From the model package root:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --python source/build_map.py
node tests/verify-assets.mjs
```

Blender recreates the source, GLB, optional metadata/collision, geometry report and two renders. The verification checks binary headers/chunks, accessor bounds, finite vertices, indices, marker axis agreement and source signature. See `exports/build-report.json` for exact model statistics and `exports/validation-report.json` for check results. These checks do not prove compatibility or performance inside the unfinished custom engine.

Geometry and graphics were procedurally authored in Blender for this request, with no downloaded model packs or stock textures. The concept image was supplied by the user; its rights were not independently verified. The model package contains no third-party game runtime.
