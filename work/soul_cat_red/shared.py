def signature(o):
    h=hashlib.sha256();co=array('f',[0])*(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',co);h.update(co.tobytes())
    loops=array('i',[0])*len(o.data.loops);o.data.loops.foreach_get('vertex_index',loops);h.update(loops.tobytes())
    totals=array('i',[0])*len(o.data.polygons);o.data.polygons.foreach_get('loop_total',totals);h.update(totals.tobytes())
    for layer in o.data.uv_layers:
        values=array('f',[0])*(len(layer.data)*2);layer.data.foreach_get('uv',values);h.update(values.tobytes())
    return h.hexdigest()
def triangles(objects):
    for o in objects:o.data.calc_loop_triangles()
    return sum(len(o.data.loop_triangles) for o in objects)
def audit(objects):
    for o in objects:
        assert len(o.data.uv_layers)>0,('Missing UV',o.name)
        assert all(math.isfinite(c) for v in o.data.vertices for c in v.co)
        o.data.calc_loop_triangles()
        for t in o.data.loop_triangles:
            a,b,c=[o.data.vertices[k].co for k in t.vertices];assert (b-a).cross(c-a).length>1e-16,('Degenerate face',o.name)
def dimensions(objects):
    vv=[o.matrix_world@v.co for o in objects for v in o.data.vertices]
    return [max(v[k] for v in vv)-min(v[k] for v in vv) for k in range(3)]
def parent_keep(o,parent):
    mw=o.matrix_world.copy();o.parent=parent;o.matrix_world=mw
def matrix_delta(a,b):return max(abs(a[i][j]-b[i][j]) for i in range(4) for j in range(4))
def patch_export_palette(path):
    raw=path.read_bytes();magic,version,size=struct.unpack_from('<4sII',raw);assert magic==b'glTF' and version==2 and size==len(raw)
    chunks=[];cursor=12
    while cursor<len(raw):
        n,kind=struct.unpack_from('<II',raw,cursor);chunks.append([kind,raw[cursor+8:cursor+8+n]]);cursor+=8+n
    binary_before=[hashlib.sha256(data).hexdigest() for kind,data in chunks if kind==0x004E4942];doc=json.loads(chunks[0][1]);count=0
    for mat in doc['materials']:
        suffix=re.sub(r'\.\d{3}$','',mat['name'].split(' | ',1)[-1])
        if mat['name'].startswith('Soul Cat |'):mat['name']=mat['name'].replace('Soul Cat |','Red Soul Cat |',1)
        if suffix not in PALETTE:continue
        color,emission=PALETTE[suffix];mat.setdefault('pbrMetallicRoughness',{})['baseColorFactor']=[*color,1];count+=1
        if emission is not None:
            mat['emissiveFactor']=[c*min(1,emission) for c in color]
            if emission>1:
                mat.setdefault('extensions',{})['KHR_materials_emissive_strength']={'emissiveStrength':emission}
                if 'KHR_materials_emissive_strength' not in doc.setdefault('extensionsUsed',[]):doc['extensionsUsed'].append('KHR_materials_emissive_strength')
            elif 'extensions' in mat:mat['extensions'].pop('KHR_materials_emissive_strength',None)
    data=json.dumps(doc,separators=(',',':')).encode();data+=b' '*((-len(data))%4);chunks[0][1]=data;body=b''.join(struct.pack('<II',len(data),kind)+data for kind,data in chunks);path.write_bytes(struct.pack('<4sII',b'glTF',2,12+len(body))+body)
    assert binary_before==[hashlib.sha256(data).hexdigest() for kind,data in chunks if kind==0x004E4942]
    return count

