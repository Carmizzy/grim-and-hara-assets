import bpy,bmesh,math
from mathutils import Vector,Matrix
from math import pi,sin,cos
parts=[];bones={}
def material(name,color,rough=.68,metal=0,emission=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1);p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Specular IOR Level'].default_value=.22
    if emission:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission
    return m
def reg(o,name,mat,bone='chest'):
    o.name=name
    for c in list(o.users_collection):c.objects.unlink(o)
    asset.objects.link(o)
    if mat:o.data.materials.append(mat)
    o['animation_bone']=bone;parts.append(o);return o
def mesh(name,v,f,mat,bone='chest'):
    d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(name,d);asset.objects.link(o);reg(o,name,mat,bone)
    normalfix(o)
    for p in d.polygons:p.use_smooth=True
    return o
def normalfix(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
def apply(o,m):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=m.name);o.select_set(False)
def ell(name,p,r,mat,bone='chest',seg=32,rings=20):
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=p)
    o=reg(bpy.context.object,name,mat,bone);o.scale=r;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for f in o.data.polygons:f.use_smooth=True
    o.select_set(False);return o
def smooth_path(points,steps=5):
    out=[];n=len(points)
    for i in range(n-1):
        a,b,c,d=[Vector(points[max(0,min(n-1,k))]) for k in [i-1,i,i+1,i+2]]
        for j in range(steps):
            t=j/steps;out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    out.append(Vector(points[-1]));return out
def sweep(name,points,radii,mat,bone='chest',n=12,steps=5):
    rows=smooth_path([(*p,r) for p,r in zip(points,radii)],steps);v=[]
    for i,row in enumerate(rows):
        p=Vector(row[:3]);r=max(.0005,row[3]);tangent=Vector(rows[min(len(rows)-1,i+1)][:3])-Vector(rows[max(0,i-1)][:3]);tangent.normalize()
        ref=Vector((0,1,0)) if abs(tangent.y)<.9 else Vector((0,0,1));a=tangent.cross(ref).normalized();b=a.cross(tangent).normalized()
        for j in range(n):v.append(tuple(p+r*(a*cos(2*pi*j/n)+b*sin(2*pi*j/n))))
    f=[tuple(reversed(range(n)))]+[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]+[tuple((len(rows)-1)*n+j for j in range(n))]
    return mesh(name,v,f,mat,bone)
def capsule(name,a,b,r,mat,bone='chest',depth=None):
    a,b=Vector(a),Vector(b);o=ell(name,(a+b)/2,(r,depth or r,(b-a).length/2+r),mat,bone,24,14)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((0,0,1)).rotation_difference(b-a);return o
def union(name,objects,voxel=.0015,decimate=.75,bone='head'):
    for o in objects:parts.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;o['animation_bone']=bone;parts.append(o)
    m=o.modifiers.new('Continuous sculpted bone','REMESH');m.mode='VOXEL';m.voxel_size=voxel;m.use_smooth_shade=True;apply(o,m)
    m=o.modifiers.new('Soft organic bone','SMOOTH');m.factor=.45;m.iterations=4;apply(o,m)
    if decimate<1:
        m=o.modifiers.new('Controlled sculpt density','DECIMATE');m.ratio=decimate;apply(o,m)
    for p in o.data.polygons:p.use_smooth=True
    return o
def remove(o):
    if o in parts:parts.remove(o)
    bpy.data.objects.remove(o,do_unlink=True)
def carve(o,cutter,label):
    m=o.modifiers.new(label,'BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=cutter;apply(o,m);remove(cutter)
def bone(name,head,tail,parent=None):bones[name]=(Vector(head),Vector(tail),parent)
def uv(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.10,island_margin=.025);bpy.ops.object.mode_set(mode='OBJECT');o.select_set(False)
