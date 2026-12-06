// Installed with Playwright.addInitScript before any application module.
(() => {
  const raf=window.requestAnimationFrame.bind(window);
  const times=[];
  let callbacks=0, faultFrame, delay=0, injected=false, workFrames=0;
  window.requestAnimationFrame=fn=>raf(t=>{callbacks++;times.push(performance.now());injected=false;fn(t);});
  const gl=WebGL2RenderingContext.prototype;
  const bind=gl.bindFramebuffer;
  gl.bindFramebuffer=function(...args) {
    if(delay && !injected) {
      injected=true;workFrames++;
      const until=performance.now()+delay;
      while(performance.now()<until) { /* calibration-only busy work */ }
    }
    return bind.apply(this,args);
  };
  const get=HTMLCanvasElement.prototype.getContext;
  const contexts=new Set();
  HTMLCanvasElement.prototype.getContext=function(...args) {
    const ctx=get.apply(this,args);
    if(args[0]==='webgl2' && ctx)contexts.add(ctx);
    return ctx;
  };
  window.__g34={
    callbacksBetween(start,end){return times.filter(t=>t>=start && t<end).length;},
    get workFrames(){return workFrames;},
    get gpu(){
      const gl=[...contexts].find(c=>!c.isContextLost()), ext=gl?.getExtension('WEBGL_debug_renderer_info');
      return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : null;
    },
    get contexts(){return [...contexts].filter(c=>!c.isContextLost()).length;},
    work(ms){delay=ms;},
    leakAmbient(){function loop(){faultFrame=requestAnimationFrame(loop);}loop();},
    stopLeak(){cancelAnimationFrame(faultFrame);},
    visibility(hidden){
      Object.defineProperty(document,'hidden',{value:hidden,configurable:true});
      Object.defineProperty(document,'visibilityState',{value:hidden?'hidden':'visible',configurable:true});
      document.dispatchEvent(new Event('visibilitychange'));
    },
  };
})();
