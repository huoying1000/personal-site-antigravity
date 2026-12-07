import {mountModel} from './realm-model.mjs';
export {default as roomUrl} from '../../scene/assets/room-c2.glb?url';

export function roomModule(id) {
  const overhead=id==='archive';
  return {mount(bytes,pose,signal,owner) {
    return mountModel(id,bytes,signal,owner,aspect=>{
      const portraitZoom = matchMedia('(orientation: portrait)').matches ? (overhead ? .85 : .88) : 1;
      const distance = (overhead ? 1.23 : 1.09) * Math.max(1, 1.32/aspect) * portraitZoom;
      const eye = overhead ? [.36,1.86,1.04] : [.20,.76,1.85];
      const at=[0,.20,-.035];
      return {at,eye:eye.map((v,i)=>at[i]+(v-at[i])*distance),fov:34};
    });
  }};
}
