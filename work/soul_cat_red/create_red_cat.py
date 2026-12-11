import bpy,bmesh,json,math,hashlib,zipfile,shutil,struct,re
from array import array
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt,tessellate_polygon
from math import sin,cos,pi
ROOT=Path(__file__).resolve().parents[2];WORK=Path(__file__).parent;OUT=ROOT/'outputs'/'Soul_Cat_Red';SRC=ROOT/'outputs'/'Soul_Cat';BASE='Soul_Cat_Red'
OUT.mkdir(parents=True,exist_ok=True);source_manifest=json.loads((SRC/'model_manifest.json').read_text())
if not source_manifest.get('dental_refinement'):
    import runpy
    runpy.run_path(str(WORK.parent/'soul_cat'/'finalize_soul_cat.py'),run_name='__main__')
    source_manifest=json.loads((SRC/'model_manifest.json').read_text())
PALETTE={'obsidian plum':((.230,.003,.009),None),'plum muscle':((.350,.007,.014),None),'purple crown':((.340,.004,.015),None),'crimson ear interiors':((.800,.012,.018),None),'mouth lining':((.085,.001,.004),None),'tongue':((.410,.006,.012),None),'scarlet fissure edge':((.980,.008,.001),.45),'orange fissure':((1,.120,.001),.9),'molten core':((1,.620,.010),1.45)}
SOCKET='Socket_FireBreath_Mouth';AIM=Vector((0,-1,0))
exec((WORK/'shared.py').read_text())
def recolor_source():
    changed=[]
    for suffix,(color,emission) in PALETTE.items():
        mat=bpy.data.materials['Soul Cat | '+suffix];p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);mat.diffuse_color=(*color,1)
        if emission is not None:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission
        changed.append(mat.name)
    for mat in bpy.data.materials:
        if mat.name.startswith('Soul Cat |'):mat.name=mat.name.replace('Soul Cat |','Red Soul Cat |',1)
    return changed
def configure_root(root):
    root['asset']='Red Soul Cat';root['variant']='Red mouth fire-breath variant';root['attack_type']='Fire breath';root['attack_origin']='Mouth';root['effect_asset']=BASE+'_FireBreath.glb'
def add_socket(parent,collection,point):
    o=bpy.data.objects.new(SOCKET,None);collection.objects.link(o);o.empty_display_type='SINGLE_ARROW';o.empty_display_size=.11;o.location=point;o.rotation_euler=AIM.to_track_quat('Z','Y').to_euler();bpy.context.view_layer.update();parent_keep(o,parent)
    o['purpose']='Mouth-origin fire stream';o['source_anatomical_region']='head';o['local_launch_axis']='+Z';o['effect_forward']='-Y';o['effect_asset']=BASE+'_FireBreath.glb';return o

# Build an independent, texture-free stylized flame stream at a local nozzle origin.
bpy.ops.wm.read_factory_settings(use_empty=True);asset=bpy.data.collections.new('FIRE BREATH | Reusable effect');bpy.context.scene.collection.children.link(asset)
exec((WORK.parent/'soul_cat'/'base_helpers.py').read_text());exec((WORK.parent/'soul_cat'/'geometry.py').read_text())
firemat=material('Fire Breath | hot vertex-colored flame',(1,.26,.003),.50,emission=1.4)
node=firemat.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='FireBreath_Glow';p=firemat.node_tree.nodes.get('Principled BSDF');firemat.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color']);p.inputs['Emission Color'].default_value=(1,.105,.001,1)
froot=bpy.data.objects.new('FireBreath_Root',None);asset.objects.link(froot);froot['forward']='-Y';froot['origin']='Nozzle at local 0,0,0';froot['gameplay']='Reusable visual mesh, no collision or damage logic'
sweep('Flame_MainJet',[(0,0,0),(0,-.13,0),(.006,-.30,.006),(-.008,-.49,.012),(.014,-.70,.020),(.003,-.89,.022),(-.012,-1.09,.04)],[.014,.035,.060,.085,.113,.079,.0007],firemat,'effect',28,9)
for i in range(7):
    angle=2*pi*i/7;radial=Vector((cos(angle),0,sin(angle)));start=Vector((0,-.37,0))+radial*.035
    end=Vector((0,-1.04-.09*sin(i*2.5),.02))+radial*(.16+.02*cos(i*2))
    controls=[tuple(start),tuple(Vector((0,-.60,.01))+radial*.09),tuple(Vector((0,-.82,.02))+radial*.16),tuple(end),tuple(end+Vector((-.012,-.12,.025))+radial*.025)]
    sweep('Flame_CurlingTongue%02d'%(i+1),controls,[.018,.030,.033,.018,.0007],firemat,'effect',16,8)
fire_parts=parts[:]
for o in fire_parts:
    if 'animation_bone' in o:del o['animation_bone']
    o['effect_component']='Stylized flame';parent_keep(o,froot);uv(o)
    colors=o.data.color_attributes.new(name='FireBreath_Glow',type='FLOAT_COLOR',domain='CORNER');o.data.color_attributes.active_color_index=0;o.data.color_attributes.render_color_index=0
    for loop in o.data.loops:
        v=o.data.vertices[loop.vertex_index].co;d=-v.y
        if o.name=='Flame_MainJet':
            stops=[(0,(1,.92,.28)),(.32,(1,.69,.018)),(.68,(1,.25,.001)),(1.20,(.85,.015,.001))]
        else:stops=[(0,(1,.56,.008)),(.60,(1,.28,.001)),(.90,(1,.07,.001)),(1.25,(.70,.004,.001))]
        for (a,ca),(b,cb) in zip(stops,stops[1:]):
            if d<=b:
                t=max(0,min(1,(d-a)/(b-a)));colors.data[loop.index].color=(*[x*(1-t)+y*t for x,y in zip(ca,cb)],1);break
audit(fire_parts);fire_triangles=triangles(fire_parts)
for o in fire_parts:
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0;bm.free()
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=str(OUT/(BASE+'_FireBreath.glb')),export_format='GLB',use_selection=True,export_skins=False,export_animations=False,export_extras=True)

# Preserve the exact original meshes, UVs, and pose in a separate red source file.
bpy.ops.wm.open_mainfile(filepath=str(SRC/'Soul_Cat.blend'));bpy.context.view_layer.update();character=[o for o in bpy.data.objects if o.type=='MESH' and 'anatomical_region' in o]
signatures={o.name:signature(o) for o in character};matrices={o.name:o.matrix_world.copy() for o in character};changed=recolor_source()
root=bpy.data.objects['SoulCat_Model_Root'];configure_root(root);headroot=bpy.data.objects['Head_Assembly'];head=bpy.data.objects['Head_SkullAndUpperJaw'];jaw=bpy.data.objects['Head_LowerJaw'];tongue=bpy.data.objects['Mouth_Tongue']
spawn=Vector((0,-.985,.688-source_manifest['floor_alignment_shift_m']));socket=add_socket(headroot,bpy.data.collections['Head, ears and crown'],spawn);bpy.context.view_layer.update();socket_rest=socket.matrix_world.copy()
rest=headroot.matrix_basis.copy();headroot.matrix_basis=rest@Matrix.Rotation(math.radians(15),4,'Z');bpy.context.view_layer.update();assert (socket.matrix_world.translation-spawn).length>.10
headroot.matrix_basis=rest;bpy.context.view_layer.update();rest=jaw.matrix_basis.copy();p0=tongue.matrix_world@tongue.data.vertices[-1].co
jaw.matrix_basis=rest@Matrix.Rotation(math.radians(15),4,'X');bpy.context.view_layer.update();assert (tongue.matrix_world@tongue.data.vertices[-1].co-p0).length>.04 and matrix_delta(socket.matrix_world,socket_rest)<1e-6
jaw.matrix_basis=rest;bpy.context.view_layer.update();assert all(signature(o)==signatures[o.name] for o in character);assert all(matrix_delta(o.matrix_world,matrices[o.name])<1e-6 for o in character)
audit(character);source_triangles=triangles(character)
previous=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(OUT/(BASE+'_FireBreath.glb')));fire_objects=[o for o in bpy.data.objects if o not in previous];fire_parts=[o for o in fire_objects if o.type=='MESH'];fire_root=next(o for o in fire_objects if o.type=='EMPTY' and not o.parent)
library=bpy.data.collections.new('FIRE BREATH | Reusable effect (hidden)');bpy.context.scene.collection.children.link(library)
for o in fire_objects:
    for c in list(o.users_collection):c.objects.unlink(o)
    library.objects.link(o)
audit(fire_parts);assert triangles(fire_parts)==fire_triangles;library.hide_viewport=True;library.hide_render=True
manifest=dict(source_manifest);manifest.update(asset='Red Soul Cat',source_asset=str(SRC/'Soul_Cat.blend'),source_file=BASE+'.blend',export_file=BASE+'.glb',geometry_identity_verified_meshes=len(character),local_geometry_and_UVs_identical=True,pose_matrix_tolerance=1e-6,geometry_signatures=signatures,attack={'type':'Fire breath','origin':'Mouth','socket':SOCKET,'source_region':'head','spawn_world_m':list(spawn),'aim_world':list(AIM),'socket_local_forward':'+Z','effect_forward':'-Y','effect_asset':BASE+'_FireBreath.glb','engine_logic_included':False},changed_materials=changed)
(OUT/'model_manifest.json').write_text(json.dumps(manifest,indent=2));scene=bpy.context.scene;cam=scene.camera;scene.cycles.samples=36;bpy.ops.object.select_all(action='DESELECT');head.select_set(True);bpy.context.view_layer.objects.active=head;bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(BASE+'.blend')));scene.render.filepath=str(OUT/(BASE+'_ThreeQuarter.png'));bpy.ops.render.render(write_still=True)

# Only the flame is animated. Its nozzle stays at the mouth as the stream pulses.
demo=bpy.data.collections.new('PREVIEW ONLY | Mouth fire stream');scene.collection.children.link(demo);launch=bpy.data.objects.new('Preview_MouthFire_Stream',None);demo.objects.link(launch);launch.location=spawn
for src in fire_parts:
    rel=fire_root.matrix_world.inverted()@src.matrix_world;o=src.copy();o.data=src.data;demo.objects.link(o);o.parent=launch;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=rel
for frame,scale in [(1,(.01,.01,.01)),(8,(.6,.14,.6)),(18,(.9,.8,.95)),(28,(1.05,1,1.05)),(36,(.9,.9,1.1)),(44,(1.05,1.05,.9)),(52,(.7,.2,.7)),(60,(.01,.01,.01))]:
    launch.scale=scale;launch.keyframe_insert(data_path='scale',frame=frame)
for curve in launch.animation_data.action.fcurves:
    for key in curve.keyframe_points:key.interpolation='LINEAR'
ld=bpy.data.lights.new('Preview | mouth flame light','POINT');ld.energy=2.0;ld.color=(1,.20,.015);ld.shadow_soft_size=.08;lo=bpy.data.objects.new('Preview | mouth flame light',ld);demo.objects.link(lo);lo.location=spawn+Vector((0,-.15,0))
scene.frame_start=1;scene.frame_end=60;scene.render.fps=30
for frame in [1,18,28,44,60]:scene.frame_set(frame);assert (launch.matrix_world.translation-socket.matrix_world.translation).length<1e-6
scene.frame_set(28);assert (launch.matrix_world.to_3x3()@Vector((0,-1,0))).normalized().dot(AIM)>.9999
target=Vector((0,-.29,.72));cam.location=target+Vector((-5.6,-3.2,1.9));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=3.85;scene.render.resolution_x=1800;scene.render.resolution_y=1100
scene.use_nodes=True;nodes=scene.node_tree.nodes;nodes.clear();rl=nodes.new('CompositorNodeRLayers');gl=nodes.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=1.7;gl.size=7;out=nodes.new('CompositorNodeComposite');scene.node_tree.links.new(rl.outputs['Image'],gl.inputs['Image']);scene.node_tree.links.new(gl.outputs['Image'],out.inputs['Image'])
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(BASE+'_Attack_Preview.blend')));scene.render.filepath=str(OUT/(BASE+'_FireBreath.png'));bpy.ops.render.render(write_still=True)

# Carry forward the verified grouped original with portable red material factors.
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(SRC/'Soul_Cat.glb'));game=[o for o in bpy.data.objects if o.type=='MESH'];expected_triangles=triangles(game);expected_dims=dimensions(game);count=len(game)
configure_root(bpy.data.objects['SoulCat_Model_Root']);gamehead=next(o for o in game if o.get('anatomical_region')=='head');add_socket(gamehead,bpy.context.scene.collection,spawn)
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=str(OUT/(BASE+'.glb')),export_format='GLB',use_selection=True,export_skins=False,export_animations=False,export_extras=True);verified_palette_materials=patch_export_palette(OUT/(BASE+'.glb'))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(OUT/(BASE+'.glb')));verify=[o for o in bpy.data.objects if o.type=='MESH'];audit(verify)
assert len(verify)==count and triangles(verify)==expected_triangles;assert max(abs(a-b) for a,b in zip(dimensions(verify),expected_dims))<1e-5;assert not any(o.type=='ARMATURE' for o in bpy.data.objects)
ih=next(o for o in verify if o.get('anatomical_region')=='head');ij=next(o for o in verify if o.get('anatomical_region')=='jaw');isocket=bpy.data.objects[SOCKET];assert ij.parent==ih and isocket.parent==ih and len(ih.data.color_attributes)>0
assert (isocket.matrix_world.translation-spawn).length<1e-5;assert ((isocket.matrix_world.to_3x3()@Vector((0,0,1))).normalized()-AIM).length<1e-5
rest=ih.matrix_basis.copy();s0=isocket.matrix_world.copy();ih.matrix_basis=rest@Matrix.Rotation(math.radians(15),4,'Z');bpy.context.view_layer.update();assert (isocket.matrix_world.translation-s0.translation).length>.10
ih.matrix_basis=rest;bpy.context.view_layer.update();rest=ij.matrix_basis.copy();tip=max(ij.data.vertices,key=lambda v:v.co.length);p0=ij.matrix_world@tip.co;h0=ih.matrix_world.copy();ij.matrix_basis=rest@Matrix.Rotation(math.radians(15),4,'X');bpy.context.view_layer.update();assert (ij.matrix_world@tip.co-p0).length>.04 and matrix_delta(isocket.matrix_world,s0)<1e-5 and matrix_delta(ih.matrix_world,h0)<1e-7
ij.matrix_basis=rest;bpy.context.view_layer.update()
with bpy.data.libraries.load(str(OUT/(BASE+'.blend')),link=False) as (src,dst):dst.collections=['STUDIO | Preview only'];dst.worlds=['Soul Cat studio']
scene=bpy.context.scene
for c in dst.collections:scene.collection.children.link(c)
scene.world=dst.worlds[0];scene.camera=bpy.data.objects['SoulCat_PreviewCamera'];scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=True;scene.render.resolution_x=1700;scene.render.resolution_y=1150;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.30;scene.render.filepath=str(OUT/(BASE+'_GLB_Check.png'));bpy.ops.render.render(write_still=True)
report={'asset':'Red Soul Cat','unchanged_source_geometry_and_UV_meshes':len(character),'pose_preserved_within':1e-6,'source_triangles':source_triangles,'export_meshes':count,'export_triangles':expected_triangles,'dimensions_m':expected_dims,'armatures':0,'UV_meshes':count,'degenerate_triangles':0,'eye_vertex_colors_exported':True,'palette_materials_verified':verified_palette_materials,'source_and_export_jaw_motion_passed':True,'mouth_origin_verified':True,'mouth_marker_follows_head':True,'mouth_marker_independent_of_jaw':True,'flame_asset_meshes':len(fire_parts),'flame_asset_triangles':fire_triangles,'fire_asset_clean_import_passed':True,'preview_nozzle_stays_at_mouth':True,'preview_direction_verified':True,'engine_attack_logic_included':False,'files_sha256':{name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in [BASE+'.blend',BASE+'.glb',BASE+'_FireBreath.glb',BASE+'_Attack_Preview.blend']}}
(OUT/'validation_report.json').write_text(json.dumps(report,indent=2));exec((WORK/'package.py').read_text())
print('RED_SOUL_CAT_VALIDATED',json.dumps(report),flush=True)
