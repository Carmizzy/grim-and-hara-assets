"""Batched mesh and organic loft helpers for the Soul Hobgoblin."""
import bpy, math
from mathutils import Vector

class Geometry:
    def __init__(self):
        self.materials={};self.buckets={};self.objects=[];self.collections={}
    def material(self,name,color,metal=0,rough=.8,glow=0):
        m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
        p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
        if glow:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=glow
        self.materials[name]=m;return m
    def poly(self,group,mat,vs,faces):
        v,f=self.buckets.setdefault((group,mat),[[],[]]);n=len(v);v.extend(vs);f.extend(tuple(n+i for i in face) for face in faces)
    def box(self,g,m,p,size,a=0):
        x,y,z=p;hx,hy,hz=[q/2 for q in size];c,s=math.cos(a),math.sin(a)
        v=[(x+u*c-w*s,y+u*s+w*c,z+t) for u,w,t in [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),(-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]]
        self.poly(g,m,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def tube(self,g,m,p,q,r,n=8,r2=None):
        p,q=Vector(p),Vector(q);axis=q-p
        if axis.length<1e-6:return
        axis.normalize();u=axis.cross(Vector((0,0,1)))
        if u.length<.01:u=axis.cross(Vector((0,1,0)))
        u.normalize();v=axis.cross(u);r2=r if r2 is None else r2
        pts=[tuple(c+rr*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*v)) for c,rr in [(p,r),(q,r2)] for i in range(n)]
        faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.poly(g,m,pts,faces)
    def sphere(self,g,m,p,scale,n=12,rings=7):
        vs=[]
        for j in range(rings+1):
            ph=math.pi*j/rings
            for i in range(n):
                th=math.tau*i/n;v=(math.sin(ph)*math.cos(th),math.sin(ph)*math.sin(th),math.cos(ph))
                vs.append(tuple(p[k]+v[k]*scale[k] for k in range(3)))
        self.poly(g,m,vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(rings) for i in range(n)])
    def ring(self,g,m,p,r,tube,axis='Z',n=48,sides=6):
        vs=[]
        for i in range(n):
            a=i*math.tau/n
            for j in range(sides):
                b=j*math.tau/sides;q=((r+tube*math.cos(b))*math.cos(a),(r+tube*math.cos(b))*math.sin(a),tube*math.sin(b))
                if axis=='Y':q=(q[0],q[2],q[1])
                elif axis=='X':q=(q[2],q[0],q[1])
                vs.append(tuple(p[k]+q[k] for k in range(3)))
        self.poly(g,m,vs,[(i*sides+j,((i+1)%n)*sides+j,((i+1)%n)*sides+(j+1)%sides,i*sides+(j+1)%sides) for i in range(n) for j in range(sides)])
    def path(self,g,m,points,r,n=6,taper=False):
        for i,(p,q) in enumerate(zip(points,points[1:])):
            self.tube(g,m,p,q,r*(1-i/len(points)*.9) if taper else r,n,r*(1-(i+1)/len(points)*.9) if taper else r)
    def loft(self,g,m,points,radii,n=12,flatten=1):
        pts=[Vector(p) for p in points];vs=[]
        for j,p in enumerate(pts):
            axis=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
            u=axis.cross(Vector((0,1,0)))
            if u.length<.01:u=axis.cross(Vector((1,0,0)))
            u.normalize();v=axis.cross(u)
            for i in range(n):
                a=i*math.tau/n;vs.append(tuple(p+radii[j]*(u*math.cos(a)+v*math.sin(a)*flatten)))
        faces=[tuple(reversed(range(n))),tuple(range((len(pts)-1)*n,len(pts)*n))]
        faces += [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pts)-1) for i in range(n)]
        self.poly(g,m,vs,faces)
    def bezier(self,g,m,control,r0,r1=0,n=10,steps=16,flatten=1):
        p=[Vector(v) for v in control];pts=[];radii=[]
        for j in range(steps+1):
            t=j/steps;s=1-t;pts.append(tuple(s*s*s*p[0]+3*s*s*t*p[1]+3*s*t*t*p[2]+t*t*t*p[3]));radii.append(max(.001,r0*(1-t)**.8+r1*t))
        self.loft(g,m,pts,radii,n,flatten)
    def plate(self,g,m,points,z,depth=.1):
        n=len(points);vs=[(x,y,z-depth) for x,y in points]+[(x,y,z) for x,y in points]
        self.poly(g,m,vs,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    def leaf(self,g,m,start,end,width,fold=.12):
        a,b=Vector(start),Vector(end);d=b-a;side=d.cross(Vector((0,0,1)))
        if side.length<.01:side=Vector((1,0,0))
        side.normalize();mid=a+d*.48
        pts=[tuple(a),tuple(mid+side*width),tuple(b),tuple(mid-side*width),tuple(mid+Vector((0,0,fold)))]
        self.poly(g,m,pts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(4,1,0),(4,2,1),(4,3,2),(4,0,3)])
    def finalize(self,bevel_groups=()):
        for (g,m),(vs,faces) in self.buckets.items():
            if g not in self.collections:
                c=bpy.data.collections.new(g);bpy.context.scene.collection.children.link(c);self.collections[g]=c
            me=bpy.data.meshes.new(g+'_'+m);me.from_pydata(vs,[],faces);me.update()
            ob=bpy.data.objects.new(g+'__'+m,me);self.collections[g].objects.link(ob);me.materials.append(self.materials[m]);self.objects.append(ob)
            ob['category']=g;ob['asset_id']='soul-hobgoblin'
            if g in bevel_groups:
                mod=ob.modifiers.new('Soft timber edges','BEVEL');mod.width=.025;mod.segments=1
                mod=ob.modifiers.new('Weighted normals','WEIGHTED_NORMAL');mod.keep_sharp=True
            bpy.context.view_layer.objects.active=ob;ob.select_set(True)
            bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');ob.select_set(False)
        return self.objects
