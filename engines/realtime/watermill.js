// Escena original de AI Film Studio, creada para el contrato público del taller privado.
// Coordenadas Three.js: Y arriba, Z frente. No usa escenas ni recursos de la galería.
import {shot} from './config.js';
export const ajustes = {
  formato:'9:16', duracion:shot.duration, fps:shot.fps,
  post:{tonemap:'aces',exposicion:1.05,bloom:{fuerza:.22,radio:.38,umbral:1.65},
    ao:{fuerza:.6,radio:.22},dof:{apertura:0},aberracion:0,grano:0,vineta:.10,
    grado:{contraste:1.04,saturacion:1.04,temperatura:.06}}
};
export function crear(T,ctx){
  const sc=ctx.escena, rng=ctx.azar(shot.seed), inside=shot.scene==='mill_room';
  const wood=ctx.superficie('madera',{color:'#80512f',semilla:9,repetir:[2,1],tam:128});
  const oak=ctx.superficie('madera',{color:'#ac7b44',semilla:6,repetir:[1,1],tam:128});
  const stone=ctx.superficie('ruido',{color:'#696f64',semilla:4,tam:128});
  const plaster=ctx.superficie('ruido',{color:'#d3b88b',semilla:12,tam:128});
  const dark=ctx.mat.metal('#4b5a5c',{roughness:.4});
  const brass=ctx.mat.metal('#c7994c',{roughness:.36});
  const terra=ctx.mat.mate('#9e4f38'), green=ctx.mat.mate('#60784c');
  const river=ctx.mat.brillante('#337e8a',{roughness:.30});
  const foam=ctx.mat.mate('#9bdad2'), cream=ctx.mat.mate('#e6d2a6');
  const leaf=ctx.mat.mate('#4d7654'), leaf2=ctx.mat.mate('#6a935b');
  const glass=ctx.mat.brillante('#568991',{roughness:.42});
  const amber=ctx.mat.luz('#ffd393',2.2);
  const unitSphere=new T.SphereGeometry(1,20,12);
  const cg=new Map();
  const gr=(name,parent=sc,x=0,y=0,z=0)=>{const g=new T.Group();g.name=name;g.position.set(x,y,z);parent.add(g);return g};
  function add(o,parent,x,y,z){o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;parent.add(o);return o}
  function box(parent,x,y,z,w,h,d,mat,round=.018){
    const key=[w,h,d,round].join(',');let g=cg.get(key);
    if(!g){const o=ctx.caja(w,h,d,mat,round);g=o.geometry;cg.set(key,g)}
    return add(new T.Mesh(g,mat),parent,x,y,z)
  }
  const sph=(p,x,y,z,a,b,c,m)=>{const o=add(new T.Mesh(unitSphere,m),p,x,y,z);o.scale.set(a,b,c);return o};
  function cyl(p,x,y,z,r,h,m,r2=r){return add(new T.Mesh(new T.CylinderGeometry(r2,r,h,24),m),p,x,y,z)}
  function rod(p,a,b,r,m){let A=new T.Vector3(...a), B=new T.Vector3(...b);let d=B.clone().sub(A);
    const o=cyl(p,...A.clone().lerp(B,.5).toArray(),r,d.length(),m);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());return o}
  function torus(p,x,y,z,r,t,m){return add(new T.Mesh(new T.TorusGeometry(r,t,8,48),m),p,x,y,z)}
  function person(name,p,x,y,z,scale=1){
    const root=gr(name,p,x,y,z);root.scale.setScalar(scale);
    const skin=ctx.mat.mate('#b67b53'), hair=ctx.mat.mate('#342a20'), jacket=ctx.superficie('tela',{color:'#21746c',tam:128,semilla:31}), pants=ctx.mat.mate('#354854'), boot=ctx.mat.mate('#39312b');
    const body=gr('cuerpo',root,0,0,0);
    sph(body,0,1.18,0,.22,.32,.13,jacket);box(body,0,.95,.02,.34,.08,.25,boot);
    sph(body,0,1.43,0,.079,.12,.075,skin);
    const head=gr('cabeza',body,0,1.65,0);
    sph(head,0,0,0,.185,.215,.17,skin);sph(head,0,.10,-.025,.19,.13,.174,hair);
    sph(head,0,.12,-.12,.10,.10,.09,hair);
    for(let side of [-1,1]){
      sph(head,side*.18,-.016,0,.036,.05,.028,skin);
      sph(head,side*.068,.021,.153,.038,.029,.018,cream);
      sph(head,side*.068,.021,.169,.014,.019,.009,boot);
      sph(head,side*.068-.004,.027,.177,.005,.006,.003,cream);
      rod(head,[side*.038,.078,.147],[side*.105,.067,.145],.009,hair);
      box(body,side*.12,1.25,.122,.096,.10,.022,oak);
      box(body,side*.12,1.29,.138,.105,.03,.018,brass);
    }
    sph(head,0,-.036,.171,.035,.043,.036,skin);
    const mouth=sph(head,0,-.093,.143,.043,.012,.014,boot);
    for(let yy of [1.07,1.17,1.28])sph(body,0,yy,.133,.013,.013,.013,brass);
    const arms=[],legs=[];
    for(let side of [-1,1]){
      const leg=gr('pierna',body,side*.10,.91,0);rod(leg,[0,0,0],[0,-.68,0],.069,pants);sph(leg,0,-.75,.035,.083,.075,.13,boot);legs.push(leg);
      const arm=gr('brazo',body,side*.23,1.37,0);rod(arm,[0,0,0],[side*.04,-.35,0],.067,jacket);sph(arm,side*.04,-.41,.005,.06,.079,.052,skin);arms.push(arm);
    }
    return {root,head,mouth,arms,legs,base:[x,y,z]};
  }
  const animated=[];
  function tree(x,z,h){
    cyl(sc,x,h*.38,z,.09*h,h*.76,wood);
    for(let i=0;i<3;i++){const o=add(new T.Mesh(new T.ConeGeometry(h*(.29-i*.055),h*.52,9),i%2?leaf2:leaf),sc,x,h*(.50+i*.20),z);o.rotation.y=rng()*6.28}
  }
  let wheel,gear1,gear2,mara,water=[];
  if(!inside){
    ctx.fondo(['#6d9cad','#bed2c1','#dce0b5']);ctx.niebla('#b3c5ad',18,40);
    ctx.luces.exterior({intensidad:1.15,direccion:[-5,8,5],area:9,cielo:'#b0e2ee',tierra:'#977c59'});
    box(sc,0,-.30,0,24,.6,25,green,.04);
    box(sc,0,.025,2.25,15,.15,2.35,river,.04);
    box(sc,0,.10,4.0,15,.12,1.12,green,.05);
    box(sc,0,.10,.05,15,.12,1.85,green,.03);
    for(let i=0;i<42;i++){
      const x=-7+rng()*14,z=rng()<.5?1.0:3.5;
      const r=.085+rng()*.14;sph(sc,x,.16,z,r,r*.55,r*.72,stone);
    }
    for(let i=0;i<22;i++){
      const x=-6+rng()*12,z=1.3+rng()*1.85;
      const o=box(sc,x,.106,z,.23+rng()*.55,.012,.025,foam,.006);water.push({o,x});
    }
    const house=gr('molino',sc,-.6,.2,-.47);
    box(house,0,.44,0,3.3,.88,2.1,stone,.04);
    box(house,0,1.47,0,3.3,1.26,2.1,plaster,.035);
    for(let x of [-1.56,0,1.56])box(house,x,1.45,1.08,.13,1.45,.14,wood);
    for(let y of [.87,2.09])box(house,0,y,1.08,3.38,.14,.14,wood);
    rod(house,[-1.5,.98,1.14],[-.23,2.02,1.14],.059,wood);
    rod(house,[1.50,.98,1.14],[.23,2.02,1.14],.059,wood);
    for(let s of [-1,1]){
      const roof=box(house,s*.85,2.43,0,1.98,.18,2.54,terra,.035);roof.rotation.z=-s*.49;
      for(let i=0;i<7;i++){const x=s*(.13+i*.24),yy=2.88-Math.abs(x)*.53;
        const o=box(house,x,yy,.0,.24,.075,2.60,i%2?terra:oak,.018);o.rotation.z=-s*.49}
      const xx=s*.93;box(house,xx,1.50,1.16,.59,.66,.12,wood,.04);box(house,xx,1.50,1.235,.45,.52,.035,glass,.012);
      box(house,xx,1.50,1.262,.045,.54,.035,wood);box(house,xx,1.50,1.263,.46,.044,.035,wood);
      box(house,xx,1.17,1.26,.70,.10,.24,stone);
    }
    box(house,0,.61,1.15,.72,1.12,.12,wood,.034);for(let i=0;i<4;i++)box(house,-.25+i*.16,.61,1.225,.013,.99,.014,dark,.003);
    sph(house,.23,.61,1.25,.037,.038,.023,brass);
    box(house,-.89,2.73,-.25,.39,.82,.39,stone,.023);box(house,-.89,3.15,-.25,.48,.12,.48,stone);
    wheel=gr('rueda',sc,1.30,1.18,.84);
    for(let z of [-.25,.25]){torus(wheel,0,0,z,1.02,.065,oak);torus(wheel,0,0,z*1.08,.91,.028,dark)}
    for(let i=0;i<12;i++){
      const a=i*Math.PI*2/12,x=Math.sin(a),y=Math.cos(a);
      for(let z of [-.24,.24])rod(wheel,[0,0,z],[x*.97,y*.97,z],.042,wood);
      const paddle=box(wheel,x*.89,y*.89,0,.31,.075,.62,oak);paddle.rotation.z=-a;
      sph(wheel,x*.94,y*.94,.34,.032,.032,.024,dark)
    }
    const axle=cyl(wheel,0,0,0,.14,.82,dark);axle.rotation.x=Math.PI/2;
    box(sc,2.75,1.15,.84,1.55,.13,.64,wood);
    for(let z of [.55,1.13])box(sc,2.75,1.28,z,1.55,.22,.068,wood);
    for(let i=0;i<14;i++)box(sc,-2.74,.25,1.04+i*.19,.88,.09,.176,oak);
    for(let x of [-3.12,-2.35]){
      rod(sc,[x,.75,.96],[x,.75,3.62],.043,wood);
      for(let z of [.96,1.84,2.73,3.62])rod(sc,[x,.27,z],[x,.76,z],.04,wood);
    }
    for(let i=0;i<22;i++){let x=-9+rng()*18,z=-5-rng()*6;tree(x,z,1.4+rng()*2.1)}
    for(let i=0;i<7;i++)sph(sc,-13+i*4.4,.5,-12-rng()*4,4.2,2.7+rng()*2,3.3,green);
    // Flores y juncos en la ribera; geometría repetible.
    for(let i=0;i<40;i++){let x=-5+rng()*10,z=3.7+rng()*.65,h=.14+rng()*.3;
      rod(sc,[x,.2,z],[x+.055,.2+h,z],.011,leaf);if(i%3===0)sph(sc,x+.055,.2+h,z,.038,.027,.038,cream)}
    mara=person('Mara',sc,-1.69,.20,.88,.92);
  }else{
    ctx.fondo('#8a9a97');ctx.luces.estudio({intensidad:1.15,direccion:[-4,6,5],area:6,ambiente:.46,relleno:.68,contra:1.1,color:'#ffe3b6'});
    box(sc,0,-.12,0,12,.24,10,wood,.03);
    for(let i=-13;i<14;i++)box(sc,i*.40,.006,0,.012,.006,10,dark,0);
    box(sc,0,2.3,-3,9,4.6,.24,plaster);
    for(let x of [-3.7,0,3.7])box(sc,x,2.2,-2.82,.17,4.4,.18,wood);
    for(let y of [.38,3.3,4.4])box(sc,0,y,-2.82,9,.16,.18,wood);
    for(let x of [-2.10,2.10]){
      box(sc,x,2.25,-2.7,1.35,1.3,.12,wood,.04);box(sc,x,2.25,-2.62,1.16,1.10,.045,glass,.025);
      box(sc,x,2.25,-2.59,.045,1.12,.035,wood);box(sc,x,2.25,-2.59,1.17,.045,.035,wood);
      box(sc,x,1.56,-2.53,1.50,.11,.24,stone);
    }
    box(sc,0,.15,-.1,2.8,.30,1.6,stone,.045);
    function gear(x,y,z,r,n,mat){
      const g=gr('engranaje',sc,x,y,z);const sh=new T.Shape();
      for(let i=0;i<n*4;i++){const a=i*Math.PI*2/(n*4),rad=r*((i%4===1||i%4===2)?1:.85);const X=rad*Math.cos(a),Y=rad*Math.sin(a);i?sh.lineTo(X,Y):sh.moveTo(X,Y)}sh.closePath();
      const geo=new T.ExtrudeGeometry(sh,{depth:.16,bevelEnabled:true,bevelSegments:1,bevelSize:.012,bevelThickness:.015});geo.translate(0,0,-.08);
      add(new T.Mesh(geo,mat),g,0,0,0);
      const hub=cyl(g,0,0,.14,r*.20,.18,dark);hub.rotation.x=Math.PI/2;
      for(let i=0;i<6;i++){let a=i*Math.PI*2/6;sph(g,r*.58*Math.sin(a),r*.58*Math.cos(a),.105,.032,.032,.019,brass)}
      return g
    }
    gear1=gear(-.50,1.12,.0,.76,20,oak);gear2=gear(.54,1.12,.0,.38,10,brass);
    for(let x of [-.5,.54]){rod(sc,[x,1.12,-.05],[x,1.12,-1.25],.084,dark);box(sc,x,.65,-.7,.25,.92,.28,wood)}
    box(sc,-2.51,.90,-1.45,1.35,.14,.70,oak);
    for(let x of [-3.01,-2.01])for(let z of [-1.67,-1.22])box(sc,x,.44,z,.10,.88,.10,wood);
    for(let i=0;i<6;i++)rod(sc,[-3+i*.19,.99,-1.49],[-2.8+i*.19,.99,-1.31],.018,dark);
    for(let x of [-2.86,2.8]){rod(sc,[x,4,-.75],[x,3.26,-.75],.021,dark);cyl(sc,x,3.19,-.75,.12,.20,brass,.24);sph(sc,x,3.08,-.75,.092,.073,.092,amber)}
    mara=person('Mara',sc,-1.58,.02,.44,1);
    const eli=person('Elías',sc,1.43,.02,-.28,1.04);eli.root.rotation.y=-.13;
  }
  let center,start,end,fov;
  if(shot.camera==='reaction'){center=[mara.base[0],mara.base[1]+1.47,mara.base[2]];start=[center[0]+.45,center[1]+.20,center[2]+3.1];end=[center[0]+.28,center[1]+.12,center[2]+2.95];fov=34}
  else if(!inside&&shot.camera==='sweep'){center=[0,1.42,.2];start=[5.1,4.4,11.4];end=[4.1,3.9,10.6];fov=44}
  else if(!inside){center=[1.3,1.25,.83];start=[3.9,2.8,5.8];end=[3.2,2.4,5.2];fov=43}
  else if(shot.camera==='detail'||shot.camera==='mechanism'){center=[.03,1.12,0];start=[.7,1.70,3.8];end=[.28,1.54,3.4];fov=43}
  else{center=[0,1.35,-.2];start=[.35,2.35,7.1];end=[.12,2.1,6.7];fov=48}
  const cam=ctx.camaraPorClaves([{t:0,pos:start,mira:center,fov,apertura:0},{t:shot.duration,pos:end,mira:center,fov,apertura:0}],{deriva:.025});
  return {pintar(t){
    const phase=(shot.start_frame/shot.fps+t)*Math.PI*2*.22;
    if(wheel)wheel.rotation.z=-phase;
    if(gear1){gear1.rotation.z=phase;gear2.rotation.z=-2*phase+Math.PI/10}
    for(const {o,x} of water)o.position.x=-6+((x+6+t*.48)%12+12)%12;
    const u=Math.min(t,1.55),move=shot.action==='walk';
    mara.root.position.x=mara.base[0]+(move?.44*u:0);
    mara.root.rotation.y=move?.70:0;
    for(let i=0;i<2;i++){
      const s=i===0?-1:1,a=Math.sin(Math.PI*2*u/.85)*.27;
      mara.legs[i].rotation.x=move&&t<1.55?s*a:0;
      mara.arms[i].rotation.x=move&&t<1.55?-s*a:shot.action==='explain'?-.75*Math.sin(Math.PI*Math.min(1,t/shot.duration)):0;
    }
    mara.head.rotation.y=.07*Math.sin(t*2.1);
    const energy=shot.voice_energy?.[Math.min(shot.voice_energy.length-1,Math.floor(t*shot.fps))]||0;
    mara.mouth.scale.y=.012+.022*energy;
    cam(t);
  },momentos:[{t:0,nombre:'Inicio'},{t:shot.duration/2,nombre:'Centro'},{t:Math.max(0,shot.duration-1/shot.fps),nombre:'Final'}]};
}
