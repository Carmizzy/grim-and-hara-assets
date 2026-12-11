import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
function spawnIsClear(p,r,map){
  if(Math.hypot(p.x,p.z)+r>map.bounds.playableRadius)return false;
  return map.collision.obstacles.every(o=>{
    const dx=p.x-o.center[0],dz=p.z-o.center[2];
    if(o.shape==='cylinder')return Math.hypot(dx,dz)>=o.radius+r;
    const c=Math.cos(o.yaw),s=Math.sin(o.yaw),u=c*dx-s*dz,v=s*dx+c*dz;
    const ex=Math.max(0,Math.abs(u)-o.halfExtents[0]),ez=Math.max(0,Math.abs(v)-o.halfExtents[2]);
    return Math.hypot(ex,ez)>=r;
  });
}
const root=path.resolve(import.meta.dirname,'..');
const read=name=>fs.readFileSync(path.join(root,name));
const map=JSON.parse(read('exports/the-cell.map.json'));

function glb(name){
  const b=read(name);assert.equal(b.readUInt32LE(0),0x46546c67);assert.equal(b.readUInt32LE(4),2);assert.equal(b.readUInt32LE(8),b.length);
  const size=b.readUInt32LE(12);assert.equal(b.readUInt32LE(16),0x4e4f534a);
  const json=JSON.parse(b.subarray(20,20+size).toString());
  const start=20+size;assert.equal(b.readUInt32LE(start+4),0x004e4942);
  const bin=b.subarray(start+8);assert.ok(bin.length>=json.buffers[0].byteLength);
  let triangles=0,vertices=0;
  const components={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4},widths={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16};
  for(const a of json.accessors){
    assert.ok(a.count>0);const v=json.bufferViews[a.bufferView];assert.ok(v);
    const width=components[a.componentType]*widths[a.type],stride=v.byteStride||width;
    assert.ok((a.byteOffset||0)+(a.count-1)*stride+width<=v.byteLength);
    assert.ok((v.byteOffset||0)+v.byteLength<=bin.length);
    if(a.componentType===5126){
      for(let i=0;i<a.count;i++)for(let k=0;k<widths[a.type];k++)assert.ok(Number.isFinite(bin.readFloatLE((v.byteOffset||0)+(a.byteOffset||0)+i*stride+k*4)),'Non-finite vertex data');
    }
  }
  for(const mesh of json.meshes)for(const p of mesh.primitives){
    assert.equal(p.mode??4,4);const pos=json.accessors[p.attributes.POSITION];vertices+=pos.count;
    const index=json.accessors[p.indices],v=json.bufferViews[index.bufferView];triangles+=index.count/3;
    const offset=(v.byteOffset||0)+(index.byteOffset||0),step=components[index.componentType];
    for(let i=0;i<index.count;i++){const at=offset+i*step;const n=step===2?bin.readUInt16LE(at):step===4?bin.readUInt32LE(at):bin.readUInt8(at);assert.ok(n<pos.count);}
  }
  assert.ok(!json.images?.length,'Assets must be self-contained without external textures');
  assert.ok(!json.buffers.some(b=>b.uri),'No external buffers');
  return {json,bytes:b.length,triangles,vertices};
}

const visual=glb('exports/the-cell.glb'),collision=glb('exports/the-cell-collision.glb');
const stats=JSON.parse(read('exports/build-report.json'));
assert.equal(visual.triangles,stats.triangles);assert.ok(visual.triangles<1000000);assert.ok(collision.triangles<5000);
assert.equal(stats.arenaDiameterMeters,72);assert.equal(map.bounds.arenaRadius,36);
assert.equal(map.units,'meters');assert.equal(map.coordinateSystem.up,'+Y');
assert.equal(map.markers.filter(m=>m.kind==='enemy').length,8);
for(const m of map.markers){
  const node=visual.json.nodes.find(n=>n.name===m.id);assert.ok(node,'Missing GLB marker '+m.id);
  const actual=node.translation||[0,0,0];m.position.forEach((n,i)=>assert.ok(Math.abs(n-actual[i])<1e-4,'Axis mismatch '+m.id));
  if(['player','enemy'].includes(m.kind))assert.ok(spawnIsClear({x:m.position[0],z:m.position[2]},.4,map),'Blocked spawn '+m.id);
}
assert.ok(visual.json.nodes.some(n=>n.extras?.roof));assert.ok(visual.json.nodes.some(n=>n.extras?.camera_cutaway));
for(const o of map.collision.obstacles){assert.ok(o.center.every(Number.isFinite));if(o.shape==='box')assert.ok(o.halfExtents.every(n=>n>0));}
assert.ok(read('source/the-cell.blend').subarray(0,7).toString().startsWith('BLENDER'));
const result={status:'PASS',arenaDiameterMeters:stats.arenaDiameterMeters,floorAreaSquareMeters:stats.floorAreaSquareMeters,visual:{bytes:visual.bytes,triangles:visual.triangles,vertices:visual.vertices},collision:{bytes:collision.bytes,triangles:collision.triangles},markers:map.markers.length,enemyStarts:8,obstacles:map.collision.obstacles.length,checks:['GLB2 header/chunks','accessor bounds','finite vertex values','valid triangle indices','large-model triangle budget','72 meter diameter','no external buffers or images','marker axis agreement','spawn clearance','cutaway/roof metadata','Blender source signature']};
fs.writeFileSync(path.join(root,'exports/validation-report.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));
