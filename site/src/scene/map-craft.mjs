import {
  BoxGeometry, BufferGeometry, CanvasTexture, Color, CylinderGeometry, ExtrudeGeometry,
  Float32BufferAttribute, Group, LatheGeometry, Mesh, MeshPhysicalMaterial,
  MeshStandardMaterial, PlaneGeometry, ShaderMaterial, Shape, SRGBColorSpace, Vector2,
} from 'three';
import { createCycloramaBackdrop } from './room-cyclorama.js';

export const corkSurface = .049;
export const stockThickness = .0035;
const railWidth = .048;
const railDepth = .036;

const clampByte = value => Math.max(0, Math.min(255, value));
const prng = seed => () => ((seed = (Math.imul(seed,1664525)+1013904223) >>> 0) / 4294967296);

function raster(size, paint) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext('2d');
  const pixels = ctx.createImageData(size,size);
  paint(pixels.data);
  ctx.putImageData(pixels,0,0);
  return canvas;
}

let corkImages;
function makeCork() {
  const size = 512;
  const rand = prng(2327619);
  const grit = new Float32Array(size*size);
  const shade = new Float32Array(size*size);
  const grid = 88;
  const cells = Array.from({length:grid*grid}, () => [rand(),rand(),rand()]);
  for (let y=0; y<size; y++) for (let x=0; x<size; x++) {
    const px=x*grid/size, py=y*grid/size;
    const ix=Math.floor(px), iy=Math.floor(py);
    let best=Infinity, second=Infinity, tone=0;
    for (let dy=-1; dy<=1; dy++) for (let dx=-1; dx<=1; dx++) {
      const cx=ix+dx, cy=iy+dy;
      const cell=cells[((cy+grid)%grid)*grid+(cx+grid)%grid];
      const d=(px-cx-cell[0])**2+(py-cy-cell[1])**2;
      if (d<best) { second=best; best=d; tone=cell[2]; }
      else if (d<second) second=d;
    }
    const seam=Math.min(1,(second-best)*4.2);
    const mottling=Math.sin(x*.038+y*.024)*Math.sin(y*.030-x*.018);
    const pore=rand();
    const at=y*size+x;
    grit[at]=seam*(.52+tone*.34)+mottling*.055-(pore<.045?.26:pore*.10);
    shade[at]=(tone-.5)*41+seam*21-13+mottling*8+(pore-.5)*14-(pore<.045?17:0);
  }
  const at=(x,y)=>grit[((y+size)%size)*size+(x+size)%size];
  return {
    color:raster(size,pixels=>{
      for (let i=0;i<shade.length;i++) pixels.set([
        clampByte(140+shade[i]),clampByte(95+shade[i]*.91),clampByte(57+shade[i]*.73),255,
      ],i*4);
    }),
    normal:raster(size,pixels=>{
      for (let y=0;y<size;y++) for(let x=0;x<size;x++){
        const nx=(at(x-1,y)-at(x+1,y))*.48, ny=(at(x,y+1)-at(x,y-1))*.48;
        const len=Math.hypot(nx,ny,1);
        pixels.set([128+127*nx/len,128+127*ny/len,128+127/len,255],(y*size+x)*4);
      }
    }),
    roughness:raster(size,pixels=>{
      for (let i=0;i<grit.length;i++) {
        const rough=209+Math.round(Math.max(0,Math.min(1,grit[i]))*31);
        pixels.set([rough,rough,rough,255],i*4);
      }
    }),
  };
}

function mapCork(maxAniso) {
  corkImages ??= makeCork();
  const maps=Object.fromEntries(Object.entries(corkImages).map(([name,image])=>{
    const texture=new CanvasTexture(image);
    texture.anisotropy=maxAniso;
    if(name==='color') texture.colorSpace=SRGBColorSpace;
    return [name,texture];
  }));
  return new MeshStandardMaterial({
    color:'#e2ba96', map:maps.color, normalMap:maps.normal, roughnessMap:maps.roughness, roughness:1,
  });
}

function solid(parent, geometry, material, x=0, y=0, z=0) {
  const mesh=new Mesh(geometry,material);
  mesh.position.set(x,y,z);
  mesh.castShadow=mesh.receiveShadow=true;
  parent.add(mesh);
  return mesh;
}

function planShape(points, thickness, bevel) {
  const shape=new Shape(points.map(([x,z])=>new Vector2(x,-z)));
  const geometry=new ExtrudeGeometry(shape,{
    depth:thickness-2*bevel, bevelEnabled:true, bevelThickness:bevel, bevelSize:bevel,
    bevelSegments:2, steps:1, curveSegments:1,
  });
  geometry.rotateX(-Math.PI/2);
  geometry.translate(0,bevel,0);
  return geometry;
}

export function dressMapWood(board, pbr) {
  if (!pbr) return;
  board.traverse(mesh=>{
    if (!mesh.userData.mapWalnut) return;
    const wood=mesh.material;
    if (wood.map || wood.normalMap) return;
    wood.color.set('#745844');
    for (const [key,src] of Object.entries({map:pbr.oakBase,normalMap:pbr.oakNormal,roughnessMap:pbr.oakOrm})) {
      if (!src) continue;
      wood[key]=src.clone();
      wood[key].needsUpdate=true;
    }
    wood.roughness=wood.roughnessMap ? .88 : .54;
    wood.normalScale.setScalar(.55);
    wood.needsUpdate=true;
  });
}

export function buildPinboard(board,w,d,pbr,maxAniso=8) {
  const wood=new MeshStandardMaterial({color:'#3e2820',roughness:.58});
  const back=new MeshStandardMaterial({color:'#38251e',roughness:.74});
  const brass=new MeshStandardMaterial({color:'#bf9557',metalness:.76,roughness:.38});
  const x=w/2, z=d/2, r=railWidth;
  solid(board,new BoxGeometry(w-.011,.055,d-.011),back,0,.002);
  const panel=solid(board,new BoxGeometry(w-r*2+.002,.019,d-r*2+.002),mapCork(maxAniso),0,corkSurface-.0095);
  panel.name='Cork_512_Grain';
  const rails=[
    {points:[[-x,-z],[x,-z],[x-r,-z+r],[-x+r,-z+r]],horizontal:true},
    {points:[[x,-z],[x,z],[x-r,z-r],[x-r,-z+r]],horizontal:false},
    {points:[[x,z],[-x,z],[-x+r,z-r],[x-r,z-r]],horizontal:true},
    {points:[[-x,z],[-x,-z],[-x+r,-z+r],[-x+r,z-r]],horizontal:false},
  ];
  rails.forEach(({points,horizontal},index)=>{
    const center=points.reduce((sum,[u,v])=>[sum[0]+u/4,sum[1]+v/4],[0,0]);
    const trimmed=points.map(([u,v])=>[u+(center[0]-u)*.008,v+(center[1]-v)*.008]);
    const geo=planShape(trimmed,railDepth,.0020);
    const {position,uv}=geo.attributes;
    for(let i=0;i<uv.count;i++){
      const u=position.getX(i),v=position.getZ(i),height=position.getY(i);
      uv.setXY(i,(horizontal?u:v)*1.05+.5,(horizontal?v:u)*5+height*1.4+index*.23);
    }
    const miter=solid(board,geo,index===0 ? wood : wood.clone(),0,.030);
    miter.name='Walnut_Miter_45';
    miter.userData.mapWalnut=true;
  });
  const grooveMat=new MeshStandardMaterial({color:'#6b472d',roughness:.52});
  for(const side of [-1,1]){
    solid(board,new BoxGeometry(w-r*2,.007,.007),grooveMat,0,.054,side*(z-r+.002));
    solid(board,new BoxGeometry(.007,.007,d-r*2),grooveMat,side*(x-r+.002),.054,0);
  }
  const leg=.056, strip=.011, inset=.008;
  for(const sx of [-1,1]) for(const sz of [-1,1]) {
    const corner=[[0,0],[leg,0],[leg,strip],[strip,strip],[strip,leg],[0,leg]]
      .map(([a,b])=>[sx*(x-inset-a),sz*(z-inset-b)]);
    const cap=solid(board,planShape(corner,.003,.0006),brass,0,.0655);
    cap.name='Brushed_Brass_Corner';
    for(const [a,b] of [[.041,.0055],[.0055,.041]])
      solid(board,new CylinderGeometry(.0024,.0024,.0012,10),back,sx*(x-inset-a),.069,sz*(z-inset-b));
  }
  dressMapWood(board,pbr);
  return board;
}

export function printTexture(width,height,draw,maxAniso=8) {
  const canvas=document.createElement('canvas');
  canvas.width=width;
  canvas.height=height;
  const ctx=canvas.getContext('2d');
  ctx.fillStyle='#f2e4c8';
  ctx.fillRect(0,0,width,height);
  const rand=prng(185931);
  for(let i=0;i<10200;i++){
    ctx.fillStyle=i%3 ? '#5c3b1d15' : '#fff8de65';
    ctx.fillRect(rand()*width,rand()*height,1+4*rand(),1);
  }
  ctx.strokeStyle='#76573221';
  ctx.lineWidth=1;
  for(let y=84;y<height-24;y+=22){
    ctx.beginPath();ctx.moveTo(29,y+.5);ctx.lineTo(width-29,y+.5);ctx.stroke();
  }
  draw(ctx,width,height);
  const texture=new CanvasTexture(canvas);
  texture.anisotropy=maxAniso;
  texture.colorSpace=SRGBColorSpace;
  return texture;
}

export function cardPose(key) {
  let hash=2166136261;
  for(const char of String(key)) hash=Math.imul(hash^char.codePointAt(0),16777619)>>>0;
  // Mix neighbouring IDs so nearby cards do not all lean at almost the same angle.
  hash=Math.imul(hash^(hash>>>16),0x7feb352d);
  hash=Math.imul(hash^(hash>>>15),0x846ca68b);
  hash=(hash^(hash>>>16))>>>0;
  return {offset:.004+.007*(hash%1001)/1000, tilt:(Math.PI/180)*(-2.8+5.6*(hash>>>12)/1048575)};
}

export function cottonCard(w,d,texture) {
  const positions=[], uv=[], index=[];
  const nx=6,nz=10, row=nx+1, layer=row*(nz+1);
  for(let side=0;side<2;side++) for(let j=0;j<=nz;j++) for(let i=0;i<=nx;i++) {
    const u=i/nx, v=j/nz;
    const lift=.0045*v**3*(.65+.35*(2*u-1)**2);
    positions.push((u-.5)*w,lift+(side===0?stockThickness:0),(v-.5)*d);
    uv.push(u,1-v);
  }
  for(let j=0;j<nz;j++) for(let i=0;i<nx;i++){
    const a=j*row+i,b=a+row;
    index.push(a,b,a+1,b,b+1,a+1);
  }
  const faceCount=index.length;
  for(let i=0;i<faceCount;i+=3) index.push(index[i]+layer,index[i+2]+layer,index[i+1]+layer);
  const border=[
    ...Array.from({length:nx},(_,i)=>i),
    ...Array.from({length:nz},(_,j)=>j*row+nx),
    ...Array.from({length:nx},(_,i)=>nz*row+nx-i),
    ...Array.from({length:nz},(_,j)=>(nz-j)*row),
  ];
  for(let i=0;i<border.length;i++){
    const a=border[i], b=border[(i+1)%border.length];
    const start=positions.length/3;
    for(const k of [a,b,b+layer,a+layer]){
      positions.push(...positions.slice(k*3,k*3+3));
      uv.push(0,0);
    }
    index.push(start,start+1,start+2,start,start+2,start+3);
  }
  const geo=new BufferGeometry();
  geo.setAttribute('position',new Float32BufferAttribute(positions,3));
  geo.setAttribute('uv',new Float32BufferAttribute(uv,2));
  geo.userData.bottomStart=layer;
  geo.setIndex(index);
  geo.addGroup(0,faceCount,0);
  geo.addGroup(faceCount,index.length-faceCount,1);
  geo.computeVertexNormals();
  const card=new Mesh(geo,[
    new MeshStandardMaterial({map:texture,roughness:.87}),
    new MeshStandardMaterial({color:'#b79265',roughness:.90}),
  ]);
  card.name='Curved_Cotton_3.5mm';
  card.castShadow=card.receiveShadow=true;
  return card;
}

const pinProfile=[[0,.001],[.008,.001],[.010,.002],[.010,.004],[.007,.006],
  [.0043,.008],[.0041,.012],[.0078,.016],[.0098,.018],[.0105,.020],
  [.0098,.022],[.0064,.024],[0,.025]];
export function turnedPin(isPerson, needleLength) {
  const pin=new Group();
  const metal=new MeshStandardMaterial({color:'#c09a60',metalness:.92,roughness:.28});
  const finish=isPerson?new MeshPhysicalMaterial({color:'#a23326',clearcoat:.7,roughness:.22}):metal;
  const head=solid(pin,new LatheGeometry(pinProfile.map(([r,y])=>new Vector2(r,y)),28),finish);
  head.name=isPerson?'Lathed_Cinnabar':'Lathed_Brass';
  const needle=[[0,-needleLength],[.0015,-needleLength+.003],[.0018,0],[0,0]];
  const stem=solid(pin,new LatheGeometry(needle.map(([r,y])=>new Vector2(r,y)),10),metal);
  stem.name='Pin_Needle';
  return pin;
}

const swatches = {
  predawn:['#434550','#181c24'], morning:['#e4ddd0','#aaa69e'],
  noon:['#ede4d7','#b2a89a'], afternoon:['#eadcc7','#9f8c77'],
  dusk:['#554132','#1b120d'], night:['#39281e','#0c0806'], late_night:['#29201a','#090605'],
};
const stops=Object.fromEntries(Object.entries(swatches).map(([key,colors])=>[key,colors.map(c=>new Color(c))]));
export function createMapStudio(scene) {
  const backdrop=createCycloramaBackdrop();
  const ground = new Mesh(new PlaneGeometry(3.4,2.8),new ShaderMaterial({
    transparent:true,depthWrite:false,toneMapped:false,
    vertexShader:`varying vec2 coord; void main(){
      coord=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
    }`,
    fragmentShader:`varying vec2 coord;
      float shadow(vec2 p,vec2 size){
        return length(max(abs(p)-size,0.));
      }
      void main(){
        vec2 p=(coord-.5)*vec2(3.4,2.8);
        float contact=shadow(p,vec2(.87,.43));
        float ambient=shadow(p-vec2(.07,-.05),vec2(.78,.40));
        gl_FragColor=vec4(0.,0.,0.,.30*exp(-25.*contact)+.19*exp(-8.*ambient));
      }`,
  }));
  ground.rotation.x=-Math.PI/2;
  ground.position.y=-.031;
  scene.add(ground);
  scene.add(backdrop);
  return ({first,second,mix})=>{
    const {inner,outer}=backdrop.material.uniforms;
    inner.value.copy(stops[first][0]).lerp(stops[second][0],mix);
    outer.value.copy(stops[first][1]).lerp(stops[second][1],mix);
  };
}
