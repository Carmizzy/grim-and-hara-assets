import test from 'node:test';
import assert from 'node:assert/strict';
import { TrainingSimulation, resolvePosition, spawnIsClear } from '../preview/simulation.mjs';

const map={bounds:{playableRadius:13.55,floorY:0},player:{radius:.38,speed:5.2},collision:{obstacles:[{id:'crate',shape:'box',center:[4,.5,0],halfExtents:[.6,.5,.6],yaw:Math.PI/4},{id:'cage',shape:'cylinder',center:[-4,1,0],radius:.66,height:3}]},markers:[{id:'player_start',position:[0,0,8]},...Array.from({length:8},(_,i)=>({id:`enemy_${i}`,kind:'enemy',position:[11.4*Math.cos(i*Math.PI/4),0,11.4*Math.sin(i*Math.PI/4)]}))],training:{initialCount:3,maxAlive:8,respawnDelay:2}};

test('boundary contains the player at the wall and after a high-speed dash',()=>{
  const p=resolvePosition({x:40,z:20},.38,map);
  assert.ok(Math.hypot(p.x,p.z)<=13.55-.38+1e-8);
  const s=new TrainingSimulation(map);s.player.x=12;s.player.z=0;s.update(.1,{moveX:1,moveZ:0,dash:true});
  assert.ok(Math.hypot(s.player.x,s.player.z)<=13.17+1e-8);
});
test('rotated crates and cage footprints cannot be occupied',()=>{
  assert.equal(spawnIsClear({x:4,z:0},.38,map),false);
  assert.equal(spawnIsClear({x:-4,z:0},.38,map),false);
  assert.equal(spawnIsClear({x:0,z:0},.38,map),true);
  assert.ok(spawnIsClear(resolvePosition({x:4,z:0},.38,map),.379,map));
});
test('movement is frame-rate independent and diagonal speed is normalized',()=>{
  const a=new TrainingSimulation(map),b=new TrainingSimulation(map);
  for(let i=0;i<60;i++) a.update(1/60,{moveX:1,moveZ:-1});
  for(let i=0;i<120;i++) b.update(1/120,{moveX:1,moveZ:-1});
  assert.ok(Math.abs(a.player.x-b.player.x)<1e-7);
  assert.ok(Math.abs(Math.hypot(a.player.x,a.player.z-8)-5.2)<1e-7);
});
test('training starts safely, melee hits only in range and arc, and a new wave follows',()=>{
  const s=new TrainingSimulation(map);s.startTraining();
  assert.equal(s.enemies.length,3);assert.equal(s.wave,1);
  s.player.x=0;s.player.z=0;s.player.aimX=0;s.player.aimZ=-1;
  s.enemies=[{id:1,x:0,z:-1.5,hp:1,attackCooldown:1,hitFlash:0},{id:2,x:0,z:1.5,hp:1,attackCooldown:1,hitFlash:0}];
  s.update(.01,{attack:true});
  assert.equal(s.kills,1);assert.equal(s.enemies.length,1);
  s.enemies=[];for(let i=0;i<180;i++)s.update(1/60,{});
  assert.equal(s.wave,2);assert.equal(s.enemies.length,4);
});
test('pause freezes timers, movement and damage; reset clears dash and encounters',()=>{
  const s=new TrainingSimulation(map);s.startTraining();s.update(.05,{moveX:1,dash:true});s.paused=true;
  const snapshot=JSON.stringify({player:s.player,enemies:s.enemies,time:s.time});
  s.update(1,{moveX:1,attack:true});
  assert.equal(JSON.stringify({player:s.player,enemies:s.enemies,time:s.time}),snapshot);
  s.reset();assert.equal(s.player.dashTime,0);assert.equal(s.enemies.length,0);assert.equal(s.wave,0);assert.equal(s.player.hp,100);assert.equal(s.paused,false);
});
test('returning from a suspended tab cannot tunnel through a crate',()=>{
  const s=new TrainingSimulation(map);s.player.x=1;s.player.z=0;
  for(let i=0;i<6;i++) s.update(.1,{moveX:1,dash:i===0});
  assert.ok(spawnIsClear(s.player,.379,map));assert.ok(s.player.x<4);
});
test('defeat respawns without losing practice progress',()=>{
  const s=new TrainingSimulation(map);s.startTraining();s.kills=5;s.player.hp=0;s.update(.01,{});
  assert.equal(s.player.hp,100);assert.equal(s.player.x,0);assert.equal(s.player.z,8);assert.equal(s.kills,5);
});
