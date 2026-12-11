import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root=path.resolve(import.meta.dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p));
function inspect(name,skinned){
  const b=read('exports/'+name);assert.equal(b.readUInt32LE(0),0x46546c67);assert.equal(b.readUInt32LE(4),2);assert.equal(b.readUInt32LE(8),b.length);
  const size=b.readUInt32LE(12);assert.equal(b.readUInt32LE(16),0x4e4f534a);const j=JSON.parse(b.subarray(20,20+size));assert.equal(b.readUInt32LE(24+size),0x004e4942);const bin=b.subarray(28+size);
  assert.ok(!j.buffers.some(b=>b.uri));assert.ok(!j.images?.length);assert.ok(!j.animations?.length);
  const sizes={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4},widths={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16};
  function value(index,row,col=0){const a=j.accessors[index],v=j.bufferViews[a.bufferView],offset=(v.byteOffset||0)+(a.byteOffset||0)+row*(v.byteStride||sizes[a.componentType]*widths[a.type])+col*sizes[a.componentType];return a.componentType===5126?bin.readFloatLE(offset):a.componentType===5125?bin.readUInt32LE(offset):a.componentType===5123?bin.readUInt16LE(offset):bin.readUInt8(offset);}
  for(const a of j.accessors){const v=j.bufferViews[a.bufferView],width=sizes[a.componentType]*widths[a.type];assert.ok((v.byteOffset||0)+v.byteLength<=bin.length);assert.ok((a.byteOffset||0)+(a.count-1)*(v.byteStride||width)+width<=v.byteLength);}
  let triangles=0,vertices=0,skinVertices=0;
  for(const n of j.nodes){
    if(n.mesh===undefined)continue;
    assert.ok(n.name!=='Studio_ground');
    for(const p of j.meshes[n.mesh].primitives){
      assert.equal(p.mode??4,4);const a=j.accessors[p.attributes.POSITION];vertices+=a.count;
      for(let i=0;i<a.count;i++)for(let c=0;c<3;c++)assert.ok(Number.isFinite(value(p.attributes.POSITION,i,c)));
      const indices=j.accessors[p.indices];triangles+=indices.count/3;for(let i=0;i<indices.count;i++)assert.ok(value(p.indices,i)<a.count);
      if(skinned){
        assert.ok(n.skin!==undefined);assert.ok(p.attributes.JOINTS_0!==undefined&&p.attributes.WEIGHTS_0!==undefined);const skin=j.skins[n.skin];
        for(let i=0;i<a.count;i++){
          let sum=0;for(let c=0;c<4;c++){const joint=value(p.attributes.JOINTS_0,i,c),w=value(p.attributes.WEIGHTS_0,i,c);assert.ok(joint<skin.joints.length);assert.ok(Number.isFinite(w)&&w>=0);sum+=w;}
          assert.ok(Math.abs(sum-1)<1e-4,'Unnormalized exported skin weights');skinVertices++;
        }
      }
    }
  }
  if(skinned){assert.ok(j.skins?.length);for(const s of j.skins){const matrices=j.accessors[s.inverseBindMatrices];assert.equal(matrices.count,s.joints.length);for(let i=0;i<matrices.count;i++)for(let c=0;c<16;c++)assert.ok(Number.isFinite(value(s.inverseBindMatrices,i,c)));}}
  else assert.ok(!j.skins?.length);
  return {bytes:b.length,triangles,vertices,skinVertices,skins:j.skins?.length||0};
}
const rigged=inspect('soul-hobgoblin-rigged.glb',true),staticModel=inspect('soul-hobgoblin-static.glb',false),stats=JSON.parse(read('exports/build-report.json'));
assert.equal(rigged.triangles,staticModel.triangles);assert.equal(rigged.triangles,stats.triangles);assert.ok(stats.heightMeters>2.5&&stats.heightMeters<3.1);assert.ok(stats.triangles<250000);
assert.ok(read('source/soul-hobgoblin.blend').subarray(0,7).toString().startsWith('BLENDER'));
const result={status:'PASS',rigged,static:staticModel,heightMeters:stats.heightMeters,checks:['GLB 2.0 headers/chunks','self-contained buffers','finite positions','accessor bounds','valid triangle indices','normalized skin weights','valid joint indices','finite inverse bind matrices','matching static/rigged geometry','studio excluded','no animation clips','Blender source signature']};
fs.writeFileSync(path.join(root,'exports/validation-report.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));
