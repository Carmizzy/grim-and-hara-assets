import bpy,json,hashlib,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'outputs'/'Soul_Cat_Red';SRC=ROOT/'outputs'/'Soul_Cat';BASE='Soul_Cat_Red'
def refine():
    mats=[m for m in bpy.data.materials if m.name.startswith('Fire Breath |')]
    assert mats
    for m in mats:
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        for link in list(p.inputs['Emission Color'].links):m.node_tree.links.remove(link)
        p.inputs['Emission Color'].default_value=(1,.105,.001,1);p.inputs['Emission Strength'].default_value=1.4
    return len(mats)
def tris(objects):
    for o in objects:o.data.calc_loop_triangles()
    return sum(len(o.data.loop_triangles) for o in objects)
bpy.ops.wm.open_mainfile(filepath=str(OUT/(BASE+'.blend')));refine();library=bpy.data.collections['FIRE BREATH | Reusable effect (hidden)'];library.hide_viewport=False;library.hide_render=False;bpy.context.view_layer.update()
effect=list(library.objects);meshes=[o for o in effect if o.type=='MESH'];count=len(meshes);triangles=tris(meshes)
bpy.ops.object.select_all(action='DESELECT')
for o in effect:o.hide_set(False);o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0];bpy.ops.export_scene.gltf(filepath=str(OUT/(BASE+'_FireBreath.glb')),export_format='GLB',use_selection=True,export_skins=False,export_animations=False,export_extras=True)
library.hide_viewport=True;library.hide_render=True;bpy.ops.object.select_all(action='DESELECT');bpy.data.objects['Head_SkullAndUpperJaw'].select_set(True);bpy.context.view_layer.objects.active=bpy.data.objects['Head_SkullAndUpperJaw'];bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(BASE+'.blend')))
bpy.ops.wm.open_mainfile(filepath=str(OUT/(BASE+'_Attack_Preview.blend')));refine();scene=bpy.context.scene;scene.frame_set(28)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(BASE+'_Attack_Preview.blend')));scene.render.filepath=str(OUT/(BASE+'_FireBreath.png'));bpy.ops.render.render(write_still=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(OUT/(BASE+'_FireBreath.glb')));verify=[o for o in bpy.data.objects if o.type=='MESH'];assert len(verify)==count and tris(verify)==triangles
assert all(len(o.data.uv_layers)>0 and len(o.data.color_attributes)>0 for o in verify)
for m in bpy.data.materials:
    if m.name.startswith('Fire Breath |'):
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');c=p.inputs['Emission Color'].default_value;assert c[0]>.9 and .07<c[1]<.14 and c[2]<.01
report=json.loads((OUT/'validation_report.json').read_text());report['flame_emission_export_verified']='Orange emission retained after clean GLB import; vertex colors drive base color';report['flame_asset_triangles']=triangles
report['files_sha256']={name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in [BASE+'.blend',BASE+'.glb',BASE+'_FireBreath.glb',BASE+'_Attack_Preview.blend']};(OUT/'validation_report.json').write_text(json.dumps(report,indent=2))
for archive,folders in [(ROOT/'outputs'/'Soul_Cat_Red_Complete.zip',[OUT]),(ROOT/'outputs'/'Soul_Cat_Complete_Set.zip',[SRC,OUT])]:
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for folder in folders:
            for p in sorted(folder.iterdir()):
                if p.is_file() and p.suffix!='.blend1':z.write(p,folder.name+'/'+p.name)
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print('FLAME_COLOR_REFINEMENT_VALIDATED',count,triangles,flush=True)
