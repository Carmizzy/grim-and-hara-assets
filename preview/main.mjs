import * as THREE from 'three';
import {GLTFLoader} from './vendor/package/examples/jsm/loaders/GLTFLoader.js';
import {mergeGeometries} from './vendor/package/examples/jsm/utils/BufferGeometryUtils.js';
import {TrainingSimulation} from './simulation.mjs';

const $=id=>document.getElementById(id);
let renderer;
try{renderer=new THREE.WebGLRenderer({canvas:$('world'),antialias:true,powerPreference:'high-performance'});}
catch(e){$('loadMessage').textContent='This preview needs a browser with WebGL 2 enabled. The Blender and GLB files are ready to use separately.';throw e;}
renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.3;
const scene=new THREE.Scene();scene.background=new THREE.Color('#100d1b');scene.fog=new THREE.FogExp2('#100d1b',.008);
const camera=new THREE.PerspectiveCamera(48,innerWidth/innerHeight,.1,130);
const ray=new THREE.Raycaster(),mouse=new THREE.Vector2(),ground=new THREE.Plane(new THREE.Vector3(0,1,0),0),aimPoint=new THREE.Vector3();
const hemisphere=new THREE.HemisphereLight(0xa395d5,0x241923,2.2);scene.add(hemisphere);
const moon=new THREE.DirectionalLight(0xc2c5ff,3);moon.position.set(-2,17,3);moon.castShadow=true;
moon.shadow.mapSize.set(2048,2048);moon.shadow.camera.left=-18;moon.shadow.camera.right=18;moon.shadow.camera.top=18;moon.shadow.camera.bottom=-18;moon.shadow.normalBias=.04;scene.add(moon);
const fill=new THREE.DirectionalLight(0x8366b8,.8);fill.position.set(0,8,12);scene.add(fill);
const map=await fetch('../exports/the-cell.map.json').then(r=>{if(!r.ok)throw Error('Missing map manifest');return r.json();});
let asset;
try{asset=await new GLTFLoader().loadAsync('../exports/the-cell.glb');}
catch(e){$('loadMessage').textContent='The map could not load. Start Launch-Preview.cmd and open the localhost address.';throw e;}
// Static batching retains the editable source groups while reducing preview draw calls.
asset.scene.updateMatrixWorld(true);
const batches=new Map(),originals=[];
asset.scene.traverse(o=>{
  if(!o.isMesh)return;
  const key=o.material.uuid+':'+!!o.userData.camera_cutaway+':'+!!o.userData.roof;
  if(!batches.has(key))batches.set(key,{material:o.material,extras:o.userData,geometry:[]});
  batches.get(key).geometry.push(o.geometry.clone().applyMatrix4(o.matrixWorld));originals.push(o);
});
for(const b of batches.values()){
  const geometry=mergeGeometries(b.geometry);
  if(!geometry)throw Error('Map batching failed');
  const mesh=new THREE.Mesh(geometry,b.material);mesh.userData={...b.extras};asset.scene.add(mesh);
  b.geometry.forEach(g=>g.dispose());
}
for(const o of originals){o.removeFromParent();o.geometry.dispose();}
scene.add(asset.scene);
const cutaway=[],roofs=[];
asset.scene.traverse(o=>{
  if(o.userData.camera_cutaway)cutaway.push(o);
  if(o.userData.roof)roofs.push(o);
  if(o.isMesh){o.castShadow=true;o.receiveShadow=true;if(o.material.name==='Banner_Plum')o.material.side=THREE.DoubleSide;}
});
const torchLights=[];
for(const l of map.lights){
  const light=new THREE.PointLight(new THREE.Color(...l.color),l.intensity,l.range,1.5);light.position.fromArray(l.position);scene.add(light);torchLights.push(light);
}
const sim=new TrainingSimulation(map);
const mats={bone:new THREE.MeshStandardMaterial({color:0xd8ccb1,roughness:.68}),robe:new THREE.MeshStandardMaterial({color:0x4a215f,roughness:.95}),iron:new THREE.MeshStandardMaterial({color:0x37303d,metalness:.7,roughness:.4}),eye:new THREE.MeshBasicMaterial({color:0xc598ff}),dark:new THREE.MeshStandardMaterial({color:0x18121e}),enemy:new THREE.MeshStandardMaterial({color:0x63323e}),red:new THREE.MeshBasicMaterial({color:0xff6856})};
function mesh(geo,mat,pos,parent){const o=new THREE.Mesh(geo,mat);o.position.set(...pos);o.castShadow=true;parent.add(o);return o;}
function character(enemy=false){
  const root=new THREE.Group(),body=new THREE.Group();root.add(body);
  mesh(new THREE.ConeGeometry(.48,1.0,7),enemy?mats.enemy:mats.robe,[0,.72,0],body);
  mesh(new THREE.SphereGeometry(.28,8,6),mats.bone,[0,1.6,0],body);
  mesh(new THREE.BoxGeometry(.25,.16,.2),mats.bone,[0,1.39,-.08],body);
  for(const x of [-.11,.11])mesh(new THREE.SphereGeometry(.063,6,4),enemy?mats.red:mats.eye,[x,1.64,-.235],body);
  mesh(new THREE.BoxGeometry(.56,.12,.26),mats.iron,[0,1.26,0],body);
  const legs=[];
  for(const x of [-.17,.17]){const l=mesh(new THREE.CylinderGeometry(.06,.08,.42,5),mats.dark,[x,.23,0],body);legs.push(l);}
  const arm=mesh(new THREE.CylinderGeometry(.07,.065,.65,5),mats.bone,[.39,1.13,-.05],body);arm.rotation.z=-.25;
  const weapon=new THREE.Group();weapon.position.set(.48,.8,-.15);body.add(weapon);
  if(enemy){const club=mesh(new THREE.BoxGeometry(.15,.9,.18),mats.iron,[0,.22,0],weapon);club.rotation.z=.25;}
  else{
    const scythe=new THREE.Group();weapon.add(scythe);
    mesh(new THREE.CylinderGeometry(.028,.035,1.9,6),mats.iron,[0,.35,0],scythe);
    const blade=mesh(new THREE.TorusGeometry(.55,.075,4,14,Math.PI*.85),mats.bone,[.28,1.17,0],scythe);blade.rotation.z=.35;
    const cleaver=new THREE.Group();weapon.add(cleaver);cleaver.visible=false;
    mesh(new THREE.BoxGeometry(.06,.6,.07),mats.iron,[0,.16,0],cleaver);
    mesh(new THREE.BoxGeometry(.42,.6,.08),mats.bone,[.12,.73,0],cleaver);
    root.userData.scythe=scythe;root.userData.cleaver=cleaver;
  }
  root.userData={...root.userData,body,legs,weapon};scene.add(root);return root;
}
const hero=character();
const playerRing=mesh(new THREE.RingGeometry(.51,.56,40),new THREE.MeshBasicMaterial({color:0xc291e8,side:THREE.DoubleSide,transparent:true,opacity:.75}),[0,.045,0],scene);playerRing.rotation.x=-Math.PI/2;
const slash=mesh(new THREE.RingGeometry(1.4,2.5,40,1,-Math.PI*.56,Math.PI*1.12),new THREE.MeshBasicMaterial({color:0xddb9ff,side:THREE.DoubleSide,transparent:true,opacity:0}),[0,.09,0],scene);slash.rotation.x=-Math.PI/2;
const enemyModels=new Map(),effects=[];
const keys=new Set();let attacking=false,pointerKnown=false,view=0,zoom=1,last=performance.now(),noticeTimer=0,moving=false,accumulator=0;
function notify(text){noticeTimer=3;$('notice').textContent=text;$('notice').style.opacity=1;}
function setView(){
  view=(view+1)%3;
  // View 0 tactical, 1 overhead, 2 walk-through. Complete roof appears only inside.
  for(const o of cutaway)o.visible=view===2;
  $('view').innerHTML=['TACTICAL VIEW','OVERHEAD VIEW','WALK-THROUGH'][view]+' <kbd>V</kbd>';
  notify(['Tactical view','Overhead view','Walk-through · WASD move · mouse look'][view]);
}
for(const o of cutaway)o.visible=false;
function pause(value=!sim.paused){sim.paused=value;$('paused').hidden=!value;$('pause').textContent=value?'RESUME':'PAUSE';keys.clear();attacking=false;accumulator=0;last=performance.now();}
function training(){if(sim.active){sim.stopTraining();notify('The gates fall silent.');}else{sim.startTraining();notify('Wave '+sim.wave+' · The dead are restless.');}updateUI();}
function reset(){sim.reset();keys.clear();attacking=false;accumulator=0;$('paused').hidden=true;$('pause').textContent='PAUSE';hero.userData.scythe.visible=true;hero.userData.cleaver.visible=false;$('weaponName').textContent='Reaper’s Scythe';notify('A fresh beginning.');updateUI();}
function weapon(){sim.weapon=sim.weapon==='scythe'?'cleaver':'scythe';hero.userData.scythe.visible=sim.weapon==='scythe';hero.userData.cleaver.visible=sim.weapon==='cleaver';$('weaponName').textContent=sim.weapon==='scythe'?'Reaper’s Scythe':'Bone Cleaver';}
$('training').onclick=training;$('reset').onclick=reset;$('pause').onclick=()=>pause();$('resume').onclick=()=>pause(false);$('view').onclick=setView;$('weapon').onclick=weapon;
document.addEventListener('keydown',e=>{
  if(['Space','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Tab'].includes(e.code)&&e.code!=='Tab')e.preventDefault();
  if(e.repeat)return;
  if(e.code==='Escape'){pause();return;}
  if(sim.paused)return;
  keys.add(e.code);
  if(e.code==='KeyR')reset();if(e.code==='KeyE')training();if(e.code==='KeyQ')weapon();if(e.code==='KeyV')setView();
});
document.addEventListener('keyup',e=>keys.delete(e.code));
window.addEventListener('blur',()=>{if(!sim.paused)pause(true);});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&!sim.paused)pause(true);});
$('world').addEventListener('pointermove',e=>{mouse.set(e.clientX/innerWidth*2-1,-e.clientY/innerHeight*2+1);pointerKnown=true;});
$('world').addEventListener('pointerdown',e=>{if(e.button===0){attacking=true;$('world').focus();}});
window.addEventListener('pointerup',()=>attacking=false);
$('world').addEventListener('contextmenu',e=>e.preventDefault());
$('world').addEventListener('wheel',e=>{e.preventDefault();zoom=THREE.MathUtils.clamp(zoom+e.deltaY*.0004,.72,1.35);},{passive:false});
window.addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);});
function sparks(x,z){
  for(let i=0;i<7;i++){
    const m=mesh(new THREE.OctahedronGeometry(.045),new THREE.MeshBasicMaterial({color:Math.random()>.4?0xf1c384:0xa97fdf}),[x,.8,z],scene);
    effects.push({m,life:.45,vx:(Math.random()-.5)*4,vy:2+Math.random()*2,vz:(Math.random()-.5)*4});
  }
}
function updateUI(){
  $('training').innerHTML=sim.active?'End training <span>□</span>':'Begin training <span>↗</span>';
  $('status').textContent=sim.active?'Endless practice · no penalties':'Free exploration';
  $('wave').textContent=sim.wave?String(sim.wave).padStart(2,'0'):'—';$('kills').textContent=String(sim.kills).padStart(2,'0');$('alive').textContent=String(sim.enemies.length).padStart(2,'0');
  $('hp').textContent=Math.ceil(sim.player.hp)+' / 100';$('healthFill').style.width=sim.player.hp+'%';
  $('dash').textContent=sim.player.dashCooldown>0?'DASH '+sim.player.dashCooldown.toFixed(1)+'s':'DASH READY';
  $('waveHint').textContent=sim.nextWave!==null?'Next wave in '+Math.ceil(sim.nextWave)+'…':sim.active?'They always come back.':'The gates are quiet.';
  $('combo').textContent=sim.combo>1?sim.combo+' HIT COMBO':'';
}
const mini=$('minimap').getContext('2d');
function minimap(){
  mini.clearRect(0,0,180,180);mini.strokeStyle='#b5a2b355';mini.lineWidth=1;mini.beginPath();mini.arc(90,90,70,0,Math.PI*2);mini.stroke();mini.beginPath();mini.arc(90,90,17,0,Math.PI*2);mini.stroke();
  for(const o of map.collision.obstacles){mini.fillStyle='#b5a2b366';mini.fillRect(88+o.center[0]*5,88+o.center[2]*5,4,4);}
  for(const e of sim.enemies){mini.fillStyle='#e49681';mini.beginPath();mini.arc(90+e.x*5,90+e.z*5,2.5,0,Math.PI*2);mini.fill();}
  mini.fillStyle='#dfc5f3';mini.beginPath();mini.arc(90+sim.player.x*5,90+sim.player.z*5,3.5,0,Math.PI*2);mini.fill();
}
function frame(now){
  requestAnimationFrame(frame);
  const dt=Math.min((now-last)/1000,.25);last=now;
  let mx=(keys.has('KeyD')||keys.has('ArrowRight')?1:0)-(keys.has('KeyA')||keys.has('ArrowLeft')?1:0),mz=(keys.has('KeyS')||keys.has('ArrowDown')?1:0)-(keys.has('KeyW')||keys.has('ArrowUp')?1:0);
  const p=sim.player;
  let ax=0,az=0;
  if(pointerKnown&&view!==2){ray.setFromCamera(mouse,camera);if(ray.ray.intersectPlane(ground,aimPoint)){ax=aimPoint.x-p.x;az=aimPoint.z-p.z;}}
  if(view===2){
    // Absolute screen position looks around without pointer lock, including in an embedded browser.
    const angle=pointerKnown?-mouse.x*Math.PI:0;
    ax=Math.sin(angle);az=-Math.cos(angle);
    const old=mx;mx=old*Math.cos(angle)-mz*Math.sin(angle);mz=old*Math.sin(angle)+mz*Math.cos(angle);
  }
  const frameEvents=[];
  accumulator=sim.paused?0:accumulator+dt;
  let dash=keys.has('Space');
  while(accumulator>=1/60){
    sim.update(1/60,{moveX:mx,moveZ:mz,aimX:ax,aimZ:az,attack:attacking||keys.has('KeyJ'),dash});
    frameEvents.push(...sim.events);dash=false;accumulator-=1/60;
  }
  // A held key produces one dash, then requires release.
  if(keys.has('Space'))keys.delete('Space');
  moving=(Math.abs(mx)+Math.abs(mz))>0&&!sim.paused;
  hero.position.set(p.x,0,p.z);hero.rotation.y=Math.atan2(-p.aimX,-p.aimZ);hero.visible=view!==2;
  hero.userData.body.position.y=moving?Math.sin(sim.time*13)*.04:0;
  hero.userData.legs.forEach((l,i)=>l.rotation.x=moving?Math.sin(sim.time*13+i*Math.PI)*.45:0);
  hero.userData.weapon.rotation.y=p.attackTime>0?Math.sin((1-p.attackTime/.24)*Math.PI)*-2.7:0;
  playerRing.position.set(p.x,.045,p.z);playerRing.material.opacity=p.dashTime>0?1:.65;
  slash.position.set(p.x,.1,p.z);slash.rotation.z=-hero.rotation.y+Math.PI/2;slash.material.opacity=Math.max(0,p.attackTime/.24)*.45;
  for(const e of sim.enemies){
    let model=enemyModels.get(e.id);if(!model){model=character(true);enemyModels.set(e.id,model);}
    model.position.set(e.x,Math.sin(sim.time*6+e.id)*.025,e.z);model.rotation.y=Math.atan2(e.x-p.x,e.z-p.z);
    model.scale.setScalar(e.hitFlash>0?1.1:1);
  }
  const alive=new Set(sim.enemies.map(e=>e.id));
  for(const [id,model] of enemyModels)if(!alive.has(id)){scene.remove(model);model.traverse(o=>{if(o.isMesh)o.geometry.dispose();});enemyModels.delete(id);}
  for(const event of frameEvents){
    if(event.type==='hit'||event.type==='kill')sparks(event.x,event.z);
    if(event.type==='wave')notify('Wave '+event.wave+' · Rise again.');
    if(event.type==='respawn')notify('Undying. Your practice continues.');
  }
  // Events are consumed once even while the simulation is paused.
  sim.events=[];
  for(let i=effects.length-1;i>=0;i--){const e=effects[i];if(!sim.paused){e.life-=dt;e.m.position.x+=e.vx*dt;e.m.position.y+=e.vy*dt;e.m.position.z+=e.vz*dt;e.vy-=8*dt;e.m.scale.setScalar(Math.max(0,e.life/.45));}if(e.life<=0){scene.remove(e.m);e.m.geometry.dispose();e.m.material.dispose();effects.splice(i,1);}}
  torchLights.forEach((l,i)=>l.intensity=map.lights[i].intensity*(.93+Math.sin(sim.time*8+i*7)*.055+Math.sin(sim.time*17+i)*.025));
  if(view===2){camera.position.set(p.x,1.68,p.z);camera.lookAt(p.x+p.aimX*8,1.6+(pointerKnown?mouse.y*3:0),p.z+p.aimZ*8);camera.fov=75;}
  else{
    const fit=Math.max(1,1.6/camera.aspect);
    const cameraOffset=view===0?new THREE.Vector3(0,29*zoom*fit,24*zoom*fit):new THREE.Vector3(0,36*zoom*fit,.01);
    camera.position.copy(cameraOffset);camera.lookAt(0,0,0);camera.fov=48;
  }
  camera.updateProjectionMatrix();
  if(noticeTimer>0&&!sim.paused){noticeTimer-=dt;$('notice').style.opacity=String(Math.min(1,noticeTimer));}
  updateUI();minimap();renderer.render(scene,camera);
}
$('world').tabIndex=0;$('loading').remove();notify('Welcome to The Cell · WASD to explore');updateUI();requestAnimationFrame(frame);

// Read-only QA snapshot; intentionally does not expose mutation or an alternate map.
window.cellPreview={snapshot:()=>({loaded:true,player:{...sim.player},wave:sim.wave,enemies:sim.enemies.length,kills:sim.kills,paused:sim.paused,view,drawCalls:renderer.info.render.calls,triangles:renderer.info.render.triangles,assetMeshes:asset.scene.children.length})};
