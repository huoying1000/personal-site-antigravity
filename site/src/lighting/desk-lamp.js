import { CylinderGeometry, DoubleSide, Group, Mesh, MeshStandardMaterial, Vector3 } from 'three';
import { lampFixture } from './lighting-presets.js';

export function createDeskLamp() {
  const group = new Group();
  group.name = 'Paper_Desk_Lamp';
  const [x, y, z] = lampFixture.base;
  const [sx, sy, sz] = lampFixture.source;
  const painted = new MeshStandardMaterial({ color: '#7f8a70', roughness: .71 });
  const bronze = new MeshStandardMaterial({ color: '#ad926c', metalness: .32, roughness: .52 });
  const linen = new MeshStandardMaterial({
    color: '#e8dbc0', roughness: .86, side: DoubleSide, emissive: '#e6a05e', emissiveIntensity: 0,
  });

  function add(name, geometry, material, position) {
    const part = new Mesh(geometry, material);
    part.name = name;
    part.position.set(...position);
    part.castShadow = true;
    part.receiveShadow = true;
    group.add(part);
    return part;
  }

  add('Lamp_Base', new CylinderGeometry(.042, .047, .014, 32), painted, [x, y + .007, z]);
  const top = new Vector3(sx + .008, sy + .047, sz);
  const bottom = new Vector3(x, y + .012, z);
  const stem = add('Lamp_Stem', new CylinderGeometry(.005, .007, top.distanceTo(bottom), 14),
    bronze, top.clone().lerp(bottom, .5).toArray());
  stem.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), top.clone().sub(bottom).normalize());
  add('Lamp_Cap', new CylinderGeometry(.018, .021, .010, 24), painted, [sx, sy + .071, sz]);
  add('Lamp_Linen_Shade', new CylinderGeometry(.020, .058, .061, 36, 1, true), linen, [sx, sy + .039, sz]);
  add('Lamp_Rim', new CylinderGeometry(.058, .058, .002, 36, 1, true), bronze, [sx, sy + .010, sz]);
  return { group, setGlow: intensity => { linen.emissiveIntensity = .24 * Math.min(1, intensity / .42); } };
}
