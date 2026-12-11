import bpy,bmesh,json,math,hashlib,zipfile,sys
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'outputs'/'Soul_Cat'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'Soul_Cat.blend'))
parts=[o for o in bpy.data.objects if o.type=='MESH' and 'anatomical_region' in o];root=bpy.data.objects['SoulCat_Model_Root'];headroot=bpy.data.objects['Head_Assembly'];jaw=bpy.data.objects['Head_LowerJaw'];skull=bpy.data.objects['Head_SkullAndUpperJaw'];tongue=bpy.data.objects['Mouth_Tongue']
manifest=json.loads((OUT/'model_manifest.json').read_text());cleaned=[]
if not manifest.get('dental_refinement'):
    # Seat the rear upper teeth in the maxilla's underside, not on the cheek wall.
    for o in parts:
        if not o.name.startswith('Tooth_UpperPremolar'):continue
        number=int(o.name.split('Premolar')[1][0]);side=1 if o.name.endswith('.L') else -1
        for v in o.data.vertices:v.co+=Vector((-side*.012,-.059 if number==1 else -.065,-.020))
        o.data.update()
    manifest['dental_refinement']='Premolars seated beneath maxilla'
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
    bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();o=bpy.context.object;o.name='SoulCat_'+region.replace('.','_');o.data.name=o.name+'_Mesh'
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
bpy.ops.export_scene.gltf(filepath=str(OUT/'Soul_Cat.glb'),export_format='GLB',use_selection=True,export_skins=False,export_animations=False,export_extras=True)
for o in game.values():bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(exportcol)
manifest.update(source_meshes=len(parts),export_meshes=len(groups),source_triangles=source_triangles,export_triangles=export_triangles,dimensions_m=dims,bounds_m=[low,high],export_groups=names,closed_solids_checked=solid_count,degenerate_cleanup=cleaned)
(OUT/'model_manifest.json').write_text(json.dumps(manifest,indent=2))
bpy.ops.object.select_all(action='DESELECT');skull.select_set(True);bpy.context.view_layer.objects.active=skull;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Soul_Cat.blend'))
scene=bpy.context.scene;cam=scene.camera;scene.cycles.samples=40
for name,target,offset,scale,res in [
 ('Soul_Cat_ThreeQuarter',(0,.12,.73),(-5.5,-4.3,2.1),3.02,(1700,1150)),
 ('Soul_Cat_Front',(0,.12,.72),(0,-7,.55),2.55,(1500,1400)),
 ('Soul_Cat_Back',(0,.16,.72),(4.0,6,2.0),2.90,(1650,1150)),
 ('Soul_Cat_Side',(0,.18,.72),(-7,-.03,.55),2.88,(1700,1100)),
 ('Soul_Cat_Head_Detail',(0,-.68,.867),(-5.5,-4.3,1.3),.88,(1300,1300)),
]:
    if '--skip-renders' in sys.argv:continue
    target=Vector(target);cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;scene.render.resolution_x,scene.render.resolution_y=res;scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)

bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(OUT/'Soul_Cat.glb'))
imported=[o for o in bpy.data.objects if o.type=='MESH'];audit(imported)
assert len(imported)==len(groups) and triangle_count(imported)==export_triangles,(len(imported),len(groups),triangle_count(imported),export_triangles)
assert not any(o.type=='ARMATURE' for o in bpy.data.objects)
ilow,ihigh,idims=bounds(imported);assert max(abs(a-b) for a,b in zip(dims,idims))<1e-5
ih=bpy.data.objects[names['head']];ij=bpy.data.objects[names['jaw']];assert ij.parent==ih and len(ih.data.color_attributes)>0
jrest=ij.matrix_basis.copy();tip=max(ij.data.vertices,key=lambda v:v.co.length);p=ij.matrix_world@tip.co;hm=ih.matrix_world.copy();ij.matrix_basis=jrest@Matrix.Rotation(math.radians(15),4,'X');bpy.context.view_layer.update();assert (ij.matrix_world@tip.co-p).length>.04
assert max(abs(ih.matrix_world[i][j]-hm[i][j]) for i in range(4) for j in range(4))<1e-7
ij.matrix_basis=jrest;bpy.context.view_layer.update()
report={'asset':'Soul Cat','source_meshes':len(parts),'export_meshes':len(imported),'source_triangles':source_triangles,'export_triangles':export_triangles,'dimensions_m':dims,'armatures':0,'UV_meshes':len(imported),'degenerate_triangles':0,'closed_solids_checked':solid_count,'closed_solids_non_manifold_edges':0,'source_jaw_tongue_displacement_15_degrees_m':jaw_displacement,'source_and_export_jaw_motion_passed':True,'head_unchanged_by_jaw_rotation':True,'eye_vertex_colors_exported':True,'feet_on_ground':True,'external_textures':0,'clean_GLB_import_passed':True,'GLB_sha256':hashlib.sha256((OUT/'Soul_Cat.glb').read_bytes()).hexdigest()}
(OUT/'validation_report.json').write_text(json.dumps(report,indent=2))
readme=f'''SOUL CAT - BLENDER CHARACTER MODEL

Open Soul_Cat.blend in Blender 4.4 or newer. Included PNGs are actual model
renders; the supplied reference and full-resolution concept are included.

Low feline stalking stance, compact skull, recessed molten eyes, saber fangs,
pointed ears, six swept ivory dorsal spines, long thin hooked tail, four claws
per paw, and two fitted studded bone cuffs on each foreleg. Purple plum skin
has modeled branching orange/gold fissures. No external textures are required.

SOURCE: {len(parts)} separately named editable meshes, organized by anatomy.
This is an unrigged concept-pose model for Claude to rig. No armature, weights,
character animation, LODs or collision meshes are included.

JAW: Head_LowerJaw has its origin at the rear hinge. Tongue, lining and lower
teeth follow it. Rotate LOCAL X +15 degrees to open farther; Alt+R restores
the rest pose. Head_Assembly moves the full head and jaw. SoulCat_Model_Root
moves the full model. Other anatomical pivot coordinates are in the manifest.

EXPORT: Soul_Cat.glb has {len(imported)} logical mesh groups: torso/spines,
head, separate movable jaw, tail, upper/lower forelegs, forepaws, thighs,
lower hindlegs and hindpaws. UVs, materials and eye vertex colors are embedded.
Fissure surfaces follow the corresponding anatomical mesh; bind them to the
same skeleton regions during rigging. The source preserves finer components.

SCALE: meters, Blender Z up, front -Y, feet at Z=0. Width {dims[0]:.3f} m,
depth {dims[1]:.3f} m, height {dims[2]:.3f} m. Standard glTF coordinate conversion
is applied by the exporter.

GEOMETRY: {source_triangles:,} source triangles, {export_triangles:,} export triangles.
Every mesh has UVs. Closed solids are manifold and outward facing. Forehead
crest and fitted emissive cracks are intentional open surface details.
Validation includes fresh GLB import, counts, dimensions, UVs, eye colors,
ground alignment, and independent source/export jaw motion. See the report.

This is the detailed asset; final game skeleton, deformation weights, LODs,
collision and engine performance tuning remain downstream production work.
'''
(OUT/'README.txt').write_text(readme,encoding='utf-8')
archive=ROOT/'outputs'/'Soul_Cat_Complete.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.suffix!='.blend1':z.write(p,'Soul_Cat/'+p.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print('SOUL_GOBLIN_VALIDATED',json.dumps(report),flush=True)
print('SOUL_GOBLIN_PACKAGE_COMPLETE',str(archive),flush=True)
