import bpy,bmesh,json,math,hashlib,zipfile
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt,tessellate_polygon
from math import sin,cos,pi
ROOT=Path(__file__).resolve().parents[2];WORK=Path(__file__).parent;OUT=ROOT/'outputs'/'Soul_Cat'
bpy.ops.wm.read_factory_settings(use_empty=True)
asset=bpy.data.collections.new('SOUL CAT | Editable model');bpy.context.scene.collection.children.link(asset)
studio=bpy.data.collections.new('STUDIO | Preview only');bpy.context.scene.collection.children.link(studio)
exec((WORK/'base_helpers.py').read_text());exec((WORK/'geometry.py').read_text())
skin=material('Soul Cat | obsidian plum',(.038,.005,.058),.72)
muscle=material('Soul Cat | plum muscle',(.064,.008,.093),.69)
crown=material('Soul Cat | purple crown',(.095,.010,.116),.65)
earred=material('Soul Cat | crimson ear interiors',(.53,.005,.034),.69)
ivory=material('Soul Cat | ivory bone',(.76,.60,.42),.57)
enamel=material('Soul Cat | claws and fangs',(.91,.76,.54),.49)
shadow=material('Soul Cat | deep cavities',(.002,.001,.003),.90)
mouthmat=material('Soul Cat | mouth lining',(.062,.001,.007),.84)
tonguemat=material('Soul Cat | tongue',(.33,.004,.018),.74)
cuffmat=material('Soul Cat | bone foreleg cuffs',(.67,.47,.28),.63)
cuffedge=material('Soul Cat | cuff lining',(.16,.074,.032),.84)
studmat=material('Soul Cat | rounded ivory studs',(.80,.66,.46),.49,.12)
red=material('Soul Cat | scarlet fissure edge',(.94,.006,.001),.59,emission=.35)
orange=material('Soul Cat | orange fissure',(1,.09,.001),.55,emission=.75)
gold=material('Soul Cat | molten core',(1,.53,.006),.52,emission=1.20)
eyemat=material('Soul Cat | fiery soul eyes',(1,.4,.003),.35,emission=.9)
eyemat.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=(1,.22,.002,1)
vc=eyemat.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='SoulCat_EyeGlow';eyemat.node_tree.links.new(vc.outputs['Color'],eyemat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
def prism(name,outline,origin,U,V,N,back,front,mat=None,region='head'):
    origin,U,V,N=map(Vector,[origin,U,V,N]);n=len(outline);verts=[tuple(origin+U*u+V*v+N*t) for t in [back,front] for u,v in outline]
    faces=[tuple(reversed(range(n))),tuple(n+j for j in range(n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    return mesh(name,verts,faces,mat,region)
def dark_cut(o):
    o.data.materials.clear();o.data.materials.append(ivory);o.data.materials.append(shadow)
    for p in o.data.polygons:p.material_index=1
    return o
drivers={};pivots={}
exec((WORK/'body.py').read_text());exec((WORK/'head.py').read_text());exec((WORK/'details.py').read_text());exec((WORK/'stage.py').read_text())
