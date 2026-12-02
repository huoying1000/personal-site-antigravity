export function disposeModel(model) {
  if (!model) return;
  const geometries = new Set();
  const materials = new Set();
  const textures = new Set();
  const bitmaps = new Set();
  model.traverse(object => {
    if (object.geometry) geometries.add(object.geometry);
    (Array.isArray(object.material) ? object.material : [object.material]).forEach(material => {
      if (!material) return;
      materials.add(material);
      Object.values(material).forEach(value => {
        if (!value?.isTexture) return;
        textures.add(value);
        if (typeof value.image?.close === 'function') bitmaps.add(value.image);
      });
    });
  });
  geometries.forEach(value => value.dispose());
  materials.forEach(value => value.dispose());
  textures.forEach(value => value.dispose());
  bitmaps.forEach(value => value.close());
}

