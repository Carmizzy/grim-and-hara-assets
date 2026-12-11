"""Separate scarlet firecaster variant from the saved Soul Hobgoblin source."""
import bpy, math, os, sys, json, hashlib
from mathutils import Vector, Matrix, Quaternion
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
sys.path.insert(0,HERE)
from character_geometry import Geometry
SEED=os.path.join(HERE,'base-soul-hobgoblin.blend')
base_hash=hashlib.sha256(open(SEED,'rb').read()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=SEED)
scene=bpy.context.scene;scene.name='Fireball_Cast';scene.render.fps=30;scene.frame_start=1;scene.frame_end=60
scene.timeline_markers.clear()
for name,frame in [('Base stance',1),('Charge',13),('FIREBALL RELEASE',24),('Recover',42),('Loop end',60)]:scene.timeline_markers.new(name,frame=frame)
arm=bpy.data.objects['Soul_Hobgoblin_Rig'];arm.name='Red_Soul_Hobgoblin_Rig';arm.data.name='Red_Soul_Hobgoblin_Skeleton';arm.animation_data_clear()
arm['rest_pose']='Base crouch bind pose; animated Fireball_Cast'
arm['rig_scope']='Starter FK deform rig; no IK/control rig'
character=[o for o in scene.objects if o.type=='MESH' and o.get('asset_id')=='soul-hobgoblin']
for ob in character:ob['asset_id']='red-soul-hobgoblin';ob['variant']='firecaster'
def recolor(name,color,new_name=None,glow=None):
    mat=bpy.data.materials.get(name)
    if mat is None:return  # Unused palette entries are not retained by Blender saves.
    mat.diffuse_color=(*color,1);p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
    if glow is not None:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=glow
    if new_name:mat.name=new_name
recolor('Soul_Skin',(.23,.009,.004),'Scarlet_Skin')
recolor('Muscle_Plum',(.28,.012,.004),'Scarlet_Muscle')
recolor('Skin_Crimson',(.40,.016,.005),'Hot_Red_Skin')
recolor('Mane_Crimson',(.016,.002,.003),'Charcoal_Mane')
recolor('Mane_Red',(.14,.009,.002),'Ember_Mane')
recolor('Mane_Shadow',(.006,.001,.002),'Mane_Soot')
recolor('Wraps',(.30,.19,.09),'Scorched_Wraps')
recolor('Leather',(.075,.024,.011),'Charred_Leather')
recolor('Leather_Light',(.13,.047,.016),'Charred_Leather_Light')
recolor('Soul_Crack',(1,.12,.003),'Fire_Fissures',4)
recolor('Soul_Core',(1,.43,.015),'Fire_Core',5)

# Isolate anatomical regions before this much larger arm movement. The starter
# mesh's broad nearest-bone blend must not let a nearby hand pull a thigh.
body=next(o for o in character if o.get('category')=='Body')
segments={b.name:(b.head_local.copy(),b.tail_local.copy()) for b in arm.data.bones if b.use_deform}
def segment_distance(p,a,b):
    d=b-a;t=max(0,min(1,(p-a).dot(d)/d.length_squared));return (p-a-d*t).length
classes={'torso':['pelvis','spine','chest','neck','head']}
for side in ['L','R']:
    classes['arm_'+side]=['clavicle_'+side,'upperarm_'+side,'forearm_'+side,'hand_'+side]+['finger%d_%s'%(j,side) for j in range(4)]
    classes['leg_'+side]=['thigh_'+side,'shin_'+side,'foot_'+side]
body.vertex_groups.clear();groups={name:body.vertex_groups.new(name=name) for name in segments}
for vertex in body.data.vertices:
    distances={name:segment_distance(vertex.co,*points) for name,points in segments.items()}
    region=min(classes,key=lambda key:min(distances[name] for name in classes[key]))
    nearest=sorted((distances[name],name) for name in classes[region])[:3]
    values=[(1/(d+.035)**4,name) for d,name in nearest];total=sum(w for w,name in values)
    for w,name in values:groups[name].add([vertex.index],w/total,'REPLACE')

# Analytic two-bone arm poses, keyed as real FK bone transforms.
for bone in arm.pose.bones:bone.rotation_mode='QUATERNION'
def aim_bone(name,head,tail):
    rest=arm.data.bones[name];direction=Vector(tail)-Vector(head)
    delta=(rest.tail_local-rest.head_local).rotation_difference(direction)
    rotation=delta@rest.matrix_local.to_quaternion()
    arm.pose.bones[name].matrix=Matrix.Translation(Vector(head))@rotation.to_matrix().to_4x4()
    bpy.context.view_layer.update()
def set_cast_pose(frame,wrist):
    scene.frame_set(frame)
    for bone in arm.pose.bones:bone.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
    if wrist is not None:
        shoulder=arm.data.bones['upperarm_L'].head_local.copy();wrist=Vector(wrist)
        upper=arm.data.bones['upperarm_L'].length;lower=arm.data.bones['forearm_L'].length
        delta=wrist-shoulder;d=min(delta.length,upper+lower-.004);axis=delta.normalized();wrist=shoulder+axis*d
        pole=Vector((1,0,.25));pole=(pole-axis*pole.dot(axis)).normalized()
        cosine=max(-1,min(1,(upper*upper+d*d-lower*lower)/(2*upper*d)))
        elbow=shoulder+axis*(upper*cosine)+pole*(upper*math.sqrt(1-cosine*cosine))
        aim_bone('upperarm_L',shoulder,elbow);aim_bone('forearm_L',elbow,wrist)
        aim_bone('hand_L',wrist,wrist+Vector((.025,-.04,.20)))
        for j in range(4):
            arm.pose.bones['finger%d_L'%j].rotation_quaternion=Quaternion((1,0,0),.06 if j==0 else -.035)
    for bone in arm.pose.bones:
        bone.keyframe_insert('location',frame=frame,group=bone.name)
        bone.keyframe_insert('rotation_quaternion',frame=frame,group=bone.name)
        bone.keyframe_insert('scale',frame=frame,group=bone.name)
for frame,wrist in [(1,None),(7,None),(13,(.80,-.36,1.79)),(20,(.88,-.57,1.89)),(24,(.95,-.74,1.94)),(30,(1.0,-.79,1.91)),(42,(.82,-.42,1.65)),(54,None),(60,None)]:set_cast_pose(frame,wrist)
arm.animation_data.action.name='Fireball_Cast'
scene.frame_set(24);bpy.context.view_layer.update()

# Stable bone-parented spawn marker at the casting palm.
socket=bpy.data.objects.new('Fireball_Socket',None);scene.collection.objects.link(socket);socket.empty_display_type='ARROWS';socket.empty_display_size=.18
socket.parent=arm;socket.parent_type='BONE';socket.parent_bone='hand_L'
hand=arm.pose.bones['hand_L'];spawn=hand.tail.copy()+Vector((0,-.32,.10))
bpy.context.view_layer.update();socket.matrix_world=Matrix.Translation(spawn)
socket['role']='projectile_spawn';socket['forward_blender']='-Y';socket['release_frame']=24;socket['asset_id']='red-soul-hobgoblin'
bpy.context.view_layer.update()

# Reusable projectile geometry, authored about its own origin, forward -Y.
G=Geometry()
G.material('Flame_Heart',(1,.38,.025),rough=.35,glow=4)
G.material('Flame_Gold',(1,.13,.003),rough=.4,glow=2.5)
G.material('Flame_Orange',(.65,.025,.0003),rough=.45,glow=2)
G.material('Flame_Red',(.30,.003,.0001),rough=.5,glow=.8)
G.sphere('Fireball_Core','Flame_Heart',(0,0,0),(.205,.25,.205),24,16)
for j in range(10):
    a=j*math.tau/10;co,si=math.cos(a),math.sin(a)
    control=[(.13*co,-.17,.13*si),(.34*co,.04,.34*si),(.31*math.cos(a+.5),.39,.31*math.sin(a+.5)),(.11*math.cos(a+1),.78+(j%3)*.08,.11*math.sin(a+1))]
    G.bezier('Fireball_Flames','Flame_Gold' if j%3==0 else 'Flame_Orange',control,.047,steps=22,n=9,flatten=.7)
for j in range(7):
    a=j*math.tau/7+.2;r=.36+(j%2)*.055;y=.24+(j%3)*.17
    G.sphere('Fireball_Embers','Flame_Gold',(r*math.cos(a),y,r*math.sin(a)),(.018,.045,.018),7,4)
for j in range(4):
    a=j*math.tau/4
    G.bezier('Fireball_Tail','Flame_Red',[(.17*math.cos(a),.20,.17*math.sin(a)),(.20*math.cos(a+.6),.48,.20*math.sin(a+.6)),(.10*math.cos(a+1),.83,.10*math.sin(a+1)),(.03*math.cos(a+1.4),1.05,.03*math.sin(a+1.4))],.04,steps=18,n=8,flatten=.55)
fire=G.finalize()
projectile=bpy.data.objects.new('Fireball_Projectile',None);scene.collection.objects.link(projectile);projectile.empty_display_type='SPHERE';projectile.empty_display_size=.25;projectile['role']='projectile';projectile['asset_id']='hobgoblin-fireball'
for ob in fire:
    ob.parent=projectile;ob['asset_id']='hobgoblin-fireball'
    for p in ob.data.polygons:p.use_smooth=True
for frame,scale in [(1,.001),(7,.001),(13,.35),(20,.75),(24,1),(31,1),(42,1),(51,.8),(55,.001),(60,.001)]:
    scene.frame_set(frame);bpy.context.view_layer.update()
    if frame<=24:position=socket.matrix_world.translation.copy()
    else:
        scene.frame_set(24);bpy.context.view_layer.update();origin=socket.matrix_world.translation.copy();scene.frame_set(frame)
        position=origin+Vector((0,-(frame-24)*.235,0))
    projectile.location=position;projectile.scale=(scale,)*3;projectile.rotation_euler=(0,frame*.14,0)
    projectile.keyframe_insert('location',frame=frame);projectile.keyframe_insert('scale',frame=frame);projectile.keyframe_insert('rotation_euler',frame=frame)
projectile.animation_data.action.name='Fireball_Projectile_Release'
# Linear travel prevents a projectile from easing back and forth during flight.
for layer in projectile.animation_data.action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for curve in bag.fcurves:
                for key in curve.keyframe_points:key.interpolation='LINEAR'
light_data=bpy.data.lights.new('Fireball_light','POINT');light_data.color=(1,.12,.01);light_data.shadow_soft_size=.65
fire_light=bpy.data.objects.new('Fireball_light',light_data);bpy.data.collections['Presentation_Only'].objects.link(fire_light);fire_light.parent=projectile
for frame,power in [(1,0),(7,0),(13,35),(20,90),(24,170),(42,130),(51,80),(55,0),(60,0)]:light_data.energy=power;light_data.keyframe_insert('energy',frame=frame)

def select(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
def animated_export(name,objects):
    select(objects)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'exports',name),export_format='GLB',use_selection=True,export_extras=True,export_apply=False,export_skins=True,export_animations=True,export_animation_mode='SCENE',export_anim_scene_split_object=False,export_nla_strips_merged_animation_name='Fireball_Cast',export_frame_range=True,export_frame_step=1,export_bake_animation=True,export_anim_slide_to_zero=True,export_lights=False,export_cameras=False,export_yup=True)
scene.frame_set(24);bpy.context.view_layer.update()
animated_export('red-soul-hobgoblin-rigged.glb',[arm,socket]+character)
animated_export('red-soul-hobgoblin-casting-demo.glb',[arm,socket,projectile]+character+fire)
# Snapshot of the release pose, independent of a renderer's skinning support.
scene.frame_set(24);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();copies=[]
for ob in character:
    me=bpy.data.meshes.new_from_object(ob.evaluated_get(deps));copy=bpy.data.objects.new(ob.name+'_casting_static',me);scene.collection.objects.link(copy);copy.matrix_world=ob.matrix_world.copy();copy['asset_id']='red-soul-hobgoblin';copy['category']=ob['category'];copies.append(copy)
select(copies)
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'exports','red-soul-hobgoblin-static.glb'),export_format='GLB',use_selection=True,export_extras=True,export_skins=False,export_animations=False,export_yup=True)
for ob in copies:bpy.data.objects.remove(ob,do_unlink=True)
# Standalone projectile at local origin, without a skin or scene trajectory.
projectile_action=projectile.animation_data.action;projectile.animation_data.action=None
projectile.location=(0,0,0);projectile.rotation_euler=(0,0,0);projectile.scale=(1,1,1);bpy.context.view_layer.update();select([projectile]+fire)
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'exports','hobgoblin-fireball.glb'),export_format='GLB',use_selection=True,export_extras=True,export_skins=False,export_animations=False,export_lights=False,export_yup=True)
projectile.animation_data.action=projectile_action;scene.frame_set(24);bpy.context.view_layer.update()

def triangle_count(objects):
    total=0
    for ob in objects:
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles();total+=len(me.loop_triangles);ev.to_mesh_clear()
    return total
stats={'asset':'red-soul-hobgoblin','variant':'firecaster','derivedFrom':'soul-hobgoblin','baseSourceSHA256':base_hash,'characterTriangles':triangle_count(character),'projectileTriangles':triangle_count(fire),'bones':len(arm.data.bones),'characterMeshObjects':len(character),'projectileMeshObjects':len(fire),'fps':30,'frameStart':1,'frameEnd':60,'releaseFrame':24,'releaseTimeSeconds':23/30,'animation':'Fireball_Cast','heightMeters':scene['character_height_m'],'blenderVersion':bpy.app.version_string}
with open(os.path.join(ROOT,'exports','build-report.json'),'w') as f:json.dump(stats,f,indent=2)
scene.frame_set(24);bpy.context.view_layer.update();origin=list(socket.matrix_world.translation)
metadata={'schemaVersion':1,'id':'red-soul-hobgoblin','variant':'firecaster','units':'meters','nativeCoordinates':'Z-up, forward -Y, right-handed','exportCoordinates':'Y-up, forward +Z, right-handed','conversion':'[x, y, z] -> [x, z, -y]','assets':{'rigged':'red-soul-hobgoblin-rigged.glb','staticReleasePose':'red-soul-hobgoblin-static.glb','projectile':'hobgoblin-fireball.glb','castingDemo':'red-soul-hobgoblin-casting-demo.glb'},'cast':{'animation':'Fireball_Cast','fps':30,'frameStart':1,'frameEnd':60,'releaseFrame':24,'releaseTimeSeconds':23/30,'socket':'Fireball_Socket','socketBone':'hand_L','socketLocalForwardBlender':[0,-1,0],'releasePositionExport':[origin[0],origin[2],-origin[1]],'projectileOrigin':'Core center at local origin; fire tail points opposite local forward','coreRadiusMeters':.25},'notes':['Separate derivative variant; original source is not edited.','Crouched base stance remains the bind pose; Blender opens at release frame 24.','Rigged export has the casting animation and launch marker, but no visible projectile.','Standalone projectile can be spawned by the engine at the hand marker.','Casting-demo GLB includes a moving projectile for visual demonstration only.','Damage, targeting, collision, cooldown and enemy AI must be connected in the custom engine.','Mesh and starter deform rig inherit the base character topology; not a finished production animation control rig.']}
with open(os.path.join(ROOT,'exports','red-soul-hobgoblin.asset.json'),'w') as f:json.dump(metadata,f,indent=2)

# Presentation: show the release pose and reusable fireball in separate views.
stage=bpy.data.collections['Presentation_Only'];ground=bpy.data.objects.get('Studio_ground')
if ground:ground.location.z=.015
scene.camera=bpy.data.objects['Camera_Three_Quarter'];scene.camera.data.ortho_scale=3.75
scene.camera.location=(4.8,-9.2,3.2);scene.camera.rotation_euler=(Vector((.10,-.20,1.42))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
bpy.data.objects['Camera_Front'].data.ortho_scale=3.7
ld=bpy.data.cameras.new('Camera_Fireball');ld.type='ORTHO';ld.ortho_scale=1.8
ball_camera=bpy.data.objects.new('Camera_Fireball',ld);stage.objects.link(ball_camera)
scene['asset_id']='red-soul-hobgoblin';scene['variant']='firecaster';scene['release_frame']=24
notes=bpy.data.texts.get('START_HERE');notes.clear();notes.write('RED SOUL HOBGOBLIN — FIRECASTER\nSeparate red variant derived from the base character.\nTimeline 1–60 at 30 FPS: charge, launch at frame 24, follow-through and recover.\nOpens at frame 24. Press Play to inspect the firing demonstration.\nFireball_Socket is parented to hand_L. Projectile is separately modeled and exported.\nRigged GLB = animated enemy + socket. Demo GLB = enemy + moving projectile.\nStatic GLB = release-pose snapshot. Fireball GLB = reusable projectile at origin.\nConnect targeting, damage, collision and cooldown in the custom engine.\nSee docs/HANDOFF.md.\n')
scene.cycles.samples=32;bpy.ops.object.select_all(action='DESELECT');scene.frame_set(24)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'red-soul-hobgoblin.blend'))
print('RED_VARIANT_BUILD_COMPLETE '+json.dumps(stats),flush=True)
if '--no-render' not in sys.argv:
    for cam,name in [(bpy.data.objects['Camera_Three_Quarter'],'red-hobgoblin-casting'),(bpy.data.objects['Camera_Front'],'red-hobgoblin-front')]:
        scene.camera=cam;scene.render.filepath=os.path.join(ROOT,'renders',name+'.png');bpy.ops.render.render(write_still=True)
    center=projectile.matrix_world.translation.copy();ball_camera.location=center+Vector((1.2,-2.5,1));ball_camera.rotation_euler=(center-ball_camera.location).to_track_quat('-Z','Y').to_euler()
    for ob in character:ob.hide_render=True
    if ground:ground.hide_render=True
    scene.camera=ball_camera;scene.render.filepath=os.path.join(ROOT,'renders','fireball-detail.png');bpy.ops.render.render(write_still=True)
    print('RED_VARIANT_RENDERS_COMPLETE',flush=True)
