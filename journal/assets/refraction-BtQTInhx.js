const __vite__mapDeps=(i,m=__vite__mapDeps,d=(m.f||(m.f=["./euclid-BF72Q0nI.js","./three-core-Bd96EUuT.js"])))=>i.map(i=>d[i]);
import{n as e,r as t}from"./quality-O26A4B7f.js";import{A as n,At as r,Bn as i,F as a,G as o,Gn as s,It as c,Kn as l,L as u,M as d,Mn as f,Mt as p,Nt as m,Pt as h,U as g,Vn as _,Xn as v,_t as y,b,c as x,dr as S,fr as C,g as w,ht as T,jt as E,k as D,m as O,o as k,s as A,tt as j,ur as M,vt as N,yt as P,zn as ee,zt as te}from"./three-core-Bd96EUuT.js";import{t as F}from"./frame-wait-r4igJ23s.js";import{n as I}from"./three-gltf-CAPR2Z-e.js";import{n as ne,t as re}from"./pair-CsoTyzzJ.js";import{t as L}from"./preload-helper-CRzLMJPS.js";var R=(...e)=>new S(...e),z=R(0,1,0),B=R(0,0,1),V=2*Math.PI,H=14654002,U=2639195,W=1139057,G=16772309,K=[R(.21,3.67,.35),R(1.28,1.43,3.52),R(3.94,1.43,1.28),R(-1,6.7,-17)],ie=R(-8.84,6.4,3.87),ae=Array.from({length:4},(e,t)=>({x:-10.06+.11*Math.sin(t*3.46),z:1.82-1.32*t,h:.135*(t+1)})),oe=K.slice(1,-1);function se(e,t,n){let a=[],s=[];function c(e,t,n){let r=e.index?e.toNonIndexed():e;e!==r&&e.dispose(),r.deleteAttribute(`uv`);let i=new O(n),o=new Float32Array(r.attributes.position.count*3);for(let e=0;e<o.length;e+=3)i.toArray(o,e);r.setAttribute(`color`,new A(o,3)),r.translate(...t),a.push(r)}function l(t){let r=new N(I(a),n);return r.name=t,e.add(r),a.forEach(e=>e.dispose()),a.length=0,r}function u(e,t,n,r,i,a,o=r,s=32){c(new b(o,r,i,s),[e,t,n],a)}function d(e,t,n,r,i=0,a=0){c(new v(t,n,6,64).rotateX(i).rotateY(a),e,r)}function p(e,t,n,r){let i=t.clone().sub(e),a=new b(n,n,i.length(),8);a.applyQuaternion(new te().setFromUnitVectors(z,i.normalize())),c(a,e.clone().lerp(t,.5),r)}function m(e,t,n,r,i){for(let a=0;a<i;a++){let o=V*a/i,s=a%4==0?1:.43;c(new k(.012,.014,r*s*.16).rotateY(o),[e+r*Math.sin(o),t,n+r*Math.cos(o)],a%4?W:H)}}for(let e of oe){let{x:t,z:n}=e;for(let[e,r,i,a,o]of[[.05,.355,.1,U,.33],[.13,.319,.076,H,.288],[.181,.29,.044,G],[.27,.125,.16,W,.081],[.61,.065,.68,H],[.94,.117,.066,U],[.997,.152,.059,H]])u(t,e,n,r,i,a,o);u(t,1.068,n,.063,.106,U,.036),u(t,1.047,n,.088,.023,H),m(t,.204,n,.24,32);for(let e=0;e<3;e++){let r=e*V/3;p(R(t+.204*Math.sin(r),.2,n+.204*Math.cos(r)),R(t,.81,n),.015,H)}}for(let e=-10;e<=10;e++){if(e>=6&&e<=8)continue;let t=-8.11,n=e*1.03;u(t,6.46,n,.149,.12,G,.135,8),u(t,6.68,n,.098,.36,G,.081,8),u(t,6.86,n,.146,.065,H,.142,8),u(t,6.925,n,.157,.069,G,.12,8),e!==5&&e<10&&(p(R(t,6.872,n),R(t,6.872,n+1.03),.035,H),p(R(t,6.61,n),R(t,6.61,n+1.03),.014,W))}let{x:h,z:g}=ie;for(let[e,t,n,r,i]of[[.054,.619,.108,W],[.136,.57,.097,G,.46],[.22,.41,.071,H],[.47,.299,.469,G,.212],[.724,.392,.075,W,.55],[.795,.59,.086,H],[.852,.562,.036,U],[.871,.49,.019,G]])u(h,6.4+e,g,t,n,r,i,56);m(h,7.289,g,.452,64),d([h,7.296,g],.361,.009,H,Math.PI/2);for(let[e,t,n]of[[.45,0,.68],[.45,1.12,-.4],[.36,-.71,.55],[.49,.44,1.84]])d([h,7.73,g],e,.014,H,t,n);p(R(h-.18,7.18,g),R(h+.22,8.34,g),.018,U),c(new o(.105,1),[h,7.73,g],H);for(let e of ae)u(e.x,6.4+e.h-.064,e.z,.568,.122,G,.61,8),u(e.x,6.4+e.h-.106,e.z,.574,.025,H,.58,8),d([e.x,6.401+e.h,e.z],.31,.009,W,Math.PI/2),c(new r(.045),[e.x,6.382+e.h,e.z],H);let _=l(`Armillary sundial and mirror piers`),y=[];function x(t,n){let r=new N(t,new P({transparent:!0,blending:2,color:new O(...n),depthWrite:!1,side:2,forceSinglePass:!0}));return r.renderOrder=11,e.add(r),y.push(r),r}let S=x(new v(6.28,.129,8,128),[3.3,1.81,.39]);S.position.copy(K[3]);let C=x(new f(5.99,6.56,128),[2.4,1.62,.83]);C.position.copy(K[3]);let w=x(new r(.33),[3.51,1.92,.74]);w.position.copy(K[3]);let E=x(new o(.129,1),[3.18,1.42,.39]);E.position.set(h,7.73,g);for(let[e,n]of oe.entries()){let a=n.clone().sub(K[e]).normalize(),o=a.clone().sub(K[e+2].clone().sub(n).normalize()).normalize();for(let[e,t,n]of[[.318,.021,H],[.288,.011,G],[.386,.009,H]])d([0,0,0],e,t,n);for(let e=0;e<36;e++){let t=V*e/36;p(R(.336*Math.sin(t),.336*Math.cos(t),0),R(.378*Math.sin(t),.378*Math.cos(t),0),e%6?.004:.01,e%6?H:W)}for(let e of[-1,1])c(new r(.041),[.388*e,0,0],H);let u=l(`Rotating brass lens `+(e+1));u.position.copy(n);let f=new N(new b(.288,.288,.029,48).rotateX(Math.PI/2),new i({uniforms:t,vertexShader:`
    varying vec3 r;void main(){vec4 wp=modelMatrix*vec4(position,1.);r=reflect(normalize(wp.xyz-cameraPosition),mat3(modelMatrix)*normal);
    gl_Position=projectionMatrix*viewMatrix*wp;}`,fragmentShader:`
    varying vec3 r;uniform float uBlue;void main(){
    float e=smoothstep(-.2,.55,r.y);
    vec3 c=mix(vec3(.018,.076,.115),vec3(.23,.75,.94),e);
    c+=vec3(1.63,1.33,.91)*exp(-abs(r.y+.14*r.x)*12.)+vec3(.17,.39,.76)*pow(abs(sin(r.x*9.)),23.);
    gl_FragColor=vec4(mix(c,c*.65,uBlue),1.);}`}));u.add(f);let m=x(new v(.372,.012,5,48),[2.45,1.53,.36]);m.position.copy(n),s.push({head:u,sign:m,normal:o,direction:a,value:-e-1,aim:-e-1})}let D=K.slice(1).map(()=>[.016,.048,.094].map((e,t)=>x(new b(e,e,1,8),t?[1.4,.76,.24]:[4.1,2.61,.97])));function j(e,t,n,r){let i=n.clone().sub(t),a=i.length();i.normalize();for(let[o,s]of D[e].entries())s.visible=r,r&&(s.position.copy(t).lerp(n,.5),s.quaternion.setFromUnitVectors(z,i),s.scale.y=a,s.material.opacity=[1,.19,.061][o])}let M=!1,ee=0,F;function ne(e,t=0,n=!1){let r=!0;j(0,K[0],K[1],!0);for(let[e,i]of s.entries()){i.value=n?i.aim:T.damp(i.value,i.aim,16,t);let a=i.normal.clone().applyAxisAngle(z,i.value*V/6),o=K[e+1];i.head.quaternion.setFromUnitVectors(B,a),i.sign.quaternion.copy(i.head.quaternion);let s=i.direction.clone().reflect(a),c=K[e+2],l=s.dot(c.clone().sub(o).normalize())>.99994;i.sign.visible=l&&r,j(e+1,o,l?c:s.multiplyScalar(2.01).add(o),r),r&&=l}let i=r&&!M;M=r,i&&(ee=e,F?.());let a=n?1:Math.min(1,(e-ee)/1.75);S.visible=C.visible=w.visible=E.visible=r,C.scale.setScalar(.12+.91*a),C.material.opacity=.74*(1-a)+.12,S.material.opacity=.6+.25*Math.cos(e*2),w.rotation.y=e,E.rotation.y=-e}return ne(0),{base:_,update:ne,turn(e){s[e].aim++},get solved(){return M},get angles(){return s.map(e=>e.aim%6)},bell(e){F=e}}}var ce=2*Math.PI,le={base:[6.13,0,0],yaw:-Math.PI/2,width:3.06,height:3.89},ue={base:[-9.03,6.4,7.24],yaw:-.91};function de(e,t,n=!1){let{stone:r,water:i}=t,a=[],o=[],s=`#f1e4cf`,c=`#dc993b`,l=`#347b83`,d=`#fff8ea`;function f(e,t=s){let n=e.index?e.toNonIndexed():e;e!==n&&e.dispose(),n.deleteAttribute(`uv`);let r=[],i=new O(t);for(let e=0;e<n.attributes.position.count;e++)r.push(...i.toArray());n.setAttribute(`color`,new u(r,3)),a.push(n)}function p(e,t,n,r,i,a,o,s=0){f(new k(r,i,a).rotateY(s).translate(e,t,n),o)}function m(e,t,n,r,i=t){f(new b(i,t,n,144).translate(0,e,0),r)}function g(e,t,n,r){f(new v(e,t,6,144).rotateX(-Math.PI/2).translate(0,n,0),r)}function _(e,t,n,r){o.push(new h(n,r).rotateX(-Math.PI/2).translate(e,-.095,t))}p(0,-.84,0,23,1.15,26,`#497d79`);for(let e of[-1,1]){for(let t of[-1,1])_(4.16*e,4.56*t,5.31,6.18),p(4.16*e,-.025,t*7.72,5.38,.04,.059,c),p(6.84*e,-.025,t*2.16,.065,.05,1.4,c);p(e*9.17,-.17,0,4.63,.34,5.72);for(let t of[-1,1])p(e*9.17,-.17,t*9.6,4.63,.34,6.8),_(e*9.357,t*4.53,5.085,3.34);p(e*6.84,-.145,0,.114,.235,5.72,d);for(let t of[-1,1])p(e*6.84,-.145,t*6.957,.114,.235,1.515,d);p(0,-.174,e*10.36,13.72,.348,5.28),p(e*1.393,.002,0,.017,.004,15.41,c),p(0,.002,e*1.405,13.78,.004,.017,c)}p(0,-.151,0,3.02,.302,15.448);for(let e of[-1,1])p(4.19*e,-.15,0,5.36,.3,3.02);m(-.135,2.98,.11,l),m(-.067,2.92,.042,c),m(-.027,2.898,.052,d,2.848),m(.005,2.767,.011,`#80abae`);for(let e of[1.58,2.216,2.563,2.704,2.829])g(e,.007,e>2.77?.001:.011,c);for(let e=0;e<120;e++){let t=ce*e/120;p(2.635*Math.sin(t),.012,2.635*Math.cos(t),e%5?.009:.026,.005,e%5?.055:.122,c,t)}for(let e=0;e<15;e++)for(let t of[-1,1])p(t*(3.07+e*.23),.004,0,.057,.008,e%4?.058:.126,c,Math.PI/4);function y({base:[e,t,n],yaw:r,width:i,height:a}){function o(i,a,o,s,c,l,u){p(e+i*Math.cos(r)+o*Math.sin(r),t+a,n-i*Math.sin(r)+o*Math.cos(r),s,c,l,u,r)}for(let e of[-1,1]){o(e*(i/2+.17),a*.5,0,.34,a,.44,d),o(e*(i/2+.183),.122,0,.46,.244,.56,s),o(e*(i/2+.02),a*.5,0,.037,a,.48,c),o(e*(i/2+.2),a*.5,.226,.018,a-.43,.02,l);for(let t=0;t<8;t++)o(e*(i/2+.185),.55+t*.046,.235,t%4?.075:.16,.009,.012,c)}o(0,a+.132,0,i+.68,.264,.44,d),o(0,a+.021,0,i+.13,.04,.484,c),o(0,a+.14,.225,.14,.18,.013,c)}n&&(y({base:[0,0,6.85],width:2.85,height:3.65,yaw:Math.PI}),p(-8.085,6.441,0,.115,.083,22.28,d),p(-8.085,6.49,0,.118,.014,22.28,c)),y(le),y({...ue,width:le.width,height:le.height});let x=new N(I(a),r);x.name=`Inlaid court`,e.add(x),a.forEach(e=>e.dispose()),a.length=0;let S=new N(I(o),i);e.add(S),o.forEach(e=>e.dispose());for(let e=0;e<8;e++){let t=e*2.4,n=52+e*13%23,r=Math.cos(t)*n,i=Math.sin(t)*n,a=5+e*17%19,o=1.26+e%4*.61,l=3+6*Math.sin(e*17.231);p(r,l,i,o,a,o,s,t),p(r,l+a*.5-.7,i,o+.05,.172,o+.05,c,t),f(new b(.02,o*.707,2.66,4).rotateY(t+Math.PI/4).translate(r,l+a*.5+1.33,i),d)}for(let[e,t,n,r]of[[-1,6.7,-17,6.31],[22,9,-3,6.4],[-27,12,14,5.4],[3,10,21,7]])for(let[i,a,o]of[[0,.223,d],[-.32,.033,c],[.41,.053,c]])f(new v(r+i,a,10,144).rotateY(-Math.atan2(e,-n)).translate(e,t,n),o);let C=new N(I(a),r);return e.add(C),a.forEach(e=>e.dispose()),{forms:x,pools:S,far:C}}async function fe(e,t,n,r){let o=[],s=[],d=16114890,f=16775399,p=13998659,m=2521226;function g(e,t,n,r,i,a=0){let s=e.index?e.toNonIndexed():e;s!==e&&e.dispose(),s.deleteAttribute(`uv`);let c=new O(t),l=new Float32Array(s.attributes.position.count*3);for(let e=0;e<l.length;e+=3)c.toArray(l,e);s.setAttribute(`color`,new A(l,3)),o.push(s.rotateY(a).translate(n,r,i))}let y=(e,t,n,r,i,a,o=d,s=0)=>g(new k(r,i,a),o,e,t,n,s);function S(e,t,n,r,i,a=0){let o=new h(i,n-r),c=new Float32Array(8);for(let e=0;e<8;e+=2)c[e]=i,c[e+1]=n-r;o.setAttribute(`span`,new A(c,2)),s.push(o.rotateY(a).translate(e,(n+r)/2,t))}function C(e,t,n,r,i,o,s,c=0){let u=Math.cos(n),h=-Math.sin(n),x=n=>[e+u*n,t+h*n];function C(e,t,r,i,a,o){let[s,c]=x(e);y(s,t,c,r,i,a,o,n)}let T=.414*o;for(let t=0;t<s;t++){let c=r-t*o*1.15,l=c-T-.38,u=new _;u.moveTo(-o*.5,0),u.lineTo(-T,0),u.absarc(0,0,T,Math.PI,0,!0),u.lineTo(.5*o,0),u.lineTo(.5*o,T+.15),u.lineTo(-.5*o,T+.15),u.closePath();let p=new a(u,{depth:1.05,bevelEnabled:!1,curveSegments:7}).translate(0,0,-.525),h=new v(T+.08,.069,4,16,Math.PI).translate(0,0,.536);for(let e=0;e<i;e++){let[r,a]=x((e+.5-i/2)*o);g(p.clone(),t?10465710:d,r,l,a,n),g(h.clone(),f,r,l,a,n)}p.dispose(),h.dispose();for(let n=0;n<=i;n++){let r=(n-i/2)*o,a=s===t+1?o*(1.12+.45*Math.sin(n*2.52+e)+(n%3==1?1.6:0)):o*1.15-T-.18;C(r,l-a/2,o*.166,a,1.11,d),C(r,l,o*.224,.19,1.42,f),C(r,l-a+.11,o*.174,.15,1.22,m)}C(0,c-.168,i*o+.84,.23,1.39,f)}C(0,r,i*o+.91,.118,1.46,p),C(0,r+.22,i*o+.75,.31,1.19,m),C(0,r+.46,i*o+.92,.19,1.52,f);let E=(c%2?-1:1)*i*o*.5,[D,O]=x(E),k=o*.71,A=r+2.21+c*.87;C(E,r-3.91,k,8.3,k,f),C(E,r+.56,k*1.21,.34,k*1.21,d);for(let e=0;e<8;e++){let t=e*Math.PI*.25;y(D+k*.44*Math.cos(t),r+.55+(A-r)/2,O+k*.44*Math.sin(t),.28,A-r,.28,f,t)}for(let[e,t,n,r]of[[A+.52,.62,.26,d],[A+.72,.59,.17,p],[A+.92,.56,.22,f]])g(new b(k*t,k*t,n,16),r,D,e,O);g(new l(k*.515,16,8,0,Math.PI*2,0,Math.PI/2),m,D,A+1,O),g(new w(.14,2.3,8),p,D,A+1.91+k*.515,O);let[j,M]=x(-E*.73);S(j-h*.81,M+u*.81,r+.4,-23,o*.6,n)}for(let e of[[1,-28,.13,1.56,7,4.7,1,0],[21,-18,.74,5.52,5,4.35,2,1],[-22,-21,-.75,3.56,5,4.05,1,2],[27,5,1.72,2.84,6,4.15,1,2],[12,25,2.91,6.27,6,5.08,2,1],[-19,24,3.59,2.22,5,4.1,1,0],[-26,0,-1.44,1.88,5,4.8,1,1],[6,-53,-.18,10.12,10,5.49,2,2],[45,-32,.97,13.37,8,5.26,2,0],[-41,-30,-1.1,14.4,7,5.16,1,1],[50,11,1.93,10.34,8,5.21,2,1],[-13,52,3.42,14,10,5.12,2,1],[-53,6,-1.56,12,9,5.54,2,1]])C(...e),await r();for(let e=0;e<12;e++){let t=e*.524+.02;C(82*Math.sin(t),-82*Math.cos(t),t,9+Math.sin(e*1.71)*10,5,7.6,2,e%3),await r()}for(let e of[-1,1]){let t=e*4.26;y(t,2.57,-7.72,4.79,.25,1.12),y(t,2.73,-7.72,4.89,.086,1.18,p),y(t,2.84,-7.68,4.68,.15,1.14,m),y(t,2.925,-7.68,4.66,.033,1.148,8640987);for(let e of[-1,1])y(t+e*2.22,1.3,-7.88,.26,2.6,.51),y(t+e*2.22,2.27,-7.88,.47,.31,.72,f);S(t,-7.082,2.94,-.12,4.57);for(let t of[-4.53,4.53])y(e*9.34,-.145,t,5.1,.095,3.34,m),S(e*11.9,t,-.088,-17,3.34,e*Math.PI/2);S(t,-13.02,-.025,-17,4.24,Math.PI),S(t,13.02,-.025,-17,4.24)}await r();let T=new N(I(o),t);e.add(T),o.forEach(e=>e.dispose());let E=new i({uniforms:n,transparent:!0,depthWrite:!1,side:2,forceSinglePass:!0,vertexShader:`attribute vec2 span;varying vec2 scale,v;varying float age;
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
 }`}),D=new N(I(s),E);D.renderOrder=1,e.add(D),s.forEach(e=>e.dispose());let j=new x,M=[];for(let e=0;e<345;e++)M.push(Math.sin(e*12.63)*9,e*7.678%9,Math.sin(5.633*e)*10);j.setAttribute(`position`,new u(M,3));let P=new c(j,new i({uniforms:n,transparent:!0,depthWrite:!1,blending:2,vertexShader:`uniform float uTime;varying float a;
 void main(){float k=position.z+position.x*7.;vec3 p=position+.36*sin(uTime*vec3(.36,.29,.23)+k);
 vec4 q=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;gl_PointSize=clamp(25./-q.z,1.,6.);
 a=smoothstep(1.,3.,-q.z)*(.5+.5*sin(k+.85*uTime));}`,fragmentShader:`varying float a;uniform float uBlue;
 void main(){float r=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(1.83,1.2,.39),a*(1.-smoothstep(.0,.5,r))*(1.-uBlue));}`}));return e.add(P),{city:T,ribbons:D,motes:P}}async function pe(e,t,n,r=!1){let i=[],a=[],o=[],s=[],{sin:c,cos:l,PI:d,hypot:f}=Math,p=e=>new O(e),m=p(16774367),h=p(15918026),g=p(16775918),_=p(14272948),v=p(10459017),y=p(14260030),b=p(16764264),S=p(3438212),C=p(2181464),w=p(12804405),T,E,D,k;function A(e,t,n=0){T=e,E=t,D=Math.round(l(n*d/2)),k=Math.round(c(n*d/2))}function j(e,t,n,r,s,c){let[l,u,d]=e;i.push(T+l*D+d*k,u,E+d*D-l*k),a.push(t*D+r*k,n,r*D-t*k);let f=c*(.72+.28*Math.min(1,Math.max(0,u)*1.6));o.push(s.r*f,s.g*f,s.b*f)}function M(e,t,n,r,a,o=1,c=o,l=o,u=c){let d=t[0]-e[0],p=t[1]-e[1],m=t[2]-e[2],h=n[0]-e[0],g=n[1]-e[1],_=n[2]-e[2],v=p*_-m*g,y=m*h-d*_,b=d*g-p*h,x=f(v,y,b),S=i.length/3;j(e,v/x,y/x,b/x,a,o),j(t,v/x,y/x,b/x,a,c),j(n,v/x,y/x,b/x,a,l),s.push(S,S+1,S+2),r&&(j(r,v/x,y/x,b/x,a,u),s.push(S,S+2,S+3))}function P(e,t,n,i,a,o,s=h,c=.035,l=1){let u=r&&c<.04?0:Math.min(c,i*.16,a*.32,o*.16),d=(t,r)=>{let a=i/2-r,s=o/2-r,c=u?1.55*u-r*.65:0;return(u?[[-a+c,-s],[a-c,-s],[a,-s+c],[a,s-c],[a-c,s],[-a+c,s],[-a,s-c],[-a,-s+c]]:[[-a,-s],[a,-s],[a,s],[-a,s]]).map(([r,i])=>[e+r,t,n+i])},f=u?[d(t,u),d(t+u,0),d(t+a-u,0),d(t+a,u)]:[d(t,0),d(t+a,0)],p=f[0],m=f.at(-1);for(let e=0;e<p.length;e++){let t=(e+1)%p.length;for(let n=1;n<f.length;n++){let r=f[n-1],i=f[n],a=n===1?.8:.96,o=n===f.length-1?1:.96;M(r[e],i[e],i[t],r[t],s,l*a,l*o,l*o,l*a)}e>0&&e<p.length-1&&(M(p[0],p[e],p[t],null,s,.68*l),M(m[0],m[t],m[e],null,s,l))}}function ee(e,t,n,a,o=0){r&&(a=Math.min(a,16),o=0);let u;for(let r=1;r<n.length;r++){let[p,m,h,g=1]=n[r-1],[_,v,,y=1]=n[r];u=i.length/3;for(let n=0;n<a;n++){let r=2*d*n/a,i=l(r),b=c(r),x=r*o,S=o?(1-l(x))*.5:0,C=1-.068*S,w=o*.034*c(x)/C,T=(_-p)*(i-b*w),E=(_-p)*(b+i*w),D=(m-v)*C,O=f(T,E,D),k=1-.21*S;j([e+m*i*C,p,t+m*b*C],T/O,D/O,E/O,h,g*k),j([e+v*i*C,_,t+v*b*C],T/O,D/O,E/O,h,y*k);let A=u+2*n,M=u+2*((n+1)%a);s.push(A,A+1,M+1,A,M+1,M)}}}function te(e,t,n,r,i,a=y,o=!0){let s=e=>t+i*e,c=t+r-1.52*i;P(e,t,n,i*2.85,.46*i,i*2.85,_,i*.09),P(e,s(.45),n,i*2.61,.29*i,i*2.61,m,i*.05);let l=(t,r)=>ee(e,n,r.map(([e,n,r,a])=>[t+e*i,n*i,r,a]),72);l(t,[[.73,1.26,h],[.9,1.32,m],[1.09,1.25,_],[1.16,1.04,a,.78],[1.29,1.05,m],[1.46,.98,h,.86],[1.57,.96]]),ee(e,n,[[s(1.55),.957*i,h,.79],[s(1.9),.93*i,m,.98],[c-(c-s(1.9))*.66,.928*i,m],[c,.765*i,g,.78]],o?144:56,o?18:0),l(c,[[0,.79,y,.67],[.09,.91,b],[.18,.91,a],[.23,.82,a],[.5,.82,m,.72],[.56,.99,g],[.69,1.03,h],[.99,1.29,m],[1.08,1.33,_],[1.13,1.33]]),P(e,c+1.11*i,n,i*2.88,i*.41,i*2.88,g,.064*i)}function F(e,t,n,r,i){return[e+r*l(i),t+r*c(i),n]}function I(e,t,n,r,i,a=0,o=d){for(let s=1;s<r.length;s++){let[c,l,u,d=1]=r[s-1],[f,p,,m=1]=r[s];for(let r=0;r<i;r++){let s=a+(o-a)*r/i,h=a+(o-a)*(r+1)/i;M(F(e,t,n+l,c,s),F(e,t,n+p,f,s),F(e,t,n+p,f,h),F(e,t,n+l,c,h),u,d,m,m,d)}}}function ne(e,t,n,r,i,a,o=!0){let s=r/2,c=s*.796,l=n+i/2,u=n-i/2,f=o?120:88;I(e,t,l,[[c+.03,-i,h,.87],[c,.035-i,_,.68],[c,-.04,h,.75],[c+.03,0]],f);for(let n=0;n<f;n++){let r=n*d/f,i=(n+1)*d/f,o=F(e,t,l,c+.03,r),s=F(e,t,l,c+.03,i),p=[s[0],a,l],m=[o[0],a,l];M(o,m,p,s,h,.81,.91,.91,.81),M(...[s,p,m,o].map(e=>[e[0],e[1],u]),h,.84,.95,.95,.84)}for(let r of[-1,1]){let o=s-c-.03;P(e+r*(s-o/2),t,n,o,a-t,i,h,0,.95)}if(I(e,t,l,[[c+.026,-.006,m],[c+.055,.066,g],[c+.098,.066,y],[c+.105,.046,b],[c+.13,.046,_],[c+.15,.018,h,.84],[s*.957,.018,m],[s*.976,-.002]],f),o)for(let n=1;n<16;n++){let r=n*d/16,i=n===8,a=i?.054:.004,o=s*(i?1.036:.953),u=i?.141:.022;if(I(e,t,l,[[c+.14,.016,i?y:_],[c+.16,u,i?m:v],[o,u,i?g:_],[o+.008,.013]],i?3:1,r-a,r+a),i)for(let n of[-1,1]){let i=(i,o)=>F(e,t,l+o,i,r+a*n),s=[i(c+.14,.016),i(c+.16,u),i(o,u),i(o+.008,.013)];n<0&&s.reverse(),M(...s,_)}}}function re(e,t,n,r,i,a=y){for(let[o,s,c,l]of[[-.5,.105,.02,_],[-.395,.15,.09,m],[-.245,.042,.126,a],[-.203,.068,.15,h],[-.135,.135,.22,g]])P(e,t+o,n,r+c,s,i+c,l,.022)}function L(e,t,n,r,i,a,o,s,c,l=y,u=!0){let d=r*i,f=e+d/2;for(let d=0;d<=r;d++){let f=e+d*i;te(f,t,n,o,c,l,u),d<r&&ne(f+i/2,t+o,n,i,a,s-.49,u)}re(f,s-.007,n,d+c*2.82,a,l)}function R(e,t,n,r,i,a,o=S){P(e,t,n,r+.18,.3,a+.18,_),P(e,t+.3,n,r+.09,.125,a+.09,m,.025),P(e,t+.425,n,r,i-.71,a,h,.054);let s=n+a/2;P(e,t+.63,s,r*.56,i-1.26,.045,_,.016),P(e,t+.72,s+.018,r*.42,i-1.44,.054,m,.016),P(e,t+i-.93,s+.052,r*.22,.22,.039,o,.012),P(e,t+i-.29,n,r+.11,.075,a+.11,y,.012),P(e,t+i-.215,n,r+.21,.215,a+.21,g)}function z(e,t,n,r,i){I(e,t,n,[[.001,.045,i],[r*.63,.045,C],[r*.72,.066,y],[r*.81,.082,b],[r*.87,.074,m],[r,.026,_],[r,-.012]],64,0,2*d),P(e,t-r*.3,n+.05,r*.15,r*.6,.04,b,.008)}await n(),A(-8.52,0,1),await n(),L(-11,0,0,5,4.4,.78,3.83,6.4,.303),await n(),L(-11,0,-2.59,5,4.4,.68,3.83,6.4,.29,y,!1),P(0,6.087,-1.23,22.32,.313,3.51,m,0);for(let e=0;e<=5;e++){let t=-11+e*4.4;A(-9.815,-t,0),ne(0,3.83,0,2.59,.64,6.09,!1),A(-8.52,0,1),z(t,5.19,.392,.289,e%3==0?w:S),(e===0||e===5)&&(R(t+(e===0?-.54:.54),0,-1.3,.9,5.9,3.1),re(t+(e===0?-.69:.69),6.393,-1.3,.65,3.1))}await n(),L(.82,6.4,-2.57,3,3.16,.53,2.56,11.16,.209,S);for(let e of[.82,10.3])R(e+.36,6.4,-2.95,.53,4.26,.64,y);P(-5.32,6.4,-2.86,11.78,.19,.32,h),P(-5.32,6.59,-2.86,11.83,.044,.358,b,.012),await n(),A(9.03,0,-1),await n(),L(-9.36,0,0,2,3.42,.63,2.65,4.98,.244,S),await n(),L(-9.36,0,-2.12,2,3.42,.55,2.65,4.98,.231,y,!1),P(-5.94,4.72,-1.05,7.23,.26,2.59,h),await n(),L(-9.32,4.98,-1.81,2,2.19,.39,1.9,8.58,.164,y,!1),R(-2.52,0,-1.04,.72,4.48,.98,w);for(let e=0;e<3;e++)z(-9.36+e*3.42,3.8,.317,.21,w);await n(),A(9.41,0,-1);for(let e=0;e<14;e++){let t=2.04-e*.045,n=.173*(e+1),r=5.83-e*.247,i=-.14-e*.038;P(r,0,i,.249,n-.048,t,h,.018),P(r-.004,n-.048,i,.272,.048,t+.045,m,.012),e%4==1&&P(r+.126,n-.086,i,.009,.03,t*.945,y,0)}P(2.235,0,-.62,.43,2.222,1.39,_),P(2.235,2.222,-.62,.52,.2,1.47,g);for(let e of[2.4,4.04,5.68]){let t=.45+(5.68-e)*.71;P(e,0,-1.57,.57,t,.57,_),te(e,t,-1.57,3.2,.167,S),P(e,t+3.2,-1.57,.6,.088,.6,b,.013),P(e,t+3.288,-1.57,.65,.106,.65,m)}await n(),A(0,-10.53),await n(),L(-7.93,0,0,1,4.48,.84,3.5,6.15,.31),await n(),L(-7.93,0,-2.34,1,4.48,.72,3.5,6.15,.28,y,!1),P(-5.69,5.96,-1.21,4.99,.19,2.87,m),await n(),L(-7.91,6.15,-.27,2,2.2,.48,2.52,10.39,.179,S),await n(),L(-7.91,6.15,-2.32,2,2.2,.45,2.52,10.39,.172,y,!1),P(-5.71,10.23,-1.27,4.81,.16,2.38,h),R(-3.25,0,-1.14,.96,5.65,1.45,w),re(-3.25,6.143,-1.14,1.05,1.48),P(-6.83,10.39,-1.31,2.45,.32,2.17,_),P(-6.83,10.71,-1.31,2.49,.063,2.21,S,.018);for(let e of[-.48,-2.11])L(-7.69,10.773,e,1,1.72,.37,1.94,14.09,.147,y,!1);P(-6.83,13.891,-1.295,2.08,.199,1.917,g),P(-6.83,14.09,-1.295,1.85,.25,1.86,S),P(-6.83,14.34,-1.295,1.95,.078,1.96,b,.016),P(-6.83,14.418,-1.295,1.49,.32,1.5,m);for(let e of[-.48,-2.11])for(let t of[-7.69,-5.97])P(t,14.09,e,.17,.61,.17,g),P(t,14.7,e,.13,.128,.13,y,.014);await n(),A(-6.83,-11.825,1);for(let e of[-1,1])ne(0,12.713,e*.86,1.63,.31,13.59,!1),ne(0,8.67,1.12+e*2.2,2.05,.4,9.89,!1);await n(),A(0,-10.4),await n(),L(3.94,0,.21,1,4.94,.94,3.91,6.91,.36,y),await n(),L(3.94,0,-2.19,1,4.94,.78,3.91,6.91,.31,S,!1),P(6.41,6.69,-.998,5.48,.22,2.86,g),R(8.69,0,-.96,1.12,6.41,1.18),re(8.69,6.903,-.96,1.16,1.19),await n(),L(5.23,6.91,-.23,1,3.32,.62,2.48,11.7,.235),await n(),L(5.23,6.91,-1.96,1,3.32,.54,2.48,11.7,.207,S,!1),P(6.89,11.49,-1.095,3.84,.21,2.17,m);for(let e=0;e<4;e++){let t=8.99+e*.526,n=-.88-e*.21,r=5.65-e*.85,i=e===0?6.91:0;P(t,i,n,.401,r+6.91-i,1.71,e===0?S:m,.046),P(t,6.91+r,n,.45,.08,1.76,b,.013),P(t,6.99+r,n,.466,.148,1.77,g)}z(5.23,10.58,.085,.227,S),z(8.55,10.58,.085,.227,S),await n();let B=new x;for(let[e,t]of[[`position`,i],[`normal`,a],[`color`,o]])B.setAttribute(e,new u(t,3));B.setIndex(s),B.computeBoundingSphere();let V=new N(B,t);return V.name=`Refraction · Court of limestone`,V.castShadow=V.receiveShadow=!0,e.add(V),V}var me=2.4,q=1.56,J=q/me,Y=3,he=.025,X=2*Math.PI,Z=(e,t,n)=>new S(e,t,n),ge=`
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
`,Q=128;function we(){let e=new x,t=1032,r=new A(new Float32Array(t*3),3).setUsage(n),i=new A(new Float32Array(t*3),3).setUsage(n),a=new A(new Float32Array(t*2),2),o=[];for(let e=0;e<4;++e)for(let t=0;t<=Q;++t){let n=2*(e*129+t);a.setXY(n,-1,t/Q),a.setXY(n+1,1,t/Q),t<Q&&o.push(n,n+1,n+2,n+1,n+3,n+2)}e.setAttribute(`position`,r),e.setAttribute(`slope`,i),e.setAttribute(`uv`,a),e.setIndex(o),e.boundingSphere=new s(Z(0,Y,0),3.6);let c,l;function u(e,t){Math.abs(e)<1e-12?t<0&&(l=-1/0):e>0?c=Math.max(c,-t/e):l=Math.min(l,-t/e)}function d(t,n,a){let o=0;for(let e=-1;e<=1;e+=2)if(c=-1/0,l=1/0,u(J*e*n-t,J*e*a),u(J*e*n+t,J*e*a),u(-e*n,me-e*a),l-c>1e-9)for(let e=-1;e<=1;e+=2){for(let i=0;i<=Q;++i){let s=c+(l-c)*(.5-.5*Math.cos(Math.PI*i/Q)),u=s*t,d=a+s*n,f=e*Math.sqrt(Math.max(0,(J*d-u)*(J*d+u))),p=o+i*2;r.setXYZ(p,u,Y+d,f),r.setXYZ(p+1,u,Y+d,f)}for(let e=0;e<=Q;++e){let t=o+e*2,n=e===0?t:t-2,a=e===Q?t:t+2,s=r.getX(a)-r.getX(n),c=r.getY(a)-r.getY(n),l=r.getZ(a)-r.getZ(n);i.setXYZ(t,s,c,l),i.setXYZ(t+1,s,c,l)}o+=258}e.setDrawRange(0,o/258*Q*6),r.needsUpdate=i.needsUpdate=!0}return{geometry:e,write:d}}var Te=`
attribute vec3 slope;
varying vec2 path;
void main(){
  path=uv;
  #ifdef GROUND
    vec2 n=vec2(-slope.z,slope.x);
    vec2 xz=position.xz+.084*uv.x*n/max(length(n),1e-9);
    vec4 mv=modelViewMatrix*vec4(xz.x,${he},xz.y,1.);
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
`;function ke(){let e=[],t=[],n=[];function r(r,i,a,o){let s=e.length/3;for(let c=0;c<6;++c){let l=X*c/6,u=r.clone().multiplyScalar(Math.cos(l)).addScaledVector(i,Math.sin(l));if(e.push(a.x+u.x*a.w,a.y+u.y*a.w,a.z+u.z*a.w),t.push(u.x,u.y,u.z),o){let e=s+c,t=s+(c+1)%6;n.push(e-6,t-6,e,t-6,t,e)}}}function i(e,t,n,i=n){let a=t.clone().sub(e).normalize(),o=Z(0,1,0);Math.abs(a.y)>.95&&o.set(1,0,0),o.cross(a).normalize();let s=a.clone().cross(o);r(o,s,new C(e.x,e.y,e.z,n),!1),r(o,s,new C(t.x,t.y,t.z,i),!0)}function a(e,t,n,i,a=96){let o=Z(0,0,1).applyEuler(i);for(let s=0;s<=a;++s){let c=X*s/a,l=Z(Math.cos(c),Math.sin(c),0).applyEuler(i),u=l.clone().multiplyScalar(e).addScaledVector(o,t);r(l,o,new C(u.x,u.y,u.z,n),s>0)}}function o(){let r=new x;return r.setAttribute(`position`,new u(e,3)),r.setAttribute(`normal`,new u(t,3)),r.setIndex(n),r}return{pin:i,circle:a,finish:o}}function Ae(){let{pin:e,circle:t,finish:n}=ke(),r=new d(-Math.PI/2,0,0);for(let n of[-1,1]){let i=Y+n*me;t(q,i,.012,r,160),t(1.5170000000000001,i-.066*n,.005,r,160),t(1.606,i+.022*n,.0045,r,160),t(.078,Y+n*.117,.006,r,40);for(let t=0;t<96;++t){let r=X*t/96,a=t%8==0,o=(e,t)=>Z(e*Math.cos(r),i+t*n,e*Math.sin(r));if(e(o(1.604,.022),o(q-(a?.104:.013),0),a?.011:.005,.0035),a){let t=o(1.407,-.235);e(o(q,0),t,.022,.001);for(let n of[-1,1]){let r=o(1.52,-.06).applyAxisAngle(Z(0,1,0),n*.026);e(o(q,0),r,.007),e(r,t,.006,.001)}}}}return n()}function je(e){let{pin:t,finish:n}=ke(),r=[],i=e.getAttribute(`position`);for(let e=0;e<i.count;++e){let t=Z().fromBufferAttribute(i,e);r.some(e=>e.equals(t))||r.push(t)}let a=1/0;for(let e of r)for(let t of r)e!==t&&(a=Math.min(a,e.distanceTo(t)));for(let e=0;e<r.length;++e){let n=r[e];t(n.clone().multiplyScalar(.924),n.clone().multiplyScalar(1.041),.019,.003);for(let i=0;i<e;++i){let e=r[i];if(n.distanceTo(e)>a*1.01)continue;t(n,e,.0065);let o=n.clone().lerp(e,.5).multiplyScalar(.931);t(n,o,.004),t(e,o,.004),t(n.clone().lerp(e,.44),n.clone().lerp(e,.56),.01)}}return n()}function Me(){let{pin:e,circle:t,finish:n}=ke(),r=new d;t(.405,0,.005,r),t(.445,0,.0036,r),t(.368,0,.005,new d(.99,.49,-.3)),t(.376,0,.004,new d(-.68,1.06,.42));for(let t=0;t<60;++t){let n=t*X/60,r=t%5==0,i=(e,t=0)=>Z(e*Math.cos(n+t),e*Math.sin(n+t),0);if(e(i(.404),i(r?.446:.423),r?.007:.003,.0025),t%15==0)for(let t of[-1,1]){let n=i(.445,t*.046);e(i(.39),n,.004),e(n,i(.492),.005,.001)}}return n()}function Ne(e,t){let n=new g;n.name=`Refraction · twin cones`,e.add(n);let a=Z(1,0,0),o={uBlue:t.uBlue,uTime:t.uTime,cut:{value:a}};function s(e,t=_e,n={}){return new i({uniforms:o,vertexShader:t,fragmentShader:ge+e,toneMapped:!1,side:2,transparent:!0,depthWrite:!1,...n})}let c={transparent:!1,depthWrite:!0},l={blending:2,forceSinglePass:!0},u=s(be,_e,c),d=s(xe,_e,{...c,side:0}),f=s(Oe,De,l),p=new h(1,1);function m(e,t,n,r,i=0){let a=new N(n,r);return a.name=t,a.renderOrder=i,e.add(a),a}function _(e,t,n){let r=m(e,`Diffraction`,p,f,12);r.position.y=t,r.scale.setScalar(n)}let v=[[1.5130000000000001,-2.384],[1.536,-2.408],[1.554,-2.407],[q,-2.4],[1.5535,-2.39],[.001,-.001/J],[.001,.001/J],[1.5535,2.39],[q,me],[1.554,2.407],[1.536,2.408],[1.5130000000000001,2.384]];m(n,`Crystal · double cone`,new j(v.map(([e,t])=>new M(e,t+Y)),160),s(ye,_e,{forceSinglePass:!1}),4),m(n,`Crown · graduated`,Ae(),u);let y=m(n,`Focus`,new r(.069),d);y.position.y=Y,_(n,Y,.95);let b=m(n,`Cutting plane`,new h(7,4.1),s(Se,_e,{forceSinglePass:!0}),5);b.rotation.set(-Math.PI/2,0,0,`ZXY`);let x=m(n,`Orthographic dial`,new h(4.8,4.8),s(Ce,_e,l),2);x.rotation.x=-Math.PI/2,x.position.y=he;let S=we();m(n,`Conic`,S.geometry,s(Ee,Te,l),7),m(n,`Orthographic trace`,S.geometry,s(Ee,Te,{...l,defines:{GROUND:1}}),3);let C=new g,w=new g,T=new g;C.name=`Spirit`,C.position.set(2.17,1.9,1.4),n.add(C),C.add(w),w.add(T);let E=new D(.33);m(T,`Spirit · crystal`,E,s(ye,_e,{forceSinglePass:!1,defines:{PRISM:1}}),9),m(T,`Spirit · filigree`,je(E),u);let O=m(w,`Spirit · astrolabe`,Me(),u),k=m(w,`Spirit · heart`,new r(.153),d);_(w,0,1.22);let A,P;function ee(e,t,n,r=0){if(t!==A||n!==P){A=t,P=n;let e=Math.cos(t),r=Math.sin(t);a.set(e,r,n),S.write(e,r,n),b.rotation.z=t,b.position.set(-e*r*n,Y+e*e*n,0)}let i=Math.sin(e*1.53);w.position.set(.026*Math.sin(e*.57),.065*i,.023*Math.cos(e*.73)),T.rotation.set(.21+.135*Math.sin(.64*e),.34*e,.16*Math.cos(.59*e)),O.rotation.set(.15+.16*Math.cos(.67*e),-.26+.18*Math.sin(.57*e),-.125*e),k.rotation.set(.33,.67*e,.24),k.scale.setScalar(1+.075*i),O.scale.setScalar(1+r*.84),O.rotation.y+=r*1.68,T.scale.setScalar(1+r*.35),T.rotation.x+=r*1.29,k.scale.multiplyScalar(1+r*.62),y.rotation.y=.46*e}return ee(0,0,.84),{update:ee,spirit:C}}var $=e=>({value:e}),Pe=(...e)=>new S(...e),Fe={base:[0,0,6.85],yaw:0},Ie={V1:[[.22,3.52,10.97],[0,3.77,0],57],V2:[[-3.32,5.18,3.99],[0,4.05,0],42],V3:[[3.58,2.55,-.32],[6.2,1.75,.12],81],V4:[[2.51,2.4,2.69],[2.17,1.9,1.4],45]};async function Le(n,{preview:r=!1,low:a=!1,signal:o,live:s=!1,viewport:c=()=>[n.domElement.width,n.domElement.height],trace:u}={}){let{euclid:d,surfaces:f,screenVS:g,glowFS:_,outputFS:v}=await L(async()=>{let{euclid:e,surfaces:t,screenVS:n,glowFS:r,outputFS:i}=await import(`./euclid-BF72Q0nI.js`);return{euclid:e,surfaces:t,screenVS:n,glowFS:r,outputFS:i}},__vite__mapDeps([0,1]),import.meta.url);o?.throwIfAborted();let b=u?.(`build.court`),x=new ee,S=new p(54,16/9,.045,550),w=S.clone(),T=[],D=n.quality,O={},k=e(D,...c(),r?`estate`:`court`);function A(e,t=8,n=!0){let{x:r,y:i,samples:a}=k.slots.find(t=>t.name===e),o=ne(e,r,i,t,n,a);return O[e]=o.target,T.push(o),o}let j,te=!1,I=0,R=!1,z=!1,B,V,H,U,W,G,K,ie,ae=new E(-1,1,1,-1,0,1);function oe(){if(z)return;z=!0,n.setRenderTarget(null),U?.dispose(),j?.dispose();let e=new Set,t=new Set([ie,K,G]);x.traverse(n=>{if(n.geometry&&e.add(n.geometry),n.material)for(let e of[].concat(n.material))t.add(e)}),e.forEach(e=>e.dispose()),t.forEach(e=>e?.dispose()),W?.geometry.dispose(),T.forEach(e=>e.dispose()),x.clear()}let ce,me,q,J,Y,he,X,Z,ge;try{he=A(`court-shadow`,!r&&D.red?1:4);let e=he.target.width;X=A(`aperture`);let t=Pe(...d.material.sun).normalize();Z={uBlue:$(0),uTime:$(0),sun:$(t),sunDepth:$(he.target.depthTexture),sunMatrix:$(new y),mirrorVP:$(new y),poolMap:$(null),realPool:$(!1),texel:$(new M(1/e,1/e))},ge=f(Z);async function n(){await F(o),r&&await new Promise(e=>setTimeout(e,0)),o?.throwIfAborted()}let a=performance.now();async function c(){(o?.aborted||performance.now()-a>(r?2.5:5))&&(await n(),a=performance.now())}r&&await n();let p=u?.(`build.plaza`);ce=de(x,ge,s),p?.(),await n();let m=u?.(`build.arcade`);await pe(x,ge.stone,c,r),m?.(),r&&await n(),me=x.children.filter(e=>e!==ce.pools&&e!==ce.far);let b=u?.(`build.aqueduct`);await fe(x,ge.stone,Z,c),b?.(),await n(),q=se(x,Z,ge.stone),me.push(q.base);let S=new N(new l(270,32,18),ge.sky);if(S.frustumCulled=!1,S.renderOrder=-2,x.add(S),J=Ne(x,Z),Y=new E(-18,18,18,-18,.1,98),Y.position.copy(t).multiplyScalar(48),Y.lookAt(0,0,0),Y.updateMatrixWorld(),Z.sunMatrix.value.multiplyMatrices(Y.projectionMatrix,Y.matrixWorldInverse),ie=new P({side:2}),!r){B=A(`court-film`),V=A(`court-glow`,8,!1),H=A(`pool`),U=re(x,le,ue),s&&(j=re(x,{...le,...ue,yaw:ue.yaw+Math.PI},{...le,yaw:le.yaw+Math.PI}));let e={...Z,film:$(B.target.texture),depth:$(B.target.depthTexture),glow:$(V.target.texture),bloom:$(d.post.glow),exposure:$(d.post.exposure)};function t(t){return new i({uniforms:e,vertexShader:g,fragmentShader:t,depthTest:!1,depthWrite:!1})}K=t(v),G=t(_),W=new N(new h(2,2),K),W.frustumCulled=!1}}catch(e){throw oe(),e}b?.();function _e(n,i){let a=e(D,n,i,r?`estate`:`court`);!r&&he.target.width!==a.shadow&&(R=!1,Z.texel.value.setScalar(1/a.shadow)),t(a,O),S.aspect=n/i,S.updateProjectionMatrix()}function ve(){if(R)return;let e=x.children.filter(e=>e.visible&&!me.includes(e));e.forEach(e=>e.visible=!1),x.overrideMaterial=ie;try{n.setRenderTarget(he.target),n.render(x,Y),R=!0}finally{x.overrideMaterial=null,e.forEach(e=>e.visible=!0)}}function ye(e,t=.41,n=.81,r=0){Z.uTime.value=e,Z.uBlue.value=r,J.update(e,t,n,I),ve()}function be(e,t){n.setRenderTarget(t),n.render(x,e)}function xe(e,t){W.material=e,n.setRenderTarget(t),n.render(W,ae)}function Se(e,t){ye(t,.48,.97),be(e,X.target)}function Ce(e,t,n,r){ye(e,t,n,r),U.node.visible=!1,j&&(j.node.visible=!1);let i=te?j:U;S.updateMatrixWorld(),Z.realPool.value=!1,Z.poolMap.value=null,w.copy(S),w.position.y=2*d.geometry.water-S.position.y;let a=S.getWorldDirection(Pe());a.y*=-1,w.lookAt(a.add(w.position)),w.updateMatrixWorld();let o=new m(Pe(0,1,0),-d.geometry.water).applyMatrix4(w.matrixWorldInverse),s=new C(...o.normal.toArray(),o.constant),c=new C(Math.sign(s.x),Math.sign(s.y),1,1).applyMatrix4(w.projectionMatrixInverse);s.multiplyScalar(2/s.dot(c));let l=w.projectionMatrix.elements;l[2]=s.x,l[6]=s.y,l[10]=s.z+1,l[14]=s.w,w.projectionMatrixInverse.copy(w.projectionMatrix).invert(),Z.mirrorVP.value.multiplyMatrices(w.projectionMatrix,w.matrixWorldInverse),ce.pools.visible=!1,be(w,H.target),ce.pools.visible=!0,Z.realPool.value=!0,Z.poolMap.value=H.target.texture,i.align(S,!0)&&(Z.realPool.value=!1,be(i.camera,X.target),Z.realPool.value=!0,i.show(X.target.texture)),be(S,B.target),xe(G,V.target),xe(K,null)}function Q(e=`V1`,t=2.2){let r=e===`V2-blueprint`,[i,a,o,s,c]=Array.isArray(e)?e:Ie[r?`V2`:e];return S.fov=o,S.position.fromArray(i),S.lookAt(...a),S.updateProjectionMatrix(),n.info.reset(),Ce(t,s??(e===`V2`||r?.565:.48),c??(e===`V2`||r?1.18:.97),+r),{eye:i,look:a,fov:o,time:t,gate:U.node.visible,pairedEye:U.node.visible?U.camera.position.toArray():null,objects:x.children.length,slots:we(),calls:n.info.render.calls,triangles:n.info.render.triangles}}let we=()=>T.map(e=>e.entry());return{primeShadow:ve,targets:O,eye:S,sc:x,optics:q,spirit:J.spirit,pose(e,t){te=e,I=t},through:Se,texture:X.target.texture,render:Ce,inspect:Q,ledger:we,resize:_e,dispose:oe}}async function Re(e,t={}){return{entrance:Fe,realm:await Le(e,{...t,preview:!0})}}export{le as a,ae as c,ue as i,Re as n,ie as o,Fe as r,oe as s,Le as t};