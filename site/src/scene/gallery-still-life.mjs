import { BoxGeometry, CanvasTexture, CatmullRomCurve3, CylinderGeometry, DoubleSide,
  BufferGeometry, Float32BufferAttribute, Group, LatheGeometry, Mesh, MeshBasicMaterial, MeshPhysicalMaterial,
  MeshStandardMaterial, PlaneGeometry, Shape, ShapeGeometry, SphereGeometry, SRGBColorSpace,
  TorusGeometry, TubeGeometry, Vector2, Vector3 } from 'three';
import { brassSurface, walnutSurface } from './gallery-surfaces.mjs';

const stock=(color,roughness=.82)=>new MeshStandardMaterial({color,roughness});
function put(parent,geometry,material,x,y,z) {
  const part=new Mesh(geometry,material);
  part.position.set(x,y,z); part.castShadow=part.receiveShadow=true;
  parent.add(part);
  return part;
}
function assembly(parent,x,y,z,angle=0) {
  const group=new Group();
  group.position.set(x,y,z); group.rotation.y=angle; parent.add(group);
  return group;
}
function rod(parent,a,b,r,material,tip=r,segments=16) {
  const axis=new Vector3(...b).sub(new Vector3(...a));
  const mid=new Vector3(...a).addScaledVector(axis,.5);
  const item=put(parent,new CylinderGeometry(tip,r,axis.length(),segments),material,...mid.toArray());
  item.quaternion.setFromUnitVectors(new Vector3(0,1,0),axis.normalize());
  return item;
}
function ring(parent,r,thickness,mat,x,y,z) {
  const rim=put(parent,new TorusGeometry(r,thickness,8,64),mat,x,y,z);
  rim.rotation.x=Math.PI/2;
  return rim;
}
function leaf(parent,length,width,material,x,y,z,angle) {
  const shape=new Shape();
  shape.moveTo(0,0); shape.bezierCurveTo(-width*.74,length*.18,-width*.64,length*.86,0,length);
  shape.bezierCurveTo(width*.70,length*.86,width*.69,length*.15,0,0);
  const geo=new ShapeGeometry(shape,9); geo.rotateX(-Math.PI/2);
  const pos=geo.attributes.position;
  for(let i=0;i<pos.count;i++) pos.setY(i,-pos.getZ(i)*.19+Math.sin(-pos.getZ(i)/length*Math.PI)*.009);
  geo.computeVertexNormals();
  const item=put(parent,geo,material,x,y,z);
  item.rotation.y=angle;
  return item;
}

function paper(parent,w,d,color,x,y,z,tilt,mode) {
  const c=document.createElement('canvas'); c.width=384; c.height=256;
  const ctx=c.getContext('2d'); ctx.fillStyle=color; ctx.fillRect(0,0,384,256);
  for(let i=0;i<760;i++) {
    ctx.fillStyle=i%3?'#66574210':'#ffffff30';
    ctx.fillRect((i*137.37)%384,(i*73.81)%256,1+i%4,1);
  }
  ctx.strokeStyle='#51493857'; ctx.lineWidth=1;
  if(mode==='ticket') {
    ctx.strokeRect(12,12,360,232); ctx.strokeRect(17,17,350,222);
    for(const r of [42,38,29]) {ctx.beginPath();ctx.arc(286,135,r,0,Math.PI*2);ctx.stroke();}
    for(let i=0;i<5;i++) {
      ctx.beginPath();ctx.moveTo(169,128+i*6);ctx.bezierCurveTo(224,100+i*6,256,149+i*6,321,120+i*6);ctx.stroke();
    }
    for(let i=0;i<26;i++) ctx.fillRect(48+i*3,132,1+(i%2),43);
  } else {
    for(let i=0;i<6;i++){
      ctx.beginPath();ctx.moveTo(34,59+i*24);ctx.lineTo(278+(i%3)*17,59+i*24);ctx.stroke();
    }
    ctx.beginPath();ctx.moveTo(45,195);ctx.lineTo(93,98);ctx.lineTo(201,156);ctx.lineTo(290,74);ctx.stroke();
  }
  const map=new CanvasTexture(c);map.colorSpace=SRGBColorSpace;
  const mat=new MeshStandardMaterial({map,roughness:.94,side:DoubleSide,
    transparent:mode==='vellum',opacity:mode==='vellum'?.68:1});
  const geo=new PlaneGeometry(w,d,8,8);geo.rotateX(-Math.PI/2);
  const pos=geo.attributes.position;
  for(let i=0;i<pos.count;i++){
    const u=pos.getX(i)/w+.5,v=pos.getZ(i)/d+.5;
    pos.setY(i,.009*(u*v)**3+.0012*Math.sin(9*u+v));
  }
  geo.computeVertexNormals();
  const sheet=put(parent,geo,mat,x,y,z);sheet.rotation.y=tilt;
  return sheet;
}

export function mountEphemera(group,w,d,height) {
  const x=w/2-.20,z=d/2-.135;
  paper(group,.275,.142,'#dedfd3',-x,height+.0015,-z,-.13,'vellum');
  paper(group,.244,.118,'#c2ab89',x-.015,height+.002,z-.008,.095,'ticket');
  const wax=stock('#803f34',.49);
  const seal=put(group,new CylinderGeometry(.023,.025,.006,15),wax,x+.08,height+.006,z+.027);
  seal.scale.x=1.12;
  ring(group,.016,.0015,wax,x+.08,height+.010,z+.027);
  const tape=stock('#e8dfc7'); tape.transparent=true; tape.opacity=.78; tape.side=DoubleSide;
  for(const [sx,sz,a] of [[-x-.106,-z+.045,-.56],[x-.106,z-.042,-.43]]) {
    const shape=new Shape();shape.moveTo(-.041,-.011);
    shape.lineTo(.041,-.011);
    for(let i=1;i<=7;i++)shape.lineTo(.041+(i%2)*.0025,-.011+i*.0032);
    shape.lineTo(-.041,.011);
    for(let i=1;i<=7;i++)shape.lineTo(-.041-(i%2)*.0025,.011-i*.0032);
    const geo=new ShapeGeometry(shape);geo.rotateX(-Math.PI/2);
    put(group,geo,tape,sx,height+.004,sz).rotation.y=a;
  }
}

// A defocused branch silhouette on the linen. The two passes represent the
// nearby leaves and the broader penumbra from a second, higher spray.
function leafProjection(scene) {
  const c=document.createElement('canvas');c.width=768;c.height=384;
  const ctx=c.getContext('2d');
  const leaf=(x,y,length,width,angle)=>{
    ctx.save();ctx.translate(x,y);ctx.rotate(angle);
    ctx.beginPath();ctx.ellipse(0,0,length,width,0,0,Math.PI*2);ctx.fill();
    ctx.restore();
  };
  for(const [dx,dy,blur,opacity] of [[0,0,6,.60],[-74,24,13,.30]]) {
    ctx.save();ctx.translate(dx,dy);
    ctx.filter='blur('+blur+'px)';
    ctx.fillStyle='rgba(48,57,47,'+opacity+')';
    ctx.strokeStyle=ctx.fillStyle;ctx.lineWidth=3;
    ctx.beginPath();ctx.moveTo(819,9);ctx.bezierCurveTo(623,23,525,179,244,233);ctx.stroke();
    for(const [x,y,l,w,angle] of [[658,57,42,16,-.97],[610,104,45,17,.53],
      [566,118,36,16,-1.19],[509,161,42,18,.61],[461,161,32,14,-1.25],
      [400,203,36,17,.64],[351,209,30,12,-1.04],[291,226,26,11,-.61]]) leaf(x,y,l,w,angle);
    ctx.restore();
  }
  // The shadow plane ends inside the frame; feather its crop into the linen.
  ctx.globalCompositeOperation='destination-in';
  const fade=ctx.createLinearGradient(0,0,c.width,0);
  fade.addColorStop(0,'transparent');fade.addColorStop(.16,'black');
  fade.addColorStop(.88,'black');fade.addColorStop(1,'transparent');
  ctx.fillStyle=fade;ctx.fillRect(0,0,c.width,c.height);
  const fadeY=ctx.createLinearGradient(0,0,0,c.height);
  fadeY.addColorStop(0,'transparent');fadeY.addColorStop(.20,'black');fadeY.addColorStop(1,'black');
  ctx.fillStyle=fadeY;ctx.fillRect(0,0,c.width,c.height);
  const texture=new CanvasTexture(c);texture.colorSpace=SRGBColorSpace;
  const mat=new MeshBasicMaterial({map:texture,color:'#4f5145',transparent:true,depthWrite:false,toneMapped:false});
  const geo=new PlaneGeometry(.78,.39);geo.rotateX(-Math.PI/2);
  const shadow=put(scene,geo,mat,.49,.0497,-.263);
  shadow.castShadow=shadow.receiveShadow=false;
  return shadow;
}

export function createWorkbench(scene) {
  const dapple=leafProjection(scene);
  const desk=assembly(scene,0,-.034,0);
  const wood=walnutSurface(8), brass=brassSurface();
  const top=new PlaneGeometry(9,6);top.rotateX(-Math.PI/2);
  put(desk,top,wood,0,0,0);
  const lamp=assembly(desk,-1.04,0,-.58);
  const profile=[[0,0],[.121,0],[.132,.009],[.131,.018],[.107,.028],[.076,.034],
    [.039,.038],[.027,.058],[.017,.063],[.015,.296],[.030,.308],[0,.315]];
  put(lamp,new LatheGeometry(profile.map(([x,y])=>new Vector2(x,y)),56),brass,0,0,0);
  const shade=stock('#c7b28c',.63);shade.side=DoubleSide;shade.flatShading=true;
  const points=[],indices=[];
  for(let i=0;i<=96;i++){
    const a=i*Math.PI/48, pleat=i%2?.94:1;
    for(const [radius,y] of [[.178,.226],[.09,.402]])points.push(Math.cos(a)*radius*pleat,y,Math.sin(a)*radius*pleat);
    if(i){const n=2*i;indices.push(n-2,n-1,n,n,n-1,n+1);}
  }
  const silk=new BufferGeometry();silk.setAttribute('position',new Float32BufferAttribute(points,3));silk.setIndex(indices);silk.computeVertexNormals();
  put(lamp,silk,shade,0,0,0);
  for(const [r,y] of [[.175,.226],[.089,.402]])ring(lamp,r,.003,brass,0,y,0);
  put(lamp,new SphereGeometry(.029,16,12),shade,0,.298,0);

  const box=assembly(desk,-.74,.001,-.61,-.18);
  put(box,new BoxGeometry(.152,.008,.100),brass,0,.004,0);
  for(const s of [-1,1]){
    put(box,new BoxGeometry(.153,.027,.004),brass,0,.015,s*.049);
    put(box,new BoxGeometry(.004,.027,.10),brass,s*.075,.015,0);
  }
  const lid=put(box,new BoxGeometry(.153,.005,.098),brass,0,.047,-.082);
  lid.rotation.x=.88;
  const red=stock('#903f36',.36);
  for(let i=0;i<5;i++){
    const p=assembly(box,-.05+.027*i,.014,(i%2-.5)*.041,.6*i);
    p.rotation.z=.70+Math.sin(i);
    rod(p,[0,-.009,0],[0,.014,0],.0021,brass);
    put(p,new CylinderGeometry(.009,.006,.009,16),i%2?brass:red,0,.013,0);
  }

  const twig=assembly(desk,1.17,.012,-.50,-.09);
  const stem=stock('#756c51');
  const leaves=['#77826c','#89927b','#627563'].map(c=>stock(c));
  leaves.forEach(m=>{m.side=DoubleSide;});
  const path=new CatmullRomCurve3([[0,.005,0],[-.13,.019,-.057],[-.27,.038,-.126],[-.46,.055,-.14]].map(v=>new Vector3(...v)));
  put(twig,new TubeGeometry(path,18,.0038,7),stem,0,0,0);
  for(let i=1;i<9;i++){
    const p=path.getPoint(i/9), s=i%2?1:-1;
    const a=s>0?2.59:.28, len=.076+.034*Math.sin(i*1.15)**2;
    const blade=leaf(twig,len,.051,leaves[i%3],p.x,p.y,p.z,a+(i%3)*.15);
    const vein=rod(twig,[p.x,p.y+.001,p.z],[p.x-.65*len*Math.sin(blade.rotation.y),p.y+.017,p.z-.65*len*Math.cos(blade.rotation.y)],.00085,stem,.0003);
    vein.castShadow=false;
  }
  const ruler=assembly(desk,.98,.003,-.095,.24);
  put(ruler,new BoxGeometry(.054,.007,.42),brass,0,.004,0);
  const markings=document.createElement('canvas');markings.width=96;markings.height=560;
  const ink=markings.getContext('2d');
  ink.fillStyle='#716448';
  for(let i=0;i<=40;i++)ink.fillRect(2,12+i*13,i%5===0?42:20,2);
  const ruleMap=new CanvasTexture(markings);ruleMap.colorSpace=SRGBColorSpace;
  const ruleFace=new PlaneGeometry(.054,.42);ruleFace.rotateX(-Math.PI/2);
  put(ruler,ruleFace,new MeshStandardMaterial({map:ruleMap,transparent:true,depthWrite:false}),0,.0081,0);

  const glass=assembly(desk,-1.044,.016,.365,-.67);
  ring(glass,.096,.006,brass,0,.007,0);
  const lens=new MeshPhysicalMaterial({color:'#bbd0ca',transparent:true,opacity:.19,roughness:.12,clearcoat:1});
  const opt=put(glass,new SphereGeometry(1,36,10),lens,0,.008,0);opt.scale.set(.093,.008,.093);opt.castShadow=false;
  rod(glass,[0,.008,.094],[0,.008,.147],.012,brass);
  rod(glass,[0,.008,.145],[0,.008,.29],.016,wood,.013);
  paper(desk,.23,.15,'#bfaa86',1.07,.003,.385,.28,'memo');
  const pencil=assembly(desk,.99,.011,.235,.65);
  rod(pencil,[0,0,-.17],[0,0,.13],.009,wood,.009,6);
  rod(pencil,[0,0,.13],[0,0,.161],.009,stock('#c7aa80'),.0023,6);
  rod(pencil,[0,0,.161],[0,0,.171],.0023,stock('#333530'),0,8);
  return (strength,daylight)=>{
    shade.emissive.set('#edb879'); shade.emissiveIntensity=strength*.34;
    dapple.visible=daylight>.001;
    dapple.material.opacity=.22*daylight;
  };
}
