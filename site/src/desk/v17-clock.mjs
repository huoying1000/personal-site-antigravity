export { galleryTime as v17LightAt } from '../lighting/gallery-periods.js';

export function deskV17Enabled(){
  return new URLSearchParams(location.search).get('desk') !== 'v14';
}

export function v17MediaPath(base, kind, clock, fit){
  return base+'v17/plates/'+kind+'-'+clock+'-'+fit+'.webp';
}
