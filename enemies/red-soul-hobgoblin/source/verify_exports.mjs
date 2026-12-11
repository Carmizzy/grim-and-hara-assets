import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root=path.resolve(import.meta.dirname,'..'),read=p=>fs.readFileSync(path.join(root,p));
function inspect(name){
  const b=read('exports/'+name);assert.equal(b.readUInt32LE(0),0x46546c67);assert.equal(b.readUInt32LE(4),2);assert.equal(b.readUInt32LE(8),b.length);
  const n=b.readUInt32LE(12);assert.equal(b.readUInt32LE(16),0x4e4f534a);const j=JSON.parse(b.subarray(20,20+n));assert.equal(b.readUInt32LE(24+n),0x004e4942);const bin=b.subarray(28+n);
  assert.ok(!j.buffers.some(b=>b.uri));assert.ok(!j.images?.length);
  const sizes={5121:1,5123:2,5125:4,5126:4},widths={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16};
  const value=(i,r,c=0)=>{const a=j.accessors[i],v=j.bufferViews[a.bufferView],offset=(v.byteOffset||0)+(a.byteOffset||0)+r*(v.byteStride||sizes[a.componentType]*widths[a.type])+c*sizes[a.componentType];return a.componentType===5126?bin.readFloatLE(offset):a.componentType===5125?bin.readUInt32LE(offset):a.componentType===5123?bin.readUInt16LE(offset):bin.readUInt8(offset);};
  for(const a of j.accessors){const v=j.bufferViews[a.bufferView],bytes=sizes[a.componentType]*widths[a.type];assert.ok((v.byteOffset||0)+v.byteLength<=bin.length);assert.ok((a.byteOffset||0)+(a.count-1)*(v.byteStride||bytes)+bytes<=v.byteLength);}
  let triangles=0,skinVertices=0;
  for(const node of j.nodes){if(node.mesh===undefined)continue;assert.ok(node.name!=='Studio_ground');for(const p of j.meshes[node.mesh].primitives){
    assert.equal(p.mode??4,4);const pos=j.accessors[p.attributes.POSITION],indices=j.accessors[p.indices];triangles+=indices.count/3;
    for(let r=0;r<pos.count;r++)for(let c=0;c<3;c++)assert.ok(Number.isFinite(value(p.attributes.POSITION,r,c)));
    for(let r=0;r<indices.count;r++)assert.ok(value(p.indices,r)<pos.count);
    if(node.skin!==undefined){const skin=j.skins[node.skin];assert.ok(p.attributes.JOINTS_0!==undefined);for(let r=0;r<pos.count;r++){let sum=0;for(let c=0;c<4;c++){assert.ok(value(p.attributes.JOINTS_0,r,c)<skin.joints.length);const w=value(p.attributes.WEIGHTS_0,r,c);assert.ok(Number.isFinite(w)&&w>=0);sum+=w;}assert.ok(Math.abs(sum-1)<1e-4);skinVertices++;}}
  }}
  for(const skin of j.skins||[]){const a=j.accessors[skin.inverseBindMatrices];assert.equal(a.count,skin.joints.length);for(let r=0;r<a.count;r++)for(let c=0;c<16;c++)assert.ok(Number.isFinite(value(skin.inverseBindMatrices,r,c)));}
  for(const animation of j.animations||[])for(const channel of animation.channels){
    const s=animation.samplers[channel.sampler],input=j.accessors[s.input],output=j.accessors[s.output];let prev=-Infinity;
    for(let r=0;r<input.count;r++){const t=value(s.input,r);assert.ok(t>prev);prev=t;}
    for(let r=0;r<output.count;r++)for(let c=0;c<widths[output.type];c++)assert.ok(Number.isFinite(value(s.output,r,c)));
    assert.ok(j.nodes[channel.target.node]);
  }
  return {j,value,bytes:b.length,triangles,skinVertices,animations:j.animations?.map(a=>a.name)||[]};
}
const rig=inspect('red-soul-hobgoblin-rigged.glb'),demo=inspect('red-soul-hobgoblin-casting-demo.glb'),stat=inspect('red-soul-hobgoblin-static.glb'),fire=inspect('hobgoblin-fireball.glb');
const stats=JSON.parse(read('exports/build-report.json')),meta=JSON.parse(read('exports/red-soul-hobgoblin.asset.json'));
assert.equal(rig.triangles,stats.characterTriangles);assert.equal(stat.triangles,rig.triangles);assert.equal(fire.triangles,stats.projectileTriangles);assert.equal(demo.triangles,rig.triangles+fire.triangles);
assert.ok(rig.skinVertices>0&&demo.skinVertices>0);assert.ok(!stat.j.skins?.length&&!fire.j.skins?.length);assert.deepEqual(rig.animations,['Fireball_Cast']);assert.deepEqual(demo.animations,['Fireball_Cast']);assert.equal(stat.animations.length,0);assert.equal(fire.animations.length,0);
assert.ok(rig.j.nodes.some(n=>n.name==='Fireball_Socket'));assert.ok(!rig.j.nodes.some(n=>n.name==='Fireball_Projectile'));
const projectile=demo.j.nodes.findIndex(n=>n.name==='Fireball_Projectile');assert.ok(projectile>=0);
const animation=demo.j.animations[0],channel=animation.channels.find(c=>c.target.node===projectile&&c.target.path==='translation');assert.ok(channel);const s=animation.samplers[channel.sampler],times=demo.j.accessors[s.input];
let release=0;for(let i=0;i<times.count;i++)if(Math.abs(demo.value(s.input,i)-meta.cast.releaseTimeSeconds)<Math.abs(demo.value(s.input,release)-meta.cast.releaseTimeSeconds))release=i;
assert.ok(Math.abs(demo.value(s.input,release)-meta.cast.releaseTimeSeconds)<1e-4);
const position=[0,1,2].map(c=>demo.value(s.output,release,c));position.forEach((v,i)=>assert.ok(Math.abs(v-meta.cast.releasePositionExport[i])<1e-4,'Release position mismatch'));
const last=[0,1,2].map(c=>demo.value(s.output,times.count-1,c));assert.ok(last[2]-position[2]>5,'Projectile did not travel along exported +Z');
const fireRoot=fire.j.nodes.find(n=>n.name==='Fireball_Projectile');assert.ok(fireRoot);assert.ok(!fireRoot.translation||fireRoot.translation.every(v=>Math.abs(v)<1e-6));
const clean=r=>({bytes:r.bytes,triangles:r.triangles,skinVertices:r.skinVertices,animations:r.animations});
const result={status:'PASS',rigged:clean(rig),demo:clean(demo),static:clean(stat),projectile:clean(fire),releaseTimeSeconds:meta.cast.releaseTimeSeconds,releasePositionExport:position,projectileTravelMeters:last[2]-position[2],checks:['GLB headers/chunks','self-contained assets','finite vertices and transforms','valid indices','normalized skin weights','valid joints and inverse binds','finite animation samples','increasing animation times','Fireball_Cast clip','hand socket present','projectile excluded from enemy-only export','release time and position match','projectile flight along +Z','projectile at local origin','static snapshots contain no animations']};
fs.writeFileSync(path.join(root,'exports/validation-report.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));
