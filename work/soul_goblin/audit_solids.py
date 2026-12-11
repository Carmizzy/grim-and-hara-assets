import bpy,bmesh,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'outputs'/'Soul_Goblin'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'Soul_Goblin.blend'))
result=[]
for o in bpy.data.objects:
    if o.type!='MESH' or 'anatomical_region' not in o or o.get('intentional_open_surface'):continue
    bm=bmesh.new();bm.from_mesh(o.data);bad=[e for e in bm.edges if not e.is_manifold]
    if bad:result.append({'name':o.name,'bad_edges':len(bad),'edges':[{'faces':len(e.link_faces),'points':[list(v.co) for v in e.verts]} for e in bad[:6]]})
    bm.free()
print('SOLID_AUDIT',json.dumps(result),flush=True)
