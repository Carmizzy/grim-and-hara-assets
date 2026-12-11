import bpy,bmesh,json,math,hashlib,zipfile,shutil,struct
from array import array
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'outputs'/'Soul_Hound_Red'
OLD=Path('C:/Users/pwkmi/Documents/Codex/2026-11-19/referenced-chatgpt-conversation-this-is-an/outputs')
SRC=OLD/'Soul_Hound';FIRE=OLD/'Soul_Bat_Red'/'Soul_Bat_Red_Fireball.glb'
BASE='Soul_Hound_Red';OUT.mkdir(parents=True,exist_ok=True)
shutil.copy2(FIRE,OUT/(BASE+'_Fireball.glb'))
source_manifest=json.loads((SRC/'model_manifest.json').read_text())
ground=source_manifest['floor_alignment_shift_m'];MUZZLE=Vector((0,-1.020,.876-ground));FIRE_SCALE=1.5

def recolor_scene():
    palette={
      'obsidian plum':((.240,.004,.008),None),
      'plum muscle':((.355,.006,.012),None),
      'crimson plum crown':((.215,.003,.008),None),
      'inner mouth':((.095,.001,.004),None),
      'tongue':((.425,.006,.012),None),
      'scarlet fissure edge':((.98,.008,.001),.45),
      'orange fissure':((1,.100,.001),.90),
      'molten fissure core':((1,.620,.010),1.45),
    }
    changed=[]
    for suffix,(color,emission) in palette.items():
        mat=bpy.data.materials.get('Soul Hound | '+suffix);assert mat is not None,suffix
        p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);mat.diffuse_color=(*color,1)
        if emission is not None:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission
        changed.append(mat.name)
    for mat in bpy.data.materials:
        if mat.name.startswith('Soul Hound |'):mat.name=mat.name.replace('Soul Hound |','Red Soul Hound |',1)
    root=bpy.data.objects.get('SoulHound_Model_Root')
    root['asset']='Red Soul Hound';root['variant']='Red fireball variant';root['attack_type']='Fireball';root['projectile_asset']=BASE+'_Fireball.glb';root['projectile_scale']=FIRE_SCALE
    return changed
def signature(o):
    h=hashlib.sha256();v=array('f',[0])*(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);h.update(v.tobytes())
    loops=array('i',[0])*len(o.data.loops);o.data.loops.foreach_get('vertex_index',loops);h.update(loops.tobytes())
    totals=array('i',[0])*len(o.data.polygons);o.data.polygons.foreach_get('loop_total',totals);h.update(totals.tobytes())
    for uv in o.data.uv_layers:
        values=array('f',[0])*(len(uv.data)*2);uv.data.foreach_get('uv',values);h.update(values.tobytes())
    h.update(json.dumps([[round(x,6) for x in row] for row in o.matrix_world]).encode());h.update((o.parent.name if o.parent else '').encode())
    return h.hexdigest()
def triangles(objects):
    for o in objects:o.data.calc_loop_triangles()
    return sum(len(o.data.loop_triangles) for o in objects)
def audit(objects):
    for o in objects:
        assert len(o.data.uv_layers)>0,('Missing UV',o.name)
        o.data.calc_loop_triangles()
        assert all(math.isfinite(c) for v in o.data.vertices for c in v.co)
        for t in o.data.loop_triangles:
            a,b,c=[o.data.vertices[i].co for i in t.vertices];assert (b-a).cross(c-a).length>1e-16,('Zero area',o.name)
def dimensions(objects):
    points=[o.matrix_world@v.co for o in objects for v in o.data.vertices]
    return [max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)]
def parent_keep(o,parent):
    mw=o.matrix_world.copy();o.parent=parent;o.matrix_world=mw
def add_socket(parent,collection):
    socket=bpy.data.objects.new('Socket_Fireball_Muzzle',None);collection.objects.link(socket);socket.empty_display_type='SINGLE_ARROW';socket.empty_display_size=.085
    socket.location=MUZZLE;socket.rotation_euler=Vector((0,-1,0)).to_track_quat('Z','Y').to_euler();bpy.context.view_layer.update();parent_keep(socket,parent)
    socket['purpose']='Fireball spawn marker; local +Z is launch direction';socket['projectile_asset']=BASE+'_Fireball.glb';socket['projectile_local_forward']='-Y';socket['projectile_scale']=FIRE_SCALE
    return socket

# Preserve the approved source exactly, changing only materials and attack data.
bpy.ops.wm.open_mainfile(filepath=str(SRC/'Soul_Hound.blend'))
bpy.context.view_layer.update();character=[o for o in bpy.data.objects if o.type=='MESH' and 'anatomical_region' in o]
before={o.name:signature(o) for o in character};changed=recolor_scene()
assert len(character)==161 and all(signature(o)==before[o.name] for o in character)
source_triangles=triangles(character);root=bpy.data.objects['SoulHound_Model_Root'];headroot=bpy.data.objects['Head_Assembly'];jaw=bpy.data.objects['Head_LowerJaw'];skull=bpy.data.objects['Head_SkullAndUpperJaw'];tongue=bpy.data.objects['Mouth_Tongue']
socket=add_socket(headroot,bpy.data.collections['Head and horns']);bpy.context.view_layer.update()
rest=jaw.matrix_basis.copy();p0=tongue.matrix_world@tongue.data.vertices[-1].co;h0=skull.matrix_world.copy();s0=socket.matrix_world.copy()
jaw.matrix_basis=rest@Matrix.Rotation(math.radians(15),4,'X');bpy.context.view_layer.update();assert (tongue.matrix_world@tongue.data.vertices[-1].co-p0).length>.045
assert max(abs(skull.matrix_world[i][j]-h0[i][j]) for i in range(4) for j in range(4))<1e-7
assert max(abs(socket.matrix_world[i][j]-s0[i][j]) for i in range(4) for j in range(4))<1e-7
jaw.matrix_basis=rest;bpy.context.view_layer.update();assert all(signature(o)==before[o.name] for o in character)

# Use the same established fireball as the red Soul Bat for a consistent game.
previous=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(OUT/(BASE+'_Fireball.glb')))
fire_objects=[o for o in bpy.data.objects if o not in previous];fire_parts=[o for o in fire_objects if o.type=='MESH'];fire_root=next(o for o in fire_objects if o.type=='EMPTY' and not o.parent)
fire_collection=bpy.data.collections.new('FIREBALL | Reusable projectile (hidden)');bpy.context.scene.collection.children.link(fire_collection)
for o in fire_objects:
    for coll in list(o.users_collection):coll.objects.unlink(o)
    fire_collection.objects.link(o)
audit(fire_parts);fire_triangles=triangles(fire_parts);fire_collection.hide_render=True;fire_collection.hide_viewport=True
manifest=dict(source_manifest)
manifest.update(asset='Red Soul Hound',variant='Red fireball variant',source_asset=str(SRC/'Soul_Hound.blend'),source_meshes=len(character),source_triangles=source_triangles,geometry_identical_to_approved_model=True,geometry_identity_verified_meshes=len(character),geometry_signatures=before,attack={'type':'Fireball','socket':'Socket_Fireball_Muzzle','socket_world_m':list(MUZZLE),'socket_local_forward':'+Z','projectile_asset':BASE+'_Fireball.glb','projectile_forward':'-Y','projectile_scale':FIRE_SCALE,'engine_logic_included':False},changed_materials=changed)
(OUT/'model_manifest.json').write_text(json.dumps(manifest,indent=2))
scene=bpy.context.scene;cam=scene.camera;scene.cycles.samples=40
bpy.ops.object.select_all(action='DESELECT');skull.select_set(True);bpy.context.view_layer.objects.active=skull;bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(BASE+'.blend')))
scene.render.filepath=str(OUT/(BASE+'_ThreeQuarter.png'));bpy.ops.render.render(write_still=True)

# Preview-only launch demonstration. Character remains completely unrigged.
demo=bpy.data.collections.new('PREVIEW ONLY | Fireball launch');scene.collection.children.link(demo)
launch=bpy.data.objects.new('Preview_Fireball_Launch',None);demo.objects.link(launch)
bpy.context.view_layer.update()
for src in fire_parts:
    relative=fire_root.matrix_world.inverted()@src.matrix_world;o=src.copy();o.data=src.data;demo.objects.link(o);o.parent=launch;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=relative
for frame,y,scale in [(1,MUZZLE.y,.02),(8,-1.080,.45),(18,-1.365,FIRE_SCALE),(36,-2.15,FIRE_SCALE),(48,-2.80,.02),(60,-2.85,.02)]:
    launch.location=(0,y,MUZZLE.z);launch.scale=(scale,)*3;launch.keyframe_insert(data_path='location',frame=frame);launch.keyframe_insert(data_path='scale',frame=frame)
for curve in launch.animation_data.action.fcurves:
    for key in curve.keyframe_points:key.interpolation='LINEAR'
lightdata=bpy.data.lights.new('Preview | warm fireball light','POINT');lightdata.energy=2.5;lightdata.color=(1,.18,.015);lightdata.shadow_soft_size=.10
light=bpy.data.objects.new('Preview | warm fireball light',lightdata);demo.objects.link(light);light.parent=launch
scene.frame_start=1;scene.frame_end=60;scene.render.fps=30
scene.frame_set(8);a=launch.matrix_world.translation.copy();scene.frame_set(36);b=launch.matrix_world.translation.copy();assert (b-a).y<-1.0 and abs((b-a).x)<1e-7
scene.frame_set(18);target=Vector((0,-.01,.78));cam.location=target+Vector((-5.3,-4.3,2.1));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=3.20
scene.use_nodes=True;nodes=scene.node_tree.nodes;nodes.clear();rl=nodes.new('CompositorNodeRLayers');gl=nodes.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=1.7;gl.size=7;out=nodes.new('CompositorNodeComposite');scene.node_tree.links.new(rl.outputs['Image'],gl.inputs['Image']);scene.node_tree.links.new(gl.outputs['Image'],out.inputs['Image'])
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(BASE+'_Attack_Preview.blend')))
scene.render.filepath=str(OUT/(BASE+'_Fireball_Attack.png'));bpy.ops.render.render(write_still=True)

# Recolor the already-validated grouped base export. Its geometry is untouched.
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(SRC/'Soul_Hound.glb'))
imported=[o for o in bpy.data.objects if o.type=='MESH'];expected_triangles=triangles(imported);expected_dims=dimensions(imported)
assert len(imported)==16;recolor_scene();head=next(o for o in imported if o.get('anatomical_region')=='head');socket=add_socket(head,bpy.context.scene.collection)
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=str(OUT/(BASE+'.glb')),export_format='GLB',use_selection=True,export_skins=False,export_animations=False,export_extras=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(OUT/(BASE+'.glb')))
verify=[o for o in bpy.data.objects if o.type=='MESH'];audit(verify);assert len(verify)==16 and triangles(verify)==expected_triangles
assert max(abs(x-y) for x,y in zip(dimensions(verify),expected_dims))<1e-5
assert not any(o.type=='ARMATURE' for o in bpy.data.objects)
isocket=bpy.data.objects['Socket_Fireball_Muzzle'];assert (isocket.matrix_world.translation-MUZZLE).length<1e-5
assert ((isocket.matrix_world.to_3x3()@Vector((0,0,1))).normalized()-Vector((0,-1,0))).length<1e-5
ijaw=next(o for o in verify if o.get('anatomical_region')=='jaw');ihead=next(o for o in verify if o.get('anatomical_region')=='head');assert ijaw.parent==ihead
assert len(ihead.data.color_attributes)>0
rest=ijaw.matrix_basis.copy();p0=ijaw.matrix_world@ijaw.data.vertices[0].co;s0=isocket.matrix_world.copy();ijaw.matrix_basis=rest@Matrix.Rotation(math.radians(15),4,'X');bpy.context.view_layer.update()
assert (ijaw.matrix_world@ijaw.data.vertices[0].co-p0).length>.01
assert max(abs(isocket.matrix_world[i][j]-s0[i][j]) for i in range(4) for j in range(4))<1e-7
ijaw.matrix_basis=rest;bpy.context.view_layer.update()
report={'asset':'Red Soul Hound','unchanged_source_meshes_verified':len(character),'source_triangles':source_triangles,'export_meshes':16,'export_triangles':expected_triangles,'dimensions_m':expected_dims,'uv_meshes':16,'degenerate_triangles':0,'armatures':0,'eye_vertex_colors_verified':True,'source_and_export_jaw_motion_passed':True,'muzzle_position_and_direction_passed':True,'muzzle_stays_with_head_during_jaw_rotation':True,'projectile_meshes':len(fire_parts),'projectile_triangles':fire_triangles,'projectile_source':'Approved red Soul Bat fireball','projectile_copy_hash_matches':hashlib.sha256(FIRE.read_bytes()).hexdigest()==hashlib.sha256((OUT/(BASE+'_Fireball.glb')).read_bytes()).hexdigest(),'attack_preview_launch_motion_passed':True,'engine_attack_logic_included':False,'files_sha256':{name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in [BASE+'.blend',BASE+'.glb',BASE+'_Fireball.glb',BASE+'_Attack_Preview.blend']}}
assert report['projectile_copy_hash_matches']
manifest.update(export_meshes=16,export_triangles=expected_triangles,source_file=BASE+'.blend',export_file=BASE+'.glb');(OUT/'model_manifest.json').write_text(json.dumps(manifest,indent=2));(OUT/'validation_report.json').write_text(json.dumps(report,indent=2))
readme=f'''RED SOUL HOUND — FIREBALL VARIANT

Open Soul_Hound_Red.blend in Blender 4.4 or newer. It uses the approved Soul
Hound's exact geometry, UVs, pose, parenting and movable jaw, verified across
all {len(character)} source mesh components. Its plum body, crown and muscles are now
crimson red, with brighter ember fissures. Ivory skull, bone spines and claws
retain the same design. No skeleton or weights have been added.

Soul_Hound_Red.glb is the grouped static character export: 16 anatomical meshes,
embedded materials/UVs/eye colors, head-parented movable jaw, and a new mouth
launch marker. No external image textures are required.

FIREBALL HANDOFF FOR CLAUDE
Socket_Fireball_Muzzle follows the HEAD, rather than the lower jaw. Its local
+Z points forward. In Blender its position is ({MUZZLE.x:.3f}, {MUZZLE.y:.3f}, {MUZZLE.z:.3f}) meters.
Soul_Hound_Red_Fireball.glb reuses the established red Soul Bat fireball so
the game's fire projectiles match. Its own forward axis is LOCAL -Y. Align
that -Y with the marker's +Z. Suggested grown projectile scale: {FIRE_SCALE:.1f}.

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

SCALE: meters, Blender Z up and front -Y. Dimensions: {expected_dims[0]:.3f} m wide,
{expected_dims[1]:.3f} m long including tail, {expected_dims[2]:.3f} m tall. GLB uses glTF's
coordinate convention and converts back when imported into Blender.

GEOMETRY: {source_triangles:,} source triangles, {expected_triangles:,} character export triangles,
{fire_triangles:,} fireball triangles. This is the detailed model; final skeleton,
weights, collision meshes, LODs and performance optimization are downstream.

Checks: unchanged source geometry and UVs, jaw motion, launch position/direction,
eye colors, UVs, finite non-degenerate faces, clean GLB import, exported counts
and dimensions, projectile integrity, and launch preview movement. Results
are in validation_report.json; provenance is in model_manifest.json.
'''
(OUT/'README.txt').write_text(readme,encoding='utf-8')
archive=ROOT/'outputs'/'Soul_Hound_Red_Complete.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.suffix!='.blend1':z.write(p,'Soul_Hound_Red/'+p.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print('RED_HOUND_VALIDATED',json.dumps(report),flush=True)
print('RED_HOUND_PACKAGE_COMPLETE',str(archive),flush=True)
