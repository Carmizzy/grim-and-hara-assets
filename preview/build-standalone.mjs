// Build an offline double-clickable viewer using only the existing local sources.
import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve(import.meta.dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const data=s=>'data:text/javascript;base64,'+Buffer.from(s).toString('base64');
const imports={};
imports['#three-core']=data(read('preview/vendor/package/build/three.core.js'));
imports.three=data(read('preview/vendor/package/build/three.module.js').replaceAll("'./three.core.js'","'#three-core'"));
imports['#buffer-utils']=data(read('preview/vendor/package/examples/jsm/utils/BufferGeometryUtils.js'));
imports['#skeleton-utils']=data(read('preview/vendor/package/examples/jsm/utils/SkeletonUtils.js'));
imports['#gltf-loader']=data(read('preview/vendor/package/examples/jsm/loaders/GLTFLoader.js').replaceAll("'../utils/BufferGeometryUtils.js'","'#buffer-utils'").replaceAll("'../utils/SkeletonUtils.js'","'#skeleton-utils'"));
imports['#simulation']=data(read('preview/simulation.mjs'));
let main=read('preview/main.mjs')
  .replaceAll("'./vendor/package/examples/jsm/loaders/GLTFLoader.js'","'#gltf-loader'")
  .replaceAll("'./vendor/package/examples/jsm/utils/BufferGeometryUtils.js'","'#buffer-utils'")
  .replaceAll("'./simulation.mjs'","'#simulation'");
const mapLine=main.split('\n').find(l=>l.startsWith('const map=await fetch('));
if(!mapLine)throw Error('Expected map loader not found');
main=main.replace(mapLine,'const map='+read('exports/the-cell.map.json')+';');
const glb=fs.readFileSync(path.join(root,'exports/the-cell.glb')).toString('base64');
main=main.replace("new GLTFLoader().loadAsync('../exports/the-cell.glb')","new GLTFLoader().parseAsync(Uint8Array.from(atob('"+glb+"'),c=>c.charCodeAt(0)).buffer,'')");
if(main.includes('await fetch(')||main.includes('loadAsync('))throw Error('An external loader remains');
let html=read('preview/index.html')
  .replace('<link rel="stylesheet" href="style.css">','<style>'+read('preview/style.css')+'</style>')
  .replace(/<script type="importmap">[\s\S]*?<\/script>/,'<script type="importmap">'+JSON.stringify({imports})+'</script>')
  .replace('<script type="module" src="main.mjs"></script>','<script type="module">'+main.replaceAll('</script','<\\/script')+'</script>');
fs.writeFileSync(path.join(root,'preview/Play-The-Cell.html'),html);
console.log('Built offline preview: '+Buffer.byteLength(html)+' bytes; GLB and all dependencies embedded.');
