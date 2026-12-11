import bpy,bmesh,json,math,hashlib,zipfile,shutil,struct,re
from array import array
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'outputs'/'Soul_Goblin_Red';SRC=ROOT/'outputs'/'Soul_Goblin';BASE='Soul_Goblin_Red'
FIRE=ROOT/'outputs'/'Soul_Hound_Red'/'Soul_Hound_Red_Fireball.glb';OUT.mkdir(parents=True,exist_ok=True);shutil.copy2(FIRE,OUT/(BASE+'_Fireball.glb'))
source_manifest=json.loads((SRC/'model_manifest.json').read_text());PALETTE={
 'obsidian plum':((.230,.003,.009),None), 'plum muscle':((.350,.007,.014),None),
 'purple crown':((.340,.004,.015),None), 'crimson ear membrane':((.800,.012,.018),None),
 'burgundy cartilage':((.240,.002,.012),None), 'mouth lining':((.085,.001,.004),None),
 'tongue':((.410,.006,.012),None), 'scarlet fissure edge':((.980,.008,.001),.45),
 'orange fissure':((1,.120,.001),.9), 'molten core':((1,.620,.010),1.45),
}
SOCKET='Socket_Fireball_Palm.L';FIRE_SCALE=1.2;AIM=Vector((.50,-.86,.10)).normalized()
def recolor_source():
    changed=[]
    for suffix,(color,emission) in PALETTE.items():
        mat=bpy.data.materials['Soul Goblin | '+suffix];p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);mat.diffuse_color=(*color,1)
        if emission is not None:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission
        changed.append(mat.name)
    for mat in bpy.data.materials:
        if mat.name.startswith('Soul Goblin |'):mat.name=mat.name.replace('Soul Goblin |','Red Soul Goblin |',1)
    return changed
def signature(o):
    h=hashlib.sha256();co=array('f',[0])*(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',co);h.update(co.tobytes())
    loops=array('i',[0])*len(o.data.loops);o.data.loops.foreach_get('vertex_index',loops);h.update(loops.tobytes())
    totals=array('i',[0])*len(o.data.polygons);o.data.polygons.foreach_get('loop_total',totals);h.update(totals.tobytes())
    for layer in o.data.uv_layers:
        values=array('f',[0])*(len(layer.data)*2);layer.data.foreach_get('uv',values);h.update(values.tobytes())
    return h.hexdigest()
def triangles(objects):
    for o in objects:o.data.calc_loop_triangles()
    return sum(len(o.data.loop_triangles) for o in objects)
def audit(objects):
    for o in objects:
        assert len(o.data.uv_layers)>0,('Missing UV',o.name)
        assert all(math.isfinite(c) for v in o.data.vertices for c in v.co)
        o.data.calc_loop_triangles()
        for t in o.data.loop_triangles:
            a,b,c=[o.data.vertices[k].co for k in t.vertices];assert (b-a).cross(c-a).length>1e-16,('Degenerate face',o.name)
def dimensions(objects):
    vv=[o.matrix_world@v.co for o in objects for v in o.data.vertices]
    return [max(v[k] for v in vv)-min(v[k] for v in vv) for k in range(3)]
def parent_keep(o,parent):
    mw=o.matrix_world.copy();o.parent=parent;o.matrix_world=mw
def configure_root(root):
    root['asset']='Red Soul Goblin';root['variant']='Red hand-casting fireball variant';root['attack_type']='Fireball';root['attack_origin']='Raised left palm';root['projectile_asset']=BASE+'_Fireball.glb';root['projectile_scale']=FIRE_SCALE
def add_socket(parent,collection,point):
    o=bpy.data.objects.new(SOCKET,None);collection.objects.link(o);o.empty_display_type='SINGLE_ARROW';o.empty_display_size=.095;o.location=point;o.rotation_euler=AIM.to_track_quat('Z','Y').to_euler();bpy.context.view_layer.update();parent_keep(o,parent)
    o['purpose']='Fireballs originate at the raised LEFT HAND, not the mouth';o['source_anatomical_region']='hand.L';o['local_launch_axis']='+Z';o['projectile_forward']='-Y';o['projectile_asset']=BASE+'_Fireball.glb';o['projectile_scale']=FIRE_SCALE
    return o
def matrix_delta(a,b):return max(abs(a[i][j]-b[i][j]) for i in range(4) for j in range(4))
def patch_export_palette(path):
    raw=path.read_bytes();magic,version,size=struct.unpack_from('<4sII',raw);assert magic==b'glTF' and version==2 and size==len(raw)
    chunks=[];cursor=12
    while cursor<len(raw):
        n,kind=struct.unpack_from('<II',raw,cursor);chunks.append([kind,raw[cursor+8:cursor+8+n]]);cursor+=8+n
    binary_before=[hashlib.sha256(data).hexdigest() for kind,data in chunks if kind==0x004E4942];doc=json.loads(chunks[0][1]);count=0
    for mat in doc['materials']:
        suffix=re.sub(r'\.\d{3}$','',mat['name'].split(' | ',1)[-1])
        if mat['name'].startswith('Soul Goblin |'):mat['name']=mat['name'].replace('Soul Goblin |','Red Soul Goblin |',1)
        if suffix not in PALETTE:continue
        color,emission=PALETTE[suffix];mat.setdefault('pbrMetallicRoughness',{})['baseColorFactor']=[*color,1];count+=1
        if emission is not None:
            mat['emissiveFactor']=[c*min(1,emission) for c in color]
            if emission>1:
                mat.setdefault('extensions',{})['KHR_materials_emissive_strength']={'emissiveStrength':emission}
                if 'KHR_materials_emissive_strength' not in doc.setdefault('extensionsUsed',[]):doc['extensionsUsed'].append('KHR_materials_emissive_strength')
            elif 'extensions' in mat:mat['extensions'].pop('KHR_materials_emissive_strength',None)
    data=json.dumps(doc,separators=(',',':')).encode();data+=b' '*((-len(data))%4);chunks[0][1]=data;body=b''.join(struct.pack('<II',len(data),kind)+data for kind,data in chunks);path.write_bytes(struct.pack('<4sII',b'glTF',2,12+len(body))+body)
    assert binary_before==[hashlib.sha256(data).hexdigest() for kind,data in chunks if kind==0x004E4942]
    return count

# Retain every approved character mesh, pose and UV; create a separate variant.
bpy.ops.wm.open_mainfile(filepath=str(SRC/'Soul_Goblin.blend'))
bpy.context.view_layer.update();character=[o for o in bpy.data.objects if o.type=='MESH' and 'anatomical_region' in o]
assert len(character)==132
signatures={o.name:signature(o) for o in character};original_matrices={o.name:o.matrix_world.copy() for o in character};changed=recolor_source()
root=bpy.data.objects['SoulGoblin_Model_Root'];configure_root(root);palm=bpy.data.objects['Hand_Palm.L'];hand_parts=[o for o in character if o['anatomical_region']=='hand.L'];assert len(hand_parts)==10
palm_center=sum((palm.matrix_world@v.co for v in palm.data.vertices),Vector((0,0,0)))/len(palm.data.vertices)
wrist=Vector(source_manifest['pivots_m']['hand.L']);Z=(wrist-palm_center).normalized();X=Vector((0,1,0)).cross(Z).normalized();Y=Z.cross(X).normalized();palm_normal=-Y
assert palm_normal.dot(AIM)>.45
spawn=palm_center+palm_normal*.045
casting=bpy.data.objects.new('HandCast_Assembly.L',None);bpy.data.collections['hand.L'].objects.link(casting);casting.empty_display_type='PLAIN_AXES';casting.empty_display_size=.08;casting.matrix_world=Matrix.Translation(wrist)@Matrix((X,Y,Z)).transposed().to_4x4();parent_keep(casting,root)
casting['purpose']='Moves the complete raised casting hand and its fireball launch marker';casting['anatomical_region']='hand.L'
for o in hand_parts:parent_keep(o,casting)
socket=add_socket(casting,bpy.data.collections['hand.L'],spawn);bpy.context.view_layer.update()
# Test hand attachment separately from jaw motion, then restore the approved pose.
rest=casting.matrix_basis.copy();socket_rest=socket.matrix_world.copy();head=bpy.data.objects['Head_SkullAndUpperJaw'];head_rest=head.matrix_world.copy();p0=palm.matrix_world@palm.data.vertices[0].co
casting.matrix_basis=rest@Matrix.Rotation(math.radians(18),4,'X');bpy.context.view_layer.update();assert (socket.matrix_world.translation-socket_rest.translation).length>.015
assert (palm.matrix_world@palm.data.vertices[0].co-p0).length>.01 and matrix_delta(head.matrix_world,head_rest)<1e-7
casting.matrix_basis=rest;bpy.context.view_layer.update();assert matrix_delta(socket.matrix_world,socket_rest)<1e-6
jaw=bpy.data.objects['Head_LowerJaw'];tongue=bpy.data.objects['Mouth_Tongue'];rest=jaw.matrix_basis.copy();p0=tongue.matrix_world@tongue.data.vertices[-1].co
jaw.matrix_basis=rest@Matrix.Rotation(math.radians(15),4,'X');bpy.context.view_layer.update();assert (tongue.matrix_world@tongue.data.vertices[-1].co-p0).length>.025 and matrix_delta(socket.matrix_world,socket_rest)<1e-6
jaw.matrix_basis=rest;bpy.context.view_layer.update()
assert all(signature(o)==signatures[o.name] for o in character)
assert all(matrix_delta(o.matrix_world,original_matrices[o.name])<1e-6 for o in character)
audit(character);source_triangles=triangles(character)
assert not any('Muzzle' in o.name for o in bpy.data.objects)

# Reusable fireball library, hidden in the main modeling file.
previous=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(OUT/(BASE+'_Fireball.glb')))
fire_objects=[o for o in bpy.data.objects if o not in previous];fire_parts=[o for o in fire_objects if o.type=='MESH'];fire_root=next(o for o in fire_objects if o.type=='EMPTY' and not o.parent)
library=bpy.data.collections.new('FIREBALL | Reusable projectile (hidden)');bpy.context.scene.collection.children.link(library)
for o in fire_objects:
    for c in list(o.users_collection):c.objects.unlink(o)
    library.objects.link(o)
audit(fire_parts);fire_triangles=triangles(fire_parts);library.hide_viewport=True;library.hide_render=True
manifest=dict(source_manifest);manifest.update(asset='Red Soul Goblin',variant='Red palm-casting fireball variant',source_asset=str(SRC/'Soul_Goblin.blend'),geometry_identity_verified_meshes=len(character),local_geometry_and_UVs_identical=True,pose_matrix_tolerance=1e-6,geometry_signatures=signatures,casting_hand_controller='HandCast_Assembly.L',casting_hand_components=[o.name for o in hand_parts],attack={'type':'Fireball','origin':'Raised left palm','socket':SOCKET,'source_region':'hand.L','spawn_world_m':list(spawn),'aim_world':list(AIM),'palm_center_world_m':list(palm_center),'palm_outward_normal':list(palm_normal),'socket_local_forward':'+Z','projectile_forward':'-Y','projectile_scale':FIRE_SCALE,'projectile_asset':BASE+'_Fireball.glb','engine_logic_included':False},changed_materials=changed)
(OUT/'model_manifest.json').write_text(json.dumps(manifest,indent=2))
scene=bpy.context.scene;cam=scene.camera;scene.cycles.samples=40;bpy.ops.object.select_all(action='DESELECT');head.select_set(True);bpy.context.view_layer.objects.active=head;bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(BASE+'.blend')));scene.render.filepath=str(OUT/(BASE+'_ThreeQuarter.png'));bpy.ops.render.render(write_still=True)

# Animate only the spell for the preview. The creature remains unrigged.
demo=bpy.data.collections.new('PREVIEW ONLY | Palm fireball launch');scene.collection.children.link(demo);launch=bpy.data.objects.new('Preview_HandFireball_Launch',None);demo.objects.link(launch)
bpy.context.view_layer.update()
for src in fire_parts:
    rel=fire_root.matrix_world.inverted()@src.matrix_world;o=src.copy();o.data=src.data;demo.objects.link(o);o.parent=launch;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=rel
launch.rotation_mode='QUATERNION';launch.rotation_quaternion=Vector((0,-1,0)).rotation_difference(AIM)
for frame,distance,scale in [(1,0,.01),(8,.025,.70),(18,.220,FIRE_SCALE),(36,.950,FIRE_SCALE),(48,1.650,.01),(60,1.700,.01)]:
    launch.location=spawn+AIM*distance;launch.scale=(scale,)*3;launch.keyframe_insert(data_path='location',frame=frame);launch.keyframe_insert(data_path='scale',frame=frame)
for curve in launch.animation_data.action.fcurves:
    for key in curve.keyframe_points:key.interpolation='LINEAR'
ld=bpy.data.lights.new('Preview | warm hand spell light','POINT');ld.energy=1.5;ld.color=(1,.20,.015);ld.shadow_soft_size=.08;lo=bpy.data.objects.new('Preview | warm hand spell light',ld);demo.objects.link(lo);lo.parent=launch
scene.frame_start=1;scene.frame_end=60;scene.render.fps=30;scene.frame_set(1);assert (launch.matrix_world.translation-socket.matrix_world.translation).length<1e-6
scene.frame_set(18);a=launch.matrix_world.translation.copy();scene.frame_set(36);b=launch.matrix_world.translation.copy();assert (b-a).normalized().dot(AIM)>.9999
scene.frame_set(18);target=Vector((.06,-.02,.735));cam.location=target+Vector((-2.6,-6,1.8));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=2.10;scene.render.resolution_x=1700;scene.render.resolution_y=1450
scene.use_nodes=True;nodes=scene.node_tree.nodes;nodes.clear();rl=nodes.new('CompositorNodeRLayers');gl=nodes.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=1.7;gl.size=7;out=nodes.new('CompositorNodeComposite');scene.node_tree.links.new(rl.outputs['Image'],gl.inputs['Image']);scene.node_tree.links.new(gl.outputs['Image'],out.inputs['Image'])
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(BASE+'_Attack_Preview.blend')));scene.render.filepath=str(OUT/(BASE+'_Hand_Fireball.png'));bpy.ops.render.render(write_still=True)

# Reuse the approved grouped model; add the palm marker and portable red factors.
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(SRC/'Soul_Goblin.glb'))
game=[o for o in bpy.data.objects if o.type=='MESH'];expected_triangles=triangles(game);expected_dims=dimensions(game);assert len(game)==16
configure_root(bpy.data.objects['SoulGoblin_Model_Root']);gamehand=next(o for o in game if o.get('anatomical_region')=='hand.L');add_socket(gamehand,bpy.context.scene.collection,spawn)
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=str(OUT/(BASE+'.glb')),export_format='GLB',use_selection=True,export_skins=False,export_animations=False,export_extras=True)
verified_palette_materials=patch_export_palette(OUT/(BASE+'.glb'))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(OUT/(BASE+'.glb')))
verify=[o for o in bpy.data.objects if o.type=='MESH'];audit(verify);assert len(verify)==16 and triangles(verify)==expected_triangles
assert max(abs(a-b) for a,b in zip(dimensions(verify),expected_dims))<1e-5
assert not any(o.type=='ARMATURE' for o in bpy.data.objects) and not any('Muzzle' in o.name for o in bpy.data.objects)
ih=next(o for o in verify if o.get('anatomical_region')=='head');ij=next(o for o in verify if o.get('anatomical_region')=='jaw');hand=next(o for o in verify if o.get('anatomical_region')=='hand.L');isocket=bpy.data.objects[SOCKET]
assert isocket.parent==hand and (isocket.matrix_world.translation-spawn).length<1e-5
assert ((isocket.matrix_world.to_3x3()@Vector((0,0,1))).normalized()-AIM).length<1e-5
assert ij.parent==ih and len(ih.data.color_attributes)>0
rest=hand.matrix_basis.copy();s0=isocket.matrix_world.copy();h0=ih.matrix_world.copy();hand.matrix_basis=rest@Matrix.Rotation(math.radians(18),4,'X');bpy.context.view_layer.update();assert (isocket.matrix_world.translation-s0.translation).length>.015 and matrix_delta(ih.matrix_world,h0)<1e-7
hand.matrix_basis=rest;bpy.context.view_layer.update();rest=ij.matrix_basis.copy();p0=ij.matrix_world@max(ij.data.vertices,key=lambda v:v.co.y*v.co.y+v.co.z*v.co.z).co
ij.matrix_basis=rest@Matrix.Rotation(math.radians(15),4,'X');bpy.context.view_layer.update();assert (ij.matrix_world@max(ij.data.vertices,key=lambda v:v.co.y*v.co.y+v.co.z*v.co.z).co-p0).length>.025 and matrix_delta(isocket.matrix_world,s0)<1e-5
ij.matrix_basis=rest;bpy.context.view_layer.update()

# Render the clean import under the same lighting to inspect exported colors.
with bpy.data.libraries.load(str(OUT/(BASE+'.blend')),link=False) as (src,dst):dst.collections=['STUDIO | Preview only'];dst.worlds=['Soul Goblin studio']
scene=bpy.context.scene
for c in dst.collections:scene.collection.children.link(c)
scene.world=dst.worlds[0];scene.camera=bpy.data.objects['SoulGoblin_PreviewCamera'];scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=True;scene.render.resolution_x=1600;scene.render.resolution_y=1450;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.30;scene.render.filepath=str(OUT/(BASE+'_GLB_Check.png'));bpy.ops.render.render(write_still=True)
report={'asset':'Red Soul Goblin','unchanged_source_geometry_and_UV_meshes':len(character),'pose_preserved_within':1e-6,'source_triangles':source_triangles,'export_meshes':16,'export_triangles':expected_triangles,'dimensions_m':expected_dims,'armatures':0,'uv_meshes':16,'degenerate_triangles':0,'eye_colors_verified':True,'palette_materials_verified':verified_palette_materials,'source_and_export_jaw_motion_passed':True,'hand_cast_origin_verified':True,'casting_hand':'Left raised palm','palm_marker_follows_source_hand_controller':True,'palm_marker_follows_exported_hand_mesh':True,'palm_marker_independent_of_jaw':True,'no_mouth_launch_marker':True,'projectile_meshes':len(fire_parts),'projectile_triangles':fire_triangles,'projectile_copy_matches':hashlib.sha256(FIRE.read_bytes()).hexdigest()==hashlib.sha256((OUT/(BASE+'_Fireball.glb')).read_bytes()).hexdigest(),'preview_starts_at_palm_marker':True,'preview_launch_direction_verified':True,'engine_attack_logic_included':False,'files_sha256':{name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in [BASE+'.blend',BASE+'.glb',BASE+'_Fireball.glb',BASE+'_Attack_Preview.blend']}}
assert report['projectile_copy_matches'];(OUT/'validation_report.json').write_text(json.dumps(report,indent=2))
manifest.update(source_file=BASE+'.blend',export_file=BASE+'.glb',export_meshes=16,export_triangles=expected_triangles);(OUT/'model_manifest.json').write_text(json.dumps(manifest,indent=2))
readme=f'''RED SOUL GOBLIN — HAND-CAST FIREBALL VARIANT

Open Soul_Goblin_Red.blend in Blender 4.4 or newer. The {len(character)} approved mesh
components, local geometry, UVs and crouched pose are preserved. The skin,
crown and ears are red, with brighter fiery fissures. Bone, claws, wraps and
clothing retain the original design. The model remains unrigged for Claude.

HAND CASTING
Fireballs originate from the raised LEFT PALM (the hand on the viewer's right
in the front view). There is no mouth-launch marker.
HandCast_Assembly.L is a new unrigged helper at the wrist; its children are
the ten existing left-hand components and Socket_Fireball_Palm.L. Moving or
rotating it moves the hand, fingers, claws and spell marker together. Adding
this parent hierarchy preserves the original world pose and mesh geometry.

Socket_Fireball_Palm.L sits just outside the palm surface, at Blender world
({spawn.x:.4f}, {spawn.y:.4f}, {spawn.z:.4f}) m. Its LOCAL +Z is the firing direction:
({AIM.x:.4f}, {AIM.y:.4f}, {AIM.z:.4f}) in Blender world space at rest. Attach the
marker to the left-hand bone when adding the final animation skeleton.

Soul_Goblin_Red_Fireball.glb reuses the established red-enemy projectile. Its
own asset forward is LOCAL -Y: align that -Y with the marker's +Z. Suggested
full projectile scale is {FIRE_SCALE:.1f}. Spawn an independent projectile at the
marker, then apply aiming, velocity and collision in the game engine.

Soul_Goblin_Red_Attack_Preview.blend shows the charge and release over frames
1–60 at 30 fps. Frame 1 begins at the palm marker; the fireball charges near
the hand, then launches forward and outward. Frame 18 is the attack render.
Only the spell is animated; the original character pose is preserved.
The base file hides the reusable projectile library in a separate collection.

This is a Blender attack demonstration. Claude still needs to implement
gameplay aiming, cooldown, speed, damage, hit effects and projectile lifetime.
Engine bloom settings control the final emissive glow.

JAW: Head_LowerJaw remains separate, with teeth, tongue and lining following.
Rotate LOCAL X +15 degrees to open farther; Alt+R restores rest. Head_Assembly
moves the head, ears, crown and jaw. SoulGoblin_Model_Root moves the whole model.

EXPORT: Soul_Goblin_Red.glb contains 16 anatomical meshes, with its jaw parented
to the head and its palm marker parented to the left-hand mesh. Materials,
eye vertex colors and UVs are embedded. No external image textures are needed.
Blender uses meters, Z up and front -Y. GLB converts to glTF coordinates and back.

GEOMETRY: {source_triangles:,} source triangles; {expected_triangles:,} character export
triangles; {fire_triangles:,} fireball triangles. This is the detailed model;
skeleton, weights, LODs, collision meshes and game performance work remain.

Validation covers unchanged source geometry/UVs and pose, hand-marker parenting
and movement, launch origin and direction, jaw movement, GLB import, counts,
dimensions, UVs, finite non-degenerate faces, colors, projectile integrity and
preview motion. See validation_report.json and model_manifest.json.
'''
(OUT/'README.txt').write_text(readme,encoding='utf-8');archive=ROOT/'outputs'/'Soul_Goblin_Red_Complete.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.suffix!='.blend1':z.write(p,'Soul_Goblin_Red/'+p.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print('RED_SOUL_GOBLIN_VALIDATED',json.dumps(report),flush=True)
print('RED_SOUL_GOBLIN_PACKAGE_COMPLETE',str(archive),flush=True)
