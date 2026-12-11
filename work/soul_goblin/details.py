# Projected bandages follow the forearm surface instead of hovering as rings.
wrap_coverage=[]
for side,s in [('L',1),('R',-1)]:
    start=Vector(pivots['forearm.'+side]);end=Vector(pivots['hand.'+side]);axis=(end-start).normalized();length=(end-start).length
    ref=Vector((1,0,0));A=(ref-axis*ref.dot(axis)).normalized();B=axis.cross(A).normalized();tree=tree_of(drivers['forearm.'+side])
    def wrapped_strip(label,t0,t1,turns,width):
        rows=max(64,int(abs(turns)*54));columns=5;verts=[];faces=[];edge=[]
        for i in range(rows+1):
            t=t0+(t1-t0)*i/rows;angle=2*pi*turns*i/rows;radial=A*cos(angle)+B*sin(angle)
            for j in range(columns):
                q=start+axis*(length*t+width*(j/(columns-1)-.5));hit,normal,_,_=tree.ray_cast(q+radial*.30,-radial,.60)
                assert hit is not None,('Wrap misses arm',side,label,i,j)
                point=hit+normal*.002;verts.append(tuple(point))
                if j==0:edge.append(tuple(point+normal*.0028))
        for i in range(rows):
            for j in range(columns-1):
                a=i*columns+j;faces.append((a,a+1,a+columns+1,a+columns))
        o=mesh('Wrap_'+label+'.'+side,verts,faces,bandage,'forearm.'+side)
        # Make the cloth's exposed surface outward, independent of arm direction.
        outward=0
        for p in o.data.polygons:
            center=p.center;along=start+axis*(center-start).dot(axis);outward+=p.normal.dot(center-along)*p.area
        if outward<0:
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
        m=o.modifiers.new('Bandage thickness','SOLIDIFY');m.thickness=.0028;m.offset=1;apply(o,m)
        if label=='Spiral':sweep('Wrap_EdgeStitch.'+side,edge,[.00085]*len(edge),bandedge,'forearm.'+side,8,1)
        wrap_coverage.append({'name':o.name,'all_surface_samples_hit':True,'rows':rows+1})
    turns=4.2 if length>.18 else 3.1;width=length*.78/turns*.88
    wrapped_strip('Spiral',.12,.88,turns,width)
    wrapped_strip('WristCuff',.91,.91,1,.028)
    wrapped_strip('UpperCuff',.10,.10,1,.028)

# Closed leather belt around the hips, with a small sculpted skull buckle.
verts=[];faces=[];n=64
for rx,ry,z in [(.145,.123,.512),(.145,.123,.552),(.132,.111,.552),(.132,.111,.512)]:
    for j in range(n):
        a=2*pi*j/n;verts.append((rx*cos(a),.030+ry*sin(a),z))
for ring in range(4):
    a=ring*n;b=((ring+1)%4)*n
    for j in range(n):faces.append((a+j,a+(j+1)%n,b+(j+1)%n,b+j))
mesh('Clothing_LeatherBelt',verts,faces,clothdark,'pelvis')
def front_y(x,z):return -.100-(.54-z)*.18+.008*sin(x*71+.45)*min(1,max(.25,(.56-z)/.22))
front=[(-.079,.540),(.080,.540),(.073,.378),(.045,.393),(.029,.256),(.008,.296),(-.012,.242),(-.037,.308),(-.060,.346),(-.075,.329)]
panel('Clothing_TornFrontPanel',front,front_y,cloth,'pelvis',.004,.012)
for side,s in [('L',1),('R',-1)]:
    shape=[(s*x,z) for x,z in [(.066,.539),(.154,.530),(.186,.490),(.153,.475),(.157,.427),(.123,.445),(.104,.350),(.085,.388),(.057,.330)]]
    panel('Clothing_SideRags.'+side,shape,lambda x,z:front_y(x,z)+.026+.15*abs(x),cloth,'pelvis',.004,.013)
back=[(-.132,.535),(.131,.535),(.145,.450),(.114,.420),(.122,.356),(.078,.385),(.060,.310),(.012,.343),(-.018,.297),(-.045,.360),(-.099,.342),(-.103,.413),(-.143,.438)]
panel('Clothing_TornBackPanel',back,lambda x,z:.148+(.54-z)*.10+.007*sin(x*66),cloth,'pelvis',.004,.014)
buckle_outline=[(-.046,.564),(-.026,.579),(0,.563),(.026,.579),(.046,.564),(.038,.528),(.016,.506),(-.016,.506),(-.038,.528)]
buckle=profile('Belt_SkullBuckle',buckle_outline,-.120,.023,ivory,'pelvis',.002)
for side,s in [('L',1),('R',-1)]:
    eye=[(s*x,z) for x,z in [(.006,.552),(.027,.563),(.033,.547),(.017,.535)]]
    carve(buckle,profile('TEMP_BuckleSocket',eye,-.170,.100,None,'pelvis'),'Buckle eye '+side);profile('Belt_SkullSocket.'+side,eye,-.100,.002,shadow,'pelvis')
nose=[(-.005,.534),(.005,.534),(0,.525)];carve(buckle,profile('TEMP_BuckleNose',nose,-.17,.10,None,'pelvis'),'Buckle nose');profile('Belt_SkullNose',nose,-.100,.002,shadow,'pelvis')
for i,x in enumerate([-.012,0,.012],1):profile('Belt_SkullTooth%d'%i,[(x-.004,.517),(x+.004,.517),(x+.003,.505),(x-.003,.505)],-.121,.012,enamel,'pelvis',.0006)

# Three nested surface patches give the molten fissures a hot center and red rim.
lava_coverage=[]
def fissure(label,control,widths,region):
    tree=tree_of(drivers[region]);points=[];sizes=[]
    for k,(a,b) in enumerate(zip(control,control[1:])):
        a,b=Vector(a),Vector(b);rows=max(3,int((b-a).length/.007))
        for j in range(rows):t=j/rows;points.append(a.lerp(b,t));sizes.append(widths[k]*(1-t)+widths[k+1]*t)
    points.append(Vector(control[-1]));sizes.append(widths[-1])
    for tier,factor,offset,mat in [('ScarletEdge',1.35,.0008,red),('Orange',.85,.0014,orange),('GoldCore',.29,.0020,gold)]:
        vertices=[];valid=[];faces=[];columns=5
        for i,(p,w) in enumerate(zip(points,sizes)):
            tangent=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized();normal2=Vector((-tangent.y,tangent.x));hits=[]
            for j in range(columns):
                q=p+normal2*(j/(columns-1)-.5)*w*factor;hit,normal,_,_=tree.ray_cast(Vector((q.x,-2,q.y)),Vector((0,1,0)),4);hits.append(hit)
                vertices.append(tuple(hit+normal*offset) if hit is not None else (0,0,0))
            valid.append(all(h is not None for h in hits))
        for i in range(len(points)-1):
            if valid[i] and valid[i+1]:
                for j in range(columns-1):
                    a=i*columns+j;faces.append((a,a+1,a+columns+1,a+columns))
        assert faces,('Fissure projection missed',label)
        o=mesh('Lava_'+label+'_'+tier,vertices,faces,mat,region)
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()
        if sum(p.normal.y*p.area for p in o.data.polygons)>0:
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
        o['intentional_open_surface']=True;o['surface_detail']='Fitted emissive fissure'
        if tier=='ScarletEdge':lava_coverage.append({'name':label,'valid_rows':sum(valid),'rows':len(valid)})
fissure('Chest',[(-.123,.803),(-.058,.748),(0,.731),(.059,.750),(.126,.803)],[.002,.015,.017,.015,.002],'body')
fissure('Abdomen',[(0,.733),(.009,.697),(0,.660)],[.014,.011,.001],'body')
fissure('Shoulder.R',[(-.174,.855),(-.195,.790),(-.235,.733),(-.265,.652)],[.001,.016,.014,.001],'upper_arm.R')
fissure('ShoulderFork.R',[(-.199,.781),(-.160,.766),(-.143,.767)],[.014,.008,.001],'upper_arm.R')
fissure('Shoulder.L',[(.160,.872),(.198,.819),(.258,.771),(.313,.733)],[.001,.016,.012,.001],'upper_arm.L')
print('DETAIL_PROJECTIONS',json.dumps({'wraps':wrap_coverage,'lava':lava_coverage}),flush=True)
