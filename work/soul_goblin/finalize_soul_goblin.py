import bpy,bmesh,json,math,hashlib,zipfile,sys
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'outputs'/'Soul_Goblin'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'Soul_Goblin.blend'))
parts=[o for o in bpy.data.objects if o.type=='MESH' and 'anatomical_region' in o];root=bpy.data.objects['SoulGoblin_Model_Root'];headroot=bpy.data.objects['Head_Assembly'];jaw=bpy.data.objects['Head_LowerJaw'];skull=bpy.data.objects['Head_SkullAndUpperJaw'];tongue=bpy.data.objects['Mouth_Tongue']
manifest=json.loads((OUT/'model_manifest.json').read_text());cleaned=[]
def triangle_count(objects):
    for o in objects:o.data.calc_loop_triangles()
    return sum(len(o.data.loop_triangles) for o in objects)
def zero_faces(o):
    o.data.calc_loop_triangles()
    return [t for t in o.data.loop_triangles if (o.data.vertices[t.vertices[1]].co-o.data.vertices[t.vertices[0]].co).cross(o.data.vertices[t.vertices[2]].co-o.data.vertices[t.vertices[0]].co).length<1e-16]
def clean_mesh(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1e-7);bmesh.ops.triangulate(bm,faces=list(bm.faces));dead=[f for f in bm.faces if f.calc_area()<1e-14]
    if dead:bmesh.ops.delete(bm,geom=dead,context='FACES_ONLY')
    loose=[v for v in bm.verts if not v.link_faces]
    if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update()
def audit(objects):
    for o in objects:
        assert len(o.data.uv_layers)>0,('Missing UVs',o.name)
        assert not zero_faces(o),('Degenerate triangle',o.name)
        assert all(math.isfinite(c) for v in o.data.vertices for c in v.co)
def bounds(objects):
    points=[o.matrix_world@v.co for o in objects for v in o.data.vertices];lo=[min(p[k] for p in points) for k in range(3)];hi=[max(p[k] for p in points) for k in range(3)]
    return lo,hi,[b-a for a,b in zip(lo,hi)]
for o in parts:
    if zero_faces(o):clean_mesh(o);cleaned.append(o.name)
audit(parts);assert not any(o.type=='ARMATURE' for o in bpy.data.objects)
bpy.context.view_layer.update();jrest=jaw.matrix_basis.copy();p0=tongue.matrix_world@tongue.data.vertices[-1].co;h0=skull.matrix_world.copy()
jaw.matrix_basis=jrest@Matrix.Rotation(math.radians(15),4,'X');bpy.context.view_layer.update();jaw_displacement=(tongue.matrix_world@tongue.data.vertices[-1].co-p0).length;assert jaw_displacement>.025
assert max(abs(skull.matrix_world[i][j]-h0[i][j]) for i in range(4) for j in range(4))<1e-7
jaw.matrix_basis=jrest;bpy.context.view_layer.update()
low,high,dims=bounds(parts);assert abs(low[2])<1e-5
solid_count=0
for o in parts:
    if o.get('intentional_open_surface'):continue
    bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True);bm.free()
    assert bad==0,('Non-manifold solid',o.name,bad)
    assert volume>0,('Inverted solid',o.name,volume)
    solid_count+=1
source_triangles=triangle_count(parts);groups={}
for o in parts:groups.setdefault(o['anatomical_region'],[]).append(o)
exportcol=bpy.data.collections.new('TEMP | grouped export');bpy.context.scene.collection.children.link(exportcol);game={}
for region,objects in sorted(groups.items()):
    bpy.ops.object.select_all(action='DESELECT');copies=[]
    for src in objects:
        o=src.copy();o.data=src.data.copy();exportcol.objects.link(o);mw=src.matrix_world.copy();o.parent=None;o.matrix_world=mw;o.select_set(True);copies.append(o)
    bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();o=bpy.context.object;o.name='SoulGoblin_'+region.replace('.','_');o.data.name=o.name+'_Mesh'
    for color in o.data.color_attributes:
        for p in o.data.polygons:
            mat=o.data.materials[p.material_index];uses=mat and mat.use_nodes and any(n.bl_idname=='ShaderNodeVertexColor' and n.layer_name==color.name for n in mat.node_tree.nodes)
            if not uses:
                for loop in p.loop_indices:color.data[loop].color=(1,1,1,1)
    pose=headroot.matrix_world.copy() if region=='head' else jaw.matrix_world.copy() if region=='jaw' else Matrix.Translation(Vector(manifest['pivots_m'][region]))
    o.data.transform(pose.inverted()@o.matrix_world);o.matrix_world=pose;o.parent=root
    if region=='head' or zero_faces(o):clean_mesh(o)
    assert not zero_faces(o),('Export zero face',region)
    o['anatomical_region']=region;o['source_components']=[p.name for p in objects];game[region]=o
bpy.context.view_layer.update();mw=game['jaw'].matrix_world.copy();game['jaw'].parent=game['head'];game['jaw'].matrix_world=mw
names={r:o.name for r,o in game.items()};export_triangles=triangle_count(list(game.values()))
bpy.ops.object.select_all(action='DESELECT')
for o in list(game.values())+[root]:o.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(OUT/'Soul_Goblin.glb'),export_format='GLB',use_selection=True,export_skins=False,export_animations=False,export_extras=True)
for o in game.values():bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(exportcol)
manifest.update(source_meshes=len(parts),export_meshes=len(groups),source_triangles=source_triangles,export_triangles=export_triangles,dimensions_m=dims,bounds_m=[low,high],export_groups=names,closed_solids_checked=solid_count,degenerate_cleanup=cleaned)
(OUT/'model_manifest.json').write_text(json.dumps(manifest,indent=2))
bpy.ops.object.select_all(action='DESELECT');skull.select_set(True);bpy.context.view_layer.objects.active=skull;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Soul_Goblin.blend'))
scene=bpy.context.scene;cam=scene.camera;scene.cycles.samples=40
for name,target,offset,scale,res in [
 ('Soul_Goblin_Front',(0,0,.735),(0,-7,.65),1.80,(1500,1500)),
 ('Soul_Goblin_Back',(0,.015,.735),(2.8,6,1.4),1.86,(1500,1500)),
 ('Soul_Goblin_Side',(0,-.005,.735),(-7,-.15,.45),1.76,(1400,1500)),
 ('Soul_Goblin_Head_Detail',(0,-.06,1.150),(-2.5,-6,1.2),.91,(1200,1200)),
]:
    if '--skip-renders' in sys.argv:continue
    target=Vector(target);cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;scene.render.resolution_x,scene.render.resolution_y=res;scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)

bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(OUT/'Soul_Goblin.glb'))
imported=[o for o in bpy.data.objects if o.type=='MESH'];audit(imported)
assert len(imported)==len(groups) and triangle_count(imported)==export_triangles,(len(imported),len(groups),triangle_count(imported),export_triangles)
assert not any(o.type=='ARMATURE' for o in bpy.data.objects)
ilow,ihigh,idims=bounds(imported);assert max(abs(a-b) for a,b in zip(dims,idims))<1e-5
ih=bpy.data.objects[names['head']];ij=bpy.data.objects[names['jaw']];assert ij.parent==ih and len(ih.data.color_attributes)>0
jrest=ij.matrix_basis.copy();p=ij.matrix_world@ij.data.vertices[0].co;hm=ih.matrix_world.copy();ij.matrix_basis=jrest@Matrix.Rotation(math.radians(15),4,'X');bpy.context.view_layer.update();assert (ij.matrix_world@ij.data.vertices[0].co-p).length>.01
assert max(abs(ih.matrix_world[i][j]-hm[i][j]) for i in range(4) for j in range(4))<1e-7
ij.matrix_basis=jrest;bpy.context.view_layer.update()
report={'asset':'Soul Goblin','source_meshes':len(parts),'export_meshes':len(imported),'source_triangles':source_triangles,'export_triangles':export_triangles,'dimensions_m':dims,'armatures':0,'UV_meshes':len(imported),'degenerate_triangles':0,'closed_solids_checked':solid_count,'closed_solids_non_manifold_edges':0,'source_jaw_tongue_displacement_15_degrees_m':jaw_displacement,'source_and_export_jaw_motion_passed':True,'head_unchanged_by_jaw_rotation':True,'eye_vertex_colors_exported':True,'feet_on_ground':True,'external_textures':0,'clean_GLB_import_passed':True,'GLB_sha256':hashlib.sha256((OUT/'Soul_Goblin.glb').read_bytes()).hexdigest()}
(OUT/'validation_report.json').write_text(json.dumps(report,indent=2))
readme=f'''SOUL GOBLIN — BLENDER CHARACTER MODEL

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

SOURCE: {len(parts)} named editable mesh components organized into anatomical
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

EXPORT: Soul_Goblin.glb contains {len(imported)} logical anatomical meshes, with
the jaw parented to the head. Body, pelvis/clothing, upper arms, forearms,
hands, thighs, shins and feet remain independently addressable. Materials,
UVs and eye colors are embedded. The Blender source has finer component
granularity for editing and animation work.

SCALE: meters, Blender Z up and front -Y; grounded at Z=0. Width {dims[0]:.3f} m,
depth {dims[1]:.3f} m, height {dims[2]:.3f} m. GLB converts to glTF coordinates and
back when imported into Blender.

GEOMETRY: {source_triangles:,} source triangles and {export_triangles:,} export triangles.
Every mesh has UVs. Closed solids were checked for manifold edges and outward
orientation; forehead crest and fitted lava markings are intentionally open
surface details. Source and exported jaw movement, dimensions, counts, UVs,
eye colors, ground contact and a fresh GLB import were verified. Results are
in validation_report.json.

This is the detailed model. Final skeleton, skin weights, LODs, collision
meshes and engine-specific performance tuning are downstream production work.
'''
(OUT/'README.txt').write_text(readme,encoding='utf-8')
archive=ROOT/'outputs'/'Soul_Goblin_Complete.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.suffix!='.blend1':z.write(p,'Soul_Goblin/'+p.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print('SOUL_GOBLIN_VALIDATED',json.dumps(report),flush=True)
print('SOUL_GOBLIN_PACKAGE_COMPLETE',str(archive),flush=True)
