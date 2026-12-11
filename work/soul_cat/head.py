bits=[ell('SkullSculpt_Cranium',(0,-.660,.865),(.190,.170,.180),ivory,'head',44,30),ell('SkullSculpt_Maxilla',(0,-.800,.815),(.145,.130,.085),ivory,'head',40,26),ell('SkullSculpt_NasalBridge',(0,-.770,.895),(.080,.100,.064),ivory,'head',32,22)]
for side,s in [('L',1),('R',-1)]:bits.append(ell('SkullSculpt_WhiskerPad',(s*.065,-.840,.810),(.076,.085,.055),ivory,'head',32,22))
skull=union('Head_SkullAndUpperJaw',bits,.0033,.33,'head');uncut_skull=tree_of([skull]);skull.data.materials.append(shadow)
socket_outline=[(-.072,.006),(-.050,.055),(.052,.075),(.093,.034),(.074,-.035),(.014,-.052),(-.048,-.035)]
for side,s in [('L',1),('R',-1)]:
    U=Vector((s*.8,.6,0));V=Vector((0,0,1));N=Vector((s*.6,-.8,0));C=Vector((s*.125,-.744,.910))
    carve(skull,dark_cut(prism('TEMP_AngularSocket',socket_outline,C,U,V,N,-.10,.23)),'Recessed feline eye '+side)
    prism('Eye_DeepSocket.'+side,socket_outline,C,U,V,N,-.092,-.088,shadow)
    shape=[(-.050,.012),(-.012,.018),(.046,.039),(.064,.020),(.044,-.023),(0,-.032),(-.040,-.019)]
    boundary=smooth_path(shape+[shape[0]],5)[:-1];count=len(boundary);rings=8;radial=[0]
    def lens_point(u,v,t):
        p=C+U*u+V*v;hit=uncut_skull.ray_cast(p+N*.5,-N,1)[0]
        assert hit is not None,('Eye projection',side,u,v)
        return tuple(hit-N*(.017-.008*(1-t*t)))
    verts=[lens_point(0,0,0)]
    for ring in range(1,rings+1):
        t=ring/rings
        for p in boundary:verts.append(lens_point(p.x*t,p.y*t,t));radial.append(t)
    faces=[(0,1+j,1+(j+1)%count) for j in range(count)]
    for ring in range(rings-1):
        a=1+ring*count;b=a+count;faces.extend((a+j,a+(j+1)%count,b+(j+1)%count,b+j) for j in range(count))
    back=len(verts);verts.append(tuple(C-N*.08));radial.append(1);a=1+(rings-1)*count;faces.extend((a+j,back,a+(j+1)%count) for j in range(count))
    eye=mesh('Eye_MoltenSoul.'+side,verts,faces,eyemat,'head');colors=eye.data.color_attributes.new(name='SoulCat_EyeGlow',type='FLOAT_COLOR',domain='CORNER');eye.data.color_attributes.active_color_index=0;eye.data.color_attributes.render_color_index=0
    for loop in eye.data.loops:
        r=radial[loop.vertex_index];stops=[(0,(1,.95,.20)),(.30,(1,.77,.04)),(.62,(1,.25,.002)),(1,(.64,.006,.001))]
        for (a,ca),(b,cb) in zip(stops,stops[1:]):
            if r<=b:
                t=(r-a)/(b-a);t=t*t*(3-2*t);colors.data[loop.index].color=(*[v*(1-t)+w*t for v,w in zip(ca,cb)],1);break
    pts=[]
    for u,v in [(-.059,.057),(-.016,.074),(.048,.085),(.086,.047)]:
        p=C+U*u+V*v;hit=uncut_skull.ray_cast(p+N*.5,-N,1)[0]
        assert hit is not None,('Brow projection',side,u,v);pts.append(tuple(hit+N*.001))
    sweep('Head_AngryBrow.'+side,pts,[.010,.018,.018,.005],ivory,'head',16,7)
    blade('Head_CheekFlare.'+side,[(s*.155,-.721,.845),(s*.220,-.644,.872),(s*.274,-.516,.907)],[.032,.031,.0007],ivory,'head',1)
    blade('Head_SweptCrownSpike.'+side,[(s*.100,-.655,.992),(s*.133,-.560,1.104),(s*.147,-.429,1.158),(s*.142,-.365,1.154)],[.036,.035,.018,.0007],ivory,'head',.8)
blade('Head_CentralCrownSpike',[(0,-.572,1.002),(0,-.507,1.122),(0,-.375,1.178),(0,-.304,1.169)],[.039,.038,.018,.0007],ivory,'head',.65)
nose=[(0,.020),(-.025,.035),(-.042,.017),(-.035,-.017),(0,-.035),(.035,-.017),(.042,.017),(.025,.035)]
carve(skull,dark_cut(prism('TEMP_Nose',nose,(0,-.940,.840),(1,0,0),(0,0,1),(0,-1,0),-.145,.18)),'Recessed feline nasal cavity')
prism('Head_NasalCavity',nose,(0,-.940,.840),(1,0,0),(0,0,1),(0,-1,0),-.116,-.112,shadow)

# Thin purple crest conforms to the bone rather than sitting above it.
outline=[(-.080,1.002),(-.050,1.024),(0,1.033),(.050,1.024),(.080,1.002),(.025,.984),(0,.977),(-.025,.984)]
boundary=smooth_path(outline+[outline[0]],5)[:-1];C=sum(boundary,Vector((0,0)))/len(boundary);n=len(boundary);verts=[];faces=[];rings=8
for ring in range(rings+1):
    for p in ([C] if ring==0 else [C.lerp(p,ring/rings) for p in boundary]):
        hit=uncut_skull.ray_cast(Vector((p.x,-2,p.y)),Vector((0,1,0)),3)[0];assert hit is not None,('Forehead patch',tuple(p));verts.append((p.x,hit.y-.0015,p.y))
faces=[(0,1+j,1+(j+1)%n) for j in range(n)]
for ring in range(rings-1):
    a=1+ring*n;b=a+n;faces.extend((a+j,a+(j+1)%n,b+(j+1)%n,b+j) for j in range(n))
cap=mesh('Head_PurpleForeheadCrest',verts,faces,crown,'head');cap['intentional_open_surface']=True
ear_shape=[(.115,.973),(.152,1.054),(.253,1.180),(.246,1.034),(.204,.961),(.150,.945)]
ear_boundary=smooth_path(ear_shape+[ear_shape[0]],5)[:-1]
def ear_y(x,z):return -.625+(z-.960)*.42
for side,s in [('L',1),('R',-1)]:
    panel('Ear_PointedOuter.'+side,[(s*p.x,p.y) for p in ear_boundary],ear_y,crown,'head',.015,.009)
    C=Vector((.181,1.028));inner=[(s*(C.x+(p.x-C.x)*.70),C.y+(p.y-C.y)*.70) for p in ear_boundary]
    panel('Ear_CrimsonInterior.'+side,inner,lambda x,z:ear_y(x,z)-.004,earred,'head',.003,.007)
    edge=[(s*p.x,ear_y(s*p.x,p.y)-.006,p.y) for p in ear_boundary]+[(s*ear_boundary[0].x,ear_y(s*ear_boundary[0].x,ear_boundary[0].y)-.006,ear_boundary[0].y)]
    sweep('Ear_RaisedRim.'+side,edge,[.0045]*len(edge),skin,'head',10,2)
    sweep('Tooth_UpperSaber.'+side,[(s*.105,-.852,.818),(s*.120,-.900,.770),(s*.120,-.920,.680),(s*.105,-.905,.615)],[.032,.029,.016,.0007],enamel,'head',18,8)
    for i,x in enumerate([.015,.040,.065],1):sweep('Tooth_UpperIncisor%d.%s'%(i,side),[(s*x,-.912,.792),(s*x,-.932,.771),(s*x,-.930,.750)],[.011,.010,.0007],enamel,'head',14,5)
    for i,y in enumerate([-.824,-.775],1):sweep('Tooth_UpperPremolar%d.%s'%(i,side),[(s*.133,y,.794),(s*.139,y-.007,.769),(s*.131,y-.012,.750)],[.014,.012,.0007],enamel,'head',14,5)
bits=[]
for side,s in [('L',1),('R',-1)]:bits.append(blade('JawSculpt_Ramus.'+side,[(s*.140,-.570,.830),(s*.145,-.580,.700),(s*.130,-.680,.585),(s*.070,-.850,.554),(0,-.910,.576)],[.019,.024,.027,.025,.023],ivory,'jaw',.85))
bits.append(ell('JawSculpt_Chin',(0,-.888,.572),(.085,.032,.026),ivory,'jaw',32,22));jaw=union('Head_LowerJaw',bits,.0024,.35,'jaw')
ell('Mouth_DeepGullet',(0,-.604,.742),(.094,.039,.089),shadow,'jaw',32,22)
path=smooth_path([(-.592,.705,.113),(-.650,.619,.113),(-.764,.587,.092),(-.880,.592,.050)],7);verts=[];faces=[];n=21
for p in path:
    for j in range(n):
        a=-pi/2+pi*j/(n-1);verts.append((p.z*sin(a),p.x,p.y+.012*(1-cos(a))))
for i in range(len(path)-1):
    for j in range(n-1):
        a=i*n+j;faces.append((a,a+1,a+n+1,a+n))
lining=mesh('Mouth_CurvedLining',verts,faces,mouthmat,'jaw');m=lining.modifiers.new('Thin mouth lining','SOLIDIFY');m.thickness=.002;m.offset=-1;apply(lining,m)
points=[(0,-.637,.671),(0,-.717,.614),(0,-.800,.604),(0,-.859,.608)];radii=[.018,.032,.034,.005]
tongue=sweep('Mouth_Tongue',points,radii,tonguemat,'jaw',20,7);rows=smooth_path([(*p,r) for p,r in zip(points,radii)],7)
for i,row in enumerate(rows):
    for v in tongue.data.vertices[i*20:(i+1)*20]:v.co.z=row.z+(v.co.z-row.z)*.33
tongue.data.update()
for side,s in [('L',1),('R',-1)]:
    for i,x in enumerate([.015,.040,.064],1):sweep('Tooth_LowerIncisor%d.%s'%(i,side),[(s*x,-.890,.593),(s*x,-.905,.612),(s*x,-.903,.634)],[.010,.009,.0007],enamel,'jaw',14,5)
    sweep('Tooth_LowerCornerFang.'+side,[(s*.100,-.825,.577),(s*.109,-.850,.611),(s*.096,-.866,.650)],[.016,.014,.0007],enamel,'jaw',16,6)
    for i,y in enumerate([-.747,-.688],1):sweep('Tooth_LowerPremolar%d.%s'%(i,side),[(s*.128,y,.605),(s*.136,y-.007,.631),(s*.126,y-.012,.648)],[.013,.011,.0007],enamel,'jaw',14,5)
pivots['head']=(0,-.490,.830);pivots['jaw']=(0,-.570,.830)
