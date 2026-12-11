"""Read-only verification of the saved Blender scene, run after reopening it."""
import bpy, json, os, math
scene=bpy.context.scene
assert scene.get('arena_diameter_m')==72.0
assert scene.unit_settings.system=='METRIC'
assert len(bpy.data.collections['Vault'].objects)>0
assert all(not ob.hide_render for ob in bpy.data.collections['Vault'].objects)
assert bpy.data.objects.get('Camera_Interior').type=='CAMERA'
assert bpy.data.objects.get('Camera_Layout').type=='CAMERA'
assert bpy.data.objects['Camera_Layout'].data.type=='ORTHO'
assert bpy.data.texts.get('START_HERE')
assert all(math.isfinite(v) for ob in scene.objects for v in ob.location)
assert bpy.data.objects['COL_TheCell'].hide_render
result={'status':'PASS','reopenedBlend':os.path.basename(bpy.data.filepath),'arenaDiameterMeters':scene['arena_diameter_m'],'floorAreaSquareMeters':scene['floor_area_m2'],'roofMeshes':len(bpy.data.collections['Vault'].objects),'roofPresentAndRenderable':True,'cameras':['Camera_Interior','Camera_Layout'],'sourceZUp':True,'units':'meters'}
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(root,'exports','blender-verification.json'),'w') as f:json.dump(result,f,indent=2)
print('BLENDER_REOPEN_VERIFIED '+json.dumps(result),flush=True)
