// Shared original procedural props. No private assets or global scene mutation.
export function createProps(T, ctx) {
  const wood=ctx.mat.mate('#94643f'), iron=ctx.mat.metal('#48545a',{roughness:.5});
  const mesh=(g,m,p,x,y,z)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;p.add(o);return o;};
  return {
    crate(){const g=new T.Group();mesh(new T.BoxGeometry(.6,.6,.6),wood,g,0,.3,0);
      for(const x of [-.25,.25])for(const z of [-.31,.31])mesh(new T.BoxGeometry(.08,.6,.04),iron,g,x,.3,z);return g;},
    barrel(){const g=new T.Group();mesh(new T.CylinderGeometry(.29,.32,.7,24),wood,g,0,.35,0);
      for(const y of [.13,.56])mesh(new T.CylinderGeometry(.325,.325,.055,24),iron,g,0,y,0);return g;},
    bench(){const g=new T.Group();mesh(new T.BoxGeometry(1.4,.12,.48),wood,g,0,.52,0);
      for(const x of [-.53,.53])for(const z of [-.15,.15])mesh(new T.BoxGeometry(.09,.46,.09),wood,g,x,.23,z);return g;}
  };
}
