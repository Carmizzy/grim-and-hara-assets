// Engine-neutral training example. All positions are meters, XZ ground plane.
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const distance=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
export function resolvePosition(point,radius,map){
  let {x,z}=point;
  for(let pass=0;pass<5;pass++){
    const limit=map.bounds.playableRadius-radius,d=Math.hypot(x,z);
    if(d>limit){x*=limit/d;z*=limit/d;}
    for(const o of map.collision.obstacles){
      const dx=x-o.center[0],dz=z-o.center[2];
      if(o.shape==='cylinder'){
        const d=Math.hypot(dx,dz),limit=o.radius+radius;
        if(d<limit){x=o.center[0]+(d?dx/d:1)*limit;z=o.center[2]+(d?dz/d:0)*limit;}
      }else if(o.shape==='box'){
        const c=Math.cos(o.yaw),s=Math.sin(o.yaw),hx=o.halfExtents[0],hz=o.halfExtents[2];
        let u=c*dx-s*dz,v=s*dx+c*dz;
        const qx=clamp(u,-hx,hx),qz=clamp(v,-hz,hz),ex=u-qx,ez=v-qz,d=Math.hypot(ex,ez);
        if(d>=radius) continue;
        if(d>1e-9){u=qx+ex*radius/d;v=qz+ez*radius/d;}
        else if(hx-Math.abs(u)<hz-Math.abs(v)){u=(u>=0?1:-1)*(hx+radius);}
        else{v=(v>=0?1:-1)*(hz+radius);}
        x=o.center[0]+c*u+s*v;z=o.center[2]-s*u+c*v;
      }
    }
  }
  return {x,z};
}
export function spawnIsClear(point,radius,map){return distance(point,resolvePosition(point,radius,map))<1e-6;}

function move(body,dx,dz,radius,map){
  // Spatial substeps prevent fast dashes from passing through thin props.
  const steps=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.12));
  for(let i=0;i<steps;i++)Object.assign(body,resolvePosition({x:body.x+dx/steps,z:body.z+dz/steps},radius,map));
}

export class TrainingSimulation{
  constructor(map){this.map=map;this.reset();}
  reset(){
    const m=this.map.markers.find(m=>m.id==='player_start');
    this.player={x:m.position[0],z:m.position[2],hp:100,aimX:0,aimZ:-1,attackCooldown:0,attackTime:0,dashTime:0,dashCooldown:0,dashX:0,dashZ:-1,invulnerable:0,lastDamage:-100};
    this.enemies=[];this.active=false;this.paused=false;this.wave=0;this.kills=0;this.hits=0;this.combo=0;this.comboTime=0;this.nextWave=null;this.time=0;this.serial=0;this.events=[];this.weapon='scythe';
  }
  startTraining(){if(this.active)return;this.active=true;this.nextWave=null;this.spawnWave();}
  stopTraining(){this.active=false;this.enemies=[];this.nextWave=null;}
  spawnWave(){
    this.wave++;
    const points=this.map.markers.filter(m=>m.kind==='enemy');
    const count=Math.min(this.map.training.maxAlive,this.map.training.initialCount+this.wave-1);
    for(let i=0;i<count;i++){
      // Favor starts away from the player; exclude starts blocked by decorations.
      const candidates=points.map((m,j)=>({m,j,p:{x:m.position[0],z:m.position[2]}})).filter(c=>spawnIsClear(c.p,.4,this.map));
      candidates.sort((a,b)=>distance(b.p,this.player)-distance(a.p,this.player));
      const start=candidates[i%candidates.length];
      if(start)this.enemies.push({id:++this.serial,...start.p,hp:60,attackCooldown:.8,hitFlash:0});
    }
    this.events.push({type:'wave',wave:this.wave});
  }
  update(delta,input={}){
    if(this.paused)return;
    const dt=clamp(delta,0,.1),p=this.player;this.time+=dt;this.events=[];
    if(p.hp<=0){
      const spawn=this.map.markers.find(m=>m.id==='player_start');
      p.x=spawn.position[0];p.z=spawn.position[2];p.hp=100;p.invulnerable=3;p.dashTime=0;this.events.push({type:'respawn'});
    }
    for(const key of ['attackCooldown','attackTime','dashCooldown','dashTime','invulnerable'])p[key]=Math.max(0,p[key]-dt);
    this.comboTime=Math.max(0,this.comboTime-dt);if(!this.comboTime)this.combo=0;
    let mx=input.moveX||0,mz=input.moveZ||0,l=Math.hypot(mx,mz);if(l>1){mx/=l;mz/=l;}
    const aimLen=Math.hypot(input.aimX||0,input.aimZ||0);
    if(aimLen>.01){p.aimX=input.aimX/aimLen;p.aimZ=input.aimZ/aimLen;}
    else if(l>.01){const d=Math.hypot(mx,mz);p.aimX=mx/d;p.aimZ=mz/d;}
    if(input.dash&&p.dashCooldown<=0){
      const d=Math.hypot(mx,mz);p.dashX=d?mx/d:p.aimX;p.dashZ=d?mz/d:p.aimZ;
      p.dashTime=.22;p.dashCooldown=1.1;p.invulnerable=.25;this.events.push({type:'dash'});
    }
    const speed=this.map.player.speed;
    if(p.dashTime>0)move(p,p.dashX*16*dt,p.dashZ*16*dt,this.map.player.radius,this.map);
    else move(p,mx*speed*dt,mz*speed*dt,this.map.player.radius,this.map);
    if(input.attack&&p.attackCooldown<=0){
      const heavy=this.weapon==='cleaver',range=heavy?2.0:2.65,damage=heavy?65:35;
      p.attackCooldown=heavy?.65:.38;p.attackTime=.24;this.events.push({type:'attack',x:p.x,z:p.z});
      for(const e of this.enemies){
        const d=distance(e,p),dot=((e.x-p.x)*p.aimX+(e.z-p.z)*p.aimZ)/(d||1);
        if(d<range&&dot>-.12){
          e.hp-=damage;e.hitFlash=.16;this.hits++;this.combo++;this.comboTime=2.2;
          move(e,p.aimX*.35,p.aimZ*.35,.4,this.map);this.events.push({type:'hit',x:e.x,z:e.z});
          if(e.hp<=0){this.kills++;this.events.push({type:'kill',x:e.x,z:e.z});}
        }
      }
      this.enemies=this.enemies.filter(e=>e.hp>0);
    }
    for(const e of this.enemies){
      e.attackCooldown=Math.max(0,e.attackCooldown-dt);e.hitFlash=Math.max(0,e.hitFlash-dt);
      const d=distance(e,p),dx=(p.x-e.x)/(d||1),dz=(p.z-e.z)/(d||1);
      let vx=dx,vz=dz;
      for(const other of this.enemies){if(other===e)continue;const gap=distance(e,other);if(gap<1.15&&gap>.001){vx+=(e.x-other.x)/gap*(1.15-gap);vz+=(e.z-other.z)/gap*(1.15-gap);}}
      if(d>1.1){const pace=1.65+Math.min(.55,this.wave*.055);move(e,vx*pace*dt,vz*pace*dt,.4,this.map);}
      if(d<1.45&&e.attackCooldown===0){
        e.attackCooldown=1.3;
        if(p.invulnerable<=0){p.hp=Math.max(0,p.hp-9);p.invulnerable=.5;p.lastDamage=this.time;this.events.push({type:'damage'});}
      }
    }
    if(this.time-p.lastDamage>2.5)p.hp=Math.min(100,p.hp+5*dt);
    if(this.active&&this.enemies.length===0){
      if(this.nextWave===null)this.nextWave=this.map.training.respawnDelay;
      else{this.nextWave-=dt;if(this.nextWave<=0){this.nextWave=null;this.spawnWave();}}
    }
  }
}
