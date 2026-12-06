import {WebGLRenderTarget, HalfFloatType, PCFShadowMap} from 'three';
import {SMAAPass} from 'three/addons/postprocessing/SMAAPass.js';
import {FXAAPass} from 'three/addons/postprocessing/FXAAPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {quality} from './tier-probe.mjs';

// These passes belong to the renderer, so crossing realms retains the same buffers.
export function createTierRenderer(renderer) {
  let source, output, aa, display, tier;
  function dispose() {
    for (const target of [source,output,aa,display]) target?.dispose();
    source=output=aa=display=null;
  }
  function apply(next) {
    if(next===tier)return;
    dispose(); tier=next;
    const spec=quality[tier];
    renderer.shadowMap.enabled=!!spec.shadow;
    // Three r187 implements filtered PCF; its retired PCFSoft enum aliases PCF.
    // Cinema uses the larger filter radius in addition to its 2048 map.
    renderer.shadowMap.type=PCFShadowMap;
    renderer.shadowMap.needsUpdate=true;
    if(spec.aa) {
      source=new WebGLRenderTarget(1,1,{type:HalfFloatType,samples:0});
      output=new WebGLRenderTarget(1,1,{type:HalfFloatType,samples:0,depthBuffer:false});
      aa=spec.aa==='SMAA' ? new SMAAPass() : new FXAAPass();
      display=new OutputPass();
    }
  }
  return {apply,dispose,render(scene,camera,key,width,height) {
    const spec=quality[tier];
    const scale=Math.min(devicePixelRatio,spec.dpr,Math.sqrt(spec.pixels/(width*height)));
    const w=Math.max(1,Math.floor(width*scale)),h=Math.max(1,Math.floor(height*scale));
    if(renderer.domElement.width!==w || renderer.domElement.height!==h)renderer.setSize(w,h,false);
    if(aa && (source.width!==w || source.height!==h)) {
      source.setSize(w,h);output.setSize(w,h);aa.setSize(w,h);
    }
    if(key.castShadow!==!!spec.shadow || key.shadow.mapSize.x!==spec.shadow) {
      key.shadow.dispose();key.shadow.map=null;
      key.castShadow=!!spec.shadow;key.shadow.mapSize.set(spec.shadow,spec.shadow);
      key.shadow.radius=tier==='cinema'?2:1;renderer.shadowMap.needsUpdate=true;
    }
    renderer.info.reset();
    renderer.setRenderTarget(source??null);
    renderer.render(scene,camera);
    if(tier==='cinema'){
      aa.render(renderer,output,source); display.renderToScreen=true;display.render(renderer,null,output);
    } else if(tier==='light'){
      display.renderToScreen=false;display.render(renderer,output,source);
      aa.renderToScreen=true;aa.render(renderer,null,output);
    }
  }};
}
