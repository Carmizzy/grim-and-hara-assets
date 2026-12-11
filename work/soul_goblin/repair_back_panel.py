import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
ROOT=Path(__file__).resolve().parents[2];WORK=Path(__file__).parent;OUT=ROOT/'outputs'/'Soul_Goblin'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'Soul_Goblin.blend'))
asset=bpy.data.collections['SOUL GOBLIN | Editable model'];exec((WORK/'base_helpers.py').read_text())
o=bpy.data.objects['Clothing_TornBackPanel'];mat=o.data.materials[0]
outline=[(-.132,.535),(.131,.535),(.145,.450),(.114,.420),(.122,.356),(.078,.385),(.060,.310),(.012,.343),(-.018,.297),(-.045,.360),(-.099,.342),(-.103,.413),(-.143,.438)]
flat=[Vector((x,0,z)) for x,z in outline];faces=[]
for tri in tessellate_polygon([flat]):faces.append(tuple(v if isinstance(v,int) else next(i for i,p in enumerate(flat) if (p-v).length<1e-7) for v in tri))
d=bpy.data.meshes.new('Clothing_TornBackPanel_Continuous');d.from_pydata([tuple(v) for v in flat],[],faces);d.materials.append(mat);o.data=d
bm=bmesh.new();bm.from_mesh(d);bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True);bm.to_mesh(d);bm.free()
for v in d.vertices:v.co.y=.148+(.54-v.co.z)*.10+.007*math.sin(v.co.x*66)
normalfix(o)
if sum(p.normal.y*p.area for p in d.polygons)>0:
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
for p in d.polygons:p.use_smooth=True
m=o.modifiers.new('Modeled cloth thickness','SOLIDIFY');m.thickness=.004;m.offset=-1;apply(o,m);uv(o)
bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True);bm.free();assert bad==0 and volume>0,(bad,volume)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Soul_Goblin.blend'))
print('REPAIRED_BACK_PANEL',json.dumps({'non_manifold_edges':bad,'volume_m3':volume}),flush=True)
