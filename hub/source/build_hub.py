"""Death's Bungalow: Blender 4.4 authoring, export and presentation renders."""
import bpy, math, random, os, sys, json
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
sys.path.insert(0,HERE)
from hub_geometry import Geometry
random.seed(11192026)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name!='Collection':bpy.data.collections.remove(c)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
G=Geometry();text_objects=[];light_positions=[]
for name,color,metal,rough,glow in [
    ('Sand',(.57,.38,.19),0,.95,0),('Beach',(.79,.62,.37),0,.9,0),('Soil',(.25,.23,.12),0,1,0),
    ('Ocean',(.015,.27,.40),.04,.3,.10),('Lagoon',(.028,.56,.59),.2,.3,.15),('Foam',(.32,.92,.83),.05,.4,.45),
    ('Wood',(.24,.105,.044),0,.8,0),('Wood_Light',(.43,.22,.08),0,.8,0),('Bamboo',(.56,.34,.12),0,.7,0),('Rope',(.53,.36,.15),0,.93,0),
    ('Bone',(.8,.7,.47),0,.66,0),('Dark',(.043,.025,.059),.2,.56,0),('Iron',(.085,.067,.12),.72,.33,0),('Gold',(.65,.36,.065),.65,.3,0),
    ('Coral',(.68,.058,.075),0,.8,0),('Cream',(.93,.78,.49),0,.8,0),('Purple',(.32,.055,.49),.15,.42,0),('Turquoise',(.035,.52,.49),.1,.4,0),
    ('Petal_Red',(.83,.045,.053),0,.75,0),('Petal_Pink',(.94,.12,.3),0,.72,0),('Petal_Yellow',(1,.59,.055),0,.7,0),
    ('Glow_Amber',(1,.45,.055),.05,.3,3),('Glow_Core',(1,.85,.28),0,.3,5),('Glow_Violet',(.47,.025,1),0,.3,4),('Glow_Lilac',(.83,.19,1),0,.3,5),('Glow_Cyan',(.025,.77,1),0,.3,4),
    ('Lava',(.97,.16,.012),0,.4,3),('Sky_Sun',(1,.47,.12),0,.5,2),('Map_Parchment',(.67,.49,.24),0,.94,0),('Thread',(.63,.035,.03),0,.8,0)]:G.material(name,color,metal,rough,glow)
for i in range(6):
    t=i/5;G.material('Rock_%d'%i,(.14+.12*t,.11+.11*t,.19+.16*t))
    G.material('Stone_%d'%i,(.32+.13*t,.29+.1*t,.32+.12*t),rough=.85)
    G.material('Thatch_%d'%i,(.30+.26*t,.16+.22*t,.055+.09*t),rough=.95)
    G.material('Leaf_%d'%i,(.045+.14*t,.16+.19*t,.025+.04*t),rough=.85)

def pos(cx,cy,u,v,z,a=0):return(cx+u*math.cos(a)-v*math.sin(a),cy+u*math.sin(a)+v*math.cos(a),z)
def text(g,body,p,size=.32,mat='Dark',angle=0):
    cu=bpy.data.curves.new(body[:24],'FONT');cu.body=body;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.006;cu.bevel_depth=.002
    ob=bpy.data.objects.new(g+'_'+body[:20],cu);scene.collection.objects.link(ob);ob.location=p;ob.rotation_euler=(math.pi/2,0,angle)
    cu.materials.append(G.materials[mat]);ob['category']=g;text_objects.append(ob);return ob
def plaque(g,body,p,w,h,size=.28):
    x,y,z=p;G.box(g,'Wood',(x,y+.08,z),(w+.12,.19,h+.1));G.box(g,'Cream',(x,y-.035,z),(w,.07,h))
    for xx in [-w*.45,w*.45]:G.sphere(g,'Gold',(x+xx,y-.085,z),(.045,.028,.045),8,4)
    text(g,body,(x,y-.09,z),size)
def skull(g,p,s=1,glasses=False):
    x,y,z=p;G.sphere(g,'Bone',(x,y,z+.12*s),(.47*s,.33*s,.47*s),14,9)
    G.box(g,'Bone',(x,y-.07*s,z-.29*s),(.54*s,.41*s,.29*s))
    for xx in [-.20,.20]:G.sphere(g,'Dark',(x+xx*s,y-.285*s,z+.14*s),(.15*s,.065*s,.15*s),10,6)
    G.poly(g,'Dark',[(x-.065*s,y-.367*s,z-.08*s),(x+.065*s,y-.367*s,z-.08*s),(x,y-.372*s,z+.045*s)],[(0,1,2)])
    for xx in [-.17,-.055,.055,.17]:G.box(g,'Dark',(x+xx*s,y-.286*s,z-.34*s),(.018*s,.02*s,.17*s))
    if glasses:
        for xx in [-.225,.225]:
            G.sphere(g,'Iron',(x+xx*s,y-.355*s,z+.20*s),(.225*s,.055*s,.165*s),12,6)
            G.sphere(g,'Purple',(x+xx*s,y-.403*s,z+.22*s),(.16*s,.015*s,.10*s),10,5)
        G.tube(g,'Iron',(x-.12*s,y-.395*s,z+.22*s),(x+.12*s,y-.395*s,z+.22*s),.035*s)
def flower(g,p,s=.4,front=False,pink=False):
    x,y,z=p;mat='Petal_Pink' if pink else 'Petal_Red'
    for i in range(5):
        a=i*math.tau/5
        pp=(x+math.sin(a)*s*.44,y if front else y+math.cos(a)*s*.44,z+math.cos(a)*s*.44 if front else z)
        G.sphere(g,mat,pp,(s*.35,s*.12 if front else s*.34,s*.34 if front else s*.12),8,5)
    G.sphere(g,'Petal_Yellow',(x,y-.1*s if front else y,z if front else z+.08*s),(s*.16,s*.16,s*.16),8,5)
    end=(x+s*.12,y-.5*s,z+s*.12) if front else (x+s*.15,y,z+s*.55)
    G.tube(g,'Petal_Yellow',(x,y,z),end,s*.025,5)
def light(name,p,color,power=70,r=.45):
    ld=bpy.data.lights.new(name,'POINT');ld.energy=power;ld.color=color;ld.shadow_soft_size=r
    ob=bpy.data.objects.new(name,ld);scene.collection.objects.link(ob);ob.location=p
    light_positions.append({'name':name,'position':[p[0],p[2],-p[1]],'color':list(color),'blenderWatts':power})
def lantern(g,p,s=1,lit=True):
    x,y,z=p
    G.box(g,'Glow_Amber',(x,y,z),(.25*s,.25*s,.4*s))
    for xx in [-.16,.16]:
        for yy in [-.16,.16]:G.tube(g,'Gold',(x+xx*s,y+yy*s,z-.24*s),(x+xx*s,y+yy*s,z+.24*s),.025*s,5)
    for zz in [-.26,.26]:G.box(g,'Gold',(x,y,z+zz*s),(.40*s,.40*s,.055*s))
    G.tube(g,'Gold',(x,y,z+.28*s),(x,y,z+.44*s),.21*s,6,r2=0)
    G.ring(g,'Iron',(x,y,z+.49*s),.08*s,.018*s,'Y',12)
    if lit:light('Lantern',p,(1,.43,.075),45*s,.35*s)
def bottle(g,p,s=1,mat=None):
    x,y,z=p;mat=mat or random.choice(['Purple','Turquoise','Coral','Glow_Amber'])
    G.tube(g,mat,(x,y,z),(x,y,z+.3*s),.105*s,8)
    G.tube(g,mat,(x,y,z+.3*s),(x,y,z+.4*s),.105*s,8,r2=.046*s)
    G.tube(g,mat,(x,y,z+.4*s),(x,y,z+.56*s),.046*s,8)
    G.tube(g,'Wood_Light',(x,y,z+.55*s),(x,y,z+.61*s),.052*s,8)
    G.box(g,'Cream',(x,y-.106*s,z+.17*s),(.11*s,.016*s,.12*s))
def barrel(g,p,s=1):
    x,y,z=p;G.tube(g,'Wood',(x,y,z),(x,y,z+.9*s),.39*s,12)
    for zz in [.1,.46,.81]:G.ring(g,'Iron',(x,y,z+zz*s),.4*s,.037*s,n=16)
    for j in range(12):
        a=j*math.tau/12;G.tube(g,'Wood_Light',(x+.395*s*math.cos(a),y+.395*s*math.sin(a),z+.06*s),(x+.395*s*math.cos(a),y+.395*s*math.sin(a),z+.86*s),.015*s,4)
def flame(g,p,s=1,cyan=False):
    x,y,z=p;cols=['Glow_Cyan','Foam'] if cyan else ['Glow_Violet','Glow_Lilac']
    for j in range(4):
        points=[]
        for k in range(18):
            t=k/17;a=t*5+j*math.tau/4;r=(1-t)*s*.45
            points.append((x+r*math.cos(a),y+r*math.sin(a),z+t*s*1.65))
        G.path(g,cols[j%2],points,.12*s,7,True)
    light('Soul flame',(x,y,z+s*.7),(.06,.6,1) if cyan else (.55,.07,1),200*s,1)
def brazier(g,p,s=1,cyan=False):
    x,y,z=p;G.tube(g,'Rock_1',(x,y,z),(x,y,z+.25*s),.82*s,12)
    G.tube(g,'Iron',(x,y,z+.25*s),(x,y,z+.85*s),.52*s,12,r2=.92*s)
    G.ring(g,'Gold',(x,y,z+.85*s),.92*s,.075*s,n=32)
    for i in range(5):
        a=i*math.tau/5;skull(g,(x+.64*s*math.cos(a),y+.64*s*math.sin(a),z+.4*s),.33*s)
    flame(g,(x,y,z+.8*s),s,cyan)
def stepping(g,x,y,r=.7):
    n=random.choice([6,7,8]);points=[(x+math.cos(i*math.tau/n)*r*random.uniform(.83,1.12),y+math.sin(i*math.tau/n)*r*random.uniform(.75,1.0)) for i in range(n)]
    G.plate(g,'Stone_%d'%random.randrange(6),points,.67+random.uniform(0,.03),.13)
def path(points):
    for p,q in zip(points,points[1:]):
        d=Vector(q)-Vector(p);count=max(1,int(d.length/1.25))
        for i in range(count):
            v=Vector(p)+d*i/count;stepping('Paths',v.x+random.uniform(-.12,.12),v.y+random.uniform(-.12,.12),random.uniform(.52,.72))
def thatch_roof(g,cx,cy,w,d,eave,ridge):
    x0,x1=cx-w/2,cx+w/2;y0,y1=cy-d/2,cy+d/2
    G.poly(g,'Thatch_1',[(x0,y0,eave),(cx,y0,ridge),(x1,y0,eave),(x0,y1,eave),(cx,y1,ridge),(x1,y1,eave)],[(0,3,4,1),(1,4,5,2),(0,1,2),(3,5,4)])
    for side in [-1,1]:
        for j in range(int(d/.065)):
            y=y0+j*.065;points=[]
            for k in range(9):
                t=k/8;x=cx+side*w*.5*t;z=ridge+(eave-ridge)*t+.08*math.sin(t*math.pi)+random.uniform(-.025,.025)
                points.append((x,y+random.uniform(-.045,.045),z))
            G.path(g,'Thatch_%d'%random.randrange(6),points,random.uniform(.035,.06),4)
        for j in range(int(w/2/.1)):
            t=j/(w/2/.1);x=cx+side*w*.5*t;z=ridge+(eave-ridge)*t
            G.tube(g,'Thatch_%d'%random.randrange(6),(x,y0+.08,z+.04),(x+side*.09,y0-random.uniform(.12,.35),z-.15),.055,4)
        # Overlapping shorter bundles break the long fibers into shaggy thatch.
        for row in range(9):
            t0=.04+row*.1;t1=min(1.035,t0+.17)
            for j in range(int(d/.16)):
                y=y0+j*.16+random.uniform(-.06,.06)
                p=(cx+side*w*.5*t0,y,ridge+(eave-ridge)*t0+.105)
                q=(cx+side*w*.5*t1,y+random.uniform(-.055,.055),ridge+(eave-ridge)*t1+.075)
                G.leaf(g,'Thatch_%d'%random.randrange(6),p,q,.06,.025)
    for y in [y0-.06,y1+.06]:
        G.tube(g,'Wood_Light',(x0,y,eave),(cx,y,ridge+.12),.11)
        G.tube(g,'Wood_Light',(cx,y,ridge+.12),(x1,y,eave),.11)
    G.tube(g,'Wood',(cx,y0-.2,ridge+.1),(cx,y1+.2,ridge+.1),.13)

# Island: low sand terrace with a faceted rock foundation and separate water.
N=112;outline=[]
for i in range(N):
    a=i*math.tau/N;f=1+.045*math.sin(3*a)+.04*math.cos(7*a)
    outline.append((26*f*math.cos(a),21*f*math.sin(a)))
vs=[(0,0,.55)]+[(x*.83,y*.83,.55) for x,y in outline]+[(x,y,.08) for x,y in outline]+[(x*.97,y*.97,-2.8-random.random()) for x,y in outline]
G.poly('Island_Terrain','Sand',vs,[(0,1+i,1+(i+1)%N) for i in range(N)]+[(1+i,1+N+i,1+N+(i+1)%N,1+(i+1)%N) for i in range(N)])
G.poly('Island_Cliffs','Rock_2',vs,[(1+N+i,1+2*N+i,1+2*N+(i+1)%N,1+N+(i+1)%N) for i in range(N)])
G.box('Ocean','Ocean',(0,15,-.38),(1600,1600,.15))
for j in range(3):
    for i in range(N):
        if random.random()<.3:continue
        a=i*math.tau/N;b=(i+random.uniform(.35,.9))*math.tau/N
        f=1.025+j*.022;x,y=outline[i]
        G.path('Shore_Foam','Foam' if j==0 else 'Lagoon',[(x*f,y*f,-.25),((x*math.cos(b-a)-y*math.sin(b-a))*f,(x*math.sin(b-a)+y*math.cos(b-a))*f,-.25)],.035+j*.018,5)
for i,(x,y) in enumerate(outline):
    if i%2 or y<-11 and abs(x)<15:continue
    G.sphere('Shore_Rocks','Rock_%d'%random.randrange(6),(x*.99,y*.99,random.uniform(-.25,.3)),(random.uniform(.8,1.8),random.uniform(.7,1.5),random.uniform(.8,2.0)),7,4)
for i in range(120):
    x=random.uniform(-70,70);y=random.uniform(-55,95)
    if (x/29)**2+(y/24)**2<1:continue
    G.path('Ocean_Glints',random.choice(['Foam','Lagoon']),[(x,y,-.275),(x+random.uniform(.4,1.6),y+.1,-.275)],.016,4)

# Central plaza and routes maintain open circulation between the five areas.
for x in range(-8,9):
    for y in range(-9,5):
        if (x/8)**2+((y+2)/7.8)**2>1 or random.random()<.08:continue
        stepping('Plaza',x*1.03+random.uniform(-.15,.15),y*1.03+random.uniform(-.15,.15),random.uniform(.45,.58))
for pp in [[(0,-2),(-1,2)],[(-4,0),(-15,4)],[(5,1),(14,5)],[(-6,-5),(-15,-7)],[(5,-7),(12,-11)]]:path(pp)
brazier('Plaza_Soul_Fire',(0,-3,.65),1.05)

# Main bungalow: raised timber floor, open front, complete side/rear walls.
CX,CY=-2,9;W,D=13.5,7.6;floor=1.25
for x in [CX-W/2+.35,CX,CX+W/2-.35]:
    for y in [2.3,6.0,12.4]:G.tube('Bungalow_Frame','Wood',(x,y,-.1),(x,y,1.3),.18)
for j in range(54):G.box('Bungalow_Deck','Wood_Light' if j%4 else 'Wood',(CX-W/2+j*.25,7.3,1.14),(.235,10.65,.19))
for j in range(4):G.box('Bungalow_Deck','Wood_Light',(CX,.3+j*.47,.66+j*.145),(3.5,.49,.23))
for j in range(40):G.box('Bungalow_Walls','Wood_Light' if j%5 else 'Wood',(CX-W/2+j*.34,12.75,2.92),(.325,.14,3.3))
for x in [CX-W/2,CX+W/2]:
    for j in range(21):G.box('Bungalow_Walls','Wood',(x,5.5+j*.34,2.9),(.15,.325,3.3))
for x in [CX-W/2,CX-2.4,CX+2.4,CX+W/2]:
    G.tube('Bungalow_Frame','Bamboo',(x,2.2,1.1),(x,2.2,4.1),.11)
    G.tube('Bungalow_Frame','Bamboo',(x,5.2,1.2),(x,5.2,4.9),.13)
    G.tube('Bungalow_Frame','Wood_Light',(x,2.2,3.5),(x+(.6 if x<CX else -.6),2.2,4.05),.065)
    for z in [1.45,2.2,3.0,3.7]:G.ring('Bungalow_Frame','Rope',(x,2.2,z),.115,.025,n=12)
for x in [CX-W/2+.1,CX+W/2-.1]:
    G.tube('Bungalow_Frame','Bamboo',(x,2.2,2.05),(x,5.2,2.05),.06)
    for y in [2.25,3,3.75,4.5,5.15]:G.tube('Bungalow_Frame','Wood_Light',(x,y,1.2),(x,y,2.05),.045)
G.tube('Bungalow_Frame','Wood',(CX-W/2,5.2,4.8),(CX+W/2,5.2,4.8),.16)
thatch_roof('Bungalow_Roof',CX,9,15.4,9.8,4.78,7.9)
# Front gable of weathered boards and exposed trim.
for j in range(28):
    x=CX-6.8+j*.5;h=max(0,3.05*(1-abs(x-CX)/7.6))
    if h:G.box('Bungalow_Gable','Wood',(x,4.13,4.8+h/2),(.48,.12,h))
G.poly('Porch_Roof','Thatch_2',[(CX-7.6,1.4,3.86),(CX+7.6,1.4,3.86),(CX+7.6,5.0,4.8),(CX-7.6,5.0,4.8)],[(0,1,2,3)])
for j in range(200):
    x=CX-7.6+j*.076
    G.path('Porch_Roof','Thatch_%d'%random.randrange(6),[(x,5,4.85),(x+.03,3.2,4.43),(x+random.uniform(-.05,.05),1.2,3.78-random.random()*.14)],.05,4)
G.tube('Porch_Roof','Bamboo',(CX-7.65,1.4,3.85),(CX+7.65,1.4,3.85),.09)
skull('Bungalow_Crest',(CX,3.85,6.3),1.4,True)
for x in [CX-1.1,CX+1.1]:flower('Bungalow_Crest',(x,3.7,6.1),.6,True)
plaque('Bungalow_Sign',"DEATH'S\nBUNGALOW",(CX,.85,3.53),3.3,1.18,.41)
for x in [-8,-5,1,4]:lantern('Bungalow_Lanterns',(x,2.4,3.18),.9)
lantern('Bungalow_Lanterns',(-6.4,9.7,3.65),1.1)
string=[]
for j in range(81):
    t=j/80;string.append((CX-6.7+t*13.4,1.15,3.72-.23*math.sin(t*math.pi*3)**2))
G.path('Porch_String_Lights','Iron',string,.012,4)
for j in range(21):
    t=j/20;x=CX-6.7+t*13.4;z=3.72-.23*math.sin(t*math.pi*3)**2
    G.tube('Porch_String_Lights','Iron',(x,1.15,z),(x,1.15,z-.10),.013,5)
    G.sphere('Porch_String_Lights','Glow_Amber',(x,1.15,z-.15),(.065,.065,.09),8,5)

# Warm bottle shelves, sofa, rug, a small drink table and a sagging hammock.
for cx,w in [(-6.5,3.3),(2.0,3.6)]:
    for z in [1.5,2.25,3.0,3.75]:
        G.box('Bungalow_Interior','Wood_Light',(cx,12.25,z),(w,.52,.1))
        if z>1.5:
            for j in range(9):bottle('Bungalow_Bottles',(cx-w*.44+j*w*.11,12.15,z+.05),random.uniform(.65,.95))
    for x in [cx-w/2,cx+w/2]:G.box('Bungalow_Interior','Wood',(x,12.4,2.7),(.1,.3,2.7))
G.box('Bungalow_Interior','Coral',(-4.7,6.7,1.72),(3.5,1.45,.38))
G.box('Bungalow_Interior','Coral',(-4.7,7.36,2.15),(3.5,.25,1.15))
for x in [-6.5,-2.9]:G.box('Bungalow_Interior','Wood_Light',(x,6.7,1.8),(.15,1.5,.6))
for x in [-5.8,-4.7,-3.6]:flower('Bungalow_Interior',(x,7.18,2.26),.29,True)
G.box('Bungalow_Interior','Coral',(-3.5,4.7,1.255),(4.7,2.1,.035))
for x in [-5.4,-4.9,-2.1,-1.6]:G.box('Bungalow_Interior','Cream',(x,4.7,1.279),(.12,2.0,.018))
G.tube('Bungalow_Interior','Wood',(-1.2,3.45,1.3),(-1.2,3.45,1.94),.12)
G.tube('Bungalow_Interior','Wood_Light',(-1.2,3.45,1.95),(-1.2,3.45,2.04),.65,24)
G.sphere('Bungalow_Interior','Wood',(-1.2,3.4,2.20),(.18,.17,.16),10,6)
G.tube('Bungalow_Interior','Cream',(-1.17,3.42,2.3),(-1.05,3.42,2.65),.014,5)
for x in [2.1,4.0]:G.tube('Bungalow_Interior','Bamboo',(x,6.3,1.2),(x,6.3,3.7),.09)
for j in range(17):
    y=5.85+j*.055;points=[]
    for k in range(20):
        t=k/19;points.append((1.0+4.1*t,y,2.75-.95*math.sin(t*math.pi)))
    G.path('Bungalow_Interior','Coral' if j%5<3 else 'Cream',points,.04,5)
for x in [1.0,5.1]:G.path('Bungalow_Interior','Rope',[(x,6.25,2.75),(2.1 if x<3 else 4.0,6.3,3.4)],.025)

# Surfboard and luggage at the porch steps.
G.sphere('Bungalow_Props','Coral',(-9.1,2.7,2.3),(.49,.115,1.72),16,10)
G.box('Bungalow_Props','Cream',(-9.1,2.57,2.35),(.065,.02,2.9))
for z in [1.7,2.3,2.9]:flower('Bungalow_Props',(-9.1,2.55,z),.3,True)
G.box('Bungalow_Props','Dark',(-8.0,.6,1.3),(.9,.5,1.3))
for x in [-8.37,-7.63]:G.box('Bungalow_Props','Gold',(x,.33,1.3),(.055,.035,1.1))
G.ring('Bungalow_Props','Iron',(-8,.6,2.03),.16,.035,'Y',16)
flower('Bungalow_Props',(-8,.32,1.5),.27,True)
barrel('Bungalow_Props',(-6.9,.6,.6),.9)
G.tube('Bungalow_Props','Thatch_5',(-6.9,.6,1.48),(-6.9,.6,1.51),.52,24)
G.sphere('Bungalow_Props','Thatch_3',(-6.9,.6,1.58),(.30,.30,.22),12,6)
flower('Bungalow_Props',(-6.65,.3,1.6),.18,True)
for x in [-2.4,-1.9]:
    G.sphere('Bungalow_Props','Gold',(x,-.55,.67),(.17,.36,.045),10,5)
    G.path('Bungalow_Props','Coral',[(x-.12,-.5,.7),(x,-.65,.83),(x+.12,-.5,.7)],.028)

# Soul restoration / upgrade nook beneath a stone arch.
FX,FY=-17,6
G.tube('Upgrade_Stonework','Stone_2',(FX,FY,.52),(FX,FY,.73),3.5,32)
for side in [-1,1]:
    for j in range(4):G.box('Upgrade_Stonework','Rock_%d'%(2+j%3),(FX+side*2.7,FY+1.1,1+j*.65),(.85,.9,.63))
for j in range(13):
    a=j*math.pi/13;b=(j+1)*math.pi/13
    G.tube('Upgrade_Stonework','Rock_%d'%(j%4+1),(FX+2.7*math.cos(a),FY+1.1,3.0+2.7*math.sin(a)),(FX+2.7*math.cos(b),FY+1.1,3.0+2.7*math.sin(b)),.47,6)
for j in range(9):
    a=(j+.5)*math.pi/9
    G.sphere('Upgrade_Stonework','Glow_Cyan',(FX+2.65*math.cos(a),FY+.59,3.0+2.65*math.sin(a)),(.10,.055,.14),6,4)
skull('Upgrade_Stonework',(FX,FY+.72,5.8),.65)
brazier('Upgrade_Soul_Forge',(FX-.8,FY,.74),.83,True)
# Anvil silhouette, extruded along its depth, with a pointed horn.
ax,ay=FX+1.35,FY-1.0
profile=[(-.72,0),(.72,0),(.59,.21),(.31,.31),(.26,.76),(.63,.9),(1.20,1.0),(.87,1.24),(-.68,1.24),(-.79,1.05),(-.29,.82),(-.27,.3),(-.64,.2)]
verts=[(ax+x,ay+d,.74+z) for d in [-.36,.36] for x,z in profile];nn=len(profile)
G.poly('Upgrade_Anvil','Iron',verts,[tuple(reversed(range(nn))),tuple(range(nn,2*nn))]+[(i,(i+1)%nn,(i+1)%nn+nn,i+nn) for i in range(nn)])
G.box('Upgrade_Anvil','Glow_Violet',(ax,ay-.374,1.33),(.12,.02,.34))
for j in range(3):
    z=1.1+j*.8;G.box('Upgrade_Shelves','Wood_Light',(FX-2.1,FY+1.1,z),(1.4,.5,.1))
    for i in range(4):bottle('Upgrade_Shelves',(FX-2.65+i*.35,FY+.99,z+.05),.8)
barrel('Upgrade_Props',(FX-2.1,FY-1.5,.6),1.05)
plaque('Upgrade_Sign','SOUL RESTORATION',(FX,FY-2.3,1.02),3.1,.54,.22)
lantern('Upgrade_Lantern',(FX+2.3,FY-.5,2.8),1)

# Open vendor hut, shelves, collectibles and a hanging floral shirt.
VX,VY=15,8
G.box('Vendor_Deck','Wood',(VX,VY,.81),(7.5,4.7,.42))
for j in range(26):G.box('Vendor_Deck','Wood_Light',(VX-3.6+j*.28,VY,.99),(.263,4.6,.13))
for x in [VX-3.3,VX+3.3]:
    for y in [VY-1.9,VY+1.9]:G.tube('Vendor_Frame','Bamboo',(x,y,.8),(x,y,3.9),.1)
thatch_roof('Vendor_Roof',VX,VY,8.3,5.7,3.8,5.4)
G.box('Vendor_Counter','Wood',(VX,VY-1.4,1.6),(6.4,.8,1.1))
G.box('Vendor_Counter','Wood_Light',(VX,VY-1.4,2.17),(6.7,1.0,.16))
for x in [VX-2.9,VX+2.9]:G.box('Vendor_Shelves','Wood',(x,VY+1.65,2.25),(.1,.45,2.3))
for z in [1.3,2.1,2.9]:
    G.box('Vendor_Shelves','Wood_Light',(VX,VY+1.5,z),(5.9,.55,.1))
    for j in range(13):bottle('Vendor_Bottles',(VX-2.7+j*.44,VY+1.4,z+.06),random.uniform(.75,1.05))
for j in range(9):bottle('Vendor_Bottles',(VX-2.6+j*.43,VY-1.5,2.25),random.uniform(.7,1.0))
for x in [VX-2.7,VX+2.7]:lantern('Vendor_Lanterns',(x,VY-1.8,3.24),.85)
plaque('Vendor_Sign','ODDS & ENDS',(VX,VY-2.97,3.42),3.7,.75,.37)
for x in [VX-3.65,VX+3.65]:barrel('Vendor_Props',(x,VY-2.8,.58),.9)
G.box('Vendor_Gems','Wood_Light',(VX-2.4,VY-3.1,1.1),(1.6,.9,.9))
for i in range(22):
    x=VX-2.4+random.uniform(-.65,.65);y=VY-3.1+random.uniform(-.32,.32)
    G.sphere('Vendor_Gems',random.choice(['Purple','Turquoise','Glow_Lilac','Gold']),(x,y,1.65+random.random()*.16),(.13,.12,.19),5,3)
shirt=[(-.47,.5),(-.25,.72),(-.13,.62),(.13,.62),(.25,.72),(.47,.5),(.35,.28),(.23,.36),(.23,-.55),(-.23,-.55),(-.23,.36),(-.35,.28)]
G.poly('Vendor_Clothing','Coral',[(VX+2.0+x,VY-.25,2.6+z) for x,z in shirt],[tuple(range(len(shirt)))])
for z in [2.5,2.9]:flower('Vendor_Clothing',(VX+2.02,VY-.28,z),.16,True)

# Memory wall: parchment, little postcards, red routes and brass pins.
MX,MY=-16,-7
for x in [MX-2.55,MX+2.55]:G.tube('Memory_Board','Wood',(x,MY,.5),(x,MY,4.3),.12)
G.box('Memory_Board','Wood_Light',(MX,MY,2.4),(5.5,.24,3.3))
G.box('Memory_Board','Map_Parchment',(MX,MY-.145,2.35),(5.05,.035,2.85))
plaque('Memory_Sign','MEMORIES & MISSIONS',(MX,MY-.20,4.13),5.3,.61,.31)
skull('Memory_Crest',(MX,MY-.12,4.65),.7)
cards=[(-1.7,.65),(-.2,.95),(1.6,.6),(-1.45,-.65),(.4,-.55),(1.8,-.7)]
for i,(u,v) in enumerate(cards):
    x,z=MX+u,2.35+v
    G.box('Memory_Postcards','Cream',(x,MY-.22,z),(.96,.045,.76))
    G.box('Memory_Postcards',random.choice(['Purple','Coral','Turquoise']),(x,MY-.25,z+.04),(.79,.02,.52))
    G.poly('Memory_Postcards','Rock_2',[(x-.38,MY-.27,z-.1),(x-.12,MY-.27,z+.22),(x+.12,MY-.27,z-.07),(x+.27,MY-.27,z+.16),(x+.38,MY-.27,z-.2)],[(0,1,2,3,4)])
    G.sphere('Memory_Postcards','Glow_Amber',(x+.22,MY-.28,z+.18),(.065,.013,.065),8,5)
    G.sphere('Memory_Postcards','Gold',(x,MY-.29,z+.4),(.045,.028,.045),8,4)
for a,b in [(0,1),(1,4),(4,2),(4,3),(3,5)]:
    u,v=cards[a];s,t=cards[b];G.tube('Memory_Threads','Thread',(MX+u,MY-.31,2.4+v),(MX+s,MY-.31,2.4+t),.014,5)
lantern('Memory_Lantern',(MX-2.8,MY-.4,3.4),1.1)
G.box('Memory_Bench','Wood_Light',(MX,MY-2.2,1.0),(3.4,.75,.15))
for x in [MX-1.3,MX+1.3]:G.box('Memory_Bench','Wood',(x,MY-2.2,.72),(.15,.55,.6))

# Rope-lined dock leading out over the water to the mission portal.
start,end=Vector((12,-10)),Vector((23,-22));vec=end-start;length=vec.length;along=vec.normalized();side=Vector((-along.y,along.x));angle=math.atan2(vec.y,vec.x)
for j in range(int(length/.3)+1):
    q=start+along*j*.3;G.box('Dock_Planks','Wood_Light' if j%4 else 'Wood',(q.x,q.y,.83),(.28,3.6,.18),angle)
for s in [-1,1]:
    for j in range(7):
        q=start+vec*j/6+side*s*1.73
        G.tube('Dock_Posts','Wood',(q.x,q.y,-2.3),(q.x,q.y,1.92),.12,10)
        G.tube('Dock_Posts','Gold',(q.x,q.y,1.88),(q.x,q.y,2.0),.16,8)
        if j%2==0:lantern('Dock_Lanterns',(q.x,q.y,2.33),.68)
        if j<6:
            n=start+vec*(j+1)/6+side*s*1.73
            for height in [1.18,1.7]:
                points=[(q.x+(n.x-q.x)*t,q.y+(n.y-q.y)*t,height-.2*math.sin(t*math.pi)) for t in [k/12 for k in range(13)]]
                G.path('Dock_Ropes','Rope',points,.035)
PX,PY=23,-22
for j in range(28):G.box('Portal_Platform','Wood_Light' if j%3 else 'Wood',(PX-4.1+j*.3,PY,.88),(.28,6.4,.23))
for x in [PX-3.6,PX+3.6]:
    for y in [PY-2.5,PY+2.5]:G.tube('Portal_Platform','Wood',(x,y,-3),(x,y,1.05),.2,10)
G.box('Portal_Stonework','Rock_3',(PX,PY,1.08),(6.8,2.5,.28))
for side_sign in [-1,1]:
    for j in range(4):G.box('Portal_Stonework','Rock_%d'%(j%3+2),(PX+side_sign*2.85,PY,1.5+j*.61),(.65,.8,.57))
for j in range(20):
    a=j*math.pi/20;b=(j+1)*math.pi/20
    G.tube('Portal_Bone_Arch','Bone',(PX+2.85*math.cos(a),PY,3.3+2.85*math.sin(a)),(PX+2.85*math.cos(b),PY,3.3+2.85*math.sin(b)),.27,8)
G.ring('Portal_Bone_Arch','Iron',(PX,PY,3.7),2.57,.16,'Y',80)
G.ring('Portal_Magic','Glow_Lilac',(PX,PY-.05,3.7),2.38,.065,'Y',96)
G.poly('Portal_Magic','Purple',[(PX,PY+.08,3.7)]+[(PX+2.35*math.cos(j*math.tau/96),PY+.08,3.7+2.35*math.sin(j*math.tau/96)) for j in range(96)],[(0,1+j,1+(j+1)%96) for j in range(96)])
for phase in [0,.6,1.2]:
    pts=[]
    for j in range(220):
        t=j/219;r=2.25*(1-t);a=t*math.pi*7+phase
        pts.append((PX+r*math.cos(a),PY-.03-.03*phase,3.7+r*math.sin(a)))
    G.path('Portal_Magic','Glow_Violet' if phase==0 else 'Glow_Lilac',pts,.027 if phase else .055,6)
for j in range(20):
    a=j*math.tau/20;G.sphere('Portal_Runes','Glow_Cyan',(PX+2.65*math.cos(a),PY-.2,3.7+2.65*math.sin(a)),(.055,.035,.10),5,3)
for s in [-1,1]:
    G.path('Portal_Bone_Arch','Bone',[(PX+s*2.8,PY,4.0),(PX+s*3.4,PY,4.8),(PX+s*3.5,PY,5.8),(PX+s*3.05,PY,6.5)],.21,8,True)
    G.path('Portal_Bone_Arch','Bone',[(PX+s*1.6,PY,6.0),(PX+s*1.7,PY,6.7),(PX+s*1.25,PY,7.18)],.16,8,True)
skull('Portal_Crest',(PX,PY-.1,6.7),1.17)
light('Portal wash',(PX,PY-1,4),(.6,.025,1),650,2)
for x in [PX-3.0,PX+3.0]:
    G.tube('Portal_Lanterns','Bamboo',(x,PY-1.7,.95),(x,PY-1.7,2.4),.10)
    lantern('Portal_Lanterns',(x,PY-1.7,2.75),1)
plaque('Portal_Sign','THE OTHER SIDE',(PX,PY-1.36,1.25),3.2,.48,.25)

# Lounge chairs and hibiscus parasol.
def chair(x,y,a=0):
    g='Beach_Furniture'
    for s in [-1,1]:
        G.path(g,'Wood_Light',[pos(x,y,s*.46,-.65,.62,a),pos(x,y,s*.46,.35,1.05,a),pos(x,y,s*.46,1.4,1.85,a)],.05)
        G.tube(g,'Wood_Light',pos(x,y,s*.46,.9,.62,a),pos(x,y,s*.46,-.4,1.0,a),.05)
    for j in range(12):
        u=-.41+j*.075
        G.path(g,'Coral' if j%4<2 else 'Cream',[pos(x,y,u,-.65,.88,a),pos(x,y,u,.35,1.0,a),pos(x,y,u,1.4,1.84,a)],.039,5)
chair(8.2,-5.1,-.25);chair(10.5,-5.4,-.12)
UX,UY=9.5,-3.1
G.tube('Beach_Parasol','Bamboo',(UX,UY,.6),(UX,UY,4.1),.055)
for j in range(12):
    a=j*math.tau/12;b=(j+1)*math.tau/12;m=(a+b)/2
    vs=[(UX,UY,4.1),(UX+1.5*math.cos(a),UY+1.5*math.sin(a),3.86),(UX+2.7*math.cos(a),UY+2.7*math.sin(a),3.17),(UX+2.7*math.cos(m),UY+2.7*math.sin(m),3.07),(UX+2.7*math.cos(b),UY+2.7*math.sin(b),3.17),(UX+1.5*math.cos(b),UY+1.5*math.sin(b),3.86)]
    G.poly('Beach_Parasol','Cream' if j%6==0 else 'Coral',vs,[(0,1,5),(1,2,3,4,5)])
    G.path('Beach_Parasol','Wood',[(UX,UY,4.06),(UX+1.5*math.cos(a),UY+1.5*math.sin(a),3.8),(UX+2.7*math.cos(a),UY+2.7*math.sin(a),3.13)],.02)
    if j%2==0:flower('Beach_Parasol',(UX+2.2*math.cos(m),UY+2.2*math.sin(m),3.4),.28)

# Palm crowns with individually modeled leaflets and curved, ringed trunks.
def palm(x,y,h,leanx,leany):
    g='Palms';pts=[]
    for j in range(19):
        t=j/18;p=(x+leanx*t*t,y+leany*t*t,.55+h*t);pts.append(p)
        if j<18:
            nt=(j+1)/18;q=(x+leanx*nt*nt,y+leany*nt*nt,.55+h*nt)
            G.tube(g,'Wood_Light',p,q,.19*(1-t*.4),9,r2=.19*(1-nt*.4))
        G.ring(g,'Wood',(p[0],p[1],p[2]),.19*(1-t*.4),.025,n=9,sides=4)
    top=Vector(pts[-1]);length=random.uniform(3.4,4.6)
    for j in range(9):
        a=j*math.tau/9+random.random()*.2;direction=Vector((math.cos(a),math.sin(a),0));side=Vector((-math.sin(a),math.cos(a),0));center=[]
        for k in range(17):
            t=k/16;p=top+direction*length*t+Vector((0,0,1.1*math.sin(t*math.pi)-1.5*t*t));center.append(tuple(p))
            if k==0 or k==16:continue
            w=.7*math.sin(t*math.pi)**.65
            for sign in [-1,1]:
                end=p+side*w*sign-direction*.34+Vector((0,0,-.27))
                G.leaf(g,'Leaf_%d'%random.randrange(6),tuple(p-direction*.22),tuple(end),.15,.055)
        # A broad folded blade under the separate leaflets gives a lush silhouette.
        blade=[]
        for k,p in enumerate(center):
            t=k/16;w=.40*math.sin(t*math.pi)**.75
            p=Vector(p)
            blade.extend([tuple(p-side*w+Vector((0,0,-.045))),tuple(p+Vector((0,0,.07))),tuple(p+side*w+Vector((0,0,-.045)))])
        faces=[]
        for k in range(16):
            q=k*3;n=(k+1)*3;faces.extend([(q,n,n+1,q+1),(q+1,n+1,n+2,q+2)])
        G.poly(g,'Leaf_%d'%(j%4+1),blade,faces)
        G.path(g,'Leaf_3',center,.035,5,True)
    for j in range(3):G.sphere(g,'Wood',(top.x+math.cos(j*2.1)*.3,top.y+math.sin(j*2.1)*.3,top.z-.25),(.22,.21,.26),8,5)
for p in [(-22,12,9,1.2,-.3),(-18,16,11,-1,-.5),(-11,17,10,-1.2,-.2),(4,17,11.5,1.2,-.4),(10,17,9.8,1.3,-.2),(19,14,10.5,-.6,-.5),(23,7,9,-.5,-.5),(-24,3,9.3,1.5,-.3),(-23,-9,8,1.5,.4),(-16,-15,8,1,1),(4,-16,7,-1,1),(17,-8,8.4,-1,1),(-2,18,12,.7,-.5)]:palm(*p)

def plants(x,y,s=1):
    g='Tropical_Plants'
    for j in range(11):
        a=j*2.4;length=random.uniform(1.0,2.1)*s
        base=Vector((x,y,.6));tip=base+Vector((math.cos(a)*length,math.sin(a)*length,random.uniform(.6,1.6)*s))
        G.leaf(g,'Leaf_%d'%random.randrange(6),tuple(base),tuple(tip),random.uniform(.18,.35)*s,.16*s)
    for j in range(3):flower('Hibiscus',(x+random.uniform(-.6,.6)*s,y-.3*s,.95+random.random()*.4*s),random.uniform(.28,.45)*s,True,j==1)
for p in [(-21,8,1),(-20,1,.9),(-21,-5,1),(-19,-11,1.1),(-13,-13,.9),(-8,-14,.85),(0,-13,.9),(6,-12,.85),(15,-9,.9),(20,-4,1),(22,3,.95),(22,10,1.1),(14,15,.9),(6,15,1),(-6,16,1),(-12,13,.9),(-11,2,.7),(6,3,.75),(11,5,.7),(-11,-8,.7)]:plants(*p)
for x,y,s in [(-22,7,1.1),(-23,-3,1.1),(-20,-10,1.2),(-18,-13,1),(-11,-15,1.1),(8,-14,1),(18,-7,1.2),(22,1,1.2),(21,12,1.2),(17,15,1),(9,15,1),(-14,14,1.1),(-10,1,.9),(7,5,.85)]:
    # A low garden bed, broad folded leaves and oversized hibiscus groups.
    points=[(x+math.cos(i*math.tau/14)*random.uniform(1.2,1.8)*s,y+math.sin(i*math.tau/14)*random.uniform(1,1.5)*s) for i in range(14)]
    G.plate('Garden_Beds','Leaf_0',points,.565,.03)
    for j in range(8):
        a=j*2.4;r=random.uniform(.7,1.3)*s
        G.leaf('Garden_Foliage','Leaf_%d'%random.randrange(2,6),(x,y,.6),(x+math.cos(a)*r,y+math.sin(a)*r,.9+random.uniform(.4,1.2)*s),.36*s,.24*s)
    for j in range(4):flower('Garden_Hibiscus',(x+random.uniform(-.7,.7)*s,y-.6+random.uniform(-.2,.2),1.0+random.random()*.6),.42*s,True,j==2)
for j in range(90):
    a=random.random()*math.tau;x=24*math.cos(a);y=19*math.sin(a)
    if y<-12 and abs(x)<10:continue
    for k in range(4):
        b=random.random()*math.tau;G.leaf('Beach_Grass','Leaf_2',(x,y,.35),(x+.5*math.cos(b),y+.5*math.sin(b),.8+random.random()*.4),.035,.02)

# Forked directional sign at the plaza's edge, with reference-inspired symbols.
SX,SY=-10,-2
G.tube('Wayfinding','Wood',(SX,SY,.6),(SX,SY,3.7),.10)
for j,label in enumerate(['REST','UPGRADE','MISSIONS','VENDOR','MEMORIES']):
    z=3.3-j*.45;G.box('Wayfinding','Wood_Light',(SX,SY-.08,z),(2.05,.12,.36))
    text('Wayfinding',label,(SX,SY-.16,z),.19,'Cream')
skull('Wayfinding',(SX,SY,4.05),.55)

# Distant skull volcano and small ruins are a separable presentation backdrop.
BX,BY=-42,73;nn=32;vs=[]
for radius,z in [(22,-2),(18,3),(13,10),(8.2,18),(4.0,26),(2.6,27.5)]:
    for j in range(nn):
        a=j*math.tau/nn;r=radius*(1+random.uniform(-.12,.12));vs.append((BX+r*math.cos(a),BY+r*math.sin(a),z+random.uniform(-.8,.8)))
for ring in range(5):G.poly('Backdrop_Volcano','Rock_%d'%(ring%4),vs,[(ring*nn+j,ring*nn+(j+1)%nn,(ring+1)*nn+(j+1)%nn,(ring+1)*nn+j) for j in range(nn)])
G.sphere('Backdrop_Skull','Rock_1',(BX,BY-9.5,17.7),(5.5,2.5,6.0),12,8)
for dx in [-2.5,2.5]:G.sphere('Backdrop_Skull','Lava',(BX+dx,BY-11.85,19.0),(1.65,.28,1.9),10,6)
G.poly('Backdrop_Skull','Lava',[(BX-.8,BY-12.1,15.8),(BX+.8,BY-12.1,15.8),(BX,BY-12.3,17.4)],[(0,1,2)])
for j in range(7):G.box('Backdrop_Skull','Lava',(BX-2.6+j*.86,BY-11.4,13.2),(.35,.16,2.0))
for j in range(7):
    x=BX+random.uniform(-6,6);G.path('Backdrop_Lava','Lava',[(x,BY-11.3,14),(x+random.uniform(-1,1),BY-14.5,9),(x+random.uniform(-3,3),BY-18.0,4),(x+random.uniform(-4,4),BY-23.0,.2)],.075,6)
for x,y in [(-62,68),(-20,80)]:
    G.sphere('Backdrop_Ruins','Rock_2',(x,y,1.5),(7,6,3),7,4)
    for dx in [-1.2,1.2]:G.box('Backdrop_Ruins','Rock_3',(x+dx,y,6.0),(.5,.5,6))
    G.box('Backdrop_Ruins','Rock_3',(x,y,9.0),(3.3,1.5,.5))
G.sphere('Backdrop_Sun','Sky_Sun',(24,130,13),(7,.5,7),40,20)

# Keep the distant volcano a secondary silhouette within the overview framing.
for (group,mat),(vertices,faces) in G.buckets.items():
    if group.startswith('Backdrop') and group!='Backdrop_Sun':
        vertices[:]=[(BX+(x-BX)*.62,BY+(y-BY)*.62,z*.62) for x,y,z in vertices]

# Consolidate editable geometry into named collections and export portable assets.
G.finalize(bevel_groups=['Bungalow_Deck','Bungalow_Walls','Bungalow_Gable','Bungalow_Interior','Vendor_Deck','Vendor_Counter','Vendor_Shelves','Memory_Board','Dock_Planks','Portal_Platform'])
for ob in text_objects:
    g=ob['category']
    if g not in G.collections:
        c=bpy.data.collections.new(g);scene.collection.children.link(c);G.collections[g]=c
    for c in list(ob.users_collection):c.objects.unlink(ob)
    G.collections[g].objects.link(ob)

zone_data=[('rest_bungalow',(-2,5,1.25),'Main bungalow / rest area'),('soul_restoration',(-17,6,.74),'Soul restoration / upgrade nook'),('vendor',(15,6,1.0),'Collectible / vendor corner'),('memory_wall',(-16,-8,.65),'Memory wall / mission board'),('mission_portal',(23,-23.4,1.02),'Mission departure / return portal'),('hub_arrival',(0,-.5,.7),'Suggested arrival position')]
markers=[]
for name,p,label in zone_data:
    ob=bpy.data.objects.new(name,None);scene.collection.objects.link(ob);ob.location=p;ob.empty_display_type='CIRCLE';ob.empty_display_size=.8;ob['zone']=label;markers.append(ob)

deps=bpy.context.evaluated_depsgraph_get();font_copies=[]
for ob in text_objects:
    me=bpy.data.meshes.new_from_object(ob.evaluated_get(deps));copy=bpy.data.objects.new(ob.name+'_export',me);scene.collection.objects.link(copy);copy.matrix_world=ob.matrix_world.copy();copy['category']=ob['category'];font_copies.append(copy)
context=[o for o in G.objects if o['presentation_only'] or o['category'] in ['Ocean','Ocean_Glints']]
main=[o for o in G.objects if o not in context]+font_copies+markers
def export(objects,name):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'exports',name),export_format='GLB',use_selection=True,export_extras=True,export_apply=True,export_lights=False,export_cameras=False,export_yup=True)
export(main,'deaths-bungalow.glb');export(context,'deaths-bungalow-context.glb')
def triangles(objects):
    total=0
    for ob in objects:
        if ob.type!='MESH':continue
        ev=ob.evaluated_get(deps);me=ev.to_mesh();me.calc_loop_triangles();total+=len(me.loop_triangles);ev.to_mesh_clear()
    return total
stats={'name':"Death's Bungalow",'game':'Grim and Hara','blenderVersion':bpy.app.version_string,'islandWidthMeters':54,'islandDepthMeters':44,'mainModelTriangles':triangles(main),'contextTriangles':triangles(context),'mainMeshObjects':sum(o.type=='MESH' for o in main),'contextMeshObjects':len(context),'materials':len(G.materials),'zones':5,'markerCount':len(markers),'palms':13,'modelOnly':True}
with open(os.path.join(ROOT,'exports','build-report.json'),'w') as f:json.dump(stats,f,indent=2)
metadata={'schemaVersion':1,'id':'deaths-bungalow','game':'Grim and Hara','units':'meters','coordinates':{'nativeBlender':'Z-up, right-handed','export':'Y-up, right-handed','conversion':'[x, y, z] -> [x, z, -y]'},'assets':{'main':'deaths-bungalow.glb','optionalContext':'deaths-bungalow-context.glb'},'zones':[{'id':name,'label':label,'position':[p[0],p[2],-p[1]]} for name,p,label in zone_data],'lights':light_positions,'notes':['Static model only; no playable prototype or engine integration.','Main GLB includes the island, shore foam, buildings, foliage, props and dock.','Optional context GLB includes ocean, distant volcano, ruins and sunset sun.','No collision or navmesh is supplied. Build those in the custom engine.','Roof meshes have extras.roof=true and named collections in the Blender source.','Blender cameras, sky and lighting are not exported to GLB.','Text is editable in Blender; export contains evaluated text meshes.']}
with open(os.path.join(ROOT,'exports','deaths-bungalow.scene.json'),'w') as f:json.dump(metadata,f,indent=2)
for ob in font_copies:bpy.data.objects.remove(ob,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')

# Sunset world and editable presentation lighting.
world=bpy.data.worlds.new('Afterlife sunset');scene.world=world;world.use_nodes=True
nodes=world.node_tree.nodes;links=world.node_tree.links
bg=nodes.get('Background');bg.inputs['Strength'].default_value=.42
tex=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');ramp=nodes.new('ShaderNodeValToRGB');mapper=nodes.new('ShaderNodeMapRange')
links.new(tex.outputs['Normal'],sep.inputs[0]);links.new(sep.outputs['Z'],mapper.inputs['Value'])
mapper.inputs['From Min'].default_value=-.3;mapper.inputs['From Max'].default_value=.8
links.new(mapper.outputs[0],ramp.inputs[0]);cr=ramp.color_ramp
cr.elements[0].position=0;cr.elements[0].color=(.68,.23,.12,1);cr.elements[1].position=1;cr.elements[1].color=(.08,.025,.2,1)
e=cr.elements.new(.4);e.color=(.36,.1,.3,1);links.new(ramp.outputs[0],bg.inputs[0])
ld=bpy.data.lights.new('Sunset key','SUN');ld.energy=2.0;ld.color=(1,.64,.38);ld.angle=.14
sun=bpy.data.objects.new('Sunset key',ld);scene.collection.objects.link(sun);sun.rotation_euler=(math.radians(26),math.radians(-23),math.radians(-32))
def area(name,p,target,color,power,size):
    ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.color=color;ld.shape='DISK';ld.size=size
    ob=bpy.data.objects.new(name,ld);scene.collection.objects.link(ob);ob.location=p;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
area('Warm portrait fill',(2,-24,22),(0,3,2),(1,.60,.32),10000,25)
area('Sea bounce',(-22,8,16),(-2,5,3),(.26,.49,1),6500,24)
area('Bungalow interior',(-2,8,4.0),(-2,7,1.3),(1,.46,.12),350,6)
def camera(name,p,target,lens=40,ortho=None):
    ld=bpy.data.cameras.new(name);ld.lens=lens;ob=bpy.data.objects.new(name,ld);scene.collection.objects.link(ob);ob.location=p;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    if ortho:ld.type='ORTHO';ld.ortho_scale=ortho
    return ob
hero=camera('Camera_Hub_Overview',(49,-69,43),(0,0,2),41.5)
close=camera('Camera_Bungalow',(0,-12,6.8),(-2,7,3),36)
inside=camera('Camera_Bungalow_Interior',(-1,3.5,2.55),(-2,10,2.6),22)
top=camera('Camera_Layout',(0,-2,95),(0,-2,0),40,64);top.rotation_euler=(0,0,0)
scene.camera=hero;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1800;scene.render.resolution_y=1200;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
scene['hub_id']='deaths-bungalow';scene['island_width_m']=54;scene['zone_count']=5
notes=bpy.data.texts.new('START_HERE');notes.write("DEATH'S BUNGALOW — GRIM & HARA\nComplete model-only hub, based on the supplied concept.\nFive areas: rest bungalow, soul restoration, vendor, memory wall, portal dock.\nOcean and Backdrop collections are optional presentation context.\nBungalow_Roof and Porch_Roof can be hidden to inspect the furnished interior.\nNative Blender Z-up meters; GLB Y-up meters. Text remains editable in source.\nSee docs/HANDOFF.md.\n")
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'deaths-bungalow.blend'))
print('HUB_BUILD_COMPLETE '+json.dumps(stats),flush=True)
if '--no-render' not in sys.argv:
    for cam,name in [(hero,'hub-overview'),(close,'bungalow-detail'),(inside,'bungalow-interior'),(top,'hub-layout')]:
        scene.camera=cam
        scene.cycles.samples=16 if cam==inside else 24
        if cam==top:scene.render.resolution_x=1500;scene.render.resolution_y=1500
        scene.render.filepath=os.path.join(ROOT,'renders',name+'.png');bpy.ops.render.render(write_still=True)
    print('HUB_RENDERS_COMPLETE',flush=True)
