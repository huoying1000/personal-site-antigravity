import {
  BoxGeometry, BufferGeometry, CanvasTexture, CubicBezierCurve3, CylinderGeometry, DoubleSide, Float32BufferAttribute,
  ExtrudeGeometry, Group, Mesh, Shape, MeshStandardMaterial, PlaneGeometry, RepeatWrapping, SRGBColorSpace, Vector3,
} from 'three';

const palette={wood:'#584535',mat:'#48554b',edge:'#8b6a4a',paper:'#e7d9b9',ink:'#29352e',blue:'#78929d',brass:'#b89969'};
const standard=(color,roughness=.83,metalness=0)=>new MeshStandardMaterial({color,roughness,metalness});
const bandWidth={public_exchange:.105,person_event:.089,event_story:.073};
const up=new Vector3(0,1,0);
const sampling = {"fabric":{"color":"#8aabb8","roughness":0.94,"bump":0.00048},"hardware":{"pad":"#bb9462","cap":"#806341","washer":"#c4a172","rim":"#a1805d","roughness":0.58,"metalness":0.47}};

function studyFabric() {
  const yarn = paintTexture(128,256,(ctx,w,h)=>{
    ctx.fillStyle='#d9d9d9';
    ctx.fillRect(0,0,w,h);
    for(let x=0;x<w;x+=4) {
      ctx.fillStyle=x%12?'#c7c7c7':'#cecece';
      ctx.fillRect(x,0,1,h);
    }
    for(let y=0;y<h;y+=4) {
      ctx.fillStyle=y%8?'#dedede':'#e2e2e2';
      for(let x=y%8?2:0;x<w;x+=4)ctx.fillRect(x,y,3,1);
    }
    ctx.fillStyle='#b7b7b7';
    for(let y=1;y<h;y+=8)for(const x of [5,w-8])ctx.fillRect(x,y,2,4);
  });
  yarn.wrapT=RepeatWrapping;
  yarn.repeat.y=2;
  return new MeshStandardMaterial({
    color:sampling.fabric.color,map:yarn,bumpMap:yarn,bumpScale:sampling.fabric.bump,
    roughness:sampling.fabric.roughness,metalness:0,side:DoubleSide,
  });
}

function rolledRim(parent,width,depth,material) {
  const bevel=.003, radius=.018, x=width/2-bevel, y=depth/2-bevel;
  const shape=new Shape();
  shape.moveTo(-x+radius,-y);
  shape.lineTo(x-radius,-y);
  shape.quadraticCurveTo(x,-y,x,-y+radius);
  shape.lineTo(x,y-radius);
  shape.quadraticCurveTo(x,y,x-radius,y);
  shape.lineTo(-x+radius,y);
  shape.quadraticCurveTo(-x,y,-x,y-radius);
  shape.lineTo(-x,-y+radius);
  shape.quadraticCurveTo(-x,-y,-x+radius,-y);
  const geometry=new ExtrudeGeometry(shape,{depth:.004,bevelEnabled:true,bevelSize:bevel,
    bevelThickness:bevel,bevelSegments:2,curveSegments:4});
  const rim=mesh(parent,geometry,material,0,.033,0);
  rim.rotation.x=-Math.PI/2;
}

export function closestTie(ray, surfaces, hooks){
  return hooks.get(ray.intersectObjects(surfaces,false)[0]?.object) ?? null;
}

export function layoutFor(compact){
  return compact
    ? [[-.51,-.24],[.45,-.24],[.48,.25],[-.46,.28]]
    : [[-.67,.08],[-.24,-.19],[.23,.15],[.66,-.10]];
}

export function tieCamera(aspect, compact, active=false){
  const distance=Math.max(1,(compact ? 1.43 : 1.69)/aspect);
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

function caption(title,detail,maxAniso=4){
  const tex=paintTexture(832,456,(ctx,w,h)=>{
    ctx.fillStyle='#f3e8ce';ctx.fillRect(0,0,w,h);
    ctx.strokeStyle='#958265';ctx.lineWidth=4;ctx.strokeRect(24,24,w-48,h-48);
    ctx.strokeStyle='#b49e78';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(80,278);ctx.lineTo(w-80,278);ctx.stroke();
    ctx.textAlign='center';
    ctx.fillStyle=palette.ink;ctx.font='600 132px "Songti SC", "STSong", "Microsoft YaHei", serif';
    ctx.fillText(title,w/2,226,w-96);
    ctx.fillStyle='#555b46';ctx.font='72px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillText(detail,w/2,372,w-92);
  });
  tex.colorSpace=SRGBColorSpace;
  tex.anisotropy=maxAniso;
  return new MeshStandardMaterial({map:tex,roughness:.92});
}

function drawMount(parent,at,metal,bolt,size=.068,washer){
  plate(parent,size,.036,.060,metal,at.x,at.y-.019,at.z);
  if(washer)mesh(parent,new CylinderGeometry(.021,.022,.004,20),washer,at.x,at.y+.009,at.z);
  mesh(parent,new CylinderGeometry(washer?.013:.017,.017,.009,washer?20:12),bolt,at.x,at.y+.013,at.z);
}

export function createBoardSurface(parent,w,d,refined=false,pbr=null){
  const oak=standard(palette.wood,.84,0), rim=standard(palette.edge,.78,0), panel=standard(palette.mat,.92,0);
  if (pbr?.oakNormal) {
    const oakN = pbr.oakNormal.clone();
    oakN.needsUpdate = true;
    oak.normalMap = oakN;
    oak.normalScale.set(0.28, 0.28);
  }
  if (pbr?.clothBump) {
    const matB = pbr.clothBump.clone();
    matB.needsUpdate = true;
    panel.bumpMap = matB;
    panel.bumpScale = 0.0024;
  }
  plate(parent,w,.058,d,oak,0,.003,0);
  if(refined) {
    rim.color.set(sampling.hardware.rim);
    rolledRim(parent,w-.035,d-.035,rim);
  } else plate(parent,w-.035,.010,d-.035,rim,0,.035,0);
  plate(parent,w-.095,.012,d-.095,panel,0,.043,0);
}

export function createTieBoard(config,compact,low,opts=null){
  const maxAniso = opts?.maxAniso || 4;
  const pbr = low ? null : (opts?.pbr || null);
  const group=new Group(), hooks=new Map(), surfaces=[], bands=new Map(), samples=new Map();
  const mount=standard(palette.brass,.42,.56), bolt=standard('#614d30',.44,.42);
  const liner=standard('#848469'), paper=standard(palette.paper,.93,0);
  const mats=createBandMaterials();
  if (mats.cloth.map) mats.cloth.map.anisotropy = maxAniso;
  if (pbr?.clothBump) {
    const clothB = pbr.clothBump.clone();
    clothB.needsUpdate = true;
    mats.cloth.bumpMap = clothB;
    mats.cloth.bumpScale = 0.0024;
    mats.cloth.roughness = 0.88;
  }
  const mode=new URLSearchParams(location.search).get('ties');
  const approved=['story:P110','story:P105'].includes(config.story.id);
  const refined=approved&&mode==='e3';
  if(approved&&(refined||mode==='e3-cloth')){
    mats.cloth.map.dispose();
    mats.cloth.dispose();
    mats.cloth=studyFabric();
  }
  let washer;
  if(refined){
    const {pad,cap,roughness,metalness}=sampling.hardware;
    mount.color.set(pad);
    mount.roughness=roughness;
    mount.metalness=metalness;
    bolt.color.set(cap);
    washer=standard(sampling.hardware.washer,roughness,metalness);
  }
  createBoardSurface(group,1.79,compact?1.10:.98,refined,pbr);
  const positions=layoutFor(compact);
  let eventHinge;
  const tabs=[['我','手记'],[config.person.label,'学习与协作'],['事件',config.event.date],
    [config.story.id.slice('story:'.length),'故事']];
  for(let i=0;i<positions.length;i++){
    const [x,z]=positions[i];
    const id=config.edges[Math.max(0,i-1)].id;
    const width=i===0?.22:.305, depth=.153;
    const foot=plate(group,width+.016,.019,depth+.015,liner,x,.062,z);
    let parent=group, tileX=x, tileY=.081, tileZ=z;
    if (i===2) {
      eventHinge = new Group();
      eventHinge.position.set(x,.081,z-depth/2);
      group.add(eventHinge);
      parent=eventHinge;
      tileX=0; tileY=0; tileZ=depth/2;
    }
    const tile=plate(parent,width,.021,depth,paper,tileX,tileY,tileZ);
    const face=mesh(parent,new PlaneGeometry(width-.007,depth-.006),caption(...tabs[i],maxAniso),tileX,tileY+.011,tileZ,false);
    face.rotation.x=-Math.PI/2;
    for(const surface of [foot,tile,face]){surfaces.push(surface);hooks.set(surface,id);}
  }
  for(const [i,edge] of config.edges.entries()){
    const [x,z]=positions[i], [tx,tz]=positions[i+1];
    const delta=new Vector3(tx-x,0,tz-z).normalize();
    const a=new Vector3(x,.112,z).addScaledVector(delta,.103);
    const b=new Vector3(tx,.112,tz).addScaledVector(delta,-.103);
    const curve=bandCurve(a,b,i===0?.113:.077,(compact && i===1)?-.083:(i===0?.115:.088));
    drawMount(group,a,mount,bolt,undefined,washer);drawMount(group,b,mount,bolt,undefined,washer);
    const material=(i===0?mats.cloth:i===1?mats.metal:mats.paper).clone();
    const ribbon=mesh(group,solidBand(curve,bandWidth[edge.kind],i===0?.019:.013,low?24:42),material,0,0,0);
    if(refined&&new URLSearchParams(location.search).get('e3proof')==='shadow-off')ribbon.castShadow=false;
    hooks.set(ribbon,edge.id);surfaces.push(ribbon);bands.set(edge.id,ribbon);
    samples.set(edge.id,curve.getPoint(.47));
  }
  Object.values(mats).forEach(material=>material.dispose());
  // Every visible opaque tabletop object participates in nearest-hit occlusion.
  group.traverse(item=> { if(item.isMesh&&!surfaces.includes(item))surfaces.push(item); });
  return {group,hooks,surfaces,bands,samples,eventHinge};
}

export function createMaterialSample(variant){
  const root=new Group(), metal=standard(palette.brass,.49,.32), bolt=standard('#614d30',.52,.20);
  createBoardSurface(root,1.79,1.04);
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
