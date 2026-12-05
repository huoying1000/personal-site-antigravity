import * as T from 'three';

// Local book coordinates are metres: +X across the right leaf, +Y above it.
const WIDTH = .192, LENGTH = .255, SEAM = .0015, GUTTER = .01745;
const columns = 28, rows = 18;
const cubic = t => t < .5 ? 4*t*t*t : 1-Math.pow(-2*t+2,3)/2;
const rad = T.MathUtils.degToRad;
const clamp = T.MathUtils.clamp;

function crown(u) {
  const q=1-u;
  return q*q*q*.0174+3*q*q*u*.033+3*q*u*u*.022+u*u*u*.0204;
}

// x(t) inversion for cubic-bezier(.22,1,.36,1), used for the eased camera path.
function lensEase(x) {
  if (x<=0 || x>=1) return clamp(x,0,1);
  let lo=0, hi=1;
  for (let i=0;i<14;i++) {
    const p=(lo+hi)/2, q=1-p;
    if (3*q*q*p*.22+3*q*p*p*.36+p*p*p<x) lo=p; else hi=p;
  }
  return 1-(1-(lo+hi)/2)**3;
}

export function bindPageCurl(nodes) {
  const book=nodes.get('Book_Pivot'), hinge=nodes.get('P110_Card_Hinge');
  const origin=hinge.position.clone(), normalRotation=hinge.quaternion.clone();
  const stock=nodes.get('Right deckle gathering 24').material;
  const mat=new T.MeshStandardMaterial({color:stock.color,roughness:.90,side:T.DoubleSide});
  const ink=nodes.get('P110_Print').material.map;
  mat.onBeforeCompile = program => {
    program.uniforms.turnInk={value:ink};
    program.vertexShader='varying vec2 leafUV;\n'+program.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nleafUV=uv;');
    program.fragmentShader='uniform sampler2D turnInk; varying vec2 leafUV;\n'+program.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      if (!gl_FrontFacing) {
        vec2 uvPrint=(leafUV-vec2(.345,.286))/vec2(.495,.279);
        float imprint=0.;
        if(all(greaterThanEqual(uvPrint,vec2(0))) && all(lessThanEqual(uvPrint,vec2(1)))) {
          imprint=(1.-dot(texture2D(turnInk,uvPrint).rgb,vec3(.21,.72,.07)))*.065;
        }
        diffuseColor.rgb=vec3(.83077,.76815,.65837)*(1.-imprint);
      }`);
  };
  const grid=new T.PlaneGeometry(1,1,columns,rows);
  const leaf=new T.Mesh(grid,mat);
  leaf.name='Turning cotton leaf';
  leaf.castShadow=leaf.receiveShadow=true;
  leaf.frustumCulled=false;
  book.add(leaf);

  // A transparent penumbra follows the fore-edge across BOTH stationary sheets.
  const receiverGeometry=new T.PlaneGeometry(2*WIDTH,LENGTH,columns*2,rows);
  receiverGeometry.rotateX(-Math.PI/2);
  const rp=receiverGeometry.attributes.position;
  for(let i=0;i<rp.count;i++) rp.setY(i,crown(Math.min(1,Math.abs(rp.getX(i))/WIDTH))+.0011);
  const soft=new T.ShaderMaterial({
    uniforms:{edge:{value:1},strength:{value:0}}, transparent:true, depthWrite:false,
    vertexShader:'varying float x; void main(){x=uv.x*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'varying float x; uniform float edge, strength; void main(){float d=(x-edge)/.11; gl_FragColor=vec4(.12,.067,.033,strength*exp(-.693*d*d));}',
  });
  const penumbra=new T.Mesh(receiverGeometry,soft);
  book.add(penumbra);
  const pos=grid.attributes.position, uv=grid.attributes.uv;
  const roll=new T.Quaternion(), zAxis=new T.Vector3(0,0,1);
  const cardU=(origin.x-SEAM)/WIDTH, cardV=.5-origin.z/LENGTH;
  let last=-1;
  const state={degrees:0,bowM:0,cornerLagM:0,shadowOpacity:0,segments:[columns,rows]};
  function update(t, hingeAngle) {
    const active=t>0;
    leaf.visible=penumbra.visible=active;
    if(!active){
      hinge.position.copy(origin);
      last=0;
      Object.assign(state,{degrees:0,bowM:0,cornerLagM:0,shadowOpacity:0});
      return;
    }
    const theta=rad(165)*cubic(t), cs=Math.cos(theta), sn=Math.sin(theta);
    const wave=t===1 ? 0 : Math.sin(Math.PI*t);
    const bow=.042*wave, corner=.018*wave;
    const lift=(u,v)=>crown(u)-GUTTER+.00068+bow*Math.sin(Math.PI*u)+corner*u*u*(1-v);
    // The mount rides the same curved stock and tangent as the printed leaf.
    const h=lift(cardU,cardV)+origin.y-crown(cardU);
    hinge.position.set(SEAM+WIDTH*cardU*cs-h*sn,GUTTER+WIDTH*cardU*sn+h*cs,origin.z);
    const extraSlope=(Math.PI*bow*Math.cos(Math.PI*cardU)+2*corner*cardU*(1-cardV))/WIDTH;
    roll.setFromAxisAngle(zAxis,theta+Math.atan(extraSlope));
    hinge.quaternion.copy(normalRotation).multiply(hingeAngle).premultiply(roll);
    if(last===t) return;
    last=t;
    for(let i=0;i<pos.count;i++){
      const u=uv.getX(i), v=uv.getY(i), x=WIDTH*u, z=lift(u,v);
      pos.setXYZ(i,SEAM+x*cs-z*sn,GUTTER+x*sn+z*cs,(.5-v)*LENGTH);
    }
    pos.needsUpdate=true;
    grid.computeVertexNormals();
    soft.uniforms.edge.value=cs;
    soft.uniforms.strength.value=.28*Math.sin(theta)*Math.min(1,(1-t)/.16);
    Object.assign(state,{degrees:T.MathUtils.radToDeg(theta),bowM:bow,cornerLagM:corner,shadowOpacity:soft.uniforms.strength.value});
  }
  update(0,normalRotation);
  return {update,state,dispose(){
    book.remove(leaf,penumbra);
    grid.dispose(); mat.dispose(); receiverGeometry.dispose(); soft.dispose();
  }};
}

export function pageDive(view,target,pageCenter,baseFov) {
  const start=new T.Vector3(), via=new T.Vector3(), end=new T.Vector3(), aim=new T.Vector3();
  return progress=>{
    const phase=Math.min(1,progress*680/560);
    const t=.65*cubic(phase)+.35*lensEase(phase), q=1-t;
    start.copy(view.position);
    const distance=start.distanceTo(pageCenter)*.87;
    end.set(0,Math.sin(rad(80)),Math.cos(rad(80))).multiplyScalar(distance).add(pageCenter);
    via.copy(start).lerp(end,.48);
    via.y+=.105;
    view.position.copy(start).multiplyScalar(q*q).addScaledVector(via,2*q*t).addScaledVector(end,t*t);
    view.lookAt(aim.copy(target).lerp(pageCenter,t));
    const fov=baseFov-3.5*t;
    if(fov!==view.fov){view.fov=fov;view.updateProjectionMatrix();}
  };
}
