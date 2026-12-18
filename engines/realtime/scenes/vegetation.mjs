// Seeded reusable coastal vegetation; caller owns placement and disposal.
export function createVegetation(T,ctx,seed=42){
  const rng=ctx.azar(seed), bark=ctx.mat.mate('#69513b'), leaf=ctx.mat.mate('#53734d'), grass=ctx.mat.mate('#87965b');
  const trunkGeo=new T.CylinderGeometry(.045,.08,1,8), crownGeo=new T.ConeGeometry(.48,.85,9), bladeGeo=new T.ConeGeometry(.025,.32,4);
  function add(parent,geo,mat,x,y,z){const m=new T.Mesh(geo,mat);m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;}
  return {
    tree(height=2){const g=new T.Group();add(g,trunkGeo,bark,0,.5,0);for(let i=0;i<3;i++){const m=add(g,crownGeo,leaf,0,.85+i*.28,0);m.scale.setScalar(1-i*.16);m.rotation.y=rng()*6.283;}g.scale.setScalar(height/1.8);return g;},
    tuft(){const g=new T.Group();for(let i=0;i<7;i++){const m=add(g,bladeGeo,grass,(rng()-.5)*.22,.13,(rng()-.5)*.22);m.rotation.z=(rng()-.5)*.65;m.scale.y=.6+rng()*.7;}return g;}
  };
}
