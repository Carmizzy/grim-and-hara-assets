# Two fitted bone cuffs on each foreleg, each with eight rounded studs.
cuff_coverage=[]
for side,s in [('L',1),('R',-1)]:
    region='fore_lower.'+side;start=Vector(pivots[region]);end=Vector(pivots['fore_paw.'+side]);axis=(end-start).normalized();length=(end-start).length
    A=Vector((1,0,0));B=axis.cross(A).normalized();tree=tree_of(drivers[region]);n=48
    for number,t in enumerate([.42,.84],1):
        width=.041 if number==1 else .038;verts=[];faces=[]
        for axial,offset in [(-width/2,.002),(width/2,.002),(width/2,.011),(-width/2,.011)]:
            for j in range(n):
                radial=A*cos(2*pi*j/n)+B*sin(2*pi*j/n);q=start+axis*(length*t+axial);hit,normal,_,_=tree.ray_cast(q+radial*.30,-radial,.60)
                assert hit is not None,('Cuff projection',side,number,j);verts.append(tuple(hit+normal*offset))
        for ring in range(4):
            for j in range(n):faces.append((ring*n+j,ring*n+(j+1)%n,((ring+1)%4)*n+(j+1)%n,((ring+1)%4)*n+j))
        cuff=mesh('Cuff_BoneBand%d.%s'%(number,side),verts,faces,cuffmat,region);cuff.data.materials.append(cuffedge)
        for p in cuff.data.polygons:
            if p.index<n:p.material_index=1
        for j in range(8):
            radial=A*cos(2*pi*(j+.25)/8)+B*sin(2*pi*(j+.25)/8);q=start+axis*(length*t);hit,normal,_,_=tree.ray_cast(q+radial*.3,-radial,.6)
            stud=ell('Cuff_Stud%d_%d.%s'%(number,j+1,side),tuple(hit+normal*.013),(.009,.009,.0045),studmat,region,16,12);stud.rotation_mode='QUATERNION';stud.rotation_quaternion=Vector((0,0,1)).rotation_difference(normal)
        cuff_coverage.append({'name':cuff.name,'all_surface_samples_hit':True,'studs':8})

# All three emissive ribbon layers follow actual body normals, including their centers.
lava_coverage=[]
def fissure(label,control,widths,region,s):
    tree=tree_of(drivers[region]);points=[];sizes=[]
    for k,(a,b) in enumerate(zip(control,control[1:])):
        a,b=Vector(a),Vector(b);rows=max(3,int((b-a).length/.006))
        for j in range(rows):
            t=j/rows;points.append(a.lerp(b,t));sizes.append(widths[k]*(1-t)+widths[k+1]*t)
    points.append(Vector(control[-1]));sizes.append(widths[-1])
    for tier,factor,offset,mat in [('ScarletEdge',1.35,.0008,red),('Orange',.85,.0014,orange),('GoldCore',.29,.0020,gold)]:
        vertices=[];valid=[];faces=[];columns=5
        for i,(p,w) in enumerate(zip(points,sizes)):
            tangent=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized();normal2=Vector((-tangent.y,tangent.x));hits=[]
            for j in range(columns):
                q=p+normal2*(j/(columns-1)-.5)*w*factor;hit,normal,_,_=tree.ray_cast(Vector((s*3,q.x,q.y)),Vector((-s,0,0)),6);hits.append(hit)
                vertices.append(tuple(hit+normal*offset) if hit is not None else (0,0,0))
            valid.append(all(h is not None for h in hits))
        for i in range(len(points)-1):
            if valid[i] and valid[i+1]:
                for j in range(columns-1):
                    a=i*columns+j;faces.append((a,a+1,a+columns+1,a+columns))
        assert faces,('Lava misses surface',label)
        o=mesh('Lava_'+label+'_'+tier,vertices,faces,mat,region);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()
        if sum(p.normal.x*s*p.area for p in o.data.polygons)<0:
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
        o['intentional_open_surface']=True;o['surface_detail']='Surface-fitted emissive lava fissure'
        if tier=='ScarletEdge':lava_coverage.append({'name':label,'valid_rows':sum(valid),'rows':len(valid)})
for side,s in [('L',1),('R',-1)]:
    fissure('Shoulder.'+side,[(-.46,.55),(-.40,.69),(-.31,.77),(-.25,.88)],[.001,.018,.021,.001],'fore_upper.'+side,s)
    fissure('ShoulderFork.'+side,[(-.32,.77),(-.21,.80),(-.19,.84)],[.019,.011,.001],'fore_upper.'+side,s)
    fissure('Foreleg.'+side,[(-.44,.42),(-.49,.35),(-.56,.26),(-.59,.19)],[.001,.015,.013,.001],'fore_lower.'+side,s)
    fissure('Haunch.'+side,[(.56,.78),(.49,.68),(.40,.57),(.33,.45)],[.001,.022,.019,.001],'hind_upper.'+side,s)
    fissure('HaunchFork.'+side,[(.49,.68),(.60,.64),(.64,.61)],[.020,.010,.001],'hind_upper.'+side,s)
    fissure('Hock.'+side,[(.38,.39),(.49,.33),(.59,.24),(.53,.14)],[.001,.013,.012,.001],'hind_lower.'+side,s)
    fissure('Flank.'+side,[(-.22,.62),(-.03,.48),(.20,.49),(.34,.60)],[.001,.017,.016,.001],'body',s)
    fissure('FlankFork.'+side,[(.20,.49),(.18,.61),(.12,.72)],[.015,.010,.001],'body',s)
    rows=smooth_path([(*p,r) for p,r in zip(tail_points,tail_radii)],9)[3:-4:2]
    widths=[max(.001,p.w*.22) for p in rows];widths[0]=.0006;widths[1]*=.5;widths[-1]=.0006
    fissure('CurledTail.'+side,[(p.y,p.z) for p in rows],widths,'tail',s)
    for number,i in enumerate([8,17,25],1):
        if i>=len(rows)-1:continue
        p=rows[i];a=rows[i-1];b=rows[i+1];t=Vector((b.y-a.y,b.z-a.z)).normalized();perp=Vector((-t.y,t.x));q=Vector((p.y,p.z));end=q+perp*p.w*.65
        fissure('TailFork%d.%s'%(number,side),[tuple(q),tuple(q.lerp(end,.6)),tuple(end)],[p.w*.22,p.w*.14,.0006],'tail',s)
print('DETAIL_PROJECTIONS',json.dumps({'cuffs':cuff_coverage,'lava':lava_coverage}),flush=True)
