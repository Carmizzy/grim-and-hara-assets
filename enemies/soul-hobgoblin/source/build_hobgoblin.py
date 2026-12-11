"""Author the Soul Hobgoblin in Blender 4.4, including a starter deform rig."""
import bpy, math, os, sys, json, random
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
sys.path.insert(0,HERE)
from character_geometry import Geometry
random.seed(1192026)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name!='Collection':bpy.data.collections.remove(c)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
G=Geometry();CRACKS=[]
for name,color,metal,rough,glow in [
    ('Soul_Skin',(.07,.0025,.022),0,.64,0),('Muscle_Plum',(.12,.004,.042),0,.64,0),('Skin_Crimson',(.20,.003,.027),0,.61,0),
    ('Mane_Crimson',(.16,.0015,.014),0,.6,0),('Mane_Red',(.30,.003,.025),0,.58,0),('Mane_Shadow',(.04,.001,.009),0,.68,0),
    ('Bone',(.50,.32,.15),0,.56,0),('Bone_Light',(.66,.47,.25),0,.55,0),('Bone_Shadow',(.24,.12,.045),0,.67,0),
    ('Socket',(.012,.004,.014),0,.52,0),('Wraps',(.53,.37,.20),0,.9,0),('Wrap_Edges',(.26,.14,.07),0,.92,0),
    ('Leather',(.18,.067,.026),0,.84,0),('Leather_Light',(.29,.12,.047),0,.83,0),('Leather_Dark',(.095,.026,.012),0,.91,0),
    ('Soul_Crack',(.95,.16,.006),0,.4,2.5),('Soul_Core',(1,.47,.025),0,.4,3.5),('Crack_Border',(.43,.005,.018),0,.6,0),
    ('Studio_Ground',(.18,.14,.20),0,.9,0)]:G.material(name,color,metal,rough,glow)

def faceplate(group,mat,points,depth=.035):
    n=len(points);vs=points+[(x,y+depth,z) for x,y,z in points]
    G.poly(group,mat,vs,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def bez(group,mat,pts,r,n=12,flat=1):G.bezier(group,mat,pts,r,n=n,steps=18,flatten=flat)
def crack(group,points,r=.009):
    CRACKS.append((group,points,r))

# Organic torso and head core. Body components will be voxel-fused into one skin.
G.loft('Body','Soul_Skin',[(0,.13,1.02),(0,.12,1.18),(0,.10,1.40),(0,.07,1.63),(0,.05,1.82),(0,.10,1.97),(0,.12,2.04)],[.25,.27,.23,.31,.40,.35,.24],20,.73)
G.loft('Body','Soul_Skin',[(0,.12,1.97),(0,-.03,2.10),(0,-.24,2.17)],[.23,.19,.18],16,.82)
G.sphere('Body','Soul_Skin',(0,-.31,2.19),(.255,.24,.29),24,16)
G.loft('Body','Soul_Skin',[(0,-.42,2.18),(0,-.59,2.10),(0,-.67,1.99)],[.17,.15,.085],16,.72)
for s in [-1,1]:
    G.sphere('Body','Soul_Skin',(s*.20,-.105,1.79),(.25,.17,.19),20,12)
    G.sphere('Body','Soul_Skin',(s*.46,.055,1.89),(.25,.225,.23),20,12)
    G.sphere('Body','Soul_Skin',(s*.14,-.075,1.52),(.115,.095,.11),16,10)
    G.sphere('Body','Soul_Skin',(s*.12,-.07,1.36),(.1,.085,.095),16,10)

limbs={
 'L':{'s':1,'shoulder':(.48,.035,1.90),'elbow':(.77,0,1.49),'wrist':(.91,-.21,1.07),'palm':(.99,-.34,.91),'hip':(.23,.12,1.13),'knee':(.46,.10,.76),'hock':(.55,.23,.29),'ball':(.65,-.13,.115)},
 'R':{'s':-1,'shoulder':(-.48,.035,1.90),'elbow':(-.69,-.22,1.55),'wrist':(-.94,-.43,1.14),'palm':(-1.03,-.49,.96),'hip':(-.23,.12,1.13),'knee':(-.56,-.28,1.00),'hock':(-.45,.03,.31),'ball':(-.60,-.25,.115)}}
finger_paths={};bone_specs=[]
for side,d in limbs.items():
    s=d['s'];a,b,c=[Vector(d[k]) for k in ['shoulder','elbow','wrist']]
    mid=a.lerp(b,.45)+Vector((0,-.045,.025))
    G.loft('Body','Soul_Skin',[tuple(a),tuple(mid),tuple(b)],[.19,.165,.115],16,.95)
    G.sphere('Body','Soul_Skin',tuple(mid),(.17,.155,.20),16,10)
    mid2=b.lerp(c,.42)
    G.loft('Body','Soul_Skin',[tuple(b),tuple(mid2),tuple(c)],[.12,.13,.078],16,.9)
    p=Vector(d['palm']);G.loft('Body','Soul_Skin',[tuple(c),tuple(c.lerp(p,.5)),tuple(p)],[.078,.105,.14],16,.57)
    G.sphere('Body','Soul_Skin',tuple(p),(.15,.085,.15),16,10)
    y=p.y;z=p.z
    paths=[
      [(s*.88,y,z+.03),(s*.74,y-.08,z-.04),(s*.70,y-.12,z-.18),(s*.76,y-.18,z-.25)],
      [(s*.91,y-.04,z-.07),(s*.85,y-.18,z-.23),(s*.86,y-.20,z-.39),(s*.92,y-.24,z-.46)],
      [(s*1.04,y-.015,z-.08),(s*1.14,y-.12,z-.25),(s*1.16,y-.16,z-.43),(s*1.12,y-.23,z-.50)],
      [(s*1.15,y+.025,z-.025),(s*1.30,y-.07,z-.21),(s*1.34,y-.15,z-.39),(s*1.30,y-.23,z-.47)]]
    finger_paths[side]=paths
    for j,points in enumerate(paths):
        G.loft('Body','Soul_Skin',points,[.067,.059,.043,.032],12,.9)
        p0,p1,p2,p3=[Vector(q) for q in points]
        # Keratin claws curve away from the fingertip, with a dark root collar.
        tangent=(p3-p2).normalized();tip=p3+tangent*.16+Vector((-s*.035,-.035,-.045))
        control=[tuple(p3-tangent*.03),tuple(p3+tangent*.06),tuple(tip+Vector((s*.03,.025,.06))),tuple(tip)]
        bez('Hand_Claws_'+side,'Bone_Light',control,.036,12)
        bone_specs.append(('finger%d_%s'%(j,side),points[0],points[-1],'hand_'+side))
    # Hunched haunches and long digitigrade shins.
    hip,knee,hock,ball=[Vector(d[k]) for k in ['hip','knee','hock','ball']]
    thighmid=hip.lerp(knee,.42)+Vector((s*.035,0,.045))
    G.loft('Body','Soul_Skin',[tuple(hip),tuple(thighmid),tuple(knee)],[.20,.225,.135],18,.9)
    G.sphere('Body','Soul_Skin',tuple(knee),(.15,.16,.15),18,12)
    calf=knee.lerp(hock,.42)+Vector((0,.04,0))
    G.loft('Body','Soul_Skin',[tuple(knee),tuple(calf),tuple(hock),tuple(ball)],[.125,.12,.070,.10],16,.8)
    G.sphere('Body','Soul_Skin',tuple(ball),(.19,.19,.09),16,10)
    for j in range(3):
        x=ball.x+(j-1)*.115;y0=ball.y-.06;y1=ball.y-.26-(.045 if j==1 else 0)
        G.loft('Body','Soul_Skin',[(x,y0,.13),(x+(j-1)*.018,y1,.09)],[.065,.047],12,.75)
        bez('Foot_Claws_'+side,'Bone_Light',[(x+(j-1)*.018,y1+.02,.10),(x+(j-1)*.023,y1-.08,.105),(x+(j-1)*.025,y1-.19,.03),(x+(j-1)*.025,y1-.21,.02)],.053,12)
    bez('Heel_Spurs_'+side,'Bone',[(hock.x,hock.y+.03,hock.z+.04),(hock.x,hock.y+.17,hock.z+.13),(hock.x,hock.y+.25,hock.z+.19),(hock.x,hock.y+.29,hock.z+.24)],.045,10)
    # Wrapped distal forearms. Shallow grooves keep each layer legible.
    axis=(c-b).normalized();u=axis.cross(Vector((0,0,1))).normalized();v=axis.cross(u)
    for j in range(7):
        t0=.40+j*.078;t1=t0+.074
        p0=b.lerp(c,t0);p1=b.lerp(c,t1);r=.122-(t0-.4)*.055
        G.loft('Forearm_Wraps_'+side,'Wraps',[tuple(p0),tuple(p1)],[r,r-.002],16)
        pts=[tuple(p0+(u*math.cos(a)+v*math.sin(a))*(r+.002)) for a in [k*math.tau/40 for k in range(41)]]
        G.path('Forearm_Wraps_'+side,'Wrap_Edges',pts,.005,5)
    bez('Elbow_Spur_'+side,'Mane_Crimson',[(b.x+s*.065,b.y+.06,b.z),(b.x+s*.16,b.y+.09,b.z+.11),(b.x+s*.16,b.y+.10,b.z+.24),(b.x+s*.11,b.y+.12,b.z+.30)],.075,12,.6)

# Angular bone face, deliberately asymmetric in depth to make a snarling mask.
faceplate('Bone_Mask','Bone_Light',[(-.21,-.40,2.37),(0,-.47,2.43),(.21,-.40,2.37),(.15,-.63,2.25),(0,-.70,2.22),(-.15,-.63,2.25)],.055)
for s in [-1,1]:
    faceplate('Eye_Sockets','Socket',[(s*.055,-.71,2.20),(s*.22,-.63,2.27),(s*.24,-.64,2.16),(s*.10,-.74,2.10)],.025)
    faceplate('Soul_Eyes','Soul_Core',[(s*.08,-.753,2.18),(s*.19,-.69,2.225),(s*.185,-.705,2.167),(s*.10,-.76,2.133)],.012)
    faceplate('Eye_Pupils','Socket',[(s*.137,-.773,2.201),(s*.150,-.770,2.206),(s*.146,-.777,2.151),(s*.137,-.778,2.15)],.004)
    G.loft('Bone_Mask','Bone_Light',[(s*.035,-.71,2.245),(s*.17,-.65,2.29),(s*.285,-.50,2.33)],[.035,.048,.008],10,.7)
    faceplate('Bone_Mask','Bone',[(s*.245,-.58,2.19),(s*.21,-.68,2.13),(s*.145,-.76,1.99),(s*.07,-.76,1.95),(s*.12,-.67,2.10)],.045)
    # Pointed cheek fins and elfin ears sweep toward the mane.
    bez('Cheek_Horns','Bone',[(s*.21,-.49,2.25),(s*.35,-.40,2.35),(s*.46,-.09,2.40),(s*.57,.05,2.42)],.075,12,.55)
    faceplate('Ears','Skin_Crimson',[(s*.18,-.19,2.22),(s*.35,-.08,2.38),(s*.66,.20,2.42),(s*.43,.18,2.15)],.045)
    faceplate('Ears','Mane_Shadow',[(s*.27,-.20,2.24),(s*.36,-.08,2.33),(s*.57,.14,2.39),(s*.40,.09,2.21)],.014)
faceplate('Bone_Mask','Bone_Light',[(0,-.71,2.25),(.065,-.77,2.12),(0,-.835,2.035),(-.065,-.77,2.12)],.055)
faceplate('Nose_Mouth','Socket',[(-.044,-.83,2.105),(.044,-.83,2.105),(0,-.859,2.035)],.015)
faceplate('Nose_Mouth','Socket',[(-.145,-.725,2.055),(.145,-.725,2.055),(.105,-.78,1.945),(0,-.80,1.91),(-.105,-.78,1.945)],.035)
faceplate('Bone_Mask','Bone',[(0,-.79,1.90),(.11,-.755,1.95),(.07,-.76,1.88),(0,-.78,1.86),(-.07,-.76,1.88),(-.11,-.755,1.95)],.04)
for j in range(6):
    x=-.105+j*.042;z=2.03-.018*abs(x)/.11
    G.loft('Teeth','Bone_Light',[(x,-.76,z),(x,-.785,z-.055)],[.018,.001],8,.55)
for s in [-1,1]:
    bez('Teeth','Bone_Light',[(s*.115,-.72,2.06),(s*.14,-.76,2.01),(s*.12,-.80,1.95),(s*.09,-.81,1.925)],.032,10)

# Forward forehead horns and the swept ivory crown.
for s in [-1,1]:
    bez('Head_Horns','Bone_Light',[(s*.10,-.48,2.33),(s*.11,-.43,2.55),(s*.23,-.26,2.71),(s*.34,-.13,2.77)],.085,16,.8)
    bez('Head_Horns','Bone',[(s*.23,-.15,2.31),(s*.33,.05,2.53),(s*.52,.29,2.68),(s*.68,.40,2.65)],.10,16,.85)
    for j in range(3):
        y=.16+j*.19;z=2.15-j*.06
        bez('Back_Spines','Bone',[(s*.26,y,z),(s*.41,y+.21,z+.23),(s*.60,y+.40,z+.25),(s*.73,y+.50,z+.14)],.09-j*.01,12,.65)

# Dense crimson blades form the iconic swept mane, with a darker underlayer.
for j in range(17):
    t=j/16;x=(t-.5)*.65;y=-.10+abs(x)*.25;z=2.33-abs(x)*.30
    tipx=x*1.7+random.uniform(-.04,.04);tipy=.63+random.uniform(.08,.44);tipz=2.53+(.18 if j%3==0 else 0)-abs(x)*.15
    bez('Crimson_Mane',random.choice(['Mane_Crimson','Mane_Red','Mane_Shadow']),[(x,y,z),(x*1.3,y+.18,z+.34),(tipx,tipy-.20,tipz+.08),(tipx,tipy,tipz)],random.uniform(.09,.14),12,.38)
for s in [-1,1]:
    for j in range(5):
        y=.02+j*.15;z=2.16-j*.035
        bez('Crimson_Mane','Mane_Crimson' if j%2 else 'Mane_Red',[(s*.18,y,z),(s*.45,y+.13,z+.14),(s*.64,y+.35,z+.13),(s*(.69-j*.035),y+.52,z+.02)],.105,12,.40)

# Leather belt and torn, layered loincloth.
G.ring('Belt','Leather_Dark',(0,.09,1.205),.285,.05,n=48)
for j in range(9):
    a=math.pi+j*math.pi/8
    G.sphere('Belt','Bone',(math.cos(a)*.29,.09+math.sin(a)*.29,1.22),(.038,.032,.043),10,6)
faceplate('Bone_Clasp','Bone',[(-.13,-.218,1.24),(0,-.27,1.34),(.13,-.218,1.24),(0,-.275,1.12)],.045)
faceplate('Bone_Clasp','Socket',[(-.045,-.284,1.24),(0,-.294,1.28),(.045,-.284,1.24),(0,-.294,1.19)],.01)
for back in [False,True]:
    yy=.30 if back else -.17
    for j in range(6):
        x=-.235+j*.094;tip=.53+random.uniform(-.06,.15)
        vertices=[(x-.065,yy,1.17),(x+.065,yy,1.17),(x+.057,yy-.015,.86),(x+.04,yy-.035,.82),(x+.022,yy-.04,tip),(x-.008,yy-.09,tip+.075),(x-.06,yy-.01,.85)]
        faceplate('Tattered_Loincloth',random.choice(['Leather','Leather_Light','Leather_Dark']),vertices,.016)
for s in [-1,1]:
    for j in range(4):
        y=.02+j*.09
        faceplate('Hip_Leather','Leather_Dark' if j%2 else 'Leather',[(s*.19,y,1.18),(s*.33,y+.03,1.17),(s*(.37-j*.015),y-.01,.97),(s*.28,y-.01,1.03)],.014)

# Soul fissures follow the chest and arms, kept orange against the deep skin.
crack('Shoulder_Fissures',[(.34,-.15,2.04),(.42,-.202,1.98),(.38,-.221,1.91)],.011)
crack('Shoulder_Fissures',[(.42,-.205,1.98),(.54,-.16,1.985),(.59,-.12,1.94)],.010)
crack('Chest_Fissures',[(-.14,-.20,1.78),(-.09,-.237,1.69),(.005,-.24,1.66),(.04,-.22,1.55)],.007)
crack('Chest_Fissures',[(.005,-.24,1.66),(.12,-.22,1.71),(.16,-.20,1.66)],.006)
crack('Rib_Fissures',[(.17,-.07,1.59),(.15,-.14,1.54),(.11,-.16,1.50),(.13,-.15,1.43)],.008)
for side,d in limbs.items():
    s=d['s'];p=Vector(d['palm']);y=p.y
    crack('Hand_Fissures_'+side,[(p.x,y-.085,p.z+.12),(p.x+s*.03,y-.096,p.z+.04),(p.x+s*.08,y-.095,p.z-.02)],.006)
    knee=Vector(d['knee']);crack('Leg_Fissures_'+side,[(knee.x-s*.04,knee.y-.153,knee.z+.1),(knee.x+s*.055,knee.y-.15,knee.z-.01),(knee.x+s*.025,knee.y-.115,knee.z-.14)],.005)

# Finalize separate parts, fuse and smooth the continuous deforming skin.
G.finalize()
body=next(o for o in G.objects if o['category']=='Body')
bpy.context.view_layer.objects.active=body;body.select_set(True)
remesh=body.modifiers.new('Unified organic skin','REMESH');remesh.mode='VOXEL';remesh.voxel_size=.018;remesh.use_smooth_shade=True
bpy.ops.object.modifier_apply(modifier=remesh.name)
smooth=body.modifiers.new('Sculpt smoothing','SMOOTH');smooth.factor=.75;smooth.iterations=5;bpy.ops.object.modifier_apply(modifier=smooth.name)
dec=body.modifiers.new('Balanced character density','DECIMATE');dec.ratio=.72;bpy.ops.object.modifier_apply(modifier=dec.name)
body.select_set(False)

# Project thin fissure strips onto the finished skin, avoiding floating tubes.
for group,points,r in CRACKS:
    if group not in G.collections:
        co=bpy.data.collections.new(group);scene.collection.children.link(co);G.collections[group]=co
    for mat,width,offset in [('Crack_Border',r*1.65,.001),('Soul_Crack',r,.003),('Soul_Core',r*.28,.0045)]:
        vs=[];faces=[];valid=[]
        for first,last in zip(points,points[1:]):
            p,q=Vector(first),Vector(last);d=q-p;length=math.hypot(d.x,d.z)
            if length<1e-6:continue
            side=Vector((-d.z/length,0,d.x/length));steps=max(3,int(length/.013))
            base=len(vs)
            for j in range(steps+1):
                center=p.lerp(q,j/steps)
                for sign in [-1,1]:
                    v=center+side*width*sign
                    hit,loc,n,index=body.ray_cast(Vector((v.x,-3,v.z)),Vector((0,1,0)))
                    vs.append((v.x,(loc.y if hit else center.y)-offset,v.z))
                    valid.append(hit)
            for j in range(steps):
                face=(base+j*2,base+j*2+1,base+(j+1)*2+1,base+(j+1)*2)
                if all(valid[k] for k in face):faces.append(face)
        me=bpy.data.meshes.new(group+'_'+mat);me.from_pydata(vs,[],faces);me.update()
        ob=bpy.data.objects.new(group+'__'+mat,me);G.collections[group].objects.link(ob);me.materials.append(G.materials[mat]);ob['category']=group;ob['asset_id']='soul-hobgoblin';G.objects.append(ob)
flat_groups=['Bone_Mask','Eye_Sockets','Soul_Eyes','Nose_Mouth','Bone_Clasp','Tattered_Loincloth','Hip_Leather']
for ob in G.objects:
    for p in ob.data.polygons:p.use_smooth=ob['category'] not in flat_groups

# Named starter deform rig. The reference crouch is the actual rest/bind pose.
bone_specs += [
 ('root',(0,.13,.05),(0,.13,.45),None),('pelvis',(0,.12,1.0),(0,.10,1.24),'root'),
 ('spine',(0,.10,1.24),(0,.08,1.64),'pelvis'),('chest',(0,.08,1.64),(0,.10,1.98),'spine'),
 ('neck',(0,.10,1.98),(0,-.18,2.14),'chest'),('head',(0,-.18,2.14),(0,-.38,2.40),'neck')]
for side,d in limbs.items():
    bone_specs += [('clavicle_'+side,(0,.10,1.91),d['shoulder'],'chest'),
        ('upperarm_'+side,d['shoulder'],d['elbow'],'clavicle_'+side),
        ('forearm_'+side,d['elbow'],d['wrist'],'upperarm_'+side),
        ('hand_'+side,d['wrist'],d['palm'],'forearm_'+side),
        ('thigh_'+side,d['hip'],d['knee'],'pelvis'),('shin_'+side,d['knee'],d['hock'],'thigh_'+side),
        ('foot_'+side,d['hock'],(d['ball'][0],d['ball'][1]-.28,.10),'shin_'+side)]
armdata=bpy.data.armatures.new('Soul_Hobgoblin_Skeleton');arm=bpy.data.objects.new('Soul_Hobgoblin_Rig',armdata);scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for name,head,tail,parent in bone_specs:
    bone=armdata.edit_bones.new(name);bone.head=head;bone.tail=tail;bone.use_deform=name!='root'
for name,head,tail,parent in bone_specs:
    if parent:armdata.edit_bones[name].parent=armdata.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT');armdata.display_type='OCTAHEDRAL';arm.show_in_front=False;arm['rest_pose']='Reference crouch; no animation clips';arm['rig_scope']='Starter deform rig, no IK/control rig'
segments={name:(Vector(a),Vector(b)) for name,a,b,parent in bone_specs if name!='root'}
def dist(p,a,b):
    ab=b-a;t=max(0,min(1,(p-a).dot(ab)/ab.length_squared));return (p-a-ab*t).length
def rigid_bone(group):
    if group in ['Bone_Mask','Eye_Sockets','Soul_Eyes','Eye_Pupils','Nose_Mouth','Teeth','Cheek_Horns','Ears','Head_Horns','Crimson_Mane']:return 'head'
    if group=='Back_Spines':return 'chest'
    if group in ['Belt','Bone_Clasp','Tattered_Loincloth','Hip_Leather']:return 'pelvis'
    if group=='Shoulder_Fissures':return 'upperarm_L'
    if group in ['Chest_Fissures','Rib_Fissures']:return 'spine'
    for side in ['L','R']:
        if group in ['Forearm_Wraps_'+side]:return 'forearm_'+side
        if group=='Elbow_Spur_'+side:return 'upperarm_'+side
        if group in ['Foot_Claws_'+side,'Heel_Spurs_'+side]:return 'foot_'+side
        if group=='Leg_Fissures_'+side:return 'shin_'+side
        if group=='Hand_Fissures_'+side:return 'hand_'+side
    return None
for ob in G.objects:
    group=ob['category'];rigid=rigid_bone(group)
    if rigid:
        vg=ob.vertex_groups.new(name=rigid);vg.add(list(range(len(ob.data.vertices))),1,'REPLACE')
    else:
        if group.startswith('Hand_Claws_'):
            side=group[-1];candidates={k:v for k,v in segments.items() if k.startswith('finger') and k.endswith(side)}
        else:candidates=segments
        vgs={name:ob.vertex_groups.new(name=name) for name in candidates}
        for v in ob.data.vertices:
            nearest=sorted((dist(v.co,a,b),name) for name,(a,b) in candidates.items())[:3]
            raw=[(1/(d+.045)**4,name) for d,name in nearest];total=sum(w for w,n in raw)
            for w,name in raw:vgs[name].add([v.index],w/total,'REPLACE')
    modifier=ob.modifiers.new('Soul Hobgoblin deform','ARMATURE');modifier.object=arm;modifier.use_deform_preserve_volume=False
    ob.parent=arm

def export_rigged():
    bpy.ops.object.select_all(action='DESELECT');arm.select_set(True)
    for o in G.objects:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'exports','soul-hobgoblin-rigged.glb'),export_format='GLB',use_selection=True,export_extras=True,export_apply=False,export_skins=True,export_animations=False,export_yup=True)
def export_static():
    copies=[]
    bpy.ops.object.select_all(action='DESELECT')
    for ob in G.objects:
        copy=bpy.data.objects.new(ob.name+'_static',ob.data);scene.collection.objects.link(copy);copy.matrix_world=ob.matrix_world.copy()
        copy['category']=ob['category'];copy['asset_id']='soul-hobgoblin';copies.append(copy);copy.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'exports','soul-hobgoblin-static.glb'),export_format='GLB',use_selection=True,export_extras=True,export_apply=True,export_skins=False,export_animations=False,export_yup=True)
    for copy in copies:bpy.data.objects.remove(copy,do_unlink=True)
export_rigged();export_static();bpy.ops.object.select_all(action='DESELECT')
deps=bpy.context.evaluated_depsgraph_get();count=0
for ob in G.objects:
    me=ob.evaluated_get(deps).to_mesh();me.calc_loop_triangles();count+=len(me.loop_triangles);ob.evaluated_get(deps).to_mesh_clear()
minimum=[min(v.co[i] for o in G.objects for v in o.data.vertices) for i in range(3)]
maximum=[max(v.co[i] for o in G.objects for v in o.data.vertices) for i in range(3)]
stats={'asset':'soul-hobgoblin','game':'Grim and Hara','blenderVersion':bpy.app.version_string,'triangles':count,'meshObjects':len(G.objects),'materials':len(G.materials)-1,'bones':len(bone_specs),'heightMeters':round(maximum[2]-minimum[2],3),'widthMeters':round(maximum[0]-minimum[0],3),'boundsBlender':{'min':minimum,'max':maximum},'restPose':'Crouched concept pose','animations':0,'rigType':'Starter deform rig, no IK/control rig','fingerCountPerHand':4}
with open(os.path.join(ROOT,'exports','build-report.json'),'w') as f:json.dump(stats,f,indent=2)
metadata={'schemaVersion':1,'id':'soul-hobgoblin','game':'Grim and Hara','units':'meters','nativeCoordinates':'Blender Z-up, forward -Y, right-handed','exportCoordinates':'glTF Y-up, forward +Z, right-handed','conversion':'[x, y, z] -> [x, z, -y]','assets':{'static':'soul-hobgoblin-static.glb','rigged':'soul-hobgoblin-rigged.glb'},'heightMeters':stats['heightMeters'],'bones':[{'name':n,'parent':p} for n,a,b,p in bone_specs],'notes':['Crouched reference pose is the rest/bind pose.','No animation clips, IK controls, collisions, AI or custom-engine integration.','Body is voxel-fused and decimated; this is a starter deformation mesh, not hand-retopologized production topology.','Face mask, bone horns, mane, claws, wraps and cloth are separately editable material meshes.','Unseen back details were inferred from the single supplied reference.']}
with open(os.path.join(ROOT,'exports','soul-hobgoblin.asset.json'),'w') as f:json.dump(metadata,f,indent=2)

# Studio presentation, excluded from both character exports.
stage=bpy.data.collections.new('Presentation_Only');scene.collection.children.link(stage)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.035));ground=bpy.context.object;ground.name='Studio_ground';ground.data.materials.append(G.materials['Studio_Ground'])
for c in list(ground.users_collection):c.objects.unlink(ground)
stage.objects.link(ground)
world=bpy.data.worlds.new('Muted violet studio');scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.12,.19,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45
def area(name,p,target,color,power,size):
    ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.color=color;ld.shape='DISK';ld.size=size
    ob=bpy.data.objects.new(name,ld);stage.objects.link(ob);ob.location=p;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
area('Warm key',(-3.3,-4.5,6),(0,0,1.4),(1,.81,.65),600,4)
area('Cool plum fill',(3.5,-2.8,3.2),(0,0,1.5),(.58,.50,1),350,3)
area('Crimson rim',(1,3,4.7),(0,0,1.5),(1,.075,.16),350,2.5)
area('Bone crown rim',(-2,2.7,5),(0,0,1.8),(1,.66,.29),250,2)
def camera(name,p,target,scale):
    ld=bpy.data.cameras.new(name);ld.type='ORTHO';ld.ortho_scale=scale;ob=bpy.data.objects.new(name,ld);stage.objects.link(ob);ob.location=p;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();return ob
hero=camera('Camera_Three_Quarter',(4.8,-9.2,3.1),(0,-.08,1.4),3.45)
front=camera('Camera_Front',(0,-9,2.15),(0,-.08,1.4),3.4)
back=camera('Camera_Back',(4.7,8,3.1),(0,.1,1.4),3.45)
scene.camera=hero;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.resolution_x=1400;scene.render.resolution_y=1400;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
scene['asset_id']='soul-hobgoblin';scene['character_height_m']=stats['heightMeters'];scene['rig_type']=stats['rigType']
notes=bpy.data.texts.new('START_HERE');notes.write('SOUL HOBGOBLIN — GRIM & HARA\nBased on the supplied reference. Crouched reference pose is the rest/bind pose.\nSelect Soul_Hobgoblin_Rig in Pose Mode for basic posing. No IK or animation clips.\nBody is a fused organic mesh; bone mask, mane, horns, claws, wraps and cloth are separate.\nPresentation_Only holds the ground, cameras and studio lights and is excluded from export.\nStatic and rigged GLBs use Y-up meters. See docs/HANDOFF.md.\n')
bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'soul-hobgoblin.blend'))
print('HOBGOBLIN_BUILD_COMPLETE '+json.dumps(stats),flush=True)
if '--no-render' not in sys.argv:
    for cam,name in [(hero,'soul-hobgoblin-three-quarter'),(front,'soul-hobgoblin-front'),(back,'soul-hobgoblin-back')]:
        scene.camera=cam;scene.render.filepath=os.path.join(ROOT,'renders',name+'.png');bpy.ops.render.render(write_still=True)
    print('HOBGOBLIN_RENDERS_COMPLETE',flush=True)
