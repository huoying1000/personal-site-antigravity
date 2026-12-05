import { CanvasTexture, MeshStandardMaterial, SRGBColorSpace, Vector2 } from 'three';

function canvas(w,h) {
  const c=document.createElement('canvas');
  c.width=w; c.height=h;
  return c;
}

function texture(image,aniso,color=true) {
  const map=new CanvasTexture(image);
  map.anisotropy=aniso;
  if(color) map.colorSpace=SRGBColorSpace;
  return map;
}

function line(ctx,x,y,u,v) {
  ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(u,v); ctx.stroke();
}

let cloth, relief, timber;
function weave() {
  const size=1024;
  cloth=canvas(size,size); relief=canvas(size,size);
  const ctx=cloth.getContext('2d'), normal=relief.getContext('2d');
  const pixels=ctx.createImageData(size,size), normals=normal.createImageData(size,size);
  const height=new Float32Array(size*size);
  for(let y=0;y<size;y++) for(let x=0;x<size;x++) {
    // Alternating twill direction; individual warp and weft cross at different heights.
    const sign=(x>>5)%2 ? -1 : 1;
    const course=Math.cos((x+sign*y)*Math.PI/8);
    const warp=Math.cos(x*Math.PI/2), weft=Math.cos(y*Math.PI/3.2);
    const h=(course+1)*.25*warp+(1-course)*.25*weft+.19*course;
    const i=y*size+x;
    height[i]=h;
    const grain=4*h+1.2*Math.sin(1.93*x+.51*Math.cos(y*.17));
    const edge=Math.min(x,y,size-1-x,size-1-y);
    const shade=grain-35*Math.exp(-edge/8)-9*Math.exp(-edge/28);
    pixels.data.set([207+shade,197+shade,180+shade,255],4*i);
  }
  for(let y=0;y<size;y++) for(let x=0;x<size;x++) {
    const i=y*size+x;
    const dx=height[y*size+((x+1)%size)]-height[i];
    const dy=height[((y+1)%size)*size+x]-height[i];
    normals.data.set([128-44*dx,128+44*dy,253,255],4*i);
  }
  ctx.putImageData(pixels,0,0); normal.putImageData(normals,0,0);
  ctx.strokeStyle='rgba(70,72,63,.11)'; ctx.lineWidth=1;
  for(let x=32;x<1000;x+=48) line(ctx,x,27,x,986);
  for(let y=32;y<1000;y+=64) line(ctx,24,y,1000,y);
  ctx.strokeStyle='rgba(53,56,48,.30)';
  for(const x of [25,999]) for(const y of [24,996]) {
    line(ctx,x-8,y,x+8,y); line(ctx,x,y-10,x,y+10);
  }
  line(ctx,60,955,964,955);
  for(let x=60,i=0;x<=964;x+=8,i++) line(ctx,x,955,x,955-(i%8===0?13:5));
}

export function mountedLinen(aniso) {
  if(!cloth) weave();
  return new MeshStandardMaterial({map:texture(cloth,aniso),normalMap:texture(relief,aniso,false),
    normalScale:new Vector2(.22,.22),roughness:.88});
}

export function walnutSurface(aniso) {
  if(!timber) {
    timber=canvas(1536,768);
    const ctx=timber.getContext('2d'), px=ctx.createImageData(1536,768);
    for(let y=0;y<768;y++) for(let x=0;x<1536;x++) {
      const u=x/1536,v=y/768;
      const wave=Math.sin(5*u+6*v)*2.7+Math.sin(12*u-9*v)*.63;
      const figure=19*v+wave+2.9*Math.exp(-((u-.37)**2*17+(v-.63)**2*31));
      const ring=Math.sin(figure*6.28);
      const ribbons=Math.sin(figure*43+1.4*Math.sin(x*.008+y*.11));
      const pore=Math.sin(y*1.39+wave*7+1.8*Math.sin(x*.016));
      const band=7*Math.sin(figure*.92)+4*ring-6*Math.max(0,ring)**9+2.6*pore+2.9*ribbons;
      const shade=band-12*Math.min(1,(u-.5)**2+(v-.5)**2);
      px.data.set([109+shade,83+shade*.85,67+shade*.73,255],4*(y*1536+x));
    }
    ctx.putImageData(px,0,0);
  }
  return new MeshStandardMaterial({map:texture(timber,aniso),roughness:.61});
}

export function brassSurface(aniso=4) {
  const image=canvas(128,64), ctx=image.getContext('2d');
  for(let y=0;y<64;y++) {
    const value=Math.round(172+23*Math.sin(y*2.6)+13*Math.cos(y*.91));
    ctx.fillStyle='rgb('+[value,value,value].join(',')+')';
    ctx.fillRect(0,y,128,1);
  }
  return new MeshStandardMaterial({color:'#a0885c',roughnessMap:texture(image,aniso,false),metalness:.65,roughness:.65});
}
