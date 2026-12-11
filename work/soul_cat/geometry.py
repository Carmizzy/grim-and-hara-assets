def sweep(name,points,radii,mat,bone='body',n=16,steps=6):
    rows=smooth_path([(*p,r) for p,r in zip(points,radii)],steps);verts=[];previous_t=None;previous_a=None
    for i,row in enumerate(rows):
        p=Vector(row[:3]);r=max(.0005,row[3]);t=Vector(rows[min(len(rows)-1,i+1)][:3])-Vector(rows[max(0,i-1)][:3]);t.normalize()
        if previous_t is None:ref=Vector((0,0,1)) if abs(t.z)<.9 else Vector((0,1,0));a=t.cross(ref).normalized()
        else:a=previous_t.rotation_difference(t)@previous_a;a=(a-t*a.dot(t)).normalized()
        b=t.cross(a).normalized();previous_t=t.copy();previous_a=a.copy()
        for j in range(n):verts.append(tuple(p+r*(a*cos(2*pi*j/n)+b*sin(2*pi*j/n))))
    faces=[tuple(reversed(range(n)))]+[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]+[tuple((len(rows)-1)*n+j for j in range(n))]
    return mesh(name,verts,faces,mat,bone)
def blade(name,points,radii,mat,region,flatten=.6):
    o=sweep(name,points,radii,mat,region,18,8);rows=smooth_path([(*p,r) for p,r in zip(points,radii)],8)
    for i,row in enumerate(rows):
        for v in o.data.vertices[i*18:(i+1)*18]:v.co.x=row.x+(v.co.x-row.x)*flatten
    o.data.update();return o
def tree_of(objects):
    vv=[];ff=[]
    bpy.context.view_layer.update()
    for o in objects:
        o.data.calc_loop_triangles();start=len(vv);vv.extend(o.matrix_world@v.co for v in o.data.vertices);ff.extend(tuple(start+k for k in t.vertices) for t in o.data.loop_triangles)
    return BVHTree.FromPolygons(vv,ff,all_triangles=True)
def inside(p,poly):
    result=False;x,y=p
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a.y>y)!=(b.y>y) and x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x:result=not result
    return result
def panel(name,outline,yfield,mat,region,thickness=.006,step=.018):
    poly=[Vector(p) for p in outline];verts=poly[:];edges=[(i,(i+1)%len(poly)) for i in range(len(poly))]
    x0=min(p.x for p in poly);x1=max(p.x for p in poly);z0=min(p.y for p in poly);z1=max(p.y for p in poly)
    for ix in range(1,int((x1-x0)/step)+1):
        for iz in range(1,int((z1-z0)/step)+1):
            p=Vector((x0+ix*step,z0+iz*step))
            if inside(p,poly):verts.append(p)
    faces=[]
    if name=='Clothing_TornBackPanel':
        vv=poly;flat=[Vector((p.x,0,p.y)) for p in vv]
        for tri in tessellate_polygon([flat]):faces.append(tuple(v if isinstance(v,int) else next(i for i,p in enumerate(flat) if (p-v).length<1e-7) for v in tri))
    else:
        vv,_,tris,_,_,_=delaunay_2d_cdt(verts,edges,[],0,1e-7,False)
        for tri in tris:
            center=sum((vv[i] for i in tri),Vector((0,0)))/len(tri)
            if inside(center,poly):faces.append(tuple(tri))
    o=mesh(name,[(p.x,yfield(p.x,p.y),p.y) for p in vv],faces,mat,region)
    if name=='Clothing_TornBackPanel':
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True);bm.to_mesh(o.data);bm.free()
        for v in o.data.vertices:v.co.y=yfield(v.co.x,v.co.z)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()
    if sum(p.normal.y*p.area for p in o.data.polygons)>0:
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
    if thickness:
        m=o.modifiers.new('Modeled material thickness','SOLIDIFY');m.thickness=thickness;m.offset=-1;apply(o,m)
    return o
def profile(name,outline,y,depth,mat,region='head',bevel=0):
    n=len(outline);o=mesh(name,[(x,y,z) for x,z in outline]+[(x,y+depth,z) for x,z in outline],[tuple(reversed(range(n))),tuple(n+i for i in range(n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat,region)
    if bevel:
        m=o.modifiers.new('Soft bone edges','BEVEL');m.width=min(bevel,abs(depth)*.25);m.segments=3;apply(o,m)
    return o

