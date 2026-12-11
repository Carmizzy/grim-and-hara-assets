"""Deterministic Blender 4.4 authoring script. Run blender -b --python source/build_map.py."""
import bpy, math, random, json, os, sys
from mathutils import Vector
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'exports')
random.seed(11819)
R = 36.0  # Latest user request: substantially larger arena, human-scale props.
WALL_H = 8.68
SEAL_SCALE = 1.8
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name != 'Collection': bpy.data.collections.remove(c)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1
M, BUCKETS, COLLECTIONS = {}, {}, {}

def material(name, color, metallic=0, rough=.82, emission=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    if emission:
        p.inputs['Emission Color'].default_value = (*color, 1)
        p.inputs['Emission Strength'].default_value = emission
    M[name] = m
    return name

for i in range(8):
    t = i / 7
    material('Basalt_%02d'%i, (.105+.085*t,.095+.075*t,.15+.10*t))
    material('Paving_%02d'%i, (.15+.12*t,.14+.11*t,.19+.12*t),rough=.7)
material('Mortar',(.045,.036,.063))
material('Iron',(.045,.04,.065),.78,.36)
material('Iron_Edge',(.14,.12,.19),.65,.38)
material('Bronze',(.39,.22,.09),.6,.4)
material('Bone',(.68,.61,.46),.1,.6)
material('Inlay_Dark',(.075,.045,.11),.2,.52)
material('Banner_Plum',(.26,.025,.11),0,.92)
material('Banner_Edge',(.48,.14,.22),0,.83)
material('Wood',(.17,.085,.044),0,.88)
material('Wood_Light',(.27,.14,.073),0,.82)
material('Flame_Amber',(1,.23,.012),0,.35,3)
material('Flame_Core',(1,.72,.12),0,.3,5)
material('Runes',(.32,.1,.65),.2,.45,1.4)
material('Recess',(.022,.016,.032))
material('Damp_Stone',(.07,.061,.095),.25,.19)

def bucket(group, mat):
    return BUCKETS.setdefault((group,mat),[[],[]])

def poly(group, mat, vertices, faces):
    v,f = bucket(group,mat); n = len(v)
    v.extend(vertices); f.extend([tuple(n+i for i in face) for face in faces])

def cube(group,mat,center,size,angle=0):
    x,y,z=center; a,b,c=(s*.5 for s in size); co,si=math.cos(angle),math.sin(angle)
    vs=[(x+u*co-v*si,y+u*si+v*co,z+w) for u,v,w in
        [(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]]
    poly(group,mat,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

def wedge(group,mat,r0,r1,a0,a1,z0,z1):
    vs=[(r*math.cos(a),r*math.sin(a),z) for z in (z0,z1) for r,a in [(r0,a0),(r1,a0),(r1,a1),(r0,a1)]]
    poly(group,mat,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

def cylinder(group,mat,p1,p2,r,n=8,r2=None):
    p1,p2=Vector(p1),Vector(p2); axis=(p2-p1).normalized()
    v=axis.cross(Vector((0,0,1)))
    if v.length < .01: v=axis.cross(Vector((0,1,0)))
    v.normalize(); w=axis.cross(v)
    vs=[tuple(p+rr*(math.cos(i*math.tau/n)*v+math.sin(i*math.tau/n)*w))
        for p,rr in [(p1,r),(p2,r if r2 is None else r2)] for i in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    poly(group,mat,vs,faces)

def ellipsoid(group,mat,center,size,n=12,rings=7):
    vs=[]
    for j in range(rings+1):
        ph=math.pi*j/rings
        for i in range(n):
            th=math.tau*i/n
            vs.append(tuple(center[k]+size[k]*q for k,q in enumerate((math.sin(ph)*math.cos(th),math.sin(ph)*math.sin(th),math.cos(ph)))))
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(rings) for i in range(n)]
    poly(group,mat,vs,faces)

def torus(group,mat,center,r,tube,axis='Z',n=48,m=6):
    vs=[]
    for i in range(n):
        a=math.tau*i/n
        for j in range(m):
            b=math.tau*j/m
            q=((r+tube*math.cos(b))*math.cos(a),(r+tube*math.cos(b))*math.sin(a),tube*math.sin(b))
            if axis=='X': q=(q[2],q[0],q[1])
            if axis=='Y': q=(q[0],q[2],q[1])
            vs.append(tuple(center[k]+q[k] for k in range(3)))
    faces=[(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)]
    poly(group,mat,vs,faces)

def local(theta,u,r,z):
    return (r*math.cos(theta)-u*math.sin(theta),r*math.sin(theta)+u*math.cos(theta),z)

def flat_shape(group,mat,points,z):
    poly(group,mat,[(x,y,z) for x,y in points],[tuple(range(len(points)))])

def skull_2d(group, center, scale, plane='floor', theta=0):
    # Own graphic: faceted skull with dark eyes and individually defined teeth.
    outline=[(-.67,.16),(-.66,.58),(-.43,.91),(0,1.03),(.43,.91),(.66,.58),(.67,.16),(.48,-.12),(.31,-.19),(.31,-.59),(-.31,-.59),(-.31,-.19),(-.48,-.12)]
    shapes=[('Bone',outline),('Inlay_Dark',[(-.5,.35),(-.19,.42),(-.08,.17),(-.23,-.02),(-.46,.06)]),('Inlay_Dark',[(.5,.35),(.46,.06),(.23,-.02),(.08,.17),(.19,.42)]),('Inlay_Dark',[(-.12,-.19),(0,.03),(.12,-.19)])]
    for x in [-.19,0,.19]: shapes.append(('Inlay_Dark',[(x-.025,-.59),(x+.025,-.59),(x+.025,-.34),(x-.025,-.34)]))
    for idx,(mat,points) in enumerate(shapes):
        if plane=='floor': vs=[(center[0]+x*scale,center[1]+y*scale,center[2]+idx*.001) for x,y in points]
        else: vs=[local(theta,x*scale,center[0]-.015*idx,center[1]+y*scale) for x,y in points]
        poly(group,mat,vs,[tuple(reversed(range(len(vs)))) if plane!='floor' else tuple(range(len(vs)))])

# Foundation and individually chamfered radial paving. Combat floor is z=0.
cylinder('Foundation','Mortar',(0,0,-.7),(0,0,-.12),R+1.05,192)
cylinder('Floor','Inlay_Dark',(0,0,-.13),(0,0,-.025),3.15*SEAL_SCALE,128)
floor_rings=[]
r0=3.18*SEAL_SCALE
while r0<R:
    r1=min(R+.1,r0+1.25)
    count=round(math.tau*((r0+r1)/2)/1.35/8)*8
    floor_rings.append((r0,r1,count));r0=r1+.045
for ring,(r0,r1,count) in enumerate(floor_rings):
    offset=(ring%2)*math.pi/count
    for i in range(count):
        a=i*math.tau/count+offset
        wedge('Floor','Paving_%02d'%random.randrange(8),r0+random.uniform(0,.02),r1,a+.004,a+math.tau/count-.004,-.15,random.uniform(-.012,.012))
torus('Seal','Bronze',(0,0,.012),3.12*SEAL_SCALE,.075,n=128)
torus('Seal','Bone',(0,0,.012),2.62*SEAL_SCALE,.038,n=128)
skull_2d('Seal',(0,0,.025),1.43*SEAL_SCALE)
for i in range(8):
    a=i*math.tau/8
    p=lambda r,t:(r*SEAL_SCALE*math.cos(t),r*SEAL_SCALE*math.sin(t))
    flat_shape('Seal','Bone',[p(2.30,a-.1),p(3.0,a),p(2.30,a+.1),p(2.50,a)],.03)
    # Outer luminous tick marks, kept sparse so the seal still looks carved.
    wedge('Seal','Runes',3.26*SEAL_SCALE,3.42*SEAL_SCALE,a-.028,a+.028,.003,.022)

# Broken seams and sparse damp patches interrupt the otherwise orderly paving.
for i in range(240):
    a=random.random()*math.tau;r=random.uniform(6.8,R-1.2)
    x,y=r*math.cos(a),r*math.sin(a);direction=random.random()*math.tau
    for j in range(3):
        nx=x+math.cos(direction)*random.uniform(.13,.33);ny=y+math.sin(direction)*random.uniform(.13,.33)
        cylinder('Floor_Detail','Mortar',(x,y,.017),(nx,ny,.017),.011,4)
        x,y=nx,ny;direction+=random.uniform(-.6,.6)
for i in range(30):
    a=random.random()*math.tau;r=random.uniform(10,R-1.6);x,y=r*math.cos(a),r*math.sin(a)
    points=[(x+math.cos(j*math.tau/12)*random.uniform(.28,.7),y+math.sin(j*math.tau/12)*random.uniform(.15,.4)) for j in range(12)]
    flat_shape('Floor_Detail','Damp_Stone',points,.018)

# Sealed approach staircase outside the south gate; combat stays inside the cell.
for i in range(6):
    h=.18*(6-i)
    cube('Entry_Stairs','Basalt_04',(0,-R-1.1-i*.48,-1.08+h/2),(3.1,.5,h))
    cube('Entry_Stairs','Basalt_06',(-1.7,-R-1.1-i*.48,-.4+h/2),(.32,.5,h+.55))
    cube('Entry_Stairs','Basalt_06',(1.7,-R-1.1-i*.48,-.4+h/2),(.32,.5,h+.55))

# Eight wall sectors, grouped separately for engine cutaway control.
for row in range(14):
    count=240; dz=.62
    for i in range(count):
        a=(i+(row%2)*.5)*math.tau/count
        mid=a+math.pi/count
        nearest=round(mid/(math.tau/8))*(math.tau/8)
        u=(R+.2)*math.sin(mid-nearest)
        z=(row+.5)*dz
        opening=abs(u)<1.58 and (z<2.15 or (u*u+(z-2.1)**2)<1.58**2)
        if opening: continue
        sector=int((mid%math.tau)/(math.tau/16))
        group='Wall_%02d'%sector
        wedge(group,'Basalt_%02d'%random.randrange(8),R+.03+random.uniform(-.035,.015),R+.92,a+.0009,a+math.tau/count-.0009,row*dz+.02,(row+1)*dz-.02)
for i in range(240):
    a=i*math.tau/240
    wedge('Wall_Trim','Basalt_05',R-.1,R+1.07,a+.0009,a+math.tau/240-.0009,WALL_H+.0,WALL_H+.28)
    # low perimeter plinth interrupted at each gate
    u=R*math.sin(a-round(a/(math.tau/8))*(math.tau/8))
    if abs(u)>1.6: wedge('Wall_Trim','Basalt_02',R-.16,R+1,a+.0009,a+math.tau/240-.0009,.04,.28)

enemy_starts=[]; lights=[]
for k in range(8):
    a=k*math.tau/8; group='Alcove_%02d'%k
    # Dark alcove back / side boxes, gate about 0.45m behind the wall face.
    cube(group,'Recess',local(a,0,R+1.45,1.7),(3.2,1.1,3.4),a+math.pi/2)
    for u in [-1.52,1.52]:
        for row in range(4): cube(group,'Basalt_%02d'%(3+row%3),local(a,u,R-.06,row*.53+.28),(.44,.65,.5),a+math.pi/2)
    for j in range(11):
        t0=j*math.pi/11+.015; t1=(j+1)*math.pi/11-.015
        vs=[]
        for r in [R-.39,R+.27]:
            for radius,t in [(1.3,t0),(1.78,t0),(1.78,t1),(1.3,t1)]: vs.append(local(a,radius*math.cos(t),r,2.12+radius*math.sin(t)))
        poly(group,'Basalt_%02d'%(j%6+2),vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for j in range(9):
        u=(j-4)*.275; top=2.1+math.sqrt(max(0,1.27**2-u*u))
        cylinder(group,'Iron',local(a,u,R+.42,.1),local(a,u,R+.42,top),.047,8)
        cylinder(group,'Iron_Edge',local(a,u,R+.42,top-.16),local(a,u,R+.42,top+.02),.075,4,r2=0)
    for z in [.45,1.6,2.28]:
        cylinder(group,'Iron_Edge',local(a,-1.22,R+.42,z),local(a,1.22,R+.42,z),.065,8)
    torus(group,'Bronze',local(a,0,R+.31,1.25),.12,.032,axis='X' if k%2==0 else 'Y',n=12)
    enemy_starts.append({'id':'enemy_%02d'%k,'position':[round((R-3)*math.cos(a),4),0,round(-(R-3)*math.sin(a),4)],'forward':[round(-math.cos(a),4),0,round(math.sin(a),4)]})
    # Banner on the wall between alcoves, with scalloped / torn hem.
    b=a+math.pi/8; bg='Banners'
    verts=[local(b,u*1.35,R-.28+(.07 if j%2 else 0),z+2.5) for j,(u,z) in enumerate([(-.65,5.1),(.65,5.1),(.65,3.0),(.34,3.13),(.08,2.85),(-.15,3.1),(-.43,2.91),(-.65,3.09)])]
    poly(bg,'Banner_Plum',verts,[tuple(reversed(range(len(verts))))])
    cylinder(bg,'Bronze',local(b,-1.05,R-.31,7.64),local(b,1.05,R-.31,7.64),.047)
    skull_2d(bg,(R-.37,6.5),.64,'wall',b)

# Sixteen torches with geometry flames; export lights separately via manifest.
for i in range(48):
    a=(i+.5)*math.tau/48; group='Torches'
    cube(group,'Iron',local(a,0,R-.14,2.45),(.22,.18,.55),a)
    cylinder(group,'Iron_Edge',local(a,0,R-.15,2.2),local(a,0,R-.87,2.8),.07)
    cylinder(group,'Wood',local(a,0,R-.9,2.45),local(a,0,R-.9,3.1),.085)
    cylinder(group,'Iron',local(a,0,R-.9,2.84),local(a,0,R-.9,3.02),.15,8,r2=.22)
    ellipsoid(group,'Flame_Amber',local(a,0,R-.9,3.21),(.17,.17,.39),n=7,rings=5)
    ellipsoid(group,'Flame_Core',local(a,0,R-.92,3.16),(.09,.09,.23),n=7,rings=5)
    cylinder(group,'Flame_Amber',local(a,0,R-.9,3.34),local(a,.12,R-.88,3.74),.1,5,r2=0)
    pos=local(a,0,R-1.17,3.35)
    light_data=bpy.data.lights.new('TorchLight_%02d'%i,'POINT');light_data.energy=160;light_data.color=(1,.30,.055);light_data.shadow_soft_size=.65
    ob=bpy.data.objects.new(light_data.name,light_data);scene.collection.objects.link(ob);ob.location=pos
    lights.append({'id':ob.name,'position':[round(pos[0],4),round(pos[2],4),round(-pos[1],4)],'color':[1,.3,.055],'intensity':32,'range':8})

# Vault: segmented dome, complete in Blender and GLB, optional hidden camera layer.
for row in range(22):
    t0=row/22; t1=(row+1)/22
    r0=R+.45-(R+.45-5.8)*t0; r1=R+.45-(R+.45-5.8)*t1
    z0=WALL_H+.28+7.7*math.sin(t0*math.pi/2);z1=WALL_H+.28+7.7*math.sin(t1*math.pi/2)
    for j in range(192):
        a0=(j+(row%2)*.5)*math.tau/192+.00045;a1=a0+math.tau/192-.0009
        vs=[(r*math.cos(a),r*math.sin(a),z) for r,z in [(r0,z0),(r1,z1),(r0+.25,z0+.3),(r1+.25,z1+.3)] for a in [a0,a1]]
        poly('Vault','Basalt_%02d'%random.randrange(8),vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
torus('Vault','Iron_Edge',(0,0,16.69),5.8,.18,n=128)
for u in [i*.65 for i in range(-8,9)]:
    span=math.sqrt(5.75**2-u*u)
    cylinder('Vault','Iron',(u,-span,16.76),(u,span,16.76),.065,8)
    cylinder('Vault','Iron',(-span,u,16.78),(span,u,16.78),.065,8)

# Human-scale buttresses and stone vault ribs emphasize the enlarged room.
for i in range(16):
    a=(i+.5)*math.tau/16
    for j in range(12):
        cube('Buttresses','Basalt_03',local(a,0,R-.22,j*.71+.38),(.74,.72,.67),a)
    cube('Buttresses','Basalt_06',local(a,0,R-.25,.3),(1.12,.96,.55),a)
    cube('Buttresses','Basalt_06',local(a,0,R-.25,8.6),(1.02,.96,.42),a)
    for j in range(24):
        t0=j/24;t1=(j+1)/24
        p0=local(a,0,R+.2-(R+.2-5.8)*t0,WALL_H+.23+7.7*math.sin(t0*math.pi/2))
        p1=local(a,0,R+.2-(R+.2-5.8)*t1,WALL_H+.23+7.7*math.sin(t1*math.pi/2))
        cylinder('Vault','Basalt_06',p0,p1,.19,6)

# Crates remain in the outer lane. Collider JSON shares their transforms exactly.
colliders=[]
crate_specs=[]
for degrees in [-154,-26,22,146]:
    a=math.radians(degrees)
    for j in range(5):
        x,y,_=local(a,(j-2)*1.35,R-1.7-(j%2)*1.05,0)
        crate_specs.append((x,y,random.uniform(.9,1.4),random.uniform(.85,1.25),a+random.uniform(-.3,.3)))
for idx,(x,y,w,h,a) in enumerate(crate_specs):
    group='Props_Crates';z=h/2
    cube(group,'Wood',(x,y,z),(w,w,h),a)
    co,si=math.cos(a),math.sin(a)
    def cp(u,v,zz):return(x+u*co-v*si,y+u*si+v*co,zz)
    for u in [-w*.43,w*.43]:
        for v in [-w*.51,w*.51]:cube(group,'Wood_Light',cp(u,v,z),(.12,.08,h+.08),a)
    for zz in [.12,h-.1]:
        for v in [-w*.52,w*.52]:cube(group,'Wood_Light',cp(0,v,zz),(w+.1,.1,.13),a)
        for u in [-w*.52,w*.52]:cube(group,'Iron',cp(u,0,zz),(.07,w+.04,.09),a)
    for v in [-w*.535,w*.535]:
        cylinder(group,'Wood_Light',cp(-w*.4,v,.2),cp(w*.4,v,h-.15),.065,4)
        cylinder(group,'Wood_Light',cp(w*.4,v,.2),cp(-w*.4,v,h-.15),.065,4)
    colliders.append({'id':'crate_%02d'%idx,'shape':'box','center':[x,z,-y],'halfExtents':[w/2,h/2,w/2],'yaw':a,'layer':'solid'})

# Suspended iron cages / chains, above floor with safe peripheral footprint.
cage_positions=[local((i+.25)*math.tau/8,0,R-1.6,0)[:2] for i in range(8)]
for idx,(x,y) in enumerate(cage_positions):
    group='Props_Cages';r=.57;bottom=1.15;top=2.65
    for z in [bottom,bottom+.15,top-.12,top]:torus(group,'Iron_Edge',(x,y,z),r,.052,n=16)
    cylinder(group,'Iron',(x,y,bottom-.05),(x,y,bottom),r,16)
    for j in range(12):
        a=j*math.tau/12
        cylinder(group,'Iron',(x+r*math.cos(a),y+r*math.sin(a),bottom),(x+r*math.cos(a),y+r*math.sin(a),top),.036,6)
        cylinder(group,'Iron',(x+r*math.cos(a),y+r*math.sin(a),top),(x,y,3.15),.035,6)
    for j in range(29):torus(group,'Iron_Edge',(x,y,3.2+j*.19),.12,.032,axis='X' if j%2 else 'Y',n=12)
    colliders.append({'id':'cage_%02d'%idx,'shape':'cylinder','center':[x,1.7,-y],'radius':.66,'height':3.4,'layer':'solid'})

# Scatter low chips; visual-only, no snagging collision in the combat lane.
for i in range(300):
    a=random.random()*math.tau;r=random.uniform(R-1.5,R-.4)
    ellipsoid('Rubble','Basalt_%02d'%random.randrange(8),(r*math.cos(a),r*math.sin(a),.07),(.12+random.random()*.13,.08+random.random()*.1,.07+random.random()*.12),n=5,rings=3)

objects=[]
for (group,mat),(verts,faces) in BUCKETS.items():
    if group not in COLLECTIONS:
        c=bpy.data.collections.new(group);scene.collection.children.link(c);COLLECTIONS[group]=c
    mesh=bpy.data.meshes.new(group+'_'+mat);mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(group+'__'+mat,mesh);COLLECTIONS[group].objects.link(ob);mesh.materials.append(M[mat]);objects.append(ob)
    ob['map_id']='the-cell';ob['category']=group
    ob['camera_cutaway']=group in ['Vault','Wall_Trim'] or (group.startswith('Wall_') and int(group[5:])>=8)
    ob['roof']=group=='Vault'
    if group in ['Floor'] or group.startswith('Wall_') or group.startswith('Alcove_'):
        bevel=ob.modifiers.new('Hand-cut edges','BEVEL');bevel.width=.025 if group=='Floor' else .035;bevel.segments=1
        bevel.affect='EDGES'
        normal=ob.modifiers.new('Weighted stone normals','WEIGHTED_NORMAL');normal.keep_sharp=True;normal.weight=50
    # Correct winding for custom n-gons and all closed solids.
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');ob.select_set(False)

markers=[{'id':'player_start','kind':'player','position':[0,0,19],'forward':[0,0,-1]},
         {'id':'entry_gate','kind':'gate','position':[0,0,R-.3],'forward':[0,0,-1]},
         {'id':'training_center','kind':'trigger','position':[0,0,0],'radius':5.7},
         {'id':'reset_station','kind':'trigger','position':[-20,0,22],'radius':1.6}]+[dict(s,kind='enemy') for s in enemy_starts]
for m in markers:
    ob=bpy.data.objects.new(m['id'],None);scene.collection.objects.link(ob);ob.empty_display_type='ARROWS';ob.empty_display_size=.6
    x,y,z=m['position'];ob.location=(x,-z,y);ob['kind']=m['kind'];objects.append(ob)

manifest={'schemaVersion':1,'id':'the-cell','title':'The Cell','game':'Grim and Hara',
    'units':'meters','coordinateSystem':{'handedness':'right','up':'+Y','north':'-Z','blenderToExport':'[x, z, -y]','yawConvention':'positive rotation about +Y; same numeric angle as Blender +Z'},
    'assets':{'visual':'the-cell.glb','collision':'the-cell-collision.glb'},
    'bounds':{'arenaRadius':R,'playableRadius':R-.45,'floorY':0,'ceilingY':16.9},
    'player':{'radius':.38,'height':1.75,'speed':5.2},
    'collision':{'floor':{'shape':'disk','radius':R,'y':0},'boundary':{'shape':'inside_cylinder','radius':R-.45,'minY':0,'maxY':WALL_H},'obstacles':colliders},
    'markers':markers,'lights':lights,
    'camera':{'position':[0,70,60],'target':[0,0,0],'fov':48,'cutawayProperty':'camera_cutaway'},
    'navigation':{'type':'flat_disk_with_obstacles','radius':R-.45,'agentRadius':.38,'note':'Generate engine navmesh from simplified collision; the JSON is a footprint description, not a baked navmesh.'},
    'training':{'enemySpawnIds':[s['id'] for s in enemy_starts],'initialCount':3,'maxAlive':8,'respawnDelay':2.0,'resetMarker':'reset_station'},
    'rendering':{'doubleSidedMaterials':['Banner_Plum','Bone','Inlay_Dark'],'roofCategory':'Vault','recommendedAmbient':[.18,.14,.3],'oculusLight':{'position':[0,19,0],'color':[.5,.6,1],'intensity':150}},
    'provenance':{'authoring':'Procedural mesh authoring in Blender 4.4; no paid generation or stock assets','reference':'User-supplied concept, source/concept-reference.png','referenceRights':'User-provided; ownership/licensing not independently verified'}}
with open(os.path.join(OUT,'the-cell.map.json'),'w') as f:json.dump(manifest,f,indent=2)

# Simplified collision meshes: actual ring wall, floor cylinder, boxes and cage cylinders.
before=set(BUCKETS)
for i in range(192):wedge('Collision','Mortar',R-.45,R+.95,i*math.tau/192,(i+1)*math.tau/192,-.3,WALL_H)
cylinder('Collision','Mortar',(0,0,-.4),(0,0,0),R,192)
for c in colliders:
    x,y,z=c['center']
    if c['shape']=='box':cube('Collision','Mortar',(x,-z,y),(c['halfExtents'][0]*2,c['halfExtents'][2]*2,c['halfExtents'][1]*2),c['yaw'])
    else:cylinder('Collision','Mortar',(x,-z,0),(x,-z,c['height']),c['radius'],12)
verts,faces=BUCKETS[('Collision','Mortar')]
me=bpy.data.meshes.new('Simplified_Collision');me.from_pydata(verts,[],faces);me.update()
co=bpy.data.collections.new('Collision_Export');scene.collection.children.link(co)
col=bpy.data.objects.new('COL_TheCell',me);co.objects.link(col);col['collision_only']=True;col.display_type='WIRE';col.hide_render=True
bpy.ops.object.select_all(action='DESELECT');col.select_set(True);bpy.context.view_layer.objects.active=col
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'the-cell-collision.glb'),export_format='GLB',use_selection=True,export_extras=True,export_materials='NONE',export_yup=True)
col.select_set(False);col.hide_set(True)

# Export authored map only: no Blender-only preview lights/cameras/collision.
for ob in objects:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'the-cell.glb'),export_format='GLB',use_selection=True,export_extras=True,export_yup=True,export_lights=False,export_cameras=False,export_apply=True)
bpy.ops.object.select_all(action='DESELECT')

# Render staging, kept in editable source, not baked into engine assets.
world=bpy.data.worlds.new('Dungeon ambience') if not bpy.data.worlds else bpy.data.worlds[0]
scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.08,.065,.15,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.4
def area(name,pos,color,power,size,target=(0,0,0)):
    ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.color=color;ld.shape='DISK';ld.size=size
    ob=bpy.data.objects.new(name,ld);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
area('Oculus moonlight',(0,0,19),(.39,.48,1),11000,11)
area('Cool fill',(0,-19,11),(.4,.31,.75),3500,22,(0,5,2))
area('Seal wash',(0,1,13),(.7,.64,1),4500,13)
def camera(name,pos,target,lens):
    d=bpy.data.cameras.new(name);d.lens=lens;ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=pos
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();return ob
hero=camera('Camera_Interior',(0,-R+3,4.3),(0,5,6),19)
top=camera('Camera_Layout',(0,-.01,95),(0,-1,0),35)
top.data.type='ORTHO';top.data.ortho_scale=81
top.location=(0,-1,95);top.rotation_euler=(0,0,0)
scene.render.engine='CYCLES';scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.resolution_x=1600;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.camera=hero
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA'
            a.spaces.active.shading.color_type='MATERIAL'
notes=bpy.data.texts.new('START_HERE')
notes.write('THE CELL — GRIM & HARA\nLarge model revision: 72 m interior diameter, 8.68 m walls, approximately 16.9 m ceiling.\nComplete editable architecture. No gameplay implementation required.\nHide collection Vault to inspect the floor. Camera_Layout is a true overhead camera.\nGLB and JSON use Y-up meters; native Blender uses Z-up meters.\nSee docs/ENGINE_HANDOFF.md.\n')
scene['arena_diameter_m']=72.0
scene['floor_area_m2']=round(math.pi*R*R,1)
scene['README']='Map authored for Grim and Hara. Export GLB and JSON use Y-up meters. Collection Vault contains complete roof. Collision_Export contains simplified collision. See docs/ENGINE_HANDOFF.md.'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'source','the-cell.blend'))
deps=bpy.context.evaluated_depsgraph_get();triangles=0
for ob in objects:
    if ob.type!='MESH':continue
    ev=ob.evaluated_get(deps);mesh=ev.to_mesh();mesh.calc_loop_triangles();triangles+=len(mesh.loop_triangles);ev.to_mesh_clear()
report={'arenaDiameterMeters':R*2,'floorAreaSquareMeters':round(math.pi*R*R,1),'wallHeightMeters':WALL_H,'ceilingHeightMeters':16.9,'meshObjects':sum(o.type=='MESH' for o in objects),'triangles':triangles,'materials':len(M),'markers':len(markers),'collisionObstacles':len(colliders),'blenderVersion':bpy.app.version_string,'exportYUp':True}
with open(os.path.join(OUT,'build-report.json'),'w') as f:json.dump(report,f,indent=2)
print('MAP_BUILD_COMPLETE '+json.dumps(report),flush=True)
if '--no-render' not in sys.argv:
    scene.render.filepath=os.path.join(ROOT,'renders','the-cell-interior.png');bpy.ops.render.render(write_still=True)
    for ob in objects:
        if ob.get('roof'):ob.hide_render=True
    scene.camera=top;scene.render.resolution_x=1400;scene.render.resolution_y=1400;scene.render.filepath=os.path.join(ROOT,'renders','the-cell-layout.png');bpy.ops.render.render(write_still=True)
    print('MAP_RENDERS_COMPLETE',flush=True)
