# Death's Bungalow — custom-engine model handoff

This is a Blender-authored hub environment for Grim and Hara. The user's current scope is the model only. It has not been integrated into the unfinished custom engine.

## Files and layout

| File | Use |
| --- | --- |
| `source/deaths-bungalow.blend` | Complete editable source with all architecture, props, lights, sky and cameras. |
| `exports/deaths-bungalow.glb` | Main static island model, buildings, foliage, dock and portal. |
| `exports/deaths-bungalow-context.glb` | Optional ocean, distant skull volcano, ruins and sun. |
| `exports/deaths-bungalow.scene.json` | Zone marker positions, lighting hints and coordinate contract. |
| `source/build_hub.py`, `hub_geometry.py` | Deterministic mesh authoring/export scripts for Blender 4.4. |
| `renders/` | Overview, bungalow detail, furnished interior and overhead layout PNGs. |

The island is approximately 54 m wide and 44 m deep, with the southeast dock extending beyond the shoreline. Five zones follow the concept overview: main bungalow at north-center, cyan restoration forge to the northwest, vendor to the northeast, memory board southwest, and violet mission portal on the southeast pier. A central plaza connects them. The extra marker `hub_arrival` is a suggested feet position for later engine integration.

## Source editing

Architecture and props are grouped by named collections and material. `Bungalow_Roof`, `Porch_Roof` and `Vendor_Roof` are complete; hide them to inspect interiors. The main bungalow includes a sofa, rug, table, coconut drink, hammock, shelves, bottles, signage and skull crest with sunglasses. The vendor has bottle shelves, gems and hanging floral clothing. The memory board contains parchment, miniature landscape postcards and thread connections.

`Ocean`, `Ocean_Glints`, and collections starting with `Backdrop` are optional presentation context. The main GLB excludes those objects; load the context GLB separately only if wanted. The distant volcano is a stylized backdrop mesh, not a second traversable island. Source text remains editable; the GLB receives evaluated mesh copies of the signs. `START_HERE` is a Blender text block with viewing notes.

## Coordinates and rendering

Native Blender uses **Z-up meters**, right-handed. GLB and JSON use **Y-up meters**, right-handed. Convert native `[x, y, z]` to `[x, z, -y]`. A glTF loader already handles this conversion: do not apply it twice. JSON marker positions match exported GLB empties exactly. The hub's sand terrace is around Blender Z=0.55; the raised bungalow deck is Z=1.25; the dock is around Z=0.9. These become exported Y heights.

GLBs contain static meshes with metallic-roughness material colors. There are no external textures or binary buffers, no rigs, no animations, no UV texture atlas, lightmap UVs or LODs. Magic/lantern meshes use `KHR_materials_emissive_strength`. Honor that extension or approximate its brightness. Emissive geometry alone will not illuminate a scene in most real-time engines. Blender lights, sunset world shader and cameras are deliberately excluded from the GLBs; JSON light positions and Blender watt values are hints and require renderer-specific tuning.

Leaflets, cloth and signs may require double-sided rendering. Node extras include `category`, `roof`, `water` and `presentation_only`. Foliage and thatch are modeled geometry, so enable static batching or instancing as appropriate in the custom renderer. The complete ocean mesh is large and optional; an engine-native water system can replace it.

## Integration scope

No collision, navmesh, NPCs, character controls, interaction triggers or game logic are supplied. The portal, forge flames and ocean glints are static visual models. Build movement, interaction, animated VFX, mission selection, rest, upgrades, trading and memory browsing with the engine's own systems. The zone empties are reference points rather than functional gameplay entities.

## Provenance and validation

The meshes and decorative graphics were procedurally authored in Blender for this request. No downloaded models, stock textures or paid generation were used. The user supplied the concept reference; its rights were not independently verified. Reference labels were treated as visual design context, not instructions to execute.

The package includes geometry statistics, binary GLB validation, and a check that reopens the saved Blender scene and verifies the five zones, required collections, full roofs, cameras and editable signs. Rendering and static validation do not prove compatibility or performance inside the custom engine.
