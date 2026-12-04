import {
  CanvasTexture, Color, ExtrudeGeometry, Mesh, MeshStandardMaterial, Path, PlaneGeometry, Shape, SRGBColorSpace,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

function walnut() {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  const image = ctx.createImageData(canvas.width, canvas.height);
  for (let y = 0; y < canvas.height; y++) {
    for (let x = 0; x < canvas.width; x++) {
      const bend = y + 3 * Math.sin(x / 71 + y / 25) + 1.4 * Math.sin(x / 29);
      const gain = 11 * Math.sin(.27 * bend) + 6 * Math.sin(1.6 * bend) + 3 * Math.cos(bend * 3.4);
      const i = 4 * (y * canvas.width + x);
      image.data.set([77 + gain, 49 + gain * .72, 32 + gain * .54, 255], i);
    }
  }
  ctx.putImageData(image, 0, 0);
  const map = new CanvasTexture(canvas);
  map.colorSpace = SRGBColorSpace;
  return map;
}

export function mountBookDisplay(scene, bounds) {
  const width = bounds.max.x - bounds.min.x;
  const depth = bounds.max.z - bounds.min.z;
  const centerX = (bounds.max.x + bounds.min.x) / 2;
  const centerZ = (bounds.max.z + bounds.min.z) / 2;
  const deck = new Mesh(new RoundedBoxGeometry(width + .081, .027, depth + .076, 3, .006),
    new MeshStandardMaterial({map: walnut(), roughness: .67}));
  deck.name = 'Walnut display tray';
  deck.position.set(centerX, bounds.min.y - .01355, centerZ);
  deck.receiveShadow = deck.castShadow = true;
  const floor = new Mesh(new PlaneGeometry(64, 64), new MeshStandardMaterial({color: new Color('#31251b'), roughness: .96}));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = bounds.min.y - .029;
  floor.receiveShadow = true;
  scene.add(deck, floor);
}

function arch(width, height) {
  const shape = new Shape();
  shape.moveTo(-width, 0);
  shape.lineTo(width, 0);
  shape.lineTo(width, height * .39);
  shape.bezierCurveTo(width, height * 1.19, -width, height * 1.19, -width, height * .39);
  shape.closePath();
  const cut = new Path();
  const opening = width * .69;
  cut.moveTo(-opening, .003);
  cut.lineTo(-opening, height * .38);
  cut.bezierCurveTo(-opening, height * .89, opening, height * .89, opening, height * .38);
  cut.lineTo(opening, .003);
  cut.closePath();
  shape.holes.push(cut);
  return new ExtrudeGeometry(shape, {depth: .00095, bevelEnabled: false, curveSegments: 10});
}

export function mountBookPaper(model) {
  const book = model.getObjectByName('Book_Pivot');
  const layers = [
    {width: .059, height: .027, z: -.109, color: '#ac6a48', angle: 68},
    {width: .049, height: .028, z: -.071, color: '#73816c', angle: 58},
    {width: .041, height: .021, z: -.034, color: '#e2c28a', angle: 47},
  ].map(({width,height,z,color,angle})=>{
    const mesh = new Mesh(arch(width,height), new MeshStandardMaterial({color, roughness:.89}));
    mesh.position.set(.098,.024,z);
    mesh.castShadow = mesh.receiveShadow = true;
    book.add(mesh);
    return {mesh, angle};
  });
  return degrees=>{
    for (const {mesh,angle} of layers) {
      mesh.rotation.x = (-84 + angle * degrees / 64) * Math.PI / 180;
    }
  };
}
