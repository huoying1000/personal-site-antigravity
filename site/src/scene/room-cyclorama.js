import {
  BufferGeometry, Color, DoubleSide, Float32BufferAttribute, MathUtils, Mesh,
  PlaneGeometry, Points, ShaderMaterial,
} from 'three';

// Two display-referred endpoints, integrated light in linear RGB between clock anchors.
const stock = {
  predawn: ['#2e3948', '#151b24', 0],
  morning: ['#eee9df', '#cfd5d9', .95],
  noon: ['#f0ebe1', '#d5cec1', 0],
  afternoon: ['#ebe3d5', '#cfc4b3', 1],
  dusk: ['#4c3426', '#1d1410', .66],
  night: ['#2a1f18', '#0d0907', 0],
  late_night: ['#1d1816', '#090706', 0],
};
const films = Object.fromEntries(Object.entries(stock).map(([id,[inner,outer,beam]]) =>
  [id, { inner:new Color(inner), outer:new Color(outer), beam }]));
const planeVertex = `
  varying vec2 coord;
  void main() {
    coord=uv;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
  }`;

export function createCycloramaBackdrop() {
  const material = new ShaderMaterial({
    uniforms:{ inner:{value:new Color()}, outer:{value:new Color()} },
    depthTest:false, depthWrite:false, toneMapped:false,
    vertexShader:`varying vec2 coord; void main(){
      coord=uv; gl_Position=vec4(position.xy,0.99999,1.);
    }`,
    fragmentShader:`varying vec2 coord; uniform vec3 inner,outer;
      void main(){
        float r=length((coord-vec2(.48,.55))*vec2(2.25,1.64));
        gl_FragColor=vec4(mix(inner,outer,smoothstep(.08,.91,r)),1.);
        #include <colorspace_fragment>
      }`,
  });
  const mesh = new Mesh(new PlaneGeometry(2,2),material);
  mesh.frustumCulled=false;
  mesh.renderOrder=-100;
  return mesh;
}

function groundShadow() {
  const mesh = new Mesh(new PlaneGeometry(3.7,2.8),new ShaderMaterial({
    transparent:true, depthWrite:false, toneMapped:false, vertexShader:planeVertex,
    fragmentShader:`varying vec2 coord;
      float footprint(vec2 p,vec2 box){
        vec2 q=abs(p)-box;
        return length(max(q,0.))+min(max(q.x,q.y),0.);
      }
      void main(){
        vec2 p=(coord-.5)*vec2(3.7,2.8);
        float shoe=footprint(p,vec2(.633,.416));
        float bounce=footprint(p-vec2(.046,-.034),vec2(.593,.371));
        float alpha=.34*exp(-27.*max(shoe,0.))+.20*exp(-7.*max(bounce,0.));
        gl_FragColor=vec4(0.,0.,0.,alpha);
        #include <colorspace_fragment>
      }`,
  }));
  mesh.rotation.x=-Math.PI/2;
  mesh.position.y=-.0715;
  mesh.renderOrder=-6;
  return mesh;
}

// Parallel cross-sections integrate a short shaft of light. Each section tests the
// real opaque depth buffer, so paper and furniture gradually truncate its optical path.
function shaft() {
  const positions=[], uvw=[], indices=[];
  const slices=36;
  for(let i=0;i<slices;i++) {
    const t=(i+.5)/slices;
    for (const [u,v] of [[-1,-1],[1,-1],[1,1],[-1,1]]) {
      positions.push(-.583+.73*t,.355-.335*t+v*(.146+.026*t),.046+.14*t+u*(.133+.053*t));
      uvw.push(u,v,t);
    }
    const k=i*4;
    indices.push(k,k+1,k+2,k,k+2,k+3);
  }
  const geometry=new BufferGeometry();
  geometry.setAttribute('position',new Float32BufferAttribute(positions,3));
  geometry.setAttribute('beamUVW',new Float32BufferAttribute(uvw,3));
  geometry.setIndex(indices);
  const material=new ShaderMaterial({
    transparent:true, depthWrite:false, side:DoubleSide, forceSinglePass:true, toneMapped:false,
    uniforms:{ density:{value:0} },
    vertexShader:`attribute vec3 beamUVW; varying vec3 uvw;
      void main(){uvw=beamUVW;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`varying vec3 uvw; uniform float density;
      void main(){
        float edge=(1.-smoothstep(.54,1.,abs(uvw.x)))*(1.-smoothstep(.43,1.,abs(uvw.y)));
        float panes=.67+.33*smoothstep(.05,.35,abs(sin((uvw.x+.06)*4.8)));
        float end=smoothstep(0.,.12,uvw.z)*(1.-smoothstep(.32,1.,uvw.z));
        gl_FragColor=vec4(1.,.76,.45,.014*density*edge*panes*end);
        #include <colorspace_fragment>
      }`,
  });
  const mesh=new Mesh(geometry,material);
  mesh.renderOrder=1;
  return mesh;
}

function motes() {
  const positions=[];
  for(let i=0;i<24;i++) {
    const t=((i*17)%29+1)/31;
    positions.push(-.53+.62*t,.34-.26*t+.082*Math.sin(i*2.40),.055+.12*t+.084*Math.cos(i*3.73));
  }
  const geometry=new BufferGeometry();
  geometry.setAttribute('position',new Float32BufferAttribute(positions,3));
  const material=new ShaderMaterial({
    uniforms:{time:{value:0},density:{value:0},pixelRatio:{value:1}},
    transparent:true,depthWrite:false,toneMapped:false,
    vertexShader:`uniform float time,pixelRatio; void main(){
      float phase=position.x*79.+position.z*45.;
      vec3 p=position+vec3(.007*sin(phase+.31*time),.009*sin(phase+.36*time),.005*cos(phase+.21*time));
      vec4 eye=modelViewMatrix*vec4(p,1.);
      gl_Position=projectionMatrix*eye;
      gl_PointSize=clamp(1.7/max(.80,-eye.z),.85,2.)*pixelRatio;
    }`,
    fragmentShader:`uniform float density; void main(){
      float disc=1.-smoothstep(.07,.49,length(gl_PointCoord-.5));
      gl_FragColor=vec4(1.,.87,.63,.50*density*disc);
      #include <colorspace_fragment>
    }`,
  });
  const cloud=new Points(geometry,material);
  cloud.renderOrder=2;
  return cloud;
}

export function createRoomCyclorama(scene) {
  const wall=createCycloramaBackdrop(), floor=groundShadow(), beam=shaft(), dust=motes();
  scene.add(wall,floor,beam,dust);
  let stirredUntil=0, lastTime=null, phase=0;
  let current=null, fadeStart=0, fading=false;
  const fromInner=new Color(), fromOuter=new Color();
  const toInner=new Color(), toOuter=new Color();
  return {
    illuminate(clock,reduced,dpr,time) {
      const {first,second,mix}=clock;
      const a=films[first], b=films[second];
      const u=wall.material.uniforms;
      if (clock!==current) {
        fromInner.copy(u.inner.value);
        fromOuter.copy(u.outer.value);
        toInner.copy(a.inner).lerp(b.inner,mix);
        toOuter.copy(a.outer).lerp(b.outer,mix);
        fadeStart=current ? time : time-480;
        current=clock;
      }
      const t=reduced ? 1 : MathUtils.smoothstep(time-fadeStart,0,480);
      u.inner.value.copy(fromInner).lerp(toInner,t);
      u.outer.value.copy(fromOuter).lerp(toOuter,t);
      fading=t<1;
      const value=reduced ? 0 : MathUtils.lerp(a.beam,b.beam,mix);
      beam.material.uniforms.density.value=dust.material.uniforms.density.value=value;
      dust.material.uniforms.pixelRatio.value=dpr;
      beam.visible=dust.visible=value>.001;
      return value;
    },
    advance(time,stir) {
      if(stir) stirredUntil=time+1450;
      const moving=dust.visible && time<stirredUntil;
      if(moving && lastTime!==null) phase+=Math.min(50,time-lastTime)*.001;
      dust.material.uniforms.time.value=phase;
      lastTime=moving ? time : null;
      return moving || fading;
    },
  };
}

// The sky card sits 80 mm behind a physical aperture. Mask its overscan at the
// glazing plane so orbiting the cutaway never reveals a floating rectangular card.
export function fitWindowSky(material) {
  material.emissiveMap=material.map;
  material.emissive.set('#dce7e9');
  material.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec3 skyWorld;\n'+shader.vertexShader.replace(
      '#include <project_vertex>', '#include <project_vertex>\n skyWorld=(modelMatrix*vec4(transformed,1.)).xyz;');
    shader.fragmentShader='varying vec3 skyWorld;\n'+shader.fragmentShader.replace(
      '#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
      vec3 rayToEye=cameraPosition-skyWorld;
      if(rayToEye.x<.0001) discard;
      vec3 sill=skyWorld+rayToEye*((-.602-skyWorld.x)/rayToEye.x);
      if(sill.y<.171 || sill.y>.549 || sill.z<-.104 || sill.z>.193) discard;`);
  };
  material.needsUpdate=true;
}
