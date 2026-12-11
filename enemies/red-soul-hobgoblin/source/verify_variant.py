"""Reopen source, verify red palette, cast motion, socket and launched projectile."""
import bpy, json, math, os, hashlib
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scene=bpy.context.scene;assert scene.get('asset_id')=='red-soul-hobgoblin';assert scene.get('variant')=='firecaster'
arm=bpy.data.objects['Red_Soul_Hobgoblin_Rig'];assert len(arm.data.bones)==28
assert arm.animation_data.action.name=='Fireball_Cast';assert scene.render.fps==30 and scene.frame_end==60
skin=bpy.data.materials['Scarlet_Skin'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value
assert skin[0]>skin[1]*10 and skin[0]>skin[2]*10
socket=bpy.data.objects['Fireball_Socket'];assert socket.parent==arm and socket.parent_type=='BONE' and socket.parent_bone=='hand_L'
projectile=bpy.data.objects['Fireball_Projectile'];assert projectile.animation_data.action.name=='Fireball_Projectile_Release'
body=next(o for o in scene.objects if o.get('category')=='Body')
character=[o for o in scene.objects if o.type=='MESH' and o.get('asset_id')=='red-soul-hobgoblin']
max_error=0
for ob in character:
    for v in ob.data.vertices:
        assert all(math.isfinite(n) for n in v.co);assert v.groups
        error=abs(sum(g.weight for g in v.groups)-1);max_error=max(error,max_error);assert error<1e-5
def evaluated_body():
    ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh();points=[v.co.copy() for v in mesh.vertices];ev.to_mesh_clear();return points
scene.frame_set(1);bpy.context.view_layer.update();rest=evaluated_body();rest_wrist=arm.pose.bones['forearm_L'].tail.copy()
scene.frame_set(24);bpy.context.view_layer.update();cast=evaluated_body();cast_wrist=arm.pose.bones['forearm_L'].tail.copy()
assert cast_wrist.z-rest_wrist.z>.65
moved=sum((a-b).length>1e-4 for a,b in zip(rest,cast));assert moved>1000
# The non-casting lower body must remain in place, despite the hand's proximity.
leg_indices=[v.index for v in body.data.vertices if .15<v.co.z<.95 and .3<abs(v.co.x)<.68 and v.co.y>-.22]
max_leg_motion=max((rest[i]-cast[i]).length for i in leg_indices);assert max_leg_motion<.001,max_leg_motion
origin=socket.matrix_world.translation.copy();assert (projectile.matrix_world.translation-origin).length<1e-4
assert (origin-arm.pose.bones['hand_L'].tail).length<.6
for frame in [1,13,20,24,30,42,60]:
    scene.frame_set(frame);bpy.context.view_layer.update()
    assert all(math.isfinite(n) for n in socket.matrix_world.translation)
    assert (socket.matrix_world.translation-arm.pose.bones['hand_L'].tail).length<.6
scene.frame_set(42);bpy.context.view_layer.update();travel=projectile.matrix_world.translation-origin
assert travel.y< -3 and abs(travel.x)<1e-4 and abs(travel.z)<1e-4
scene.frame_set(55);assert projectile.scale.x<.01
scene.frame_set(24);bpy.context.view_layer.update()
stats=json.load(open(os.path.join(ROOT,'exports','build-report.json')))
seed_hash=hashlib.sha256(open(os.path.join(ROOT,'source','base-soul-hobgoblin.blend'),'rb').read()).hexdigest();assert seed_hash==stats['baseSourceSHA256']
result={'status':'PASS','reopenedFile':os.path.basename(bpy.data.filepath),'variant':'red firecaster','bones':28,'redPalette':True,'castWristLiftMeters':cast_wrist.z-rest_wrist.z,'deformedVertices':moved,'maxNonCastingLegMotionMeters':max_leg_motion,'normalizedWeightsMaxError':max_error,'socketAttachedTo':'hand_L','releaseFrame':24,'projectileTravelAtFrame42Meters':list(travel),'hiddenAfterFrame55':True,'frameRestored':24,'baseSnapshotSHA256':seed_hash}
with open(os.path.join(ROOT,'exports','blender-verification.json'),'w') as f:json.dump(result,f,indent=2)
print('RED_VARIANT_VERIFIED '+json.dumps(result),flush=True)
