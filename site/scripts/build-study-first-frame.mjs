// Derive the temporary V18 study from the V17 meshes and their baked photographs.
// Navigation moves the camera, so meshes sharing one projection can be batched in world space.
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { Matrix4, Quaternion, Vector3, PerspectiveCamera } from 'three';
import meshopt from 'meshoptimizer';
import sharp from 'sharp';

const source = new URL('../public/v17/', import.meta.url);
const output = new URL('../public/v18/study/', import.meta.url);
await mkdir(output, {recursive: true});
const original = await readFile(new URL('desk-v17.glb', source));
const jsonEnd = 20 + original.readUInt32LE(12);
const doc = JSON.parse(original.subarray(20, jsonEnd));
const binary = original.subarray(jsonEnd + 8);
const setup = JSON.parse(await readFile(new URL('layers-v17.json', source)));
await meshopt.MeshoptDecoder.ready;
await meshopt.MeshoptEncoder.ready;

function accessor(id) {
  const a = doc.accessors[id], view = doc.bufferViews[a.bufferView];
  const part = view.extensions.EXT_meshopt_compression;
  const bytes = new Uint8Array(part.count * part.byteStride);
  meshopt.MeshoptDecoder.decodeGltfBuffer(bytes, part.count, part.byteStride,
    binary.subarray(part.byteOffset, part.byteOffset + part.byteLength), part.mode, part.filter);
  if (a.componentType === 5126) return new Float32Array(bytes.buffer);
  if (a.componentType === 5123) return new Uint16Array(bytes.buffer);
  throw Error('Unexpected V17 accessor format');
}

const groups = Object.fromEntries(['plate','book','floor'].map(id =>
  [id, {positions: [], indices: [], normals: [], vertices: new Map()}]));
const staticNames = new Set(setup.staticDepthNodes);
function visit(id, parent, inherited) {
  const node = doc.nodes[id];
  const local = node.matrix ? new Matrix4().fromArray(node.matrix) : new Matrix4().compose(
    new Vector3(...(node.translation ?? [0,0,0])), new Quaternion(...(node.rotation ?? [0,0,0,1])),
    new Vector3(...(node.scale ?? [1,1,1])));
  const world = new Matrix4().multiplyMatrices(parent, local);
  const layer = node.name === 'Book_Pivot' ? 'book' : staticNames.has(node.name) ? 'plate' : inherited;
  for (const primitive of doc.meshes[node.mesh]?.primitives ?? []) {
    const floor = doc.materials[primitive.material].name.startsWith('Backdrop');
    const group = groups[floor ? 'floor' : layer];
    if (!group || world.determinant() <= 0) throw Error('Unexpected mesh or winding: ' + node.name);
    const positions = accessor(primitive.attributes.POSITION);
    const normals = floor ? accessor(primitive.attributes.NORMAL) : null;
    const remap = [];
    for (let i=0; i<positions.length; i+=3) {
      const point = new Vector3().fromArray(positions,i).applyMatrix4(world).toArray().map(Math.fround);
      const normal = normals ? new Vector3().fromArray(normals,i).transformDirection(world).toArray() : [];
      const key = [...point,...normal].join(',');
      if (!group.vertices.has(key)) {
        group.vertices.set(key, group.positions.length/3);
        group.positions.push(...point); group.normals.push(...normal);
      }
      remap.push(group.vertices.get(key));
    }
    const indices = primitive.indices === undefined ? remap : Array.from(accessor(primitive.indices), i => remap[i]);
    for (const index of indices) group.indices.push(index);
  }
  for (const child of node.children ?? []) visit(child, world, layer);
}
for (const id of doc.scenes[doc.scene].nodes) visit(id, new Matrix4());

const floorMat = doc.materials.find(m => m.name.startsWith('Backdrop'));
const extensions=['EXT_meshopt_compression','KHR_mesh_quantization'];
const gltf = {asset:{version:'2.0'},extensionsUsed:extensions,extensionsRequired:extensions,
  scene:0,scenes:[{nodes:[0,1,2]}],nodes:[],meshes:[],
  materials:[floorMat],bufferViews:[],accessors:[],buffers:[]};
let size = 0, decodedSize = 0;
const buffers = [];
function field(values, type, target, bounds, quantized=false) {
  const stride=quantized?8:type==='SCALAR'?2:12, count=values.byteLength/stride;
  const mode=type==='SCALAR'?'TRIANGLES':'ATTRIBUTES';
  const bytes=meshopt.MeshoptEncoder.encodeGltfBuffer(new Uint8Array(values.buffer),count,stride,mode);
  const view = gltf.bufferViews.push({buffer:1,byteOffset:decodedSize,byteLength:values.byteLength,target,
    ...(type!=='SCALAR' && {byteStride:stride}),extensions:{EXT_meshopt_compression:{
      buffer:0,byteOffset:size,byteLength:bytes.length,byteStride:stride,count,mode}}})-1;
  decodedSize+=(values.byteLength+3)&~3;
  buffers.push(bytes,Buffer.alloc((4-bytes.length%4)%4)); size += (bytes.length+3)&~3;
  return gltf.accessors.push({bufferView:view,componentType:quantized?5122:type==='SCALAR'?5123:5126,
    ...(quantized && {normalized:true}), count,type,...bounds})-1;
}
for (const [name, group] of Object.entries(groups)) {
  if (group.vertices.size > 65535) throw Error('Study batch exceeds 16-bit indices');
  const min=[Infinity,Infinity,Infinity], max=min.map(()=>-Infinity);
  group.positions.forEach((v,i)=>{min[i%3]=Math.min(min[i%3],v);max[i%3]=Math.max(max[i%3],v);});
  const attributes = {};
  const node={name};
  if (name==='floor') attributes.POSITION=field(new Float32Array(group.positions),'VEC3',34962,{min,max});
  else {
    node.translation=min.map((v,i)=>(v+max[i])/2);
    node.scale=min.map((v,i)=>(max[i]-v)/2||1);
    const positions=new Int16Array(4*group.vertices.size);
    group.positions.forEach((v,i)=>{const axis=i%3;
      positions[4*Math.floor(i/3)+axis]=Math.round(32767*(v-node.translation[axis])/node.scale[axis]);
    });
    attributes.POSITION=field(positions,'VEC3',34962,{min:[-32767,-32767,-32767],max:[32767,32767,32767]},true);
  }
  if (group.normals.length) attributes.NORMAL=field(new Float32Array(group.normals),'VEC3',34962);
  const primitive={attributes, indices:field(new Uint16Array(group.indices),'SCALAR',34963)};
  if (name==='floor') primitive.material=0;
  gltf.nodes.push({...node,mesh:gltf.meshes.push({primitives:[primitive]})-1});
}
gltf.buffers.push({byteLength:size},{byteLength:decodedSize,extensions:{EXT_meshopt_compression:{fallback:true}}});
function chunk(data, type, padding) {
  const length=(data.length+3)&~3, header=Buffer.alloc(8);
  header.writeUInt32LE(length); header.writeUInt32LE(type,4);
  return Buffer.concat([header,data,Buffer.alloc(length-data.length,padding)]);
}
const header=Buffer.alloc(12);
header.write('glTF'); header.writeUInt32LE(2,4);
const json=chunk(Buffer.from(JSON.stringify(gltf)),0x4e4f534a,32);
const bin=chunk(Buffer.concat(buffers),0x004e4942,0);
header.writeUInt32LE(12+json.length+bin.length,8);
await writeFile(new URL('desk.glb',output),Buffer.concat([header,json,bin]));

// Only texels reached by the book's projected vertices are sampled. Keep two
// extra pixels for bilinear filtering at the crop boundary.
const periods=['late_night','predawn','morning','noon','afternoon','dusk','night'];
for (const [fit,view] of Object.entries(setup.views)) {
  const camera=new PerspectiveCamera(view.fov,view.canvas[0]/view.canvas[1],.025,12);
  camera.position.fromArray(view.camera.position); camera.up.fromArray(view.camera.up);
  camera.lookAt(...view.camera.target); camera.updateMatrixWorld();
  let left=1,top=1,right=0,bottom=0;
  for (let i=0; i<groups.book.positions.length; i+=3) {
    const p=new Vector3().fromArray(groups.book.positions,i).project(camera);
    const x=(p.x+1)/2, y=(1-p.y)/2;
    left=Math.min(left,x); right=Math.max(right,x); top=Math.min(top,y); bottom=Math.max(bottom,y);
  }
  for (const period of periods) {
    const data=await readFile(new URL('plates/poster-'+period+'-'+fit+'.webp',source));
    const {width,height}=await sharp(data).metadata();
    const x=Math.max(0,Math.floor(left*width)-2), y=Math.max(0,Math.floor(top*height)-2);
    const w=Math.min(width,Math.ceil(right*width)+2)-x, h=Math.min(height,Math.ceil(bottom*height)+2)-y;
    const uv=[x/width,1-(y+h)/height,w/width,h/height];
    if (view.bookUV && String(uv)!==String(view.bookUV)) throw Error('Plate dimensions changed by period');
    view.bookUV=uv;
    const image=await sharp(data).extract({left:x,top:y,width:w,height:h}).webp({quality:88,effort:6}).toBuffer();
    await writeFile(new URL('book-'+period+'-'+fit+'.webp',output),image);
  }
}
await writeFile(new URL('views.json',output),JSON.stringify({views:setup.views}));
