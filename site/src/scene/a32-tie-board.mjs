import {
  BoxGeometry, BufferGeometry, CanvasTexture, CatmullRomCurve3, Color, CubicBezierCurve3, CylinderGeometry, DoubleSide, Float32BufferAttribute,
  ExtrudeGeometry, Group, Mesh, Shape, MeshStandardMaterial, TorusGeometry, TubeGeometry, RepeatWrapping, SRGBColorSpace, Vector3,
} from 'three';
import { buildPinboard, cardPose, corkSurface, cottonCard, printTexture, stockThickness, turnedPin } from './map-craft.mjs';

const palette={paper:'#e7d9b9',ink:'#29352e',blue:'#78929d',brass:'#b89969'};
const standard=(color,roughness=.83,metalness=0)=>new MeshStandardMaterial({color,roughness,metalness});
const up=new Vector3(0,1,0);
export function closestTie(ray, surfaces, hooks){
  return hooks.get(ray.intersectObjects(surfaces,false)[0]?.object) ?? null;
}

export function layoutFor(compact){
  return compact
    ? [[-.51,-.24],[.45,-.24],[.48,.25],[-.46,.28]]
    : [[-.67,.08],[-.24,-.19],[.23,.15],[.66,-.10]];
}

export function tieCamera(aspect, compact, active=false){
  const distance=Math.max(compact ? 1.23 : 1.21,(compact ? 1.60 : 1.69)/aspect);
  return { eye:[.14*distance,(active?1.05:1.18)*distance,(active?.92:1.17)*distance], at:[0,.08,0], fov:compact?42:35 };
}

function mesh(parent,geometry,material,x,y,z,shadow=true){
  const item=new Mesh(geometry,material);
  item.position.set(x,y,z);
  item.castShadow=shadow;
  item.receiveShadow=true;
  parent.add(item);
  return item;
}

function plate(parent,w,h,d,material,x,y,z,shadow=true){
  return mesh(parent,new BoxGeometry(w,h,d),material,x,y,z,shadow);
}

function paintTexture(width,height,draw){
  const canvas=document.createElement('canvas');
  canvas.width=width;canvas.height=height;
  draw(canvas.getContext('2d'),width,height);
  return new CanvasTexture(canvas);
}

function weave(){
  const texture=paintTexture(64,256,(ctx,w,h)=>{
    ctx.fillStyle='#999';ctx.fillRect(0,0,w,h);
    for(let y=0;y<h;y+=4)for(let x=0;x<w;x+=4){
      ctx.fillStyle=(x+y)%8?'#a5a5a5':'#797979';
      ctx.fillRect(x,y,3,2);
      ctx.fillStyle=(x+y)%8?'#606060':'#8c8c8c';
      ctx.fillRect(x+3,y,1,4);
    }
    ctx.fillStyle='#b7b7b7';
    for(let y=0;y<h;y+=9){
      ctx.fillRect(4,y,3,5);ctx.fillRect(w-7,y,3,5);
    }
  });
  texture.wrapT=RepeatWrapping;
  texture.repeat.y=2;
  return texture;
}

export function createBandMaterials(){
  const fibers=weave();
  return {
    cloth:new MeshStandardMaterial({color:palette.blue,roughness:.92,metalness:0,map:fibers,bumpMap:fibers,bumpScale:.0019,side:DoubleSide}),
    metal:new MeshStandardMaterial({color:'#bfa273',roughness:.43,metalness:.45,side:DoubleSide}),
    paper:new MeshStandardMaterial({color:'#c7b58c',roughness:.74,metalness:.12,side:DoubleSide}),
  };
}

export function bandCurve(a,b,lift=.10,bend=.12){
  const spread=b.clone().sub(a);
  const side=new Vector3().crossVectors(spread,up).normalize().multiplyScalar(bend);
  const c=a.clone().addScaledVector(spread,.31).add(side);
  const d=a.clone().addScaledVector(spread,.69).add(side);
  c.y+=lift; d.y+=lift;
  return new CubicBezierCurve3(a,c,d,b);
}

// The top, bottom, walls, and end caps use the same spine and UV distances.
export function solidBand(curve,width,thickness=.016,steps=42){
  const positions=[],uv=[],indices=[];
  for(let i=0;i<=steps;i++){
    const t=i/steps;
    const center=curve.getPoint(t);
    const sideways=new Vector3().crossVectors(curve.getTangent(t),up).normalize();
    for(const [x,y] of [[-1,1],[1,1],[1,-1],[-1,-1]]){
      const vertex=center.clone().addScaledVector(sideways,x*width/2).addScaledVector(up,y*thickness/2);
      positions.push(...vertex.toArray());uv.push((x+1)/2,t);
    }
    if(i)for(let j=0;j<4;j++){
      const current=i*4+j, next=i*4+(j+1)%4;
      indices.push(current-4,current,next,next,next-4,current-4);
    }
  }
  const cap=steps*4;
  indices.push(0,1,2,0,2,3,cap,cap+2,cap+1,cap,cap+3,cap+2);
  const g=new BufferGeometry();
  g.setAttribute('position',new Float32BufferAttribute(positions,3));
  g.setAttribute('uv',new Float32BufferAttribute(uv,2));
  g.setIndex(indices);g.computeVertexNormals();
  return g;
}

function caption(title,detail,index,maxAniso) {
  const labels=['01 · ARCHIVE','02 · PERSON','03 · EVENT','04 · STORY'];
  return printTexture(1024,640,(ctx,w,h)=>{
    ctx.strokeStyle='#918a766e';ctx.lineWidth=1;
    ctx.strokeRect(20.5,20.5,w-41,h-41);ctx.strokeRect(29.5,29.5,w-59,h-59);
    ctx.fillStyle='#575548';ctx.font='42px Consolas, monospace';
    ctx.fillText(labels[index],70,118);
    ctx.fillRect(70,147,w-140,1);
    ctx.fillStyle='#242822';
    ctx.font='600 '+(index===2?'96':'136')+'px "Songti SC","SimSun","Noto Serif CJK SC",serif';
    ctx.fillText(title,69,354,w-135);
    ctx.fillStyle='#605d51';ctx.font='48px "SimSun",serif';
    ctx.fillText(detail,73,474,w-170);
    ctx.fillStyle=index%2?'#4d6658':'#97534b';
    ctx.fillRect(72,516,62,3);
    ctx.strokeStyle=ctx.fillStyle;ctx.lineWidth=3;
    ctx.strokeRect(w-111,h-107,31,34);
    ctx.fillRect(w-105,h-100,3,18);ctx.fillRect(w-96,h-95,10,3);
  },maxAniso);
}

function drawMount(parent,at,metal,bolt,size=.068,washer){
  plate(parent,size,.036,.060,metal,at.x,at.y-.019,at.z);
  if(washer)mesh(parent,new CylinderGeometry(.021,.022,.004,20),washer,at.x,at.y+.009,at.z);
  mesh(parent,new CylinderGeometry(washer?.013:.017,.017,.009,washer?20:12),bolt,at.x,at.y+.013,at.z);
}

const yarnTypes = {
  public_exchange: { color:'#9e3b33', radius:.0042 },
  person_event: { color:'#c8b89d', radius:.0036 },
  event_story: { color:'#3d6356', radius:.0028 },
};

function spunCotton(bump, repeat, maxAniso) {
  const texture=paintTexture(128,128,(ctx,w,h)=>{
    const pixels=ctx.createImageData(w,h);
    for(let y=0;y<h;y++) for(let x=0;x<w;x++) {
      const twist=2*Math.PI*(x/w+3*y/h);
      const strand=.5+.5*Math.cos(twist);
      const fiber=Math.sin(8*twist+2*Math.sin(2*Math.PI*y/h));
      const gray=bump ? 152+82*strand+11*fiber : 208+39*strand+7*fiber;
      const i=4*(y*w+x);
      pixels.data.set([gray,gray,gray,255],i);
    }
    ctx.putImageData(pixels,0,0);
  });
  texture.wrapS=texture.wrapT=RepeatWrapping;
  texture.repeat.x=repeat;
  texture.anisotropy=maxAniso;
  if(!bump) texture.colorSpace=SRGBColorSpace;
  return texture;
}

// +Z points down the displayed pinboard. +Y is relief away from the paper.
// Solve the catenary parameter for the prescribed midpoint drop.
function hangingSpine(start,end,radius,papers) {
  const span=Math.hypot(end.x-start.x,end.z-start.z);
  const sag=Math.min(.055,.014+.085*span);
  let lo=.01, hi=30;
  for(let k=0;k<30;k++) {
    const a=(lo+hi)/2;
    if(a*(Math.cosh(span/(2*a))-1)>sag) lo=a;
    else hi=a;
  }
  const a=(lo+hi)/2, rim=Math.cosh(span/(2*a));
  const points=Array.from({length:19},(_,i)=>{
    const t=i/18, drop=a*(rim-Math.cosh(span*(t-.5)/a));
    const v=start.clone().lerp(end,t);
    v.z+=drop;
    // The neck is 10 mm above the stock. Let the free span settle
    // towards its surface, preserving a 3.5 mm gap beneath the yarn.
    v.y+=(corkSurface+radius+.0035-v.y)*Math.sin(Math.PI*t);
    for(const {holder,width,depth} of papers) {
      const local=holder.worldToLocal(v.clone());
      const along=Math.max(0,Math.min(1,(local.z+.025)/depth+.5));
      const curl=.0045*along**3;
      const outside=Math.max(0,Math.abs(local.x)-width/2,Math.abs(local.z)-depth/2);
      // Support near the curled edge. Fade over two spine intervals so
      // the interpolated tube keeps its clearance as it crosses the edge.
      const weight=1-Math.min(1,Math.max(0,outside-.025)/.055);
      const floor=holder.position.y+stockThickness+curl+radius+.0028;
      v.y+=Math.max(0,floor-v.y)*weight;
    }
    return v;
  });
  return new CatmullRomCurve3(points);
}

function hangYarn(group,from,to,kind,maxAniso,papers) {
  const {color,radius}=yarnTypes[kind];
  const direction=to.clone().sub(from);
  direction.y=0;
  direction.normalize();
  const loopRadius=.0042+radius*.75;
  const start=from.clone().addScaledVector(direction,loopRadius);
  const end=to.clone().addScaledVector(direction,-loopRadius);
  const curve=hangingSpine(start,end,radius,papers);
  const repeats=Math.round(curve.getLength()/.010);
  const twist=spunCotton(true,repeats,maxAniso);
  const material=new MeshStandardMaterial({
    color, emissive:'#eab374', emissiveIntensity:0, roughness:.92,
    map:spunCotton(false,repeats,maxAniso), bumpMap:twist, roughnessMap:twist,
    bumpScale:.00068, transparent:true,
  });
  const tube=mesh(group,new TubeGeometry(curve,20,radius,7,false),material,0,0,0);
  const shade=new Color(color);
  const muted=shade.clone();
  const gray=.2126*shade.r+.7152*shade.g+.0722*shade.b;
  muted.lerp(new Color(gray,gray,gray),.6);
  const rest=tube.geometry.attributes.position.array.slice();
  const across=new Vector3(-direction.z,0,direction.x);
  const loops=[from,to].map(neck=>{
    const knot=mesh(group,new TorusGeometry(loopRadius,radius*.74,7,18),material,...neck.toArray());
    knot.rotation.x=Math.PI/2;
    return knot;
  });
  // Bounds include the maximum deflection so picking never depends on render order.
  tube.geometry.computeBoundingSphere();
  tube.geometry.boundingSphere.radius+=.003;
  const sample=curve.getPointAt(.5);
  return {tube,loops,rest,across,shade,muted,sample,offset:0,focus:0,fade:0,fromFocus:0,fromFade:0};
}

export function focusYarn(board,id,reduced,related) {
  if(board.focus===id && board.reduced===reduced && board.related===related) return;
  board.related=related;
  board.relatedIds=new Set(related?.split(' '));
  board.focus=id;
  board.reduced=reduced;
  board.started=null;
  board.animating=true;
  for(const yarn of board.yarns.values()) {
    yarn.fromFocus=yarn.focus;
    yarn.fromFade=yarn.fade;
  }
}

export function animateYarn(board,time) {
  if(!board?.animating) return false;
  board.started??=time;
  const t=(time-board.started)/1000;
  const mix=board.reduced ? 1 : Math.min(1,t/.16);
  for(const [id,yarn] of board.yarns) {
    const hovered=id===board.focus;
    const linked=board.relatedIds.has(id);
    const focus=hovered ? 1 : linked ? .18 : 0;
    const fade=board.related ? (linked ? 0 : .52) : Number(!!board.focus&&!hovered);
    yarn.focus=yarn.fromFocus+(focus-yarn.fromFocus)*mix;
    yarn.fade=yarn.fromFade+(fade-yarn.fromFade)*mix;
    const {material,geometry}=yarn.tube;
    material.emissiveIntensity=.42*yarn.focus;
    material.opacity=1-.68*yarn.fade;
    material.color.copy(yarn.shade).lerp(yarn.muted,yarn.fade);
    const offset=hovered&&!board.reduced&&t<.48 ? .003*Math.exp(-6*t)*Math.sin(26*t) : 0;
    if(offset===yarn.offset) continue;
    yarn.offset=offset;
    const pos=geometry.attributes.position;
    for(let ring=0;ring<=20;ring++) {
      const move=ring===20 ? 0 : offset*Math.sin(Math.PI*ring/20);
      for(let j=0;j<=7;j++) {
        const k=(ring*8+j)*3;
        pos.array[k]=yarn.rest[k]+yarn.across.x*move;
        pos.array[k+2]=yarn.rest[k+2]+yarn.across.z*move;
      }
    }
    pos.needsUpdate=true;
  }
  board.animating=!board.reduced && t<(board.focus ? .48 : .16);
  return board.animating;
}

export function createTieBoard(config,compact,low,opts=null){
  const maxAniso = opts?.maxAniso || 4;
  const pbr = low ? null : (opts?.pbr || null);
  const group=new Group(), hooks=new Map(), surfaces=[], yarns=new Map(), samples=new Map();
  const necks=[], papers=[];
  buildPinboard(group,1.79,compact?1.10:.98,pbr,maxAniso);
  const positions=layoutFor(compact);
  const cards=[];
  const tabs=[['我','手记'],[config.person.label,'学习与协作'],[config.event.label,config.event.date],
    [config.story.id.slice('story:'.length),'故事']];
  for(let i=0;i<positions.length;i++){
    const [x,z]=positions[i];
    const id=config.edges[Math.max(0,i-1)].id;
    const width=i===0?(compact?.22:.265):(compact?.305:.346);
    const depth=compact?.175:.200;
    const {offset}=cardPose(config.person.id+':'+i);
    const tilt=[-1.6,1.2,-.8,1.5][i]*Math.PI/180;
    const holder=new Group();
    holder.position.set(x,corkSurface+offset,z + (i===1 || i===3 ? .037 : 0));
    holder.rotation.y=tilt;
    const hinge=new Group();
    hinge.position.z=-depth/2+.017;
    holder.add(hinge);
    group.add(holder);
    const card=cottonCard(width,depth,caption(...tabs[i],i,maxAniso));
    card.position.z=depth/2-.017;
    hinge.add(card);
    cards.push({pivot:hinge,paper:card,group:holder});
    const pin=turnedPin(i<=1,offset+stockThickness+.004);
    const pinX=compact && (i===1 || i===2) ? width/2-.022 : 0;
    pin.position.set(pinX,stockThickness,-depth/2+.017);
    holder.add(pin);
    papers.push({holder,width,depth});
    necks.push(pin.localToWorld(new Vector3(0,.010,0)));
    pin.traverse(object=>{
      if(object.isMesh){surfaces.push(object);hooks.set(object,id);}
    });
    surfaces.push(card);
    hooks.set(card,id);
  }
  for(const [i,edge] of config.edges.entries()){
    const yarn=hangYarn(group,necks[i],necks[i+1],edge.kind,maxAniso,papers);
    for(const part of [yarn.tube,...yarn.loops]) {
      part.castShadow=new URLSearchParams(location.search).get('e3proof')!=='shadow-off';
      hooks.set(part,edge.id);
      surfaces.push(part);
    }
    yarns.set(edge.id,yarn);
    samples.set(edge.id,yarn.sample);
  }
  // Every visible opaque tabletop object participates in nearest-hit occlusion.
  group.traverse(item=> { if(item.isMesh&&!surfaces.includes(item))surfaces.push(item); });
  return {group,hooks,surfaces,yarns,samples,cards};
}

export function createMaterialSample(variant){
  const root=new Group(), metal=standard(palette.brass,.49,.32), bolt=standard('#614d30',.52,.20);
  buildPinboard(root,1.79,1.04);
  const a=new Vector3(-.60,.127,.14), b=new Vector3(.57,.127,-.16);
  const curve=bandCurve(a,b,.20,.21);
  const materials=createBandMaterials();
  const band=mesh(root,solidBand(curve,.134,.022,56),materials[variant],0,0,0);
  for(const [id,material] of Object.entries(materials))if(id!==variant)material.dispose();
  if(variant!=='cloth')materials.cloth.map.dispose();
  for(const at of [a,b]){
    plate(root,.235,.030,.181,standard(palette.paper),at.x,.074,at.z);
    drawMount(root,at,metal,bolt,.099);
  }
  return {root,band,a,b,curve};
}
