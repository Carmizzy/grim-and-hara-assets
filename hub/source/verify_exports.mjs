import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root=path.resolve(import.meta.dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p));
function inspect(name){
  const b=read('exports/'+name);assert.equal(b.readUInt32LE(0),0x46546c67);assert.equal(b.readUInt32LE(4),2);assert.equal(b.readUInt32LE(8),b.length);
  assert.equal(b.readUInt32LE(16),0x4e4f534a);const n=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+n));
  assert.equal(b.readUInt32LE(24+n),0x004e4942);const bin=b.subarray(28+n);
  assert.ok(!j.buffers.some(b=>b.uri));assert.ok(!j.images?.length);
  const widths={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16},sizes={5121:1,5123:2,5125:4,5126:4};
  for(const a of j.accessors){
    const view=j.bufferViews[a.bufferView],bytes=widths[a.type]*sizes[a.componentType],stride=view.byteStride||bytes;
    assert.ok(view.byteOffset+view.byteLength<=bin.length);assert.ok((a.byteOffset||0)+(a.count-1)*stride+bytes<=view.byteLength);
    if(a.componentType===5126)for(let i=0;i<a.count;i++)for(let c=0;c<widths[a.type];c++)assert.ok(Number.isFinite(bin.readFloatLE((view.byteOffset||0)+(a.byteOffset||0)+stride*i+4*c)));
  }
  let triangles=0;
  for(const m of j.meshes)for(const p of m.primitives){
    assert.equal(p.mode??4,4);const pos=j.accessors[p.attributes.POSITION],idx=j.accessors[p.indices],v=j.bufferViews[idx.bufferView],step=sizes[idx.componentType];triangles+=idx.count/3;
    for(let i=0;i<idx.count;i++){const offset=(v.byteOffset||0)+(idx.byteOffset||0)+i*step,n=step===2?bin.readUInt16LE(offset):step===4?bin.readUInt32LE(offset):bin.readUInt8(offset);assert.ok(n<pos.count);}
  }
  return {bytes:b.length,triangles,json:j};
}
const main=inspect('deaths-bungalow.glb'),context=inspect('deaths-bungalow-context.glb'),stats=JSON.parse(read('exports/build-report.json')),meta=JSON.parse(read('exports/deaths-bungalow.scene.json'));
assert.equal(main.triangles,stats.mainModelTriangles);assert.equal(context.triangles,stats.contextTriangles);assert.ok(main.triangles<1000000);assert.equal(stats.zones,5);
for(const z of meta.zones){const n=main.json.nodes.find(n=>n.name===z.id);assert.ok(n,'Missing zone '+z.id);const p=n.translation||[0,0,0];z.position.forEach((v,i)=>assert.ok(Math.abs(v-p[i])<1e-4,'Axis mismatch '+z.id));}
assert.ok(main.json.nodes.some(n=>n.extras?.roof));assert.ok(!main.json.nodes.some(n=>n.extras?.presentation_only));
assert.ok(context.json.nodes.some(n=>n.extras?.presentation_only));assert.ok(context.json.nodes.some(n=>n.extras?.water));
assert.ok(read('source/deaths-bungalow.blend').subarray(0,7).toString().startsWith('BLENDER'));
const result={status:'PASS',main:{bytes:main.bytes,triangles:main.triangles},context:{bytes:context.bytes,triangles:context.triangles},zones:5,markers:meta.zones.length,checks:['GLB 2.0 header/chunks','self-contained buffers','finite vertex attributes','accessor bounds','valid triangle indices','Blender/export triangle agreement','zone-marker axis agreement','separate optional backdrop','roof metadata','Blender source signature']};
fs.writeFileSync(path.join(root,'exports/validation-report.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));
