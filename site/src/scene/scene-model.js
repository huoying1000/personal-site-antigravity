import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export function parseSceneModel(buffer) {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  loader.register(parser => ({
    name: 'V11_B1_pivot_description',
    beforeRoot() {
      // r187 interprets extras.pivot as a 3D vector. B1 uses it as a label.
      for (const node of parser.json.nodes ?? []) {
        if (typeof node.extras?.pivot !== 'string') continue;
        const { pivot, ...extras } = node.extras;
        node.extras = { ...extras, pivotDescription: pivot };
      }
    },
  }));
  return loader.parseAsync(buffer, '');
}
