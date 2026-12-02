import {
  CanvasTexture, CylinderGeometry, ExtrudeGeometry, Group, Mesh, MeshStandardMaterial, PlaneGeometry, Shape,
  SRGBColorSpace,
} from 'three';

const palette = { oak: '#aa8259', felt: '#697565', binding: '#8a7250', paper: '#e9dcc1', clay: '#9a5f49' };
const metal = () => new MeshStandardMaterial({ color: palette.binding, roughness: .46, metalness: .34 });
const material = color => new MeshStandardMaterial({ color, roughness: .86 });

function plank(w, d, thickness, r, color) {
  const x = w / 2, y = d / 2;
  const shape = new Shape();
  shape.moveTo(-x + r, -y);
  shape.lineTo(x - r, -y); shape.quadraticCurveTo(x, -y, x, -y + r);
  shape.lineTo(x, y - r); shape.quadraticCurveTo(x, y, x - r, y);
  shape.lineTo(-x + r, y); shape.quadraticCurveTo(-x, y, -x, y - r);
  shape.lineTo(-x, -y + r); shape.quadraticCurveTo(-x, -y, -x + r, -y);
  const geometry = new ExtrudeGeometry(shape, {
    depth: thickness, bevelSize: r / 8, bevelThickness: r / 8, bevelSegments: 1, curveSegments: 4,
  });
  geometry.rotateX(-Math.PI / 2);
  const mesh = new Mesh(geometry, material(color));
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function addGrain(mesh, w, d, wood) {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 512;
  const context = canvas.getContext('2d');
  context.fillStyle = wood ? palette.oak : palette.felt;
  context.fillRect(0, 0, 1024, 512);
  if (wood) {
    for (let i = 0; i < 170; i++) {
      const y = i * 3 + 1;
      const bend = Math.sin(i * .17) * 9;
      context.strokeStyle = i % 4 ? '#62472c16' : '#f5d6a715';
      context.lineWidth = 1 + i % 2;
      context.beginPath();
      context.moveTo(0, y);
      context.bezierCurveTo(324, y + bend, 772, y - bend, 1024, y + bend * .4);
      context.stroke();
    }
  } else {
    context.fillStyle = '#e2daba13';
    for (let y = 0; y < 512; y += 4) {
      for (let x = (y % 8) / 2; x < 1024; x += 8) context.fillRect(x, y, 3, 1);
    }
  }
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  const positions = mesh.geometry.attributes.position;
  const uv = mesh.geometry.attributes.uv;
  for (let i = 0; i < positions.count; i++) uv.setXY(i, positions.getX(i) / w + .5, positions.getZ(i) / d + .5);
  mesh.material.color.set('#ffffff');
  mesh.material.map = texture;
}

export function createMapTable() {
  const table = new Group();
  table.name = 'Map_Oak_Table';
  const oak = plank(1.82, 1.10, .052, .058, palette.oak);
  const mat = plank(1.69, .965, .010, .044, palette.felt);
  addGrain(oak, 1.82, 1.10, true);
  addGrain(mat, 1.69, .965, false);
  mat.position.y = .053;
  oak.name = 'Oak_Board';
  mat.name = 'Green_Felt_Inset';
  table.add(oak, mat);
  const rail = new Group();
  rail.name = 'Timeline_Rail';
  const bracket = plank(1.51, .014, .004, .006, '#c2a674');
  bracket.position.set(0, .068, -.208);
  rail.add(bracket);
  for (let i = 0; i < 13; i++) {
    const tick = plank(.006, i % 3 ? .023 : .037, .002, .002, '#b29b72');
    tick.position.set(-.72 + i * .12, .072, -.189);
    rail.add(tick);
  }
  table.add(rail);
  return { table, rail };
}

function lines(context, title, max, limit) {
  const result = [''];
  for (const char of title) {
    const last = result.length - 1;
    if (context.measureText(result[last] + char).width <= max) result[last] += char;
    else if (result.length < limit) result.push(char);
    else {
      result[last] = result[last].slice(0, -1) + '…';
      break;
    }
  }
  return result;
}

function makePaperFace(record, w, d) {
  const canvas = document.createElement('canvas');
  canvas.width = 704;
  canvas.height = 528;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#f7e9ce';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  let seed = 317;
  for (let i = 0; i < 6200; i++) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const x = seed % canvas.width;
    const y = (seed >>> 11) % canvas.height;
    ctx.fillStyle = i % 2 ? '#a3805720' : '#fff8e940';
    ctx.fillRect(x, y, 2 + i % 5, 1);
  }
  ctx.strokeStyle = '#aa9875';
  ctx.lineWidth = 2;
  ctx.strokeRect(22, 22, 660, 484);
  ctx.fillStyle = record.link ? '#a2644d' : '#73806c';
  ctx.fillRect(42, 45, 8, 125);
  const person = record.font === 'person';
  ctx.fillStyle = '#5d644c';
  ctx.font = '42px "Microsoft YaHei", sans-serif';
  ctx.fillText(record.note, 75, 115, 550);
  ctx.fillStyle = '#30392d';
  ctx.font = person ? '600 83px "Microsoft YaHei", sans-serif' : '600 52px "Microsoft YaHei", sans-serif';
  lines(ctx, record.title, 550, person ? 1 : 3).forEach((line, i) => ctx.fillText(line, 75, 225 + i * 69, 550));
  if (record.link && !person) {
    ctx.fillStyle = '#824832';
    ctx.font = '36px "Microsoft YaHei", sans-serif';
    ctx.fillText('有故事', 75, 463);
  }
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  const face = new Mesh(new PlaneGeometry(w - .006, d - .006), new MeshStandardMaterial({ map: texture, roughness: .94 }));
  face.rotation.x = -Math.PI / 2;
  face.position.y = .0083;
  face.receiveShadow = true;
  return face;
}

export function createMapCard(record, position, directory) {
  const size = directory ? [.371, .235] : [.257, .282];
  const [w, d] = size;
  const group = new Group();
  group.position.set(position[0], .077, position[1]);
  group.rotation.y = directory ? position[2] : 0;
  group.add(plank(w + .013, d + .014, .006, .011, record.link ? palette.clay : palette.paper));
  const pivot = new Group();
  pivot.name = 'Paper_Hinge';
  pivot.position.set(0, .010, -d / 2);
  group.add(pivot);
  const paper = new Group();
  paper.position.z = d / 2;
  paper.add(plank(w, d, .007, .009, palette.paper), makePaperFace(record, w, d));
  pivot.add(paper);
  const pin = new Mesh(new CylinderGeometry(.014, .017, .016, 14), metal());
  pin.position.set(0, .021, -d / 2 + .007);
  pin.castShadow = true;
  group.add(pin);
  return { group, pivot, paper };
}
