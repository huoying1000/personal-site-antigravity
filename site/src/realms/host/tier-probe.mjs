export const grades = ['cinema', 'light', 'lite', 'read'];
export const quality = {
  cinema: {dpr:2, pixels:3700000, shadow:2048, aa:'SMAA', rain:'refraction', caustics:'shader', bloom:true, grain:'shader', wind:'full', animals:'animated'},
  light: {dpr:1.5, pixels:2900000, shadow:1024, aa:'FXAA', rain:'mask-sequence', caustics:'mask-sequence', bloom:false, grain:'css', wind:'grouped', animals:'animated'},
  lite: {dpr:1, pixels:500000, shadow:0, aa:null, rain:'still', caustics:'still', bloom:false, grain:null, wind:'static', animals:'tap'},
  read: {dpr:0, pixels:0, shadow:0, aa:null, rain:'still', caustics:'still', bloom:false, grain:null, wind:'static', animals:'dom'},
};
export const capGrade = (grade, cap) => grades[Math.max(grades.indexOf(grade), grades.indexOf(cap))];

export function deviceCap(ua, touch) {
  const ios = /iPhone|iPod|iPad/.test(ua) || (/Macintosh/.test(ua) && touch > 1);
  const version = regex => Number((ua.match(regex)?.[1] ?? '999').replace('_','.'));
  if (ios && version(/(?:OS |Version\/)(\d+[._]\d+)/) < 16.4) return 'read';
  // The desktop study is the Blender room: the WeChat in-app browser reads the magazine, whatever its version.
  if (/MicroMessenger/.test(ua)) return 'read';
  if (ios) return 'light';
  if (/Firefox\//.test(ua)) return version(/Firefox\/(\d+)/) < 115 ? 'read' : 'light';
  if (/Chrom(?:e|ium)\//.test(ua)) {
    if (version(/Chrom(?:e|ium)\/(\d+)/) < 110) return 'read';
    return /Android/.test(ua) ? 'light' : 'cinema';
  }
  if (/Safari/.test(ua)) return version(/Version\/(\d+(?:\.\d+)?)/) < 16.4 ? 'read' : 'light';
  return 'lite';
}

export function stored(area, key, value) {
  try {
    const store = window[area];
    if (value === undefined) return store.getItem(key);
    if (value === null) store.removeItem(key);
    else store.setItem(key, value);
  } catch { /* Storage can be disabled in private browsing. */ }
}

// Use the eventual renderer context at thumbnail size. Read back a pixel to include
// completion of the instanced draw and fullscreen pass, not the display refresh rate.
const yieldProbe = () => globalThis.scheduler?.yield?.() ?? new Promise(resolve => setTimeout(resolve, 0));

async function warmup(gl, deadline) {
  const program = gl.createProgram(), shaders = [];
  const samples = [];
  try {
    for (const [type, source] of [
      [gl.VERTEX_SHADER, 'void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0.,1.); if(gl_InstanceID>0) gl_Position.xy=gl_Position.xy/16.+vec2(gl_InstanceID%16,gl_InstanceID/16)/8.-1.;}'],
      [gl.FRAGMENT_SHADER, 'precision mediump float;out vec4 c;void main(){c=vec4(fract(gl_FragCoord.xy*.01),.2,1.);}'],
    ]) {
      const shader = gl.createShader(type);
      shaders.push(shader);
      gl.shaderSource(shader, '#version 300 es\n'+source);
      gl.compileShader(shader);
      gl.attachShader(program,shader);
    }
    gl.linkProgram(program);
    await yieldProbe();
    if (!gl.getProgramParameter(program,gl.LINK_STATUS)) return Infinity;
    gl.useProgram(program);
    gl.viewport(0,0,Math.min(256,gl.drawingBufferWidth),Math.min(144,gl.drawingBufferHeight));
    const pixel=new Uint8Array(4);
    let sliceStart=performance.now();
    while (samples.length<12 && performance.now()<deadline) {
      const start=performance.now();
      gl.drawArraysInstanced(gl.TRIANGLES,0,3,256);
      gl.drawArrays(gl.TRIANGLES,0,3);
      gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
      samples.push(performance.now()-start);
      if (samples.length<12 && performance.now()-sliceStart>=8) {
        await yieldProbe();
        sliceStart=performance.now();
      }
    }
    samples.sort((a,b)=>a-b);
    return samples[Math.floor(samples.length/2)] ?? Infinity;
  } finally {
    gl.useProgram(null);
    gl.deleteProgram(program);
    for (const shader of shaders) gl.deleteShader(shader);
  }
}

export async function probeTier(openContext) {
  const start=performance.now();
  const cap=deviceCap(navigator.userAgent,navigator.maxTouchPoints);
  const forced=new URLSearchParams(location.search).get('grade');
  const pending=stored('sessionStorage','v18:gpu-init-pending')==='1';
  const saved=stored('localStorage','v18:tier:1');
  const preferred=grades.includes(forced) ? forced : pending ? 'lite' : grades.includes(saved) ? saved : null;
  const sessionCap=stored('sessionStorage','v18:runtime-cap');
  const result=(grade,p50=null)=>({grade:capGrade(capGrade(grade,cap),
    !grades.includes(forced) && grades.includes(sessionCap) ? sessionCap : 'cinema'), cap, p50,
    elapsedMs:performance.now()-start});
  if (cap==='read' || preferred==='read' || (!forced && sessionCap==='read')) return result('read');
  if (preferred) return result(preferred);
  const gl=openContext();
  if (!gl) return result('read');
  if (navigator.connection?.saveData) return result('lite');
  if (stored('localStorage','v12:desk-quality:1')==='low') return result('light');
  const coarse=matchMedia('(pointer: coarse)').matches;
  const mem=navigator.deviceMemory ?? (coarse?4:8), size=gl.getParameter(gl.MAX_TEXTURE_SIZE);
  const deadline=Math.min(start+180,performance.now()+160);
  await yieldProbe();
  const p50=await warmup(gl,deadline);
  if (!coarse && mem>=8 && size>=8192 && p50<=6) return result('cinema',p50);
  if (p50<=14 && size>=4096) return result(coarse && (mem<=4 || /iP(?:hone|ad|od)|Macintosh/.test(navigator.userAgent))?'lite':'light',p50);
  return result(p50<=22?'lite':'read',p50);
}

// Delay acceptance by one second so a subsequent hidden event can discard its
// preceding second as well. GPU timer queries are polled without blocking.
export function frameMonitor(gl, onSlow) {
  const ext=gl.getExtension('EXT_disjoint_timer_query_webgl2');
  const samples=[], pending=[];
  let skipUntil=0, timer, consecutive=0;
  const windows=[];
  function reset() {
    clearTimeout(timer); timer=undefined;
    for (const s of pending) if(s.query) gl.deleteQuery(s.query);
    pending.length=samples.length=0; consecutive=0;
  }
  function drain() {
    timer=undefined;
    const now=performance.now(), disjoint=ext && gl.getParameter(ext.GPU_DISJOINT_EXT);
    if(disjoint) for(const s of pending) if(s.query) {gl.deleteQuery(s.query);s.query=null;}
    while(pending.length && now-pending[0].at>=1000) {
      const s=pending[0];
      if (s.query && !gl.getQueryParameter(s.query,gl.QUERY_RESULT_AVAILABLE)) break;
      pending.shift();
      const gpu=s.query ? gl.getQueryParameter(s.query,gl.QUERY_RESULT)/1e6 : 0;
      if(s.query) gl.deleteQuery(s.query);
      samples.push(Math.max(s.cpu,gpu));
      if(samples.length===120) {
        const p95=samples.sort((a,b)=>a-b)[113];
        samples.length=0;
        windows.push(p95); if(windows.length>24)windows.shift();
        consecutive=p95>22 ? consecutive+1 : 0;
        if(consecutive===2) {reset(); onSlow(); break;}
      }
    }
    if(pending.length) timer=setTimeout(drain,Math.max(16,1001-(now-pending[0].at)));
  }
  return {
    windows, reset,
    visibility() {
      clearTimeout(timer);timer=undefined;
      const cutoff=performance.now()-1000;
      for(let i=pending.length-1;i>=0 && pending[i].at>=cutoff;i--) {
        const s=pending.pop(); if(s.query) gl.deleteQuery(s.query);
      }
      skipUntil=performance.now()+1000;
      if(pending.length) drain();
    },
    measure(draw) {
      const start=performance.now();
      if(document.hidden || start<skipUntil) return draw();
      const query=ext ? gl.createQuery() : null;
      if(query) gl.beginQuery(ext.TIME_ELAPSED_EXT,query);
      try {return draw();}
      finally {
        if(query) gl.endQuery(ext.TIME_ELAPSED_EXT);
        pending.push({at:start,cpu:performance.now()-start,query});
        if(timer===undefined)timer=setTimeout(drain,1001);
      }
    },
  };
}
