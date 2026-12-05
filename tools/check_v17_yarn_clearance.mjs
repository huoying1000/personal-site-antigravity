// Sample the actual tube triangles against the upper faces of the curved paper.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Raycaster, Vector3} from '../site/node_modules/three/build/three.module.js';
import {createTieBoard} from '../site/src/scene/a32-tie-board.mjs';

const context=new Proxy({
  createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),
},{get:(object,key)=>object[key] ?? (()=>{})});
globalThis.document={createElement:()=>({getContext:()=>context})};
globalThis.location={search:''};
const graph=JSON.parse(readFileSync(new URL('../site/src/scene/a31-public-ties.json',import.meta.url),'utf8'));

function clearance(tube,cards) {
  const {position}=tube.geometry.attributes;
  const indices=tube.geometry.index.array;
  const ray=new Raycaster();
  const down=new Vector3(0,-1,0);
  let min=Infinity;
  for(let i=0;i<indices.length;i+=3) {
    const [a,b,c]=[0,1,2].map(k=>new Vector3().fromBufferAttribute(position,indices[i+k]));
    for(let u=0;u<=4;u++) for(let v=0;v<=4-u;v++) {
      const point=a.clone().multiplyScalar((4-u-v)/4).addScaledVector(b,u/4).addScaledVector(c,v/4);
      ray.set(new Vector3(point.x,1,point.z),down);
      const hit=ray.intersectObjects(cards,false)[0];
      if(hit) min=Math.min(min,point.y-hit.point.y);
    }
  }
  return +(min*1000).toFixed(2);
}

const rows=[];
for(const person of graph.nodes.filter(node=>node.kind==='person')) {
  const exchange=graph.edges.find(edge=>edge.to===person.id);
  const eventEdge=graph.edges.find(edge=>edge.from===person.id);
  const storyEdge=graph.edges.find(edge=>edge.from===eventEdge.to);
  const event=graph.nodes.find(node=>node.id===eventEdge.to);
  const story=graph.nodes.find(node=>node.id===storyEdge.to);
  for(const compact of [false,true]) {
    const board=createTieBoard({person,event,story,edges:[exchange,eventEdge,storyEdge]},compact,false);
    board.group.updateMatrixWorld(true);
    const cards=board.surfaces.filter(mesh=>mesh.name==='Curved_Cotton_3.5mm');
    const minimumGapMm=Array.from(board.yarns.values(),({tube})=>clearance(tube,cards));
    assert(minimumGapMm.every(gap=>gap>=2.8 && gap<=3.6),JSON.stringify({person,compact,minimumGapMm}));
    rows.push({alias:person.label,compact,minimumGapMm});
  }
}
console.log(JSON.stringify(rows,null,2));
