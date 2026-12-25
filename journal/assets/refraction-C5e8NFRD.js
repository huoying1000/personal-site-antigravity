const __vite__mapDeps=(i,m=__vite__mapDeps,d=(m.f||(m.f=["./euclid-dMZ5KteJ.js","./three-core-DcN091AB.js"])))=>i.map(i=>d[i]);
import{n as e,r as t}from"./quality-D9vfA1rw.js";import{$ as n,An as r,At as i,I as a,Jn as o,Ln as s,Lt as c,Mt as l,O as u,Ot as d,P as f,Pt as p,Rn as m,U as h,Un as g,V as _,Wn as v,_t as y,b,c as x,cr as S,g as C,gt as w,ht as T,j as E,jt as D,k as O,kt as k,lr as A,m as j,o as M,pt as N,s as P,ur as F,zn as ee}from"./three-core-DcN091AB.js";import{t as I}from"./frame-wait-r4igJ23s.js";import{n as L}from"./three-gltf-pKGixeDt.js";import{n as te,t as ne}from"./pair-B7w_kZw9.js";import{t as R}from"./preload-helper-CRzLMJPS.js";var z=(...e)=>new A(...e),B=z(0,1,0),V=z(0,0,1),H=2*Math.PI,U=14654002,W=2639195,G=1139057,K=16772309,q=[z(.21,3.67,.35),z(1.28,1.43,3.52),z(3.94,1.43,1.28),z(-1,6.7,-17)],re=z(-8.84,6.4,3.87),ie=Array.from({length:4},(e,t)=>({x:-10.06+.11*Math.sin(t*3.46),z:1.82-1.32*t,h:.135*(t+1)})),ae=q.slice(1,-1);function oe(e,t,n){let i=[],a=[];function s(e,t,n){let r=e.index?e.toNonIndexed():e;e!==r&&e.dispose(),r.deleteAttribute(`uv`);let a=new j(n),o=new Float32Array(r.attributes.position.count*3);for(let e=0;e<o.length;e+=3)a.toArray(o,e);r.setAttribute(`color`,new P(o,3)),r.translate(...t),i.push(r)}function l(t){let r=new w(L(i),n);return r.name=t,e.add(r),i.forEach(e=>e.dispose()),i.length=0,r}function u(e,t,n,r,i,a,o=r,c=32){s(new b(o,r,i,c),[e,t,n],a)}function f(e,t,n,r,i=0,a=0){s(new o(t,n,6,64).rotateX(i).rotateY(a),e,r)}function p(e,t,n,r){let i=t.clone().sub(e),a=new b(n,n,i.length(),8);a.applyQuaternion(new c().setFromUnitVectors(B,i.normalize())),s(a,e.clone().lerp(t,.5),r)}function g(e,t,n,r,i){for(let a=0;a<i;a++){let o=H*a/i,c=a%4==0?1:.43;s(new M(.012,.014,r*c*.16).rotateY(o),[e+r*Math.sin(o),t,n+r*Math.cos(o)],a%4?G:U)}}for(let e of ae){let{x:t,z:n}=e;for(let[e,r,i,a,o]of[[.05,.355,.1,W,.33],[.13,.319,.076,U,.288],[.181,.29,.044,K],[.27,.125,.16,G,.081],[.61,.065,.68,U],[.94,.117,.066,W],[.997,.152,.059,U]])u(t,e,n,r,i,a,o);u(t,1.068,n,.063,.106,W,.036),u(t,1.047,n,.088,.023,U),g(t,.204,n,.24,32);for(let e=0;e<3;e++){let r=e*H/3;p(z(t+.204*Math.sin(r),.2,n+.204*Math.cos(r)),z(t,.81,n),.015,U)}}for(let e=-10;e<=10;e++){if(e>=6&&e<=8)continue;let t=-8.11,n=e*1.03;u(t,6.46,n,.149,.12,K,.135,8),u(t,6.68,n,.098,.36,K,.081,8),u(t,6.86,n,.146,.065,U,.142,8),u(t,6.925,n,.157,.069,K,.12,8),e!==5&&e<10&&(p(z(t,6.872,n),z(t,6.872,n+1.03),.035,U),p(z(t,6.61,n),z(t,6.61,n+1.03),.014,G))}let{x:_,z:v}=re;for(let[e,t,n,r,i]of[[.054,.619,.108,G],[.136,.57,.097,K,.46],[.22,.41,.071,U],[.47,.299,.469,K,.212],[.724,.392,.075,G,.55],[.795,.59,.086,U],[.852,.562,.036,W],[.871,.49,.019,K]])u(_,6.4+e,v,t,n,r,i,56);g(_,7.289,v,.452,64),f([_,7.296,v],.361,.009,U,Math.PI/2);for(let[e,t,n]of[[.45,0,.68],[.45,1.12,-.4],[.36,-.71,.55],[.49,.44,1.84]])f([_,7.73,v],e,.014,U,t,n);p(z(_-.18,7.18,v),z(_+.22,8.34,v),.018,W),s(new h(.105,1),[_,7.73,v],U);for(let e of ie)u(e.x,6.4+e.h-.064,e.z,.568,.122,K,.61,8),u(e.x,6.4+e.h-.106,e.z,.574,.025,U,.58,8),f([e.x,6.401+e.h,e.z],.31,.009,G,Math.PI/2),s(new d(.045),[e.x,6.382+e.h,e.z],U);let x=l(`Armillary sundial and mirror piers`),S=[];function C(t,n){let r=new w(t,new y({transparent:!0,blending:2,color:new j(...n),depthWrite:!1,side:2,forceSinglePass:!0}));return r.renderOrder=11,e.add(r),S.push(r),r}let T=C(new o(6.28,.129,8,128),[3.3,1.81,.39]);T.position.copy(q[3]);let E=C(new r(5.99,6.56,128),[2.4,1.62,.83]);E.position.copy(q[3]);let D=C(new d(.33),[3.51,1.92,.74]);D.position.copy(q[3]);let O=C(new h(.129,1),[3.18,1.42,.39]);O.position.set(_,7.73,v);for(let[e,n]of ae.entries()){let r=n.clone().sub(q[e]).normalize(),i=r.clone().sub(q[e+2].clone().sub(n).normalize()).normalize();for(let[e,t,n]of[[.318,.021,U],[.288,.011,K],[.386,.009,U]])f([0,0,0],e,t,n);for(let e=0;e<36;e++){let t=H*e/36;p(z(.336*Math.sin(t),.336*Math.cos(t),0),z(.378*Math.sin(t),.378*Math.cos(t),0),e%6?.004:.01,e%6?U:G)}for(let e of[-1,1])s(new d(.041),[.388*e,0,0],U);let c=l(`Rotating brass lens `+(e+1));c.position.copy(n);let u=new w(new b(.288,.288,.029,48).rotateX(Math.PI/2),new m({uniforms:t,vertexShader:`
    varying vec3 r;void main(){vec4 wp=modelMatrix*vec4(position,1.);r=reflect(normalize(wp.xyz-cameraPosition),mat3(modelMatrix)*normal);
    gl_Position=projectionMatrix*viewMatrix*wp;}`,fragmentShader:`
    varying vec3 r;uniform float uBlue;void main(){
    float e=smoothstep(-.2,.55,r.y);
    vec3 c=mix(vec3(.018,.076,.115),vec3(.23,.75,.94),e);
    c+=vec3(1.63,1.33,.91)*exp(-abs(r.y+.14*r.x)*12.)+vec3(.17,.39,.76)*pow(abs(sin(r.x*9.)),23.);
    gl_FragColor=vec4(mix(c,c*.65,uBlue),1.);}`}));c.add(u);let h=C(new o(.372,.012,5,48),[2.45,1.53,.36]);h.position.copy(n),a.push({head:c,sign:h,normal:i,direction:r,value:-e-1,aim:-e-1})}let k=q.slice(1).map(()=>[.016,.048,.094].map((e,t)=>C(new b(e,e,1,8),t?[1.4,.76,.24]:[4.1,2.61,.97])));function A(e,t,n,r){let i=n.clone().sub(t),a=i.length();i.normalize();for(let[o,s]of k[e].entries())s.visible=r,r&&(s.position.copy(t).lerp(n,.5),s.quaternion.setFromUnitVectors(B,i),s.scale.y=a,s.material.opacity=[1,.19,.061][o])}let F=!1,ee=0,I;function te(e,t=0,n=!1){let r=!0;A(0,q[0],q[1],!0);for(let[e,i]of a.entries()){i.value=n?i.aim:N.damp(i.value,i.aim,16,t);let a=i.normal.clone().applyAxisAngle(B,i.value*H/6),o=q[e+1];i.head.quaternion.setFromUnitVectors(V,a),i.sign.quaternion.copy(i.head.quaternion);let s=i.direction.clone().reflect(a),c=q[e+2],l=s.dot(c.clone().sub(o).normalize())>.99994;i.sign.visible=l&&r,A(e+1,o,l?c:s.multiplyScalar(2.01).add(o),r),r&&=l}let i=r&&!F;F=r,i&&(ee=e,I?.());let o=n?1:Math.min(1,(e-ee)/1.75);T.visible=E.visible=D.visible=O.visible=r,E.scale.setScalar(.12+.91*o),E.material.opacity=.74*(1-o)+.12,T.material.opacity=.6+.25*Math.cos(e*2),D.rotation.y=e,O.rotation.y=-e}return te(0),{base:x,update:te,turn(e){a[e].aim++},get solved(){return F},get angles(){return a.map(e=>e.aim%6)},bell(e){I=e}}}var se=2*Math.PI,ce={base:[6.13,0,0],yaw:-Math.PI/2,width:3.06,height:3.89},le={base:[-9.03,6.4,7.24],yaw:-.91};function ue(e,t,n=!1){let{stone:r,water:i}=t,s=[],c=[],u=`#f1e4cf`,d=`#dc993b`,f=`#347b83`,p=`#fff8ea`;function m(e,t=u){let n=e.index?e.toNonIndexed():e;e!==n&&e.dispose(),n.deleteAttribute(`uv`);let r=[],i=new j(t);for(let e=0;e<n.attributes.position.count;e++)r.push(...i.toArray());n.setAttribute(`color`,new a(r,3)),s.push(n)}function h(e,t,n,r,i,a,o,s=0){m(new M(r,i,a).rotateY(s).translate(e,t,n),o)}function g(e,t,n,r,i=t){m(new b(i,t,n,144).translate(0,e,0),r)}function _(e,t,n,r){m(new o(e,t,6,144).rotateX(-Math.PI/2).translate(0,n,0),r)}function v(e,t,n,r){c.push(new l(n,r).rotateX(-Math.PI/2).translate(e,-.095,t))}h(0,-.84,0,23,1.15,26,`#497d79`);for(let e of[-1,1]){for(let t of[-1,1])v(4.16*e,4.56*t,5.31,6.18),h(4.16*e,-.025,t*7.72,5.38,.04,.059,d),h(6.84*e,-.025,t*2.16,.065,.05,1.4,d);h(e*9.17,-.17,0,4.63,.34,5.72);for(let t of[-1,1])h(e*9.17,-.17,t*9.6,4.63,.34,6.8),v(e*9.357,t*4.53,5.085,3.34);h(e*6.84,-.145,0,.114,.235,5.72,p);for(let t of[-1,1])h(e*6.84,-.145,t*6.957,.114,.235,1.515,p);h(0,-.174,e*10.36,13.72,.348,5.28),h(e*1.393,.002,0,.017,.004,15.41,d),h(0,.002,e*1.405,13.78,.004,.017,d)}h(0,-.151,0,3.02,.302,15.448);for(let e of[-1,1])h(4.19*e,-.15,0,5.36,.3,3.02);g(-.135,2.98,.11,f),g(-.067,2.92,.042,d),g(-.027,2.898,.052,p,2.848),g(.005,2.767,.011,`#80abae`);for(let e of[1.58,2.216,2.563,2.704,2.829])_(e,.007,e>2.77?.001:.011,d);for(let e=0;e<120;e++){let t=se*e/120;h(2.635*Math.sin(t),.012,2.635*Math.cos(t),e%5?.009:.026,.005,e%5?.055:.122,d,t)}for(let e=0;e<15;e++)for(let t of[-1,1])h(t*(3.07+e*.23),.004,0,.057,.008,e%4?.058:.126,d,Math.PI/4);function y({base:[e,t,n],yaw:r,width:i,height:a}){function o(i,a,o,s,c,l,u){h(e+i*Math.cos(r)+o*Math.sin(r),t+a,n-i*Math.sin(r)+o*Math.cos(r),s,c,l,u,r)}for(let e of[-1,1]){o(e*(i/2+.17),a*.5,0,.34,a,.44,p),o(e*(i/2+.183),.122,0,.46,.244,.56,u),o(e*(i/2+.02),a*.5,0,.037,a,.48,d),o(e*(i/2+.2),a*.5,.226,.018,a-.43,.02,f);for(let t=0;t<8;t++)o(e*(i/2+.185),.55+t*.046,.235,t%4?.075:.16,.009,.012,d)}o(0,a+.132,0,i+.68,.264,.44,p),o(0,a+.021,0,i+.13,.04,.484,d),o(0,a+.14,.225,.14,.18,.013,d)}n&&(y({base:[0,0,6.85],width:2.85,height:3.65,yaw:Math.PI}),h(-8.085,6.441,0,.115,.083,22.28,p),h(-8.085,6.49,0,.118,.014,22.28,d)),y(ce),y({...le,width:ce.width,height:ce.height});let x=new w(L(s),r);x.name=`Inlaid court`,e.add(x),s.forEach(e=>e.dispose()),s.length=0;let S=new w(L(c),i);e.add(S),c.forEach(e=>e.dispose());for(let e=0;e<8;e++){let t=e*2.4,n=52+e*13%23,r=Math.cos(t)*n,i=Math.sin(t)*n,a=5+e*17%19,o=1.26+e%4*.61,s=3+6*Math.sin(e*17.231);h(r,s,i,o,a,o,u,t),h(r,s+a*.5-.7,i,o+.05,.172,o+.05,d,t),m(new b(.02,o*.707,2.66,4).rotateY(t+Math.PI/4).translate(r,s+a*.5+1.33,i),p)}for(let[e,t,n,r]of[[-1,6.7,-17,6.31],[22,9,-3,6.4],[-27,12,14,5.4],[3,10,21,7]])for(let[i,a,s]of[[0,.223,p],[-.32,.033,d],[.41,.053,d]])m(new o(r+i,a,10,144).rotateY(-Math.atan2(e,-n)).translate(e,t,n),s);let C=new w(L(s),r);return e.add(C),s.forEach(e=>e.dispose()),{forms:x,pools:S,far:C}}async function de(e,t,n,r){let i=[],s=[],c=16114890,u=16775399,d=13998659,h=2521226;function g(e,t,n,r,a,o=0){let s=e.index?e.toNonIndexed():e;s!==e&&e.dispose(),s.deleteAttribute(`uv`);let c=new j(t),l=new Float32Array(s.attributes.position.count*3);for(let e=0;e<l.length;e+=3)c.toArray(l,e);s.setAttribute(`color`,new P(l,3)),i.push(s.rotateY(o).translate(n,r,a))}let _=(e,t,n,r,i,a,o=c,s=0)=>g(new M(r,i,a),o,e,t,n,s);function y(e,t,n,r,i,a=0){let o=new l(i,n-r),c=new Float32Array(8);for(let e=0;e<8;e+=2)c[e]=i,c[e+1]=n-r;o.setAttribute(`span`,new P(c,2)),s.push(o.rotateY(a).translate(e,(n+r)/2,t))}function S(e,t,n,r,i,a,s,l=0){let p=Math.cos(n),m=-Math.sin(n),x=n=>[e+p*n,t+m*n];function S(e,t,r,i,a,o){let[s,c]=x(e);_(s,t,c,r,i,a,o,n)}let w=.414*a;for(let t=0;t<s;t++){let l=r-t*a*1.15,d=l-w-.38,p=new ee;p.moveTo(-a*.5,0),p.lineTo(-w,0),p.absarc(0,0,w,Math.PI,0,!0),p.lineTo(.5*a,0),p.lineTo(.5*a,w+.15),p.lineTo(-.5*a,w+.15),p.closePath();let m=new f(p,{depth:1.05,bevelEnabled:!1,curveSegments:7}).translate(0,0,-.525),_=new o(w+.08,.069,4,16,Math.PI).translate(0,0,.536);for(let e=0;e<i;e++){let[r,o]=x((e+.5-i/2)*a);g(m.clone(),t?10465710:c,r,d,o,n),g(_.clone(),u,r,d,o,n)}m.dispose(),_.dispose();for(let n=0;n<=i;n++){let r=(n-i/2)*a,o=s===t+1?a*(1.12+.45*Math.sin(n*2.52+e)+(n%3==1?1.6:0)):a*1.15-w-.18;S(r,d-o/2,a*.166,o,1.11,c),S(r,d,a*.224,.19,1.42,u),S(r,d-o+.11,a*.174,.15,1.22,h)}S(0,l-.168,i*a+.84,.23,1.39,u)}S(0,r,i*a+.91,.118,1.46,d),S(0,r+.22,i*a+.75,.31,1.19,h),S(0,r+.46,i*a+.92,.19,1.52,u);let T=(l%2?-1:1)*i*a*.5,[E,D]=x(T),O=a*.71,k=r+2.21+l*.87;S(T,r-3.91,O,8.3,O,u),S(T,r+.56,O*1.21,.34,O*1.21,c);for(let e=0;e<8;e++){let t=e*Math.PI*.25;_(E+O*.44*Math.cos(t),r+.55+(k-r)/2,D+O*.44*Math.sin(t),.28,k-r,.28,u,t)}for(let[e,t,n,r]of[[k+.52,.62,.26,c],[k+.72,.59,.17,d],[k+.92,.56,.22,u]])g(new b(O*t,O*t,n,16),r,E,e,D);g(new v(O*.515,16,8,0,Math.PI*2,0,Math.PI/2),h,E,k+1,D),g(new C(.14,2.3,8),d,E,k+1.91+O*.515,D);let[A,j]=x(-T*.73);y(A-m*.81,j+p*.81,r+.4,-23,a*.6,n)}for(let e of[[1,-28,.13,1.56,7,4.7,1,0],[21,-18,.74,5.52,5,4.35,2,1],[-22,-21,-.75,3.56,5,4.05,1,2],[27,5,1.72,2.84,6,4.15,1,2],[12,25,2.91,6.27,6,5.08,2,1],[-19,24,3.59,2.22,5,4.1,1,0],[-26,0,-1.44,1.88,5,4.8,1,1],[6,-53,-.18,10.12,10,5.49,2,2],[45,-32,.97,13.37,8,5.26,2,0],[-41,-30,-1.1,14.4,7,5.16,1,1],[50,11,1.93,10.34,8,5.21,2,1],[-13,52,3.42,14,10,5.12,2,1],[-53,6,-1.56,12,9,5.54,2,1]])S(...e),await r();for(let e=0;e<12;e++){let t=e*.524+.02;S(82*Math.sin(t),-82*Math.cos(t),t,9+Math.sin(e*1.71)*10,5,7.6,2,e%3),await r()}for(let e of[-1,1]){let t=e*4.26;_(t,2.57,-7.72,4.79,.25,1.12),_(t,2.73,-7.72,4.89,.086,1.18,d),_(t,2.84,-7.68,4.68,.15,1.14,h),_(t,2.925,-7.68,4.66,.033,1.148,8640987);for(let e of[-1,1])_(t+e*2.22,1.3,-7.88,.26,2.6,.51),_(t+e*2.22,2.27,-7.88,.47,.31,.72,u);y(t,-7.082,2.94,-.12,4.57);for(let t of[-4.53,4.53])_(e*9.34,-.145,t,5.1,.095,3.34,h),y(e*11.9,t,-.088,-17,3.34,e*Math.PI/2);y(t,-13.02,-.025,-17,4.24,Math.PI),y(t,13.02,-.025,-17,4.24)}await r();let T=new w(L(i),t);e.add(T),i.forEach(e=>e.dispose());let E=new m({uniforms:n,transparent:!0,depthWrite:!1,side:2,forceSinglePass:!0,vertexShader:`attribute vec2 span;varying vec2 scale,v;varying float age;
 void main(){scale=span;v=uv;age=distance(cameraPosition,position);gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,fragmentShader:`uniform float uTime,uBlue;varying vec2 scale,v;varying float age;
 float h(float p){return fract(sin(mod(p,1024.)*127.1)*433.54);}
 void main(){
 float y=(1.-v.y)*scale.y,x=v.x*scale.x+.009*sin(y*6.+uTime)*min(y,2.);
 float w=smoothstep(0.,.027,min(v.x,1.-v.x));
 float a=h(floor(x*31.)),b=h(floor(x*8.)),s=sqrt(max(.0,y+.001));
 float g=.5+.5*cos(16.*s-uTime*6.+a*2.+b);
 float glint=pow(g,15.)*smoothstep(.46,.94,a);
 float mist=exp(-v.y*13.);
 vec3 c=mix(vec3(.023,.29,.43),vec3(.59,1.48,1.76),.19+.58*b+.2*a);
 c+=vec3(1.35,1.33,.99)*(glint+exp(-y*14.)+.72*mist);
 c=mix(c,vec3(.56,.81,.94),smoothstep(15.,51.,age));
 gl_FragColor=vec4(mix(c,vec3(.04,.37,.72)+glint,uBlue),w*(.51+.24*b+.14*g+.21*mist)*smoothstep(-12.,-1.,-y)*(1.-smoothstep(14.,78.,age))*(1.-.48*uBlue));
 }`}),D=new w(L(s),E);D.renderOrder=1,e.add(D),s.forEach(e=>e.dispose());let O=new x,k=[];for(let e=0;e<345;e++)k.push(Math.sin(e*12.63)*9,e*7.678%9,Math.sin(5.633*e)*10);O.setAttribute(`position`,new a(k,3));let A=new p(O,new m({uniforms:n,transparent:!0,depthWrite:!1,blending:2,vertexShader:`uniform float uTime;varying float a;
 void main(){float k=position.z+position.x*7.;vec3 p=position+.36*sin(uTime*vec3(.36,.29,.23)+k);
 vec4 q=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;gl_PointSize=clamp(25./-q.z,1.,6.);
 a=smoothstep(1.,3.,-q.z)*(.5+.5*sin(k+.85*uTime));}`,fragmentShader:`varying float a;uniform float uBlue;
 void main(){float r=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(1.83,1.2,.39),a*(1.-smoothstep(.0,.5,r))*(1.-uBlue));}`}));return e.add(A),{city:T,ribbons:D,motes:A}}async function fe(e,t,n,r=!1){let i=[],o=[],s=[],c=[],{sin:l,cos:u,PI:d,hypot:f}=Math,p=e=>new j(e),m=p(16774367),h=p(15918026),g=p(16775918),_=p(14272948),v=p(10459017),y=p(14260030),b=p(16764264),S=p(3438212),C=p(2181464),T=p(12804405),E,D,O,k;function A(e,t,n=0){E=e,D=t,O=Math.round(u(n*d/2)),k=Math.round(l(n*d/2))}function M(e,t,n,r,a,c){let[l,u,d]=e;i.push(E+l*O+d*k,u,D+d*O-l*k),o.push(t*O+r*k,n,r*O-t*k);let f=c*(.72+.28*Math.min(1,Math.max(0,u)*1.6));s.push(a.r*f,a.g*f,a.b*f)}function N(e,t,n,r,a,o=1,s=o,l=o,u=s){let d=t[0]-e[0],p=t[1]-e[1],m=t[2]-e[2],h=n[0]-e[0],g=n[1]-e[1],_=n[2]-e[2],v=p*_-m*g,y=m*h-d*_,b=d*g-p*h,x=f(v,y,b),S=i.length/3;M(e,v/x,y/x,b/x,a,o),M(t,v/x,y/x,b/x,a,s),M(n,v/x,y/x,b/x,a,l),c.push(S,S+1,S+2),r&&(M(r,v/x,y/x,b/x,a,u),c.push(S,S+2,S+3))}function P(e,t,n,i,a,o,s=h,c=.035,l=1){let u=r&&c<.04?0:Math.min(c,i*.16,a*.32,o*.16),d=(t,r)=>{let a=i/2-r,s=o/2-r,c=u?1.55*u-r*.65:0;return(u?[[-a+c,-s],[a-c,-s],[a,-s+c],[a,s-c],[a-c,s],[-a+c,s],[-a,s-c],[-a,-s+c]]:[[-a,-s],[a,-s],[a,s],[-a,s]]).map(([r,i])=>[e+r,t,n+i])},f=u?[d(t,u),d(t+u,0),d(t+a-u,0),d(t+a,u)]:[d(t,0),d(t+a,0)],p=f[0],m=f.at(-1);for(let e=0;e<p.length;e++){let t=(e+1)%p.length;for(let n=1;n<f.length;n++){let r=f[n-1],i=f[n],a=n===1?.8:.96,o=n===f.length-1?1:.96;N(r[e],i[e],i[t],r[t],s,l*a,l*o,l*o,l*a)}e>0&&e<p.length-1&&(N(p[0],p[e],p[t],null,s,.68*l),N(m[0],m[t],m[e],null,s,l))}}function F(e,t,n,a,o=0){r&&(a=Math.min(a,16),o=0);let s;for(let r=1;r<n.length;r++){let[p,m,h,g=1]=n[r-1],[_,v,,y=1]=n[r];s=i.length/3;for(let n=0;n<a;n++){let r=2*d*n/a,i=u(r),b=l(r),x=r*o,S=o?(1-u(x))*.5:0,C=1-.068*S,w=o*.034*l(x)/C,T=(_-p)*(i-b*w),E=(_-p)*(b+i*w),D=(m-v)*C,O=f(T,E,D),k=1-.21*S;M([e+m*i*C,p,t+m*b*C],T/O,D/O,E/O,h,g*k),M([e+v*i*C,_,t+v*b*C],T/O,D/O,E/O,h,y*k);let A=s+2*n,j=s+2*((n+1)%a);c.push(A,A+1,j+1,A,j+1,j)}}}function ee(e,t,n,r,i,a=y,o=!0){let s=e=>t+i*e,c=t+r-1.52*i;P(e,t,n,i*2.85,.46*i,i*2.85,_,i*.09),P(e,s(.45),n,i*2.61,.29*i,i*2.61,m,i*.05);let l=(t,r)=>F(e,n,r.map(([e,n,r,a])=>[t+e*i,n*i,r,a]),72);l(t,[[.73,1.26,h],[.9,1.32,m],[1.09,1.25,_],[1.16,1.04,a,.78],[1.29,1.05,m],[1.46,.98,h,.86],[1.57,.96]]),F(e,n,[[s(1.55),.957*i,h,.79],[s(1.9),.93*i,m,.98],[c-(c-s(1.9))*.66,.928*i,m],[c,.765*i,g,.78]],o?144:56,o?18:0),l(c,[[0,.79,y,.67],[.09,.91,b],[.18,.91,a],[.23,.82,a],[.5,.82,m,.72],[.56,.99,g],[.69,1.03,h],[.99,1.29,m],[1.08,1.33,_],[1.13,1.33]]),P(e,c+1.11*i,n,i*2.88,i*.41,i*2.88,g,.064*i)}function I(e,t,n,r,i){return[e+r*u(i),t+r*l(i),n]}function L(e,t,n,r,i,a=0,o=d){for(let s=1;s<r.length;s++){let[c,l,u,d=1]=r[s-1],[f,p,,m=1]=r[s];for(let r=0;r<i;r++){let s=a+(o-a)*r/i,h=a+(o-a)*(r+1)/i;N(I(e,t,n+l,c,s),I(e,t,n+p,f,s),I(e,t,n+p,f,h),I(e,t,n+l,c,h),u,d,m,m,d)}}}function te(e,t,n,r,i,a,o=!0){let s=r/2,c=s*.796,l=n+i/2,u=n-i/2,f=o?120:88;L(e,t,l,[[c+.03,-i,h,.87],[c,.035-i,_,.68],[c,-.04,h,.75],[c+.03,0]],f);for(let n=0;n<f;n++){let r=n*d/f,i=(n+1)*d/f,o=I(e,t,l,c+.03,r),s=I(e,t,l,c+.03,i),p=[s[0],a,l],m=[o[0],a,l];N(o,m,p,s,h,.81,.91,.91,.81),N(...[s,p,m,o].map(e=>[e[0],e[1],u]),h,.84,.95,.95,.84)}for(let r of[-1,1]){let o=s-c-.03;P(e+r*(s-o/2),t,n,o,a-t,i,h,0,.95)}if(L(e,t,l,[[c+.026,-.006,m],[c+.055,.066,g],[c+.098,.066,y],[c+.105,.046,b],[c+.13,.046,_],[c+.15,.018,h,.84],[s*.957,.018,m],[s*.976,-.002]],f),o)for(let n=1;n<16;n++){let r=n*d/16,i=n===8,a=i?.054:.004,o=s*(i?1.036:.953),u=i?.141:.022;if(L(e,t,l,[[c+.14,.016,i?y:_],[c+.16,u,i?m:v],[o,u,i?g:_],[o+.008,.013]],i?3:1,r-a,r+a),i)for(let n of[-1,1]){let i=(i,o)=>I(e,t,l+o,i,r+a*n),s=[i(c+.14,.016),i(c+.16,u),i(o,u),i(o+.008,.013)];n<0&&s.reverse(),N(...s,_)}}}function ne(e,t,n,r,i,a=y){for(let[o,s,c,l]of[[-.5,.105,.02,_],[-.395,.15,.09,m],[-.245,.042,.126,a],[-.203,.068,.15,h],[-.135,.135,.22,g]])P(e,t+o,n,r+c,s,i+c,l,.022)}function R(e,t,n,r,i,a,o,s,c,l=y,u=!0){let d=r*i,f=e+d/2;for(let d=0;d<=r;d++){let f=e+d*i;ee(f,t,n,o,c,l,u),d<r&&te(f+i/2,t+o,n,i,a,s-.49,u)}ne(f,s-.007,n,d+c*2.82,a,l)}function z(e,t,n,r,i,a,o=S){P(e,t,n,r+.18,.3,a+.18,_),P(e,t+.3,n,r+.09,.125,a+.09,m,.025),P(e,t+.425,n,r,i-.71,a,h,.054);let s=n+a/2;P(e,t+.63,s,r*.56,i-1.26,.045,_,.016),P(e,t+.72,s+.018,r*.42,i-1.44,.054,m,.016),P(e,t+i-.93,s+.052,r*.22,.22,.039,o,.012),P(e,t+i-.29,n,r+.11,.075,a+.11,y,.012),P(e,t+i-.215,n,r+.21,.215,a+.21,g)}function B(e,t,n,r,i){L(e,t,n,[[.001,.045,i],[r*.63,.045,C],[r*.72,.066,y],[r*.81,.082,b],[r*.87,.074,m],[r,.026,_],[r,-.012]],64,0,2*d),P(e,t-r*.3,n+.05,r*.15,r*.6,.04,b,.008)}await n(),A(-8.52,0,1),await n(),R(-11,0,0,5,4.4,.78,3.83,6.4,.303),await n(),R(-11,0,-2.59,5,4.4,.68,3.83,6.4,.29,y,!1),P(0,6.087,-1.23,22.32,.313,3.51,m,0);for(let e=0;e<=5;e++){let t=-11+e*4.4;A(-9.815,-t,0),te(0,3.83,0,2.59,.64,6.09,!1),A(-8.52,0,1),B(t,5.19,.392,.289,e%3==0?T:S),(e===0||e===5)&&(z(t+(e===0?-.54:.54),0,-1.3,.9,5.9,3.1),ne(t+(e===0?-.69:.69),6.393,-1.3,.65,3.1))}await n(),R(.82,6.4,-2.57,3,3.16,.53,2.56,11.16,.209,S);for(let e of[.82,10.3])z(e+.36,6.4,-2.95,.53,4.26,.64,y);P(-5.32,6.4,-2.86,11.78,.19,.32,h),P(-5.32,6.59,-2.86,11.83,.044,.358,b,.012),await n(),A(9.03,0,-1),await n(),R(-9.36,0,0,2,3.42,.63,2.65,4.98,.244,S),await n(),R(-9.36,0,-2.12,2,3.42,.55,2.65,4.98,.231,y,!1),P(-5.94,4.72,-1.05,7.23,.26,2.59,h),await n(),R(-9.32,4.98,-1.81,2,2.19,.39,1.9,8.58,.164,y,!1),z(-2.52,0,-1.04,.72,4.48,.98,T);for(let e=0;e<3;e++)B(-9.36+e*3.42,3.8,.317,.21,T);await n(),A(9.41,0,-1);for(let e=0;e<14;e++){let t=2.04-e*.045,n=.173*(e+1),r=5.83-e*.247,i=-.14-e*.038;P(r,0,i,.249,n-.048,t,h,.018),P(r-.004,n-.048,i,.272,.048,t+.045,m,.012),e%4==1&&P(r+.126,n-.086,i,.009,.03,t*.945,y,0)}P(2.235,0,-.62,.43,2.222,1.39,_),P(2.235,2.222,-.62,.52,.2,1.47,g);for(let e of[2.4,4.04,5.68]){let t=.45+(5.68-e)*.71;P(e,0,-1.57,.57,t,.57,_),ee(e,t,-1.57,3.2,.167,S),P(e,t+3.2,-1.57,.6,.088,.6,b,.013),P(e,t+3.288,-1.57,.65,.106,.65,m)}await n(),A(0,-10.53),await n(),R(-7.93,0,0,1,4.48,.84,3.5,6.15,.31),await n(),R(-7.93,0,-2.34,1,4.48,.72,3.5,6.15,.28,y,!1),P(-5.69,5.96,-1.21,4.99,.19,2.87,m),await n(),R(-7.91,6.15,-.27,2,2.2,.48,2.52,10.39,.179,S),await n(),R(-7.91,6.15,-2.32,2,2.2,.45,2.52,10.39,.172,y,!1),P(-5.71,10.23,-1.27,4.81,.16,2.38,h),z(-3.25,0,-1.14,.96,5.65,1.45,T),ne(-3.25,6.143,-1.14,1.05,1.48),P(-6.83,10.39,-1.31,2.45,.32,2.17,_),P(-6.83,10.71,-1.31,2.49,.063,2.21,S,.018);for(let e of[-.48,-2.11])R(-7.69,10.773,e,1,1.72,.37,1.94,14.09,.147,y,!1);P(-6.83,13.891,-1.295,2.08,.199,1.917,g),P(-6.83,14.09,-1.295,1.85,.25,1.86,S),P(-6.83,14.34,-1.295,1.95,.078,1.96,b,.016),P(-6.83,14.418,-1.295,1.49,.32,1.5,m);for(let e of[-.48,-2.11])for(let t of[-7.69,-5.97])P(t,14.09,e,.17,.61,.17,g),P(t,14.7,e,.13,.128,.13,y,.014);await n(),A(-6.83,-11.825,1);for(let e of[-1,1])te(0,12.713,e*.86,1.63,.31,13.59,!1),te(0,8.67,1.12+e*2.2,2.05,.4,9.89,!1);await n(),A(0,-10.4),await n(),R(3.94,0,.21,1,4.94,.94,3.91,6.91,.36,y),await n(),R(3.94,0,-2.19,1,4.94,.78,3.91,6.91,.31,S,!1),P(6.41,6.69,-.998,5.48,.22,2.86,g),z(8.69,0,-.96,1.12,6.41,1.18),ne(8.69,6.903,-.96,1.16,1.19),await n(),R(5.23,6.91,-.23,1,3.32,.62,2.48,11.7,.235),await n(),R(5.23,6.91,-1.96,1,3.32,.54,2.48,11.7,.207,S,!1),P(6.89,11.49,-1.095,3.84,.21,2.17,m);for(let e=0;e<4;e++){let t=8.99+e*.526,n=-.88-e*.21,r=5.65-e*.85,i=e===0?6.91:0;P(t,i,n,.401,r+6.91-i,1.71,e===0?S:m,.046),P(t,6.91+r,n,.45,.08,1.76,b,.013),P(t,6.99+r,n,.466,.148,1.77,g)}B(5.23,10.58,.085,.227,S),B(8.55,10.58,.085,.227,S),await n();let V=new x;for(let[e,t]of[[`position`,i],[`normal`,o],[`color`,s]])V.setAttribute(e,new a(t,3));V.setIndex(c),V.computeBoundingSphere();let H=new w(V,t);return H.name=`Refraction · Court of limestone`,H.castShadow=H.receiveShadow=!0,e.add(H),H}var pe=2.4,J=1.56,Y=J/pe,X=3,me=.025,he=2*Math.PI,Z=(e,t,n)=>new A(e,t,n),ge=`
uniform float uBlue, uTime;
uniform vec3 cut; // cos(tilt), sin(tilt), height
const float TAU = 6.28318530718;
const vec3 sun = vec3(-.662,.632,.401);
const vec3 ice = vec3(.14,1.16,1.65);
const vec3 gold = vec3(1.65,.77,.18);
const vec3 pearl = vec3(1.28,1.13,.83);
vec3 ink(vec3 day,vec3 plan){return mix(day,plan,uBlue);}
float sq(float x){return x*x;}
float hair(float d,float w){
  float aa=max(.0001,fwidth(d)*.58);
  return 1.-smoothstep(w-aa,w+aa,abs(d));
}
vec3 film(float phase){return .5+.5*cos(phase+vec3(0.,2.094,4.189));}
`,_e=`
varying vec3 P,N,L;
void main(){
  vec4 w=modelMatrix*vec4(position,1.);
  P=w.xyz;
  L=position;
  N=mat3(modelMatrix)*normal;
  gl_Position=projectionMatrix*viewMatrix*w;
}
`,ve=`
varying vec3 P,N,L;
// Sky, a dark horizon and two long soft windows reflected in polished facets.
vec3 sky(vec3 r){
  float h=r.y+.09*r.x;
  vec3 col=mix(vec3(.018,.071,.12),vec3(.45,.85,1.1),smoothstep(-.16,.035,h));
  col=mix(col,vec3(.048,.25,.62),smoothstep(.06,.72,h));
  col+=pearl*(.9*exp(-sq((h-.045)*27.))+4.*pow(max(0.,dot(r,sun)),80.));
  col+=vec3(.64,1.,1.3)*exp(-sq((r.x+.66-.21*r.y)*14.));
  col+=vec3(1.,.77,.48)*exp(-sq((r.x-.83+.12*r.y)*42.));
  return col;
}
`,ye=ve+`
void main(){
  vec3 V=normalize(cameraPosition-P);
  vec3 n=normalize(N)*(gl_FrontFacing?1.:-1.);
  float mu=clamp(dot(n,V),0.,1.);
  float f=.042+.958*pow(1.-mu,4.);
  vec3 r=reflect(-V,n);
  vec3 t=refract(-V,n,1./1.48);
  vec3 fringe=film(13.*mu+2.6*t.y+.16*sin(.47*uTime));
  // Separate refractive indices disperse the horizon at grazing incidence.
  vec3 through=vec3(sky(refract(-V,n,1./1.464)).r,sky(t).g,
                    sky(refract(-V,n,1./1.506)).b)*vec3(.22,.77,1.07);
  vec3 shine=sky(r)*(.54+1.6*f)*(.77+.36*fringe);
  vec3 col=through*vec3(.045,.21,.48)+shine*vec3(.46,.58,.82)+ice*.028;
  float a=.29+.43*f;
  #ifdef PRISM
    // Face centre to pentagon edge, in the rotating crystal's own frame.
    vec3 m=normalize(cross(dFdx(L),dFdy(L)));
    float rim=length(L-m*dot(m,L));
    col+=fringe*(.05+1.2*smoothstep(.128,.196,rim));
    col+=pearl*pow(max(dot(r,sun),0.),26.)*2.;
    col=ink(col*vec3(.37,.54,.83),.61*shine+ice*(.53+f+.45*smoothstep(.12,.2,rim)));
    a+=.18;
  #else
    vec3 q=L-vec3(0.,3.,0.);
    float h=abs(q.y);
    float ang=atan(q.z,q.x);
    float phase=ang+.029*sin(h*2.7-.24*uTime);
    float flutes=pow(.5+.5*cos(phase*36.),8.)*smoothstep(.36,1.7,h);
    float flash=pow(.5+.5*cos(phase*3.-.36*uTime),9.);
    float d=dot(q.xy,vec2(-cut.y,cut.x))-cut.z*cut.x;
    float internal=exp(-abs(d)*12.);
    float lip=exp(-abs(h-2.385)*32.);
    float waist=exp(-h*5.);
    float latitude=hair(fract(h*2.5+.5)-.5,.007);
    col+=ice*(.16*flutes+.56*flash*flutes+.55*lip+.42*waist);
    col+=fringe*(.034+.28*flash)+gold*internal*.87;
    col+=pearl*(.12+.6*flash)*latitude;
    a+=.08*flutes+.17*lip+.18*internal+.15*waist;
    col=ink(col*vec3(.29,.54,.84),ice*(.31+f+latitude*.79+.43*flutes)+vec3(.03,.08,.23));
    a=mix(a,.052+.235*f+.17*latitude+.15*lip,uBlue);
  #endif
  if(!gl_FrontFacing) a*=.68;
  gl_FragColor=vec4(col,clamp(a,.04,.91));
}
`,be=ve+`
void main(){
  vec3 v=normalize(cameraPosition-P), n=normalize(N);
  vec3 r=reflect(-v,n);
  float light=.053+.65*max(dot(n,sun),0.);
  vec3 c=gold*(light+.46*sky(r))+pearl*(.027+4.*pow(max(0.,dot(r,sun)),48.));
  gl_FragColor=vec4(ink(c,ice*(.87+light)+.24*sky(r)),1.);
}
`,xe=ve+`
void main(){
  float v=dot(normalize(N),sun)*.5+.5;
  float pulse=1.+.09*sin(1.93*uTime);
  vec3 c=mix(vec3(1.52,.33,.025),vec3(5.8,4.4,1.7),v);
  gl_FragColor=vec4(ink(c,ice*(1.5+2.4*v)+1.25)*pulse,1.);
}
`,Se=`
varying vec3 L;
void main(){
  float s=L.x-cut.y*cut.z;
  vec3 q=vec3(cut.x*s,cut.z+cut.y*s,-L.y);
  float side=length(q.xz)-1.94, end=abs(q.y)-2.68;
  float edge=max(side,end)+sq(max(.38-abs(side-end),0.))/.38*.25;
  float border=hair(edge,.007), inner=hair(edge+.052,.0028);
  float inside=.65*abs(q.y)-length(q.xz);
  float aa=max(fwidth(inside),.0001);
  float pool=smoothstep(-aa,aa,inside);
  float glint=.5+.5*sin(q.z*3.+q.y*2.+q.x*1.7-.78*uTime);
  vec2 grid=abs(fract(vec2(s,q.z)*2.+.5)-.5);
  float rule=hair(min(grid.x,grid.y),.006);
  float ax=max(hair(q.z,.004),hair(s,.004));
  if(edge>.022) discard;
  vec3 tint=ink(mix(vec3(.035,.09,.18),vec3(.006,.033,.088),pool),vec3(.024,.105,.187));
  vec3 c=tint+ink(pearl,ice)*(.017*glint+border*(.46+.7*glint)+.29*ax);
  float a=.15+.66*pool+.48*border+.21*inner+.14*ax+(.035+.12*uBlue)*rule;
  a+=.093*exp(-abs(edge)*19.);
  gl_FragColor=vec4(c,min(a,.88)*(1.-smoothstep(.0,.019,edge)));
}
`,Ce=`
varying vec3 L;
void main(){
  float r=length(L.xy), a=atan(L.y,L.x+1e-7);
  float divisions=hair(sin(60.*a),.087);
  float major=hair(sin(12.*a),.042);
  float ticks=divisions*smoothstep(1.85,1.875,r)+major*smoothstep(1.77,1.8,r);
  ticks*=1.-smoothstep(1.94,1.958,r);
  float band=hair(r-1.56,.008)+.66*hair(r-1.973,.006)+.29*hair(r-2.017,.004);
  float arcs=smoothstep(.38,.44,cos(4.*a)) * hair(r-2.14,.006);
  float crosshair=max(hair(L.x,.006),hair(L.y,.006))*(1.-smoothstep(1.69,1.78,r));
  float focus=exp(-sq((r-1.56)*8.))*(.46+.21*cos(a*8.-.5*uTime));
  float pool=sq(.65*(cut.x*cut.z+cut.y*L.x))-sq(r*cut.x);
  float inside=smoothstep(.0,.006,pool)*step(r,1.56)*smoothstep(.0,.09,abs(cut.x));
  if(r>2.38) discard;
  vec3 c=ink(ice,vec3(.13,.66,1.5))*(.33*focus+.24*band+.074*crosshair);
  c+=ink(gold,ice)*(.25*ticks+.28*arcs+.095*inside+.26*exp(-r*5.));
  gl_FragColor=vec4(c,1.);
}
`,Q=128;function we(){let e=new x,t=1032,n=new P(new Float32Array(t*3),3).setUsage(O),r=new P(new Float32Array(t*3),3).setUsage(O),i=new P(new Float32Array(t*2),2),a=[];for(let e=0;e<4;++e)for(let t=0;t<=Q;++t){let n=2*(e*129+t);i.setXY(n,-1,t/Q),i.setXY(n+1,1,t/Q),t<Q&&a.push(n,n+1,n+2,n+1,n+3,n+2)}e.setAttribute(`position`,n),e.setAttribute(`slope`,r),e.setAttribute(`uv`,i),e.setIndex(a),e.boundingSphere=new g(Z(0,X,0),3.6);let o,s;function c(e,t){Math.abs(e)<1e-12?t<0&&(s=-1/0):e>0?o=Math.max(o,-t/e):s=Math.min(s,-t/e)}function l(t,i,a){let l=0;for(let e=-1;e<=1;e+=2)if(o=-1/0,s=1/0,c(Y*e*i-t,Y*e*a),c(Y*e*i+t,Y*e*a),c(-e*i,pe-e*a),s-o>1e-9)for(let e=-1;e<=1;e+=2){for(let r=0;r<=Q;++r){let c=o+(s-o)*(.5-.5*Math.cos(Math.PI*r/Q)),u=c*t,d=a+c*i,f=e*Math.sqrt(Math.max(0,(Y*d-u)*(Y*d+u))),p=l+r*2;n.setXYZ(p,u,X+d,f),n.setXYZ(p+1,u,X+d,f)}for(let e=0;e<=Q;++e){let t=l+e*2,i=e===0?t:t-2,a=e===Q?t:t+2,o=n.getX(a)-n.getX(i),s=n.getY(a)-n.getY(i),c=n.getZ(a)-n.getZ(i);r.setXYZ(t,o,s,c),r.setXYZ(t+1,o,s,c)}l+=258}e.setDrawRange(0,l/258*Q*6),n.needsUpdate=r.needsUpdate=!0}return{geometry:e,write:l}}var Te=`
attribute vec3 slope;
varying vec2 path;
void main(){
  path=uv;
  #ifdef GROUND
    vec2 n=vec2(-slope.z,slope.x);
    vec2 xz=position.xz+.084*uv.x*n/max(length(n),1e-9);
    vec4 mv=modelViewMatrix*vec4(xz.x,${me},xz.y,1.);
  #else
    vec4 mv=modelViewMatrix*vec4(position,1.);
    vec3 tangentView=mat3(modelViewMatrix)*slope;
    vec2 d=tangentView.xy*max(.0001,-mv.z)+mv.xy*tangentView.z;
    mv.xy+=.065*uv.x*vec2(-d.y,d.x)/max(length(d),1e-9);
  #endif
  gl_Position=projectionMatrix*mv;
}
`,Ee=`
varying vec2 path;
void main(){
  float x=abs(path.x);
  float w=max(.024,fwidth(path.x)*.54);
  float wave=pow(.5+.5*cos(TAU*path.y-1.45*uTime),14.);
  #ifdef GROUND
    float line=1.-smoothstep(.18-w,.18+w,x);
    vec3 light=ink(gold,ice)*(.52*exp(-x*4.)+.86*line)+.31*line;
  #else
    float line=1.-smoothstep(.156-w,.156+w,x);
    vec3 light=ink(vec3(2.6,.82,.059),vec3(2.8,1.5,.18))*(.87*exp(-x*4.1)+1.15*line);
    light+=ink(pearl,vec3(.69,1.12,1.32))*line*(.58+1.7*wave);
    light+=film(path.x*4.+path.y*TAU)*.35*exp(-sq((x-.32)*5.));
  #endif
  gl_FragColor=vec4(light*(1.-smoothstep(.76,1.,x)),1.);
}
`,De=`
varying vec2 xy;
void main(){
  xy=position.xy*2.;
  vec4 mv=modelViewMatrix*vec4(0.,0.,0.,1.);
  mv.xy+=position.xy*vec2(length(modelMatrix[0].xyz),length(modelMatrix[1].xyz));
  gl_Position=projectionMatrix*mv;
}
`,Oe=`
varying vec2 xy;
void main(){
  float d=length(xy);
  float rays=exp(-abs(xy.x)*74.-abs(xy.y)*5.)+exp(-abs(xy.y)*83.-abs(xy.x)*3.7);
  float light=.54*exp(-d*5.)+1.8*exp(-d*22.)+.65*rays;
  gl_FragColor=vec4(ink(mix(pearl,gold,smoothstep(.0,.36,d)),ice)*light*(1.-smoothstep(.65,1.,d)),1.);
}
`;function ke(){let e=[],t=[],n=[];function r(r,i,a,o){let s=e.length/3;for(let c=0;c<6;++c){let l=he*c/6,u=r.clone().multiplyScalar(Math.cos(l)).addScaledVector(i,Math.sin(l));if(e.push(a.x+u.x*a.w,a.y+u.y*a.w,a.z+u.z*a.w),t.push(u.x,u.y,u.z),o){let e=s+c,t=s+(c+1)%6;n.push(e-6,t-6,e,t-6,t,e)}}}function i(e,t,n,i=n){let a=t.clone().sub(e).normalize(),o=Z(0,1,0);Math.abs(a.y)>.95&&o.set(1,0,0),o.cross(a).normalize();let s=a.clone().cross(o);r(o,s,new F(e.x,e.y,e.z,n),!1),r(o,s,new F(t.x,t.y,t.z,i),!0)}function o(e,t,n,i,a=96){let o=Z(0,0,1).applyEuler(i);for(let s=0;s<=a;++s){let c=he*s/a,l=Z(Math.cos(c),Math.sin(c),0).applyEuler(i),u=l.clone().multiplyScalar(e).addScaledVector(o,t);r(l,o,new F(u.x,u.y,u.z,n),s>0)}}function s(){let r=new x;return r.setAttribute(`position`,new a(e,3)),r.setAttribute(`normal`,new a(t,3)),r.setIndex(n),r}return{pin:i,circle:o,finish:s}}function Ae(){let{pin:e,circle:t,finish:n}=ke(),r=new E(-Math.PI/2,0,0);for(let n of[-1,1]){let i=X+n*pe;t(J,i,.012,r,160),t(1.5170000000000001,i-.066*n,.005,r,160),t(1.606,i+.022*n,.0045,r,160),t(.078,X+n*.117,.006,r,40);for(let t=0;t<96;++t){let r=he*t/96,a=t%8==0,o=(e,t)=>Z(e*Math.cos(r),i+t*n,e*Math.sin(r));if(e(o(1.604,.022),o(J-(a?.104:.013),0),a?.011:.005,.0035),a){let t=o(1.407,-.235);e(o(J,0),t,.022,.001);for(let n of[-1,1]){let r=o(1.52,-.06).applyAxisAngle(Z(0,1,0),n*.026);e(o(J,0),r,.007),e(r,t,.006,.001)}}}}return n()}function je(e){let{pin:t,finish:n}=ke(),r=[],i=e.getAttribute(`position`);for(let e=0;e<i.count;++e){let t=Z().fromBufferAttribute(i,e);r.some(e=>e.equals(t))||r.push(t)}let a=1/0;for(let e of r)for(let t of r)e!==t&&(a=Math.min(a,e.distanceTo(t)));for(let e=0;e<r.length;++e){let n=r[e];t(n.clone().multiplyScalar(.924),n.clone().multiplyScalar(1.041),.019,.003);for(let i=0;i<e;++i){let e=r[i];if(n.distanceTo(e)>a*1.01)continue;t(n,e,.0065);let o=n.clone().lerp(e,.5).multiplyScalar(.931);t(n,o,.004),t(e,o,.004),t(n.clone().lerp(e,.44),n.clone().lerp(e,.56),.01)}}return n()}function Me(){let{pin:e,circle:t,finish:n}=ke(),r=new E;t(.405,0,.005,r),t(.445,0,.0036,r),t(.368,0,.005,new E(.99,.49,-.3)),t(.376,0,.004,new E(-.68,1.06,.42));for(let t=0;t<60;++t){let n=t*he/60,r=t%5==0,i=(e,t=0)=>Z(e*Math.cos(n+t),e*Math.sin(n+t),0);if(e(i(.404),i(r?.446:.423),r?.007:.003,.0025),t%15==0)for(let t of[-1,1]){let n=i(.445,t*.046);e(i(.39),n,.004),e(n,i(.492),.005,.001)}}return n()}function Ne(e,t){let r=new _;r.name=`Refraction · twin cones`,e.add(r);let i=Z(1,0,0),a={uBlue:t.uBlue,uTime:t.uTime,cut:{value:i}};function o(e,t=_e,n={}){return new m({uniforms:a,vertexShader:t,fragmentShader:ge+e,toneMapped:!1,side:2,transparent:!0,depthWrite:!1,...n})}let s={transparent:!1,depthWrite:!0},c={blending:2,forceSinglePass:!0},f=o(be,_e,s),p=o(xe,_e,{...s,side:0}),h=o(Oe,De,c),g=new l(1,1);function v(e,t,n,r,i=0){let a=new w(n,r);return a.name=t,a.renderOrder=i,e.add(a),a}function y(e,t,n){let r=v(e,`Diffraction`,g,h,12);r.position.y=t,r.scale.setScalar(n)}let b=[[1.5130000000000001,-2.384],[1.536,-2.408],[1.554,-2.407],[J,-2.4],[1.5535,-2.39],[.001,-.001/Y],[.001,.001/Y],[1.5535,2.39],[J,pe],[1.554,2.407],[1.536,2.408],[1.5130000000000001,2.384]];v(r,`Crystal · double cone`,new n(b.map(([e,t])=>new S(e,t+X)),160),o(ye,_e,{forceSinglePass:!1}),4),v(r,`Crown · graduated`,Ae(),f);let x=v(r,`Focus`,new d(.069),p);x.position.y=X,y(r,X,.95);let C=v(r,`Cutting plane`,new l(7,4.1),o(Se,_e,{forceSinglePass:!0}),5);C.rotation.set(-Math.PI/2,0,0,`ZXY`);let T=v(r,`Orthographic dial`,new l(4.8,4.8),o(Ce,_e,c),2);T.rotation.x=-Math.PI/2,T.position.y=me;let E=we();v(r,`Conic`,E.geometry,o(Ee,Te,c),7),v(r,`Orthographic trace`,E.geometry,o(Ee,Te,{...c,defines:{GROUND:1}}),3);let D=new _,O=new _,k=new _;D.name=`Spirit`,D.position.set(2.17,1.9,1.4),r.add(D),D.add(O),O.add(k);let A=new u(.33);v(k,`Spirit · crystal`,A,o(ye,_e,{forceSinglePass:!1,defines:{PRISM:1}}),9),v(k,`Spirit · filigree`,je(A),f);let j=v(O,`Spirit · astrolabe`,Me(),f),M=v(O,`Spirit · heart`,new d(.153),p);y(O,0,1.22);let N,P;function F(e,t,n,r=0){if(t!==N||n!==P){N=t,P=n;let e=Math.cos(t),r=Math.sin(t);i.set(e,r,n),E.write(e,r,n),C.rotation.z=t,C.position.set(-e*r*n,X+e*e*n,0)}let a=Math.sin(e*1.53);O.position.set(.026*Math.sin(e*.57),.065*a,.023*Math.cos(e*.73)),k.rotation.set(.21+.135*Math.sin(.64*e),.34*e,.16*Math.cos(.59*e)),j.rotation.set(.15+.16*Math.cos(.67*e),-.26+.18*Math.sin(.57*e),-.125*e),M.rotation.set(.33,.67*e,.24),M.scale.setScalar(1+.075*a),j.scale.setScalar(1+r*.84),j.rotation.y+=r*1.68,k.scale.setScalar(1+r*.35),k.rotation.x+=r*1.29,M.scale.multiplyScalar(1+r*.62),x.rotation.y=.46*e}return F(0,0,.84),{update:F,spirit:D}}var $=e=>({value:e}),Pe=(...e)=>new A(...e),Fe={base:[0,0,6.85],yaw:0},Ie={V1:[[.22,3.52,10.97],[0,3.77,0],57],V2:[[-3.32,5.18,3.99],[0,4.05,0],42],V3:[[3.58,2.55,-.32],[6.2,1.75,.12],81],V4:[[2.51,2.4,2.69],[2.17,1.9,1.4],45]};async function Le(n,{preview:r=!1,low:a=!1,signal:o,live:c=!1,viewport:u=()=>[n.domElement.width,n.domElement.height],trace:d}={}){let{euclid:f,surfaces:p,screenVS:h,glowFS:g,outputFS:_}=await R(async()=>{let{euclid:e,surfaces:t,screenVS:n,glowFS:r,outputFS:i}=await import(`./euclid-dMZ5KteJ.js`);return{euclid:e,surfaces:t,screenVS:n,glowFS:r,outputFS:i}},__vite__mapDeps([0,1]),import.meta.url);o?.throwIfAborted();let b=d?.(`build.court`),x=new s,C=new i(54,16/9,.045,550),E=C.clone(),O=[],A=n.quality,j={},M=e(A,...u(),r?`estate`:`court`);function N(e,t=8,n=!0){let{x:r,y:i,samples:a}=M.slots.find(t=>t.name===e),o=te(e,r,i,t,n,a);return j[e]=o.target,O.push(o),o}let P,ee=!1,L=0,z=!1,B=!1,V,H,U,W,G,K,q,re,ie=new k(-1,1,1,-1,0,1);function ae(){if(B)return;B=!0,n.setRenderTarget(null),W?.dispose(),P?.dispose();let e=new Set,t=new Set([re,q,K]);x.traverse(n=>{if(n.geometry&&e.add(n.geometry),n.material)for(let e of[].concat(n.material))t.add(e)}),e.forEach(e=>e.dispose()),t.forEach(e=>e?.dispose()),G?.geometry.dispose(),O.forEach(e=>e.dispose()),x.clear()}let se,pe,J,Y,X,me,he,Z,ge;try{me=N(`court-shadow`,!r&&A.red?1:4);let e=me.target.width;he=N(`aperture`);let t=Pe(...f.material.sun).normalize();Z={uBlue:$(0),uTime:$(0),sun:$(t),sunDepth:$(me.target.depthTexture),sunMatrix:$(new T),mirrorVP:$(new T),poolMap:$(null),realPool:$(!1),texel:$(new S(1/e,1/e))},ge=p(Z);async function n(){await I(o),r&&await new Promise(e=>setTimeout(e,0)),o?.throwIfAborted()}let i=performance.now();async function a(){(o?.aborted||performance.now()-i>(r?2.5:5))&&(await n(),i=performance.now())}r&&await n();let s=d?.(`build.plaza`);se=ue(x,ge,c),s?.(),await n();let u=d?.(`build.arcade`);await fe(x,ge.stone,a,r),u?.(),r&&await n(),pe=x.children.filter(e=>e!==se.pools&&e!==se.far);let b=d?.(`build.aqueduct`);await de(x,ge.stone,Z,a),b?.(),await n(),J=oe(x,Z,ge.stone),pe.push(J.base);let C=new w(new v(270,32,18),ge.sky);if(C.frustumCulled=!1,C.renderOrder=-2,x.add(C),Y=Ne(x,Z),X=new k(-18,18,18,-18,.1,98),X.position.copy(t).multiplyScalar(48),X.lookAt(0,0,0),X.updateMatrixWorld(),Z.sunMatrix.value.multiplyMatrices(X.projectionMatrix,X.matrixWorldInverse),re=new y({side:2}),!r){V=N(`court-film`),H=N(`court-glow`,8,!1),U=N(`pool`),W=ne(x,ce,le),c&&(P=ne(x,{...ce,...le,yaw:le.yaw+Math.PI},{...ce,yaw:ce.yaw+Math.PI}));let e={...Z,film:$(V.target.texture),depth:$(V.target.depthTexture),glow:$(H.target.texture),bloom:$(f.post.glow),exposure:$(f.post.exposure)};function t(t){return new m({uniforms:e,vertexShader:h,fragmentShader:t,depthTest:!1,depthWrite:!1})}q=t(_),K=t(g),G=new w(new l(2,2),q),G.frustumCulled=!1}}catch(e){throw ae(),e}b?.();function _e(n,i){let a=e(A,n,i,r?`estate`:`court`);!r&&me.target.width!==a.shadow&&(z=!1,Z.texel.value.setScalar(1/a.shadow)),t(a,j),C.aspect=n/i,C.updateProjectionMatrix()}function ve(){if(z)return;let e=x.children.filter(e=>e.visible&&!pe.includes(e));e.forEach(e=>e.visible=!1),x.overrideMaterial=re;try{n.setRenderTarget(me.target),n.render(x,X),z=!0}finally{x.overrideMaterial=null,e.forEach(e=>e.visible=!0)}}function ye(e,t=.41,n=.81,r=0){Z.uTime.value=e,Z.uBlue.value=r,Y.update(e,t,n,L),ve()}function be(e,t){n.setRenderTarget(t),n.render(x,e)}function xe(e,t){G.material=e,n.setRenderTarget(t),n.render(G,ie)}function Se(e,t){ye(t,.48,.97),be(e,he.target)}function Ce(e,t,n,r){ye(e,t,n,r),W.node.visible=!1,P&&(P.node.visible=!1);let i=ee?P:W;C.updateMatrixWorld(),Z.realPool.value=!1,Z.poolMap.value=null,E.copy(C),E.position.y=2*f.geometry.water-C.position.y;let a=C.getWorldDirection(Pe());a.y*=-1,E.lookAt(a.add(E.position)),E.updateMatrixWorld();let o=new D(Pe(0,1,0),-f.geometry.water).applyMatrix4(E.matrixWorldInverse),s=new F(...o.normal.toArray(),o.constant),c=new F(Math.sign(s.x),Math.sign(s.y),1,1).applyMatrix4(E.projectionMatrixInverse);s.multiplyScalar(2/s.dot(c));let l=E.projectionMatrix.elements;l[2]=s.x,l[6]=s.y,l[10]=s.z+1,l[14]=s.w,E.projectionMatrixInverse.copy(E.projectionMatrix).invert(),Z.mirrorVP.value.multiplyMatrices(E.projectionMatrix,E.matrixWorldInverse),se.pools.visible=!1,be(E,U.target),se.pools.visible=!0,Z.realPool.value=!0,Z.poolMap.value=U.target.texture,i.align(C,!0)&&(Z.realPool.value=!1,be(i.camera,he.target),Z.realPool.value=!0,i.show(he.target.texture)),be(C,V.target),xe(K,H.target),xe(q,null)}function Q(e=`V1`,t=2.2){let r=e===`V2-blueprint`,[i,a,o,s,c]=Array.isArray(e)?e:Ie[r?`V2`:e];return C.fov=o,C.position.fromArray(i),C.lookAt(...a),C.updateProjectionMatrix(),n.info.reset(),Ce(t,s??(e===`V2`||r?.565:.48),c??(e===`V2`||r?1.18:.97),+r),{eye:i,look:a,fov:o,time:t,gate:W.node.visible,pairedEye:W.node.visible?W.camera.position.toArray():null,objects:x.children.length,slots:we(),calls:n.info.render.calls,triangles:n.info.render.triangles}}let we=()=>O.map(e=>e.entry());return{primeShadow:ve,targets:j,eye:C,sc:x,optics:J,spirit:Y.spirit,pose(e,t){ee=e,L=t},through:Se,texture:he.target.texture,render:Ce,inspect:Q,ledger:we,resize:_e,dispose:ae}}async function Re(e,t={}){return{entrance:Fe,realm:await Le(e,{...t,preview:!0})}}export{ce as a,ie as c,le as i,Re as n,re as o,Fe as r,ae as s,Le as t};