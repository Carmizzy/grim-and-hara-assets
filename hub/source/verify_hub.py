"""Reopen-and-check verification for the actual saved hub Blender source."""
import bpy, json, math, os
scene=bpy.context.scene
assert scene.get('hub_id')=='deaths-bungalow'
assert scene.get('zone_count')==5
assert scene.unit_settings.system=='METRIC'
expected=['Bungalow_Roof','Porch_Roof','Bungalow_Interior','Upgrade_Stonework','Upgrade_Anvil','Vendor_Roof','Memory_Board','Portal_Magic','Dock_Planks','Palms','Tropical_Plants','Ocean','Backdrop_Volcano']
for name in expected:assert bpy.data.collections.get(name) and len(bpy.data.collections[name].objects)>0,name
assert len([o for o in scene.objects if o.type=='CAMERA'])==4
assert len([o for o in scene.objects if o.type=='FONT'])>=9
assert bpy.data.texts.get('START_HERE')
for ob in scene.objects:
    assert all(math.isfinite(n) for n in ob.location),ob.name
    if ob.type=='MESH':
        assert all(math.isfinite(n) for v in ob.data.vertices for n in v.co),ob.name
assert all(not o.hide_render for o in bpy.data.collections['Bungalow_Roof'].objects)
result={'status':'PASS','reopenedFile':os.path.basename(bpy.data.filepath),'hub':'deaths-bungalow','zones':5,'requiredCollections':expected,'editableTextObjects':len([o for o in scene.objects if o.type=='FONT']),'fullRoofRetained':True,'cameras':4,'nativeCoordinates':'Z-up meters'}
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(root,'exports','blender-verification.json'),'w') as f:json.dump(result,f,indent=2)
print('HUB_REOPEN_VERIFIED '+json.dumps(result),flush=True)
