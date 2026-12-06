// Installed only by Playwright before page creation. Production never imports this file.
// Tag one texture in the mounted realm and omit its deletion exactly once when armed.
(() => {
  const gl = WebGL2RenderingContext.prototype;
  const textures = new Set(), bitmaps = new Set(), urls = new Set(), contexts = new Set();
  const create = gl.createTexture, remove = gl.deleteTexture;
  let arm = false, leaked = 0, zeroed = 0, dirty = 0;
  gl.createTexture = function() {
    const tex = create.call(this);
    if (tex) textures.add(tex);
    return tex;
  };
  gl.deleteTexture = function(tex) {
    if (arm && tex && textures.has(tex)) { arm=false; leaked++; return; }
    textures.delete(tex);
    return remove.call(this,tex);
  };
  const getContext=HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext=function(kind,...args) {
    const ctx=getContext.call(this,kind,...args);
    if (ctx && kind.startsWith('webgl')) contexts.add(ctx);
    return ctx;
  };
  const createBitmap=window.createImageBitmap, close=ImageBitmap.prototype.close;
  window.createImageBitmap=async (...args)=>{
    const image=await createBitmap(...args);bitmaps.add(image);return image;
  };
  ImageBitmap.prototype.close=function(){bitmaps.delete(this);return close.call(this);};
  const createURL=URL.createObjectURL,revoke=URL.revokeObjectURL;
  URL.createObjectURL=(blob)=>{const url=createURL.call(URL,blob);urls.add(url);return url;};
  URL.revokeObjectURL=url=>{urls.delete(url);return revoke.call(URL,url);};
  const removeNode=Element.prototype.remove;
  Element.prototype.remove=function() {
    if(this instanceof HTMLCanvasElement && this.parentElement?.classList.contains('realm-freeze')) {
      if(this.width===0 && this.height===0) zeroed++; else dirty++;
    }
    return removeNode.call(this);
  };
  window.__g2Fixture={
    arm(){arm=true;},
    read(){return {textures:textures.size,bitmaps:bitmaps.size,urls:urls.size,contexts:contexts.size,
      leaked,zeroed,dirty,preserved:[...contexts].some(ctx=>ctx.getContextAttributes()?.preserveDrawingBuffer)};},
  };
})();
