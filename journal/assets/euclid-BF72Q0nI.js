import{Bn as e}from"./three-core-Bd96EUuT.js";var t=Object.freeze({geometry:{span:23,radius:2.72,level:6.4,water:-.095},material:{sun:[-.66,.63,.4],stone:`#ece4ce`,brass:`#cb9340`,teal:`#247888`},sky:{top:`#3279b2`,haze:`#ffe0af`},post:{exposure:.74,glow:.16}}),n=`
 uniform float uBlue,uTime;
 uniform vec3 sun;
 float hash(vec2 p){vec3 v=fract(p.xyx*vec3(.1031,.11369,.13787));v+=dot(v,v.yzx+19.19);return fract((v.x+v.y)*v.z);}
 float noise(vec2 p){
  vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
 }
 float grid(vec2 p,float w){
  vec2 q=abs(fract(p+.5)-.5)/max(fwidth(p),vec2(.00001));
  return 1.-smoothstep(w,w+1.,min(q.x,q.y));
 }
`,r=`
 varying vec3 P,N,C;
 void main(){
  vec4 w=modelMatrix*vec4(position,1.);
  P=w.xyz;N=normalize(mat3(modelMatrix)*normal);C=color;
  gl_Position=projectionMatrix*viewMatrix*w;
 }`;function i(t){return{stone:new e({uniforms:t,side:2,vertexColors:!0,vertexShader:r,fragmentShader:n+`
 varying vec3 P,N,C;
 uniform mat4 sunMatrix;
 uniform sampler2D sunDepth;
 uniform vec2 texel;
 float shade(vec3 at){
  vec3 s=(sunMatrix*vec4(at,1.)).xyz*.5+.5;
  if(any(greaterThan(abs(s-.5),vec3(.494))))return 1.;
  float v=0.;
  for(int i=0;i<12;i++){
   float a=float(i)*2.39996;
   v+=step(s.z-.00023,textureLod(sunDepth,s.xy+texel*vec2(cos(a),sin(a))*sqrt(float(i)+.5)*.47,0.).x);
  }
  return v/12.;
 }
 void main(){
  vec3 n=normalize(N),eye=normalize(cameraPosition-P);if(dot(n,eye)<0.)n=-n;
  float direct=max(0.,dot(n,sun));
  float key=shade(P+n*.016);
  vec3 ax=abs(n);
  vec2 uv=ax.y>max(ax.z,ax.x)?P.xz:ax.x>ax.z?P.zy:P.xy;
  float chip=noise(uv*22.)-.5, pores=hash(floor(uv*330.))-.5;
  float grit=(chip*.064+pores*.083)*(1.-smoothstep(.003,.027,length(fwidth(uv))));
  float vein=noise(uv*vec2(.58,4.5)+noise(uv*2.)*.65);
  float metal=step(C.b*2.8+.013,C.r);
  vec3 albedo=C*(.97+grit+.038*vein);
  float h=clamp(P.y,0.,1.);
  float ao=1.-.25*exp(-max(0.,P.y)*3.5)*(1.-abs(n.y));
  vec3 skyLight=mix(vec3(.25,.155,.09),vec3(.21,.36,.58),n.y*.5+.5);
  vec3 c=albedo*(skyLight*ao+key*direct*vec3(1.93,1.57,1.14));
  c+=vec3(.07,.15,.17)*(1.-h)*(1.-max(0.,n.y))*albedo;
  c+=metal*vec3(1.,.72,.31)*(.26+3.1*pow(max(0.,dot(eye,reflect(-sun,n))),15.));
  c+=pow(1.-max(0.,dot(n,eye)),4.)*vec3(.10,.125,.14);
  float caustic=(1.-smoothstep(2.,7.6,P.y))*(1.-smoothstep(8.,13.,max(abs(P.x),abs(P.z))))*(1.-.83*abs(n.y));
  if(caustic>.01){
   vec2 s=(P.xz+P.y*vec2(.58,.74))*3.7;
   vec2 k=s+.75*sin(s.yx*1.38+uTime*.6)+.45*cos(1.85*s.yx-uTime*.56);
   float f=abs(cos(k.x)+cos(k.y)+sin(.81*k.x+.62*k.y+.4*uTime)*.58);
   c+=vec3(.17,.46,.51)*caustic*(.37+.63*(1.-direct*key))*(.42*exp(-4.*f)+.61*exp(-17.*f));
  }
  float r=length(P.xz);
  if(n.y>.95&&abs(P.y)<.016&&r>2.73){
   float cut=grid(uv/vec2(1.5,2.),.06);
   c*=1.-.18*cut;
  }
  float d=length(cameraPosition-P);
  float fog=1.-exp(-.008*max(0.,d-18.)-.014*max(0.,d-32.));
  c=mix(c,vec3(.48,.70,.97),fog);
  float ink=grid(uv,.54)*.42+grid(uv*4.,.07)*.12;
  float contour=1.-smoothstep(.0,.011+fwidth(P.y),abs(fract(P.y*2.+.5)-.5));
  vec3 blue=vec3(.008,.031,.092)*(1.+direct*key+max(n.y,0.)*.58)
    +vec3(.074,.27,.54)*ink+vec3(.22,.51,.64)*contour*(1.-abs(n.y));
  blue+=metal*vec3(1.5,.84,.24)+.28*pow(1.-max(dot(n,eye),0.),5.);
  gl_FragColor=vec4(mix(c,mix(blue,vec3(.02,.094,.17),fog),uBlue),1.);
 }`}),sky:new e({uniforms:t,side:1,depthWrite:!1,vertexShader:`
 varying vec3 ray;
 void main(){ray=position;vec4 p=projectionMatrix*viewMatrix*vec4(cameraPosition+position,1.);gl_Position=p.xyww;}`,fragmentShader:n+`
 varying vec3 ray;
 void main(){
  vec3 d=normalize(ray);
  float a=smoothstep(-.17,.55,d.y);
  vec3 c=mix(vec3(1.75,1.30,.83),vec3(.048,.26,.73),pow(a,.35));
  c=mix(c,vec3(.016,.154,.49),smoothstep(.32,.93,d.y));
  vec2 p=d.xz/max(.07,d.y+.08)*1.9;
  float cirrus=noise(p)+.37*noise(p*2.58)+.17*noise(p*6.2)+.08*noise(p*19.);
  c+=smoothstep(.92,1.24,cirrus)*smoothstep(.02,.18,d.y)*vec3(.96,.82,.65);
  c+=vec3(1.,.75,.38)*pow(max(0.,dot(sun,d)),13.);
  float stars=step(.997,hash(floor(d.xy*230.)));
  gl_FragColor=vec4(mix(c,vec3(.002,.011,.061)+.033*(1.-a)+stars*.58,uBlue),1.);
 }`}),water:new e({uniforms:t,side:2,vertexShader:`
 varying vec3 wp;void main(){wp=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,fragmentShader:n+`
 varying vec3 wp;uniform mat4 mirrorVP;uniform sampler2D poolMap;uniform bool realPool;
 void main(){
  vec4 q=mirrorVP*vec4(wp,1.);
  vec2 p=wp.xz;
  float wave=noise(p*vec2(4.,19.)+vec2(0.,uTime*.37))-.5;
  vec3 v=normalize(cameraPosition-wp);
  vec3 c=mix(vec3(.014,.22,.29),vec3(.08,.64,.71),noise(p*.93));
  vec2 uv=q.xy/q.w*.5+.5+vec2(.003,.011)*wave;
  if(realPool)c=mix(c,texture2D(poolMap,clamp(uv,.001,.999)).rgb,.42+.45*pow(1.-abs(v.y),2.));
  if(!realPool){
   float a=clamp(abs(v.y)+wave*.06,.0,1.);
   vec3 daylight=mix(vec3(1.55,1.18,.79),vec3(.044,.35,.72),smoothstep(.05,.74,a));
   float ripple=noise(p*vec2(2.,12.)+uTime*.25);
   c=mix(c,daylight,.28+.5*pow(1.-a,3.))+vec3(.64,.55,.34)*smoothstep(.77,.997,ripple);
  }
  c+=(realPool?.10:.035)*wave;
  gl_FragColor=vec4(mix(c,vec3(.01,.085,.16)+grid(p,.3)*vec3(.12,.36,.48),uBlue),1.);
 }`})}}var a=`varying vec2 v; void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`,o=`uniform sampler2D film;varying vec2 v;
 void main(){
  vec2 px=1./vec2(textureSize(film,0));vec3 s=vec3(0.);
  for(int i=0;i<16;i++){
   vec2 xy=vec2(i%4,i/4)-1.5;
   s+=clamp(texture2D(film,v+px*xy).rgb-1.72,0.,6.);
  }
  gl_FragColor=vec4(s*.0625,1.);
 }`,s=`
 varying vec2 v;uniform sampler2D film,glow,depth;uniform float uBlue,exposure,bloom;
 float z(vec2 p){return .045/(1.-texture2D(depth,p).x*(1.-.045/550.));}
 vec3 tonemap(vec3 x){return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);}
 void main(){
  vec2 px=1./vec2(textureSize(film,0));
  vec3 c=texture2D(film,v).rgb,shine=vec3(0.);
  float d=z(v),edge=0.,ao=0.;
  for(int i=0;i<20;i++){
   float a=float(i)*2.4;
   vec2 dir=vec2(cos(a),sin(a))*px;
   shine+=texture2D(glow,v+dir*(1.+float(i)*1.48)).rgb;
   float r=clamp(132./d,3.,35.)*(.10+.9*float(i)/20.);
   float h=d-z(v+dir*r),j=d-z(v-dir*r);
   ao+=smoothstep(.006,.064,max(h,j))*smoothstep(.005,.10,h+j)*exp(-3.6*max(0.,max(h,j)));
   if(i<5)edge=max(edge,abs(z(v+dir*1.15)-d)/d);
  }
  c*=exp(-.072*ao);
  c+=shine*bloom*.05;
  c=mix(c,vec3(1.7,1.61,1.16),smoothstep(.014,.07,edge)*uBlue*.94);
  c*=1.-.36*dot(v-.5,v-.5);
  gl_FragColor=vec4(pow(tonemap(max(c,0.)*exposure),vec3(.45455)),1.);
 }`;export{t as euclid,o as glowFS,s as outputFS,a as screenVS,i as surfaces};