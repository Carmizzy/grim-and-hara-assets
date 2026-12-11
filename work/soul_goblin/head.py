bits=[ell('SkullSculpt_Cranium',(0,-.100,1.120),(.180,.132,.180),ivory,'head',44,30),ell('SkullSculpt_Maxilla',(0,-.191,1.018),(.106,.095,.074),ivory,'head',40,26)]
for side,s in [('L',1),('R',-1)]:bits.append(ell('SkullSculpt_Cheek',(s*.122,-.121,1.078),(.074,.079,.052),ivory,'head',32,22))
skull=union('Head_SkullAndUpperJaw',bits,.0034,.33,'head')
uncut_skull=tree_of([skull]);skull.data.materials.append(shadow)
def dark_cutter(o):
    o.data.materials.clear();o.data.materials.append(ivory);o.data.materials.append(shadow)
    for p in o.data.polygons:p.material_index=1
    return o
socket_outline=[(.018,1.139),(.047,1.198),(.131,1.218),(.155,1.195),(.147,1.139),(.106,1.109),(.039,1.116)]
for side,s in [('L',1),('R',-1)]:
    outline=[(s*x,z) for x,z in socket_outline]
    carve(skull,dark_cutter(profile('TEMP_HollowSocket',outline,-.370,.310,None)),'Angular recessed eye '+side)
    profile('Eye_DeepSocket.'+side,outline,-.091,.004,shadow,'head')
    shape=[(-.053,.003),(-.014,.008),(.036,.030),(.061,.017),(.036,-.020),(-.005,-.028),(-.039,-.015)]
    boundary=smooth_path(shape+[shape[0]],5)[:-1];count=len(boundary);rings=8;C=Vector((s*.087,-.191,1.159));radial=[0];faces=[]
    def lens_point(x,z,t):
        hit=uncut_skull.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),2)[0]
        assert hit is not None,('Eye fitted surface',side,x,z)
        return (x,hit.y+.026-.010*(1-t*t),z)
    verts=[lens_point(C.x,C.z,0)]
    for ring in range(1,rings+1):
        t=ring/rings
        for p in boundary:verts.append(lens_point(C.x+s*p.x*t,C.z+p.y*t,t));radial.append(t)
    faces.extend((0,1+j,1+(j+1)%count) for j in range(count))
    for ring in range(rings-1):
        a=1+ring*count;b=a+count;faces.extend((a+j,a+(j+1)%count,b+(j+1)%count,b+j) for j in range(count))
    back=len(verts);verts.append((C.x,-.086,C.z));radial.append(1);a=1+(rings-1)*count;faces.extend((a+j,back,a+(j+1)%count) for j in range(count))
    eye=mesh('Eye_MoltenSoul.'+side,verts,faces,eyemat,'head')
    colors=eye.data.color_attributes.new(name='SoulGoblin_EyeGlow',type='FLOAT_COLOR',domain='CORNER');eye.data.color_attributes.active_color_index=0;eye.data.color_attributes.render_color_index=0
    for loop in eye.data.loops:
        r=radial[loop.vertex_index];stops=[(0,(1,.95,.20)),(.30,(1,.77,.04)),(.62,(1,.25,.002)),(1,(.64,.006,.001))]
        for (a,ca),(b,cb) in zip(stops,stops[1:]):
            if r<=b:
                t=(r-a)/(b-a);t=t*t*(3-2*t);colors.data[loop.index].color=(*[v*(1-t)+w*t for v,w in zip(ca,cb)],1);break
    blade('Head_CheekFlare.'+side,[(s*.129,-.135,1.095),(s*.189,-.108,1.110),(s*.226,-.057,1.143)],[.029,.024,.0007],ivory,'head',1.0)
    blade('Head_SweptCrownHorn.'+side,[(s*.086,-.035,1.245),(s*.108,.015,1.345),(s*.160,.151,1.404),(s*.231,.290,1.363)],[.052,.057,.032,.0007],ivory,'head',.95)
blade('Head_CentralCrownHorn',[(0,-.025,1.268),(0,.043,1.387),(-.014,.184,1.438),(-.025,.309,1.397)],[.052,.054,.027,.0007],ivory,'head',.75)

# Fitted bony brow ridges follow the actual skull surface, above each socket.
tree=tree_of([skull])
for side,s in [('L',1),('R',-1)]:
    pts=[]
    for x,z in [(.021,1.190),(.067,1.218),(.121,1.240),(.156,1.205)]:
        hit=tree.ray_cast(Vector((s*x,-1,z)),Vector((0,1,0)),2)[0]
        assert hit is not None,('Brow projection',side,x,z);pts.append(tuple(hit+Vector((0,-.002,0))))
    sweep('Head_AngryBrow.'+side,pts,[.011,.020,.020,.005],ivory,'head',16,7)

nose=[(0,1.072),(-.021,1.058),(-.032,1.033),(-.016,1.018),(0,1.029),(.016,1.018),(.032,1.033),(.021,1.058)]
carve(skull,dark_cutter(profile('TEMP_Nose',nose,-.40,.245,None)),'Recessed skull nose');profile('Head_NasalCavity',nose,-.166,.004,shadow,'head')
tree=tree_of([skull]);outline=[(-.102,1.246),(-.060,1.278),(0,1.292),(.060,1.278),(.102,1.246),(.044,1.226),(0,1.204),(-.044,1.226)]
boundary=smooth_path(outline+[outline[0]],5)[:-1];center=sum(boundary,Vector((0,0)))/len(boundary);n=len(boundary);verts=[];faces=[];rings=9
for ring in range(rings+1):
    samples=[center] if ring==0 else [center.lerp(p,ring/rings) for p in boundary]
    for p in samples:
        hit=tree.ray_cast(Vector((p.x,-1,p.y)),Vector((0,1,0)),2)[0];assert hit is not None,('Crown projection',tuple(p));verts.append((p.x,hit.y-.0015,p.y))
faces=[(0,1+j,1+(j+1)%n) for j in range(n)]
for ring in range(rings-1):
    a=1+ring*n;b=a+n;faces.extend((a+j,a+(j+1)%n,b+(j+1)%n,b+j) for j in range(n))
cap=mesh('Head_PurpleForeheadCrest',verts,faces,crownmat,'head');cap['intentional_open_surface']=True

# Large cupped ears have modeled purple backs, red interiors and cartilage.
ear_shape=[(.144,1.245),(.283,1.295),(.471,1.323),(.635,1.396),(.581,1.284),(.542,1.223),(.482,1.231),(.427,1.180),(.402,1.125),(.323,1.149),(.256,1.120),(.199,1.093),(.143,1.131)]
ear_boundary=smooth_path(ear_shape+[ear_shape[0]],5)[:-1]
def ear_y(x,z):
    u=max(0,min(1,(abs(x)-.144)/.491));return -.065+.080*u-.018*sin(pi*u)
for side,s in [('L',1),('R',-1)]:
    ell('Ear_Base.'+side,(s*.148,-.034,1.164),(.056,.056,.080),skin,'head',32,22)
    outside=[(s*p.x,p.y) for p in ear_boundary]
    panel('Ear_OuterVolume.'+side,outside,ear_y,crownmat,'head',.016,.015)
    C=Vector((.334,1.231));inside_outline=[(s*(C.x+(p.x-C.x)*.866),C.y+(p.y-C.y)*.866) for p in ear_boundary]
    panel('Ear_RedInterior.'+side,inside_outline,lambda x,z:ear_y(x,z)-.0035,earmat,'head',.003,.014)
    border=[(s*p.x,ear_y(s*p.x,p.y)-.006,p.y) for p in ear_boundary]+[(s*ear_boundary[0].x,ear_y(s*ear_boundary[0].x,ear_boundary[0].y)-.006,ear_boundary[0].y)]
    sweep('Ear_RaisedRim.'+side,border,[.008]*len(border),skin,'head',10,2)
    for i,line in enumerate([[(.180,1.174),(.302,1.229),(.459,1.292),(.602,1.365)],[(.302,1.229),(.365,1.220),(.418,1.171)]],1):
        pts=[(s*x,ear_y(s*x,z)-.009,z) for x,z in line];sweep('Ear_Cartilage%d.%s'%(i,side),pts,[.010]+[.006]*(len(pts)-2)+[.0007],earfold,'head',12,7)

for side,s in [('L',1),('R',-1)]:
    sweep('Tooth_UpperCanine.'+side,[(s*.075,-.232,1.026),(s*.088,-.257,.991),(s*.083,-.274,.947),(s*.066,-.271,.925)],[.022,.018,.011,.0007],enamel,'head',18,7)
    for i,x in enumerate([.012,.034,.052],1):sweep('Tooth_UpperIncisor%d.%s'%(i,side),[(s*x,-.264,1.011),(s*x,-.278,.988),(s*x,-.278,.973)],[.0095,.008,.0007],enamel,'head',14,5)
    for i,y in enumerate([-.181,-.136],1):sweep('Tooth_UpperPremolar%d.%s'%(i,side),[(s*.115,y,1.031),(s*.121,y-.005,1.012),(s*.113,y-.009,.998)],[.012,.010,.0007],enamel,'head',14,5)

bits=[]
for side,s in [('L',1),('R',-1)]:
    bits.append(blade('JawSculpt_Ramus.'+side,[(s*.112,-.086,1.029),(s*.122,-.107,.971),(s*.105,-.169,.910),(s*.056,-.229,.876),(0,-.247,.876)],[.017,.021,.023,.023,.019],ivory,'jaw',.72))
bits.append(ell('JawSculpt_Chin',(0,-.235,.874),(.058,.027,.021),ivory,'jaw',32,22));jaw=union('Head_LowerJaw',bits,.0024,.35,'jaw')
ell('Mouth_DeepGullet',(0,-.098,.976),(.075,.035,.066),shadow,'jaw',32,22)
path=smooth_path([(-.111,.963,.086),(-.151,.920,.086),(-.196,.900,.067),(-.237,.897,.033)],7);verts=[];faces=[];n=21
for p in path:
    for j in range(n):
        a=-pi/2+pi*j/(n-1);verts.append((p.z*sin(a),p.x,p.y+.013*(1-cos(a))))
for i in range(len(path)-1):
    for j in range(n-1):
        a=i*n+j;faces.append((a,a+1,a+n+1,a+n))
lining=mesh('Mouth_CurvedLining',verts,faces,mouthmat,'jaw');m=lining.modifiers.new('Thin mouth lining','SOLIDIFY');m.thickness=.002;m.offset=-1;apply(lining,m)
points=[(0,-.122,.951),(0,-.164,.920),(0,-.206,.912),(0,-.227,.911)];radii=[.016,.025,.026,.004]
tongue=sweep('Mouth_Tongue',points,radii,tonguemat,'jaw',20,7);rows=smooth_path([(*p,r) for p,r in zip(points,radii)],7)
for i,row in enumerate(rows):
    for v in tongue.data.vertices[i*20:(i+1)*20]:v.co.y=row.y+(v.co.y-row.y)*.40;v.co.z=row.z+(v.co.z-row.z)*.40
tongue.data.update()
for side,s in [('L',1),('R',-1)]:
    for i,x in enumerate([.012,.032,.049],1):sweep('Tooth_LowerIncisor%d.%s'%(i,side),[(s*x,-.235,.896),(s*x,-.245,.913),(s*x,-.242,.927)],[.0085,.007,.0007],enamel,'jaw',14,5)
    sweep('Tooth_LowerCornerFang.'+side,[(s*.078,-.205,.902),(s*.083,-.224,.929),(s*.070,-.231,.957)],[.013,.010,.0007],enamel,'jaw',16,6)
    for i,y in enumerate([-.172,-.138],1):sweep('Tooth_LowerPremolar%d.%s'%(i,side),[(s*.107,y,.919),(s*.111,y-.005,.938),(s*.104,y-.008,.949)],[.010,.008,.0007],enamel,'jaw',14,5)
pivots['head']=(0,-.020,1.005);pivots['jaw']=(0,-.086,1.029)
