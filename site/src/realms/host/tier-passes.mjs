const passes = {};

export async function preparePasses(tier) {
  if (tier === 'read' || tier === 'lite') return;
  const aa = tier === 'cinema' ? 'SMAAPass' : 'FXAAPass';
  if (passes[aa]) return;
  const [antialias,output] = await Promise.all([
    tier === 'cinema' ? import('three/addons/postprocessing/SMAAPass.js')
      : import('three/addons/postprocessing/FXAAPass.js'),
    import('three/addons/postprocessing/OutputPass.js'),
  ]);
  passes[aa] = antialias[aa];
  passes.OutputPass = output.OutputPass;
}

export {passes};
