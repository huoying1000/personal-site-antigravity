// Measure a conservative lower bound against the GLB mesh bounding boxes in world space.
import fs from 'node:fs';
import { Object3D, Box3, Vector3 } from '../site/node_modules/three/build/three.module.js';
import { overview, createRoomOrbit } from '../site/src/scene/room-camera.js';
import { roomHotspots } from '../site/src/scene/room-hotspots.js';

const glb = fs.readFileSync(new URL('../site/public/v17/room-v17.glb',import.meta.url));
const doc = JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12)));
const nodes = doc.nodes.map(n => {
  const o = new Object3D();
  o.position.fromArray(n.translation ?? [0,0,0]);
  o.quaternion.fromArray(n.rotation ?? [0,0,0,1]);
  o.scale.fromArray(n.scale ?? [1,1,1]);
  if (n.matrix) o.matrix.fromArray(n.matrix).decompose(o.position,o.quaternion,o.scale);
  return o;
});
doc.nodes.forEach((n,i) => n.children?.forEach(c => nodes[i].add(nodes[c])));
const bounds = [];
const seen = new Set();
const binaryStart=28+glb.readUInt32LE(12);
function read(index,components) {
  const a=doc.accessors[index], bv=doc.bufferViews[a.bufferView];
  const size=({5121:1,5123:2,5125:4,5126:4})[a.componentType];
  const stride=bv.byteStride ?? size*components;
  return Array.from({length:a.count},(_,i)=>Array.from({length:components},(_,j)=>{
    const at=binaryStart+(a.byteOffset??0)+(bv.byteOffset??0)+i*stride+j*size;
    return a.componentType===5126 ? glb.readFloatLE(at) : glb.readUIntLE(at,size);
  }));
}
function hierarchy(boxes) {
  if(boxes.length===1) return boxes[0];
  const parent=new Box3();
  for(const box of boxes) parent.union(box);
  const ext=parent.getSize(new Vector3());
  const axis=ext.x>ext.y && ext.x>ext.z?'x':ext.y>ext.z?'y':'z';
  boxes.sort((a,b)=>a.min[axis]+a.max[axis]-b.min[axis]-b.max[axis]);
  const mid=boxes.length>>1;
  parent.children=[hierarchy(boxes.slice(0,mid)),hierarchy(boxes.slice(mid))];
  return parent;
}
function nearest(box,point,best) {
  const d=box.distanceToPoint(point);
  if(d>=best || !box.children) return Math.min(d,best);
  for(const child of box.children) best=nearest(child,point,best);
  return best;
}
const near = .03;
const distances = {};
const v = new Vector3();
const object = name => nodes[doc.nodes.findIndex(n=>n.name===name)];
for (let step=0;step<=10;step++) {
  const t=step/10;
  object('Drawer_Travel').position.z=.229*t;
  object('Small_Drawer_Travel').position.z=.024+.095*t;
  object('Notebook_Spine').rotation.z=2.98*t;
  object('Calendar_Pivot').rotation.x=-2.56*t;
  object('Board_Left_Hinge').rotation.y=-2.71*t;
  object('Board_Right_Hinge').rotation.y=2.71*t;
  object('Screen_Cloth').scale.y=.11+.89*t;
  object('Screen_Hem').position.y=-.302*(.11+.89*t);
  object('Screen_Roll').rotation.x=-9*(.11+.89*t);
  doc.nodes.forEach((n,i)=>{
    if (n.mesh===undefined) return;
    nodes[i].updateWorldMatrix(true,false);
    const matrix=nodes[i].matrixWorld;
    const key=i+':'+matrix.elements.join(',');
    if(seen.has(key)) return;
    seen.add(key);
    for (const p of doc.meshes[n.mesh].primitives) {
      const vertices=read(p.attributes.POSITION,3).map(x=>new Vector3(...x).applyMatrix4(matrix));
      const idx=p.indices===undefined?vertices.map((_,i)=>i):read(p.indices,1).flat();
      const faces=[];
      for(let j=0;j<idx.length;j+=3)
        faces.push(new Box3().setFromPoints([vertices[idx[j]],vertices[idx[j+1]],vertices[idx[j+2]]]));
      bounds.push(hierarchy(faces));
    }
  });
}
let samples=0;
function check(key,eye) {
  v.fromArray(eye);
  let min=Infinity;
  for (const b of bounds) min=nearest(b,v,min);
  distances[key]=Math.min(distances[key]??Infinity,min);
  samples++;
  if (min<=near) throw new Error(key+' clears only '+min+' m at '+eye);
}
const orbitStarts=[];
for(let a=-55;a<=55;a+=5) for(let e=22;e<=66;e+=4) for(const r of [.62,1,1.25]) {
  const orbit=createRoomOrbit(), pose={};
  const offset=overview.eye.map((v,i)=>v-overview.at[i]);
  const baseA=Math.atan2(offset[0],offset[2]);
  const baseE=Math.asin(offset[1]/Math.hypot(...offset));
  orbit.drag((baseA-a*Math.PI/180)/.006,(e*Math.PI/180-baseE)/.005);
  orbit.zoom(r);
  orbit.step(0,true,pose);
  check('orbit',pose.eye);
  if ((a===-55||a===0||a===55)&&(e===22||e===66)) orbitStarts.push(pose.eye);
}
const poses=[overview,...Object.values(roomHotspots)].map(p=>p.eye);
for(const from of [...poses,...orbitStarts]) for(const to of poses) {
  const arc=Math.min(.19,Math.hypot(...from.map((v,i)=>v-to[i]))*.19);
  for(let n=0;n<=36;n++) {
    const u=n/36, rise=4*u*(1-u)*arc;
    const eye=from.map((v,i)=>v+(to[i]-v)*u);
    eye[1]+=rise; eye[2]+=.65*rise;
    check('crane',eye);
  }
}
console.log(JSON.stringify({samples, posesPerMovingNode:11, nearMeters:near, minBoxDistanceMeters:distances},null,2));
