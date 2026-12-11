"""Verify the actual saved Blender character, weights and starter deformation."""
import bpy, math, json, os
from mathutils import Vector
scene=bpy.context.scene;assert scene.get('asset_id')=='soul-hobgoblin';assert scene.unit_settings.system=='METRIC'
arm=bpy.data.objects.get('Soul_Hobgoblin_Rig');assert arm and arm.type=='ARMATURE'
required=['Body','Bone_Mask','Soul_Eyes','Head_Horns','Crimson_Mane','Back_Spines','Tattered_Loincloth','Hand_Claws_L','Hand_Claws_R','Foot_Claws_L','Foot_Claws_R','Forearm_Wraps_L','Forearm_Wraps_R']
for name in required:assert bpy.data.collections.get(name) and len(bpy.data.collections[name].objects),name
assert len(arm.data.bones)==28
assert bpy.data.texts.get('START_HERE')
assert len([o for o in scene.objects if o.type=='CAMERA'])==3
meshes=[o for o in scene.objects if o.type=='MESH' and o.get('asset_id')=='soul-hobgoblin']
vertices=0;max_weight_error=0
for ob in meshes:
    assert ob.parent==arm
    assert any(m.type=='ARMATURE' and m.object==arm for m in ob.modifiers)
    for v in ob.data.vertices:
        assert all(math.isfinite(n) for n in v.co),ob.name
        assert len(v.groups)>0,(ob.name,v.index)
        total=sum(g.weight for g in v.groups);max_weight_error=max(max_weight_error,abs(total-1));assert abs(total-1)<1e-5
        assert all(ob.vertex_groups[g.group].name in arm.data.bones for g in v.groups)
        vertices+=1
# A small temporary forearm rotation must move the evaluated skin; restore it.
body=next(o for o in meshes if o.get('category')=='Body');deps=bpy.context.evaluated_depsgraph_get()
ev=body.evaluated_get(deps);me=ev.to_mesh();before=[v.co.copy() for v in me.vertices];ev.to_mesh_clear()
bone=arm.pose.bones['forearm_L'];bone.rotation_mode='XYZ';bone.rotation_euler.y=.12;bpy.context.view_layer.update()
ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();moved=sum((v.co-before[i]).length>1e-5 for i,v in enumerate(me.vertices));assert moved>50
assert all(math.isfinite(n) for v in me.vertices for n in v.co);ev.to_mesh_clear();bone.rotation_euler=(0,0,0);bpy.context.view_layer.update()
result={'status':'PASS','reopenedBlend':os.path.basename(bpy.data.filepath),'requiredCollections':required,'meshes':len(meshes),'bones':len(arm.data.bones),'weightedVertices':vertices,'maxWeightSumError':max_weight_error,'temporaryForearmPoseMovedVertices':moved,'restPoseRestored':True,'heightMeters':scene['character_height_m'],'cameras':3}
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(root,'exports','blender-verification.json'),'w') as f:json.dump(result,f,indent=2)
print('HOBGOBLIN_REOPEN_VERIFIED '+json.dumps(result),flush=True)
