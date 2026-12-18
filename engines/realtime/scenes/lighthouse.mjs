import {createProps} from './props.mjs';
import {createVegetation} from './vegetation.mjs';
// Original procedural environment; independent of the actor/camera modules.
// Y up. Caller supplies the private engine context and seeded random function.
export function buildLighthouse(T, ctx, seed=42) {
  const root=new T.Group(); root.name='lighthouse_coast'; ctx.escena.add(root);
  const rng=ctx.azar(seed);
  const mat=c=>ctx.mat.mate(c);
  const stone=mat('#777d79'), grass=mat('#687a54'), white=mat('#e6dfcb'), red=mat('#a34839'), dark=mat('#303b42');
  const sea=ctx.mat.brillante('#386d83',{roughness:.35});
  const glass=ctx.mat.brillante('#92c5ce',{roughness:.2});
  const light=ctx.mat.luz('#ffe0a1',3);
  function mesh(g,m,x,y,z,parent=root){
    const o=new T.Mesh(g,m); o.position.set(x,y,z); o.castShadow=true; o.receiveShadow=true; parent.add(o); return o;
  }
  const box=(w,h,d,m,x,y,z,p=root)=>mesh(new T.BoxGeometry(w,h,d),m,x,y,z,p);
  const cyl=(rt,rb,h,m,x,y,z,p=root)=>mesh(new T.CylinderGeometry(rt,rb,h,32),m,x,y,z,p);
  ctx.fondo(['#698fa7','#b4c6ce','#e8d8b8']);
  ctx.niebla('#b4c6ce',25,65);
  ctx.luces.exterior({intensidad:1.15,direccion:[-5,8,5],area:9,cielo:'#c2deed',tierra:'#a08c72'});
  box(65,.2,65,sea,0,-.8,0);
  box(12,1.4,10,stone,0,-.05,0);
  box(11.8,.15,9.8,grass,0,.72,0);
  for(let i=0;i<35;i++){
    const a=rng()*Math.PI*2, r=5+rng()*2;
    const o=mesh(new T.DodecahedronGeometry(.4+rng()*.7),stone,Math.cos(a)*r,-.15,Math.sin(a)*r);
    o.scale.set(1,.6,1.2);o.rotation.y=rng()*6.28;
  }
  const props=createProps(T,ctx), vegetation=createVegetation(T,ctx,seed+1);
  function place(o,x,z,y=.8){o.position.set(x,y,z);root.add(o);return o;}
  place(props.bench(),-2.8,1.1).rotation.y=.3;
  place(props.crate(),2.2,-1.8);
  place(props.barrel(),2.8,-1.8);
  for(let i=0;i<24;i++){const x=(rng()-.5)*10,z=(rng()-.5)*8;if(Math.abs(x)<2.5 && Math.abs(z)<3)continue;place(vegetation.tuft(),x,z);}
  for(const [x,z,h] of [[-4,-3,1.6],[4,-3,2],[-4,2,1.3]])place(vegetation.tree(h),x,z);
  const tower=new T.Group();tower.position.set(0,.8,-1);root.add(tower);
  for(let i=0;i<6;i++)cyl(.85-i*.055,.905-i*.055,.7,i%2?red:white,0,.35+i*.7,0,tower);
  cyl(1.05,1.05,.15,dark,0,4.28,0,tower);
  cyl(.63,.63,.85,glass,0,4.78,0,tower);
  for(let i=0;i<8;i++){const a=i*Math.PI/4;cyl(.035,.035,.9,dark,.64*Math.cos(a),4.78,.64*Math.sin(a),tower)}
  mesh(new T.ConeGeometry(.9,.65,32),red,0,5.53,0,tower);
  box(.46,.85,.08,dark,0,.45,.91,tower);
  const beacon=new T.Group();beacon.position.set(0,4.78,0);tower.add(beacon);
  mesh(new T.SphereGeometry(.22,16,12),light,0,0,0,beacon);
  box(.12,.25,.45,light,0,0,.32,beacon);
  const foam=mat('#b7d4d5'), waves=[];
  for(let i=0;i<24;i++){const x=-12+rng()*24,z=6+rng()*9;waves.push({x,z,o:box(.5+rng(),.025,.07,foam,x,-.68,z)})}
  return {root,actorAnchor:[-2,.8,2],focus:[0,3,-1],update(t){beacon.rotation.y=t*.8;for(const w of waves){w.o.position.x=w.x+Math.sin(t*.8+w.z)*.5;w.o.position.z=w.z+Math.sin(t*.5+w.x)*.2;}}};
}
