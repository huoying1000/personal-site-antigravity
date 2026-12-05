import { AdditiveBlending, Color, CylinderGeometry, DoubleSide, Group, Mesh, MeshStandardMaterial, ShaderMaterial, Vector3 } from 'three';
import { lampFixture } from './lighting-presets.js';

export function createDeskLamp() {
  const group = new Group();
  group.name = 'Paper_Desk_Lamp';
  const [x, y, z] = lampFixture.base;
  const [sx, sy, sz] = lampFixture.source;
  const painted = new MeshStandardMaterial({ color: '#7f8a70', roughness: .71 });
  const bronze = new MeshStandardMaterial({ color: '#ad926c', metalness: .52, roughness: .42 });
  const linen = new MeshStandardMaterial({
    color: '#e8dbc0', roughness: .86, side: DoubleSide, emissive: '#f0a85a', emissiveIntensity: 0,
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
  return { group, setGlow: intensity => { linen.emissiveIntensity = .42 * Math.min(1, intensity / .42); } };
}

// One translucent, depth-tested light volume anchored at the shade's opening.
export function createLampVolume() {
  const height = .122;
  const material = new ShaderMaterial({
    uniforms: { strength: { value: 0 }, amber: { value: new Color('#e89852') } },
    vertexShader: `
      varying vec3 eyeDirection;
      varying vec3 normalDirection;
      varying float depth;
      void main() {
        vec4 vertex = modelViewMatrix * vec4(position, 1.0);
        eyeDirection = -vertex.xyz;
        normalDirection = normalMatrix * normal;
        depth = 1.0 - uv.y;
        gl_Position = projectionMatrix * vertex;
      }
    `,
    fragmentShader: `
      uniform float strength;
      uniform vec3 amber;
      varying vec3 eyeDirection;
      varying vec3 normalDirection;
      varying float depth;
      void main() {
        float edge = abs(dot(normalize(eyeDirection), normalize(normalDirection)));
        float feather = smoothstep(0.04, 0.83, edge);
        float falloff = smoothstep(0.0, 0.16, depth) * (1.0 - smoothstep(0.22, 1.0, depth));
        gl_FragColor = vec4(amber, strength * feather * falloff);
        #include <colorspace_fragment>
      }
    `,
    transparent: true, depthWrite: false, side: DoubleSide, blending: AdditiveBlending,
  });
  material.forceSinglePass = true;
  const mesh = new Mesh(new CylinderGeometry(.051, .112, height, 40, 1, true), material);
  mesh.position.fromArray(lampFixture.source);
  mesh.position.y -= height / 2 + .003;
  mesh.rotateZ(-.24);
  mesh.visible = false;
  return { mesh, illuminate(amount) {
    const weight = Math.min(1, amount / .42);
    mesh.visible = weight > .08;
    material.uniforms.strength.value = .25 * weight ** 2;
  } };
}
