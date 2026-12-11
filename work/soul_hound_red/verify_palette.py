import bpy,json,struct,re,hashlib,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'outputs'/'Soul_Hound_Red';BASE='Soul_Hound_Red';path=OUT/(BASE+'.glb')
palette={'obsidian plum':((.240,.004,.008),None),'plum muscle':((.355,.006,.012),None),'crimson plum crown':((.215,.003,.008),None),'inner mouth':((.095,.001,.004),None),'tongue':((.425,.006,.012),None),'scarlet fissure edge':((.98,.008,.001),.45),'orange fissure':((1,.100,.001),.90),'molten fissure core':((1,.620,.010),1.45)}
raw=path.read_bytes();magic,version,length=struct.unpack_from('<4sII',raw);assert magic==b'glTF' and version==2 and length==len(raw)
chunks=[];cursor=12
while cursor<len(raw):
    size,kind=struct.unpack_from('<II',raw,cursor);chunks.append([kind,raw[cursor+8:cursor+8+size]]);cursor+=8+size
doc=json.loads(chunks[0][1]);bin_before=[hashlib.sha256(data).hexdigest() for kind,data in chunks if kind==0x004E4942];changes=[]
# The grouped head has COLOR_0, so the importer creates linked multiply nodes.
# Set the portable material factors explicitly, including duplicated materials,
# rather than relying on a linked Principled socket's unused default value.
for mat in doc['materials']:
    suffix=re.sub(r'\.\d{3}$','',mat['name'].split(' | ',1)[-1])
    if suffix not in palette:continue
    color,emission=palette[suffix];pbr=mat.setdefault('pbrMetallicRoughness',{});old=pbr.get('baseColorFactor',[1,1,1,1])
    if max(abs(x-y) for x,y in zip(old,[*color,1]))>1e-6:changes.append(mat['name'])
    pbr['baseColorFactor']=[*color,1]
    if emission is not None:
        mat['emissiveFactor']=[c*min(1,emission) for c in color]
        if emission>1:
            mat.setdefault('extensions',{})['KHR_materials_emissive_strength']={'emissiveStrength':emission}
            if 'KHR_materials_emissive_strength' not in doc.setdefault('extensionsUsed',[]):doc['extensionsUsed'].append('KHR_materials_emissive_strength')
        elif 'extensions' in mat:mat['extensions'].pop('KHR_materials_emissive_strength',None)
    assert max(abs(x-y) for x,y in zip(pbr['baseColorFactor'],[*color,1]))<1e-8
payload=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();payload+=b' '*((-len(payload))%4);chunks[0][1]=payload
body=b''.join(struct.pack('<II',len(data),kind)+data for kind,data in chunks);path.write_bytes(struct.pack('<4sII',b'glTF',2,12+len(body))+body)
assert bin_before==[hashlib.sha256(data).hexdigest() for kind,data in chunks if kind==0x004E4942]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(path))
meshes=[o for o in bpy.data.objects if o.type=='MESH'];assert len(meshes)==16
for o in meshes:o.data.calc_loop_triangles()
assert sum(len(o.data.loop_triangles) for o in meshes)==502476
assert bpy.data.objects['Socket_Fireball_Muzzle'].parent.get('anatomical_region')=='head'
with bpy.data.libraries.load(str(OUT/(BASE+'.blend')),link=False) as (src,dst):
    dst.collections=['STUDIO | Preview only'];dst.worlds=['Soul Hound studio']
scene=bpy.context.scene
for coll in dst.collections:scene.collection.children.link(coll)
scene.world=dst.worlds[0];scene.camera=bpy.data.objects['SoulHound_PreviewCamera'];scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=True
scene.render.resolution_x=1700;scene.render.resolution_y=1150;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.30
scene.render.filepath=str(OUT/(BASE+'_GLB_Check.png'));bpy.ops.render.render(write_still=True)
report=json.loads((OUT/'validation_report.json').read_text());report.update(export_material_colors_verified=True,export_material_factor_corrections=changes,export_binary_geometry_unchanged=True,glb_roundtrip_render=BASE+'_GLB_Check.png')
report['files_sha256'][BASE+'.glb']=hashlib.sha256(path.read_bytes()).hexdigest();(OUT/'validation_report.json').write_text(json.dumps(report,indent=2))
archive=ROOT/'outputs'/'Soul_Hound_Red_Complete.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.suffix!='.blend1':z.write(p,'Soul_Hound_Red/'+p.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print('RED_HOUND_PALETTE_VERIFIED',json.dumps({'corrected_factors':changes,'geometry_binary_unchanged':True,'meshes':16,'triangles':502476}),flush=True)
