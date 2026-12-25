import{F as e,Ft as t,Ln as n,Nt as r,gt as i,l as a,m as o,pt as s}from"./vendor-three-core-Cno-a38Q.js";var c=Object.fromEntries(Object.entries({predawn:[`#2e3948`,`#151b24`,0],morning:[`#eee9df`,`#cfd5d9`,.95],noon:[`#f0ebe1`,`#d5cec1`,0],afternoon:[`#ebe3d5`,`#cfc4b3`,1],dusk:[`#4c3426`,`#1d1410`,.66],night:[`#2a1f18`,`#0d0907`,0],late_night:[`#1d1816`,`#090706`,0]}).map(([e,[t,n,r]])=>[e,{inner:new o(t),outer:new o(n),beam:r}])),l=`
  varying vec2 coord;
  void main() {
    coord=uv;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
  }`;function u(){let e=new n({uniforms:{inner:{value:new o},outer:{value:new o}},depthTest:!1,depthWrite:!1,toneMapped:!1,vertexShader:`varying vec2 coord; void main(){
      coord=uv; gl_Position=vec4(position.xy,0.99999,1.);
    }`,fragmentShader:`varying vec2 coord; uniform vec3 inner,outer;
      void main(){
        float r=length((coord-vec2(.48,.55))*vec2(2.25,1.64));
        gl_FragColor=vec4(mix(inner,outer,smoothstep(.08,.91,r)),1.);
        #include <colorspace_fragment>
      }`}),t=new i(new r(2,2),e);return t.frustumCulled=!1,t.renderOrder=-100,t}function d(){let e=new i(new r(3.7,2.8),new n({transparent:!0,depthWrite:!1,toneMapped:!1,vertexShader:l,fragmentShader:`varying vec2 coord;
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
      }`}));return e.rotation.x=-Math.PI/2,e.position.y=-.0715,e.renderOrder=-6,e}function f(){let t=[],r=[],o=[];for(let e=0;e<36;e++){let n=(e+.5)/36;for(let[e,i]of[[-1,-1],[1,-1],[1,1],[-1,1]])t.push(-.583+.73*n,.355-.335*n+i*(.146+.026*n),.046+.14*n+e*(.133+.053*n)),r.push(e,i,n);let i=e*4;o.push(i,i+1,i+2,i,i+2,i+3)}let s=new a;s.setAttribute(`position`,new e(t,3)),s.setAttribute(`beamUVW`,new e(r,3)),s.setIndex(o);let c=new n({transparent:!0,depthWrite:!1,side:2,forceSinglePass:!0,toneMapped:!1,uniforms:{density:{value:0}},vertexShader:`attribute vec3 beamUVW; varying vec3 uvw;
      void main(){uvw=beamUVW;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec3 uvw; uniform float density;
      void main(){
        float edge=(1.-smoothstep(.54,1.,abs(uvw.x)))*(1.-smoothstep(.43,1.,abs(uvw.y)));
        float panes=.67+.33*smoothstep(.05,.35,abs(sin((uvw.x+.06)*4.8)));
        float end=smoothstep(0.,.12,uvw.z)*(1.-smoothstep(.32,1.,uvw.z));
        gl_FragColor=vec4(1.,.76,.45,.014*density*edge*panes*end);
        #include <colorspace_fragment>
      }`}),l=new i(s,c);return l.renderOrder=1,l}function p(){let r=[];for(let e=0;e<24;e++){let t=(e*17%29+1)/31;r.push(-.53+.62*t,.34-.26*t+.082*Math.sin(e*2.4),.055+.12*t+.084*Math.cos(e*3.73))}let i=new a;i.setAttribute(`position`,new e(r,3));let o=new n({uniforms:{time:{value:0},density:{value:0},pixelRatio:{value:1}},transparent:!0,depthWrite:!1,toneMapped:!1,vertexShader:`uniform float time,pixelRatio; void main(){
      float phase=position.x*79.+position.z*45.;
      vec3 p=position+vec3(.007*sin(phase+.31*time),.009*sin(phase+.36*time),.005*cos(phase+.21*time));
      vec4 eye=modelViewMatrix*vec4(p,1.);
      gl_Position=projectionMatrix*eye;
      gl_PointSize=clamp(1.7/max(.80,-eye.z),.85,2.)*pixelRatio;
    }`,fragmentShader:`uniform float density; void main(){
      float disc=1.-smoothstep(.07,.49,length(gl_PointCoord-.5));
      gl_FragColor=vec4(1.,.87,.63,.50*density*disc);
      #include <colorspace_fragment>
    }`}),s=new t(i,o);return s.renderOrder=2,s}function m(e){let t=u(),n=d(),r=f(),i=p();e.add(t,n,r,i);let a=0,l=null,m=0,h=null,g=0,_=!1,v=new o,y=new o,b=new o,x=new o;return{illuminate(e,n,a,o){let{first:l,second:u,mix:d}=e,f=c[l],p=c[u],m=t.material.uniforms;e!==h&&(v.copy(m.inner.value),y.copy(m.outer.value),b.copy(f.inner).lerp(p.inner,d),x.copy(f.outer).lerp(p.outer,d),g=h?o:o-480,h=e);let S=n?1:s.smoothstep(o-g,0,480);m.inner.value.copy(v).lerp(b,S),m.outer.value.copy(y).lerp(x,S),_=S<1;let C=n?0:s.lerp(f.beam,p.beam,d);return r.material.uniforms.density.value=i.material.uniforms.density.value=C,i.material.uniforms.pixelRatio.value=a,r.visible=i.visible=C>.001,C},advance(e,t){t&&(a=e+1450);let n=i.visible&&e<a;return n&&l!==null&&(m+=Math.min(50,e-l)*.001),i.material.uniforms.time.value=m,l=n?e:null,n||_}}}function h(e){e.emissiveMap=e.map,e.emissive.set(`#dce7e9`),e.onBeforeCompile=e=>{e.vertexShader=`varying vec3 skyWorld;
`+e.vertexShader.replace(`#include <project_vertex>`,`#include <project_vertex>
 skyWorld=(modelMatrix*vec4(transformed,1.)).xyz;`),e.fragmentShader=`varying vec3 skyWorld;
`+e.fragmentShader.replace(`#include <clipping_planes_fragment>`,`#include <clipping_planes_fragment>
      vec3 rayToEye=cameraPosition-skyWorld;
      if(rayToEye.x<.0001) discard;
      vec3 sill=skyWorld+rayToEye*((-.602-skyWorld.x)/rayToEye.x);
      if(sill.y<.171 || sill.y>.549 || sill.z<-.104 || sill.z>.193) discard;`)},e.needsUpdate=!0}export{m as n,h as r,u as t};