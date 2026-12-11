import { createSerialQueue } from './serial-queue.mjs';
import { ResourceLedger, SharedLedger } from './resource-ledger.mjs';
import { routeIntent, Superseded, untilAborted, withTimeout } from './intents.mjs';

import {probeTier, grades, quality, capGrade, frameMonitor, stored} from './tier-probe.mjs';
import {createScheduler} from './scheduler.mjs';
import {createPalette,clockNow,paletteId} from '../../theme/palette-runtime.mjs';
import {attachHud, createDrawRate} from './debug-hud-loader.mjs';
import {createCover,captureStill} from './freeze-cover.mjs';
import {preparePasses} from './tier-passes.mjs';

const edges = {
  BOOT: ['POSTER'], POSTER: ['SHELL'], SHELL: ['PROBE'], PROBE: ['READ_ONLY', 'LOADING'],
  LOADING: ['LIVE_IDLE', 'FAILED'], LIVE_IDLE: ['LIVE_ACTIVE', 'HIDDEN', 'APPROACH', 'CONTEXT_LOST'],
  LIVE_ACTIVE: ['LIVE_IDLE', 'HIDDEN', 'APPROACH', 'CONTEXT_LOST'], HIDDEN: ['LIVE_IDLE'],
  APPROACH: ['FREEZE'], FREEZE: ['RELEASE'], RELEASE: ['FETCH'], FETCH: ['MOUNT', 'FAILED'],
  MOUNT: ['REVEAL', 'FAILED'], REVEAL: ['LIVE_IDLE'], FAILED: ['READ_ONLY'],
  CONTEXT_LOST: ['READ_ONLY'], READ_ONLY: ['LOADING'],
};

const unbuiltRooms = ['conservatory', 'archive'];
export class IllegalTransition extends Error {
  constructor(from, to) {
    super('Illegal realm transition: ' + from + ' → ' + to);
    this.name = 'IllegalTransition';
  }
}

function release(slot) {
  if (!slot) return;
  try {
    slot.realm?.stop();
  } finally {
    try { slot.realm?.dispose(); } finally { slot.ledger.drain(); }
  }
}

let siteHost;
/** Bootstrap supplies ports once. Route adapters reuse the same host. */
export function getRealmHost(ports) {
  if (!siteHost && !ports) throw new Error('Initialize the realm host before requesting a route');
  return siteHost ??= new RealmHost(ports);
}

/** One site-owned instance. The renderer, rendering operations and DOM router are injected. */
export class RealmHost {
  #state = 'BOOT';
  #slot = null;
  #lastIntent = null;
  #covered = false;
  #controller;
  #generation = 0;
  #queue = createSerialQueue();
  #log = [];
  #ports;
  #global = false;
  #background = false;
  /** Why the page fell back to DOM: 'nowebgl' | 'contextlost' | 'assets404'. null = a reader's own choice (read grade). */
  faultReason = null;

  constructor(ports) {
    this.#ports = ports;
    this.#log.push({ from: '[*]', to: 'BOOT', reason: 'transition', generation: 0 });
    this.canvas = ports.canvas;
    this.renderer = ports.renderer;
    this.scheduler = ports.scheduler;
    this.period = ports.period;
    this.palette = ports.palette;
    this.sharedLedger = new SharedLedger();
    this.tier = null;
    this.timeoutMs = (ports.mobile ?? globalThis.matchMedia?.('(pointer: coarse)').matches) ? 10000 : 8000;
    if (new URLSearchParams(globalThis.location?.search).get('debug') !== null && globalThis.window) {
      window.__v18Debug ??= {};
      window.__v18Debug.realmHost = () => this.diagnostics();
    }
  }
  get state() { return this.#state; }
  get active() { return this.#slot?.realm ?? null; }
  diagnostics() {
    return { tier:this.tier, probe:this.probe, policy:quality[this.tier], windows:this.monitor?.windows.slice(),
      reasons:this.scheduler?.reasons, state: this.state, generation: this.#generation, realm: this.active?.id ?? null,
      covered: this.#covered, ledger: this.#slot?.ledger.counts() ?? {}, shared: this.sharedLedger.counts(),
      events: this.#log.map(event => ({ ...event })) };
  }
  #record(to, reason) {
    this.#log.push({ from: this.state, to, reason, generation: this.#generation, at: performance.now() });
    if (this.#log.length > 128) this.#log.shift();
  }
  transition(to) {
    if (!edges[this.state].includes(to)) {
      this.#record(to, 'IllegalTransition');
      throw new IllegalTransition(this.state, to);
    }
    this.#record(to, 'transition');
    this.#state = to;
    this.scheduler?.suspend('layer',to==='HIDDEN' || to==='READ_ONLY');
  }
  // Exceptional exits roll back to the last resource ownership boundary. They
  // are recorded separately and are never legal lifecycle transitions for callers.
  /** Every DOM route carries the failure reason (when there is one) so the page can pick the right fault copy. */
  #dom(intent, signal) {
    return this.#ports.openDomRoute(this.faultReason ? { ...intent, reason: this.faultReason } : intent, signal);
  }
  #recover(to, reason) {
    if (this.state !== to) {
      this.#record(to, reason);
      this.#state = to;
    }
  }
  selectTier(tier) {
    this.transition(tier === 'read' ? 'READ_ONLY' : 'LOADING');
    this.tier = tier;
  }
  #pendingTier;
  #tierRequest = 0;
  async changeTier(grade, manual=true) {
    if(!grades.includes(grade))return;
    const next=capGrade(grade,this.probe?.cap??'cinema');
    const request=++this.#tierRequest;
    if(manual) {
      stored('localStorage','v18:tier:1',grade);
      stored('sessionStorage','v18:runtime-cap',null);
    } else {
      stored('sessionStorage','v18:runtime-cap',next);
    }
    if(next!=='read' && this.#ports.ensureGraphics) await this.#ports.ensureGraphics(next);
    if(request!==this.#tierRequest)return;
    this.#pendingTier=next;
    await this.#applyPending();
  }
  async #applyPending() {
    if(!this.#pendingTier || this.#controller || this.scheduler?.reasons?.includes('tween') ||
        !['LIVE_IDLE','READ_ONLY'].includes(this.state))return;
    const next=this.#pendingTier;
    this.#pendingTier=null;
    if(next===this.tier)return;
    if(next==='read') {
      this.#releaseActive();
      this.#recover('READ_ONLY','grade-read');
      this.sharedLedger.flushDeferred();
      this.#ports.cover.clear();
      this.#ports.applyTier(next);
      this.tier=next;
      this.faultReason=null; // the reader chose the read grade
      await this.#dom({ ...this.#lastIntent, initial: false });
    } else if(this.state==='READ_ONLY'){
      if(!this.#ports.applyTier(next)){this.#ports.applyTier('read');return;}
      this.faultReason=null;
      this.selectTier(next);
      await this.request(this.#lastIntent??{realm:'study',iface:'I-01',pose:'study.overview',focusKey:'study'});
    } else {
      this.#ports.applyTier(next);
      this.tier=next;
      this.scheduler.invalidate();
    }
  }
  settled() {void this.#applyPending();}
  setHidden(hidden) {
    this.#background = hidden;
    if (hidden && this.state.startsWith('LIVE_')) this.transition('HIDDEN');
    if (!hidden && !this.#global && this.state === 'HIDDEN') {this.transition('LIVE_IDLE');void this.#applyPending();}
  }
  closeGlobal() {
    if (!this.#global) return;
    this.#ports.closeGlobalLayer();
    this.#global = false;
    if (!this.#background && this.state === 'HIDDEN') this.transition('LIVE_IDLE');
  }
  #releaseActive() {
    const old = this.#slot;
    this.#slot = null;
    release(old);
    if (old) this.#ports.onRelease?.(old);
  }
  contextLost(intent) {
    if (this.state === 'READ_ONLY') return;
    if (edges[this.state].includes('CONTEXT_LOST')) this.transition('CONTEXT_LOST');
    else this.#recover('CONTEXT_LOST','context-lost');
    this.#controller?.abort();
    this.#releaseActive();
    this.faultReason='contextlost';
    return this.#readOnly(intent);
  }
  #readOnly(intent) {
    if (this.#global) this.closeGlobal();
    this.#ports.cover.clear();
    this.#covered = false;
    this.sharedLedger.flushDeferred();
    this.transition('READ_ONLY');
    this.tier='read';
    this.#ports.applyTier?.('read');
    return this.#dom(intent);
  }
  /** A page-level failure the host cannot see itself (the catalog 404): same exit as a failed request, no stored preference. */
  async fault(reason) {
    const home = this.#lastIntent ?? { realm: 'study', iface: 'I-01', pose: 'study.overview', focusKey: 'study' };
    this.faultReason = reason;
    if (this.state === 'READ_ONLY') return this.#dom(home);
    this.#controller?.abort();
    this.#recover('FAILED', reason);
    this.#releaseActive();
    return this.#readOnly(home);
  }
  async request(intent) {
    const gen = ++this.#generation;
    this.#ports.onIntent?.(intent);
    this.#controller?.abort(new Superseded());
    const controller = this.#controller = new AbortController();
    const signal = controller.signal;
    const check = () => {
      if (gen !== this.#generation) throw new Superseded();
      signal.throwIfAborted();
    };
    try {
      await withTimeout(() => {
        if (this.state === 'READ_ONLY' || this.tier === 'read') {
          if(intent.realm!=='global')this.#lastIntent=intent;
          return this.#dom(intent, signal);
        }
        return this.#queue.run(async () => {
          check();
          try {
            await this.#dispatch(intent, { signal, check });
            check();
          } catch (error) {
            if (error instanceof IllegalTransition || error instanceof AggregateError) throw error;
            if (signal.reason instanceof Superseded || error instanceof Superseded || error.name === 'AbortError') {
              if (this.state !== 'HIDDEN' && this.state !== 'READ_ONLY' && this.state !== 'FAILED') {
                this.#recover(this.active ? 'LIVE_IDLE' : 'LOADING', 'interrupted');
              }
            }
            throw error;
          }
        });
      }, this.timeoutMs, controller, this.#ports.clock);
      check();
    } catch (error) {
      if (error instanceof IllegalTransition || error instanceof AggregateError) throw error;
      if (gen !== this.#generation || error instanceof Superseded || error.name === 'AbortError') return;
      if (this.state === 'READ_ONLY') throw error;
      if (edges[this.state].includes('FAILED')) this.transition('FAILED');
      else this.#recover('FAILED', error.name);
      this.#releaseActive();
      this.faultReason='assets404';
      await this.#readOnly(intent);
    } finally {
      if (this.#controller === controller) {this.#controller=null; await this.#applyPending();}
    }
  }
  async #dispatch(intent, job) {
    job.check();
    this.scheduler?.suspend('reader',false);
    if (this.#global) this.closeGlobal();
    // Hidden pages can receive history changes. Stop rendering again at delivery.
    if (this.state === 'HIDDEN') this.transition('LIVE_IDLE');
    let route = routeIntent(this.state, this.tier, this.active?.id, intent);
    // 20.1-pre C12: rooms that are not built yet open the placeholder page (the same one the paper tier shows) instead
    // of the temporary scene. A live realm keeps rendering behind it like it does behind the magazine.
    if (unbuiltRooms.includes(intent.screen)) {
      if (route === 'resume') route = 'dom';
      else if (route === 'local' || route === 'handoff') route = 'global';
    }
    if (route === 'dom') {
      await this.#dom(intent, job.signal);
      job.check();
      return;
    }
    if (route === 'resume') {
      if (this.state !== 'LOADING') {
        this.#record('LOADING', 'IllegalTransition');
        throw new IllegalTransition(this.state, 'LOADING');
      }
      // A global or foreign reader intent may supersede a fetch after RELEASE.
      // Rebuild the previous physical realm behind the retained still first.
      const restore = this.#lastIntent && (intent.realm === 'global' ||
        (intent.iface === 'I-02' && this.#lastIntent.realm !== 'study'));
      if (!restore && intent.realm === 'global') {
        await this.#dom(intent, job.signal);
        job.check();
        return;
      }
      await this.#handoff(restore ? this.#lastIntent : intent, job, true);
      job.check();
      route = routeIntent(this.state, this.tier, this.active.id, intent);
      // The mount already placed the camera at the requested pose.
      if (!restore) route = 'mounted';
    }
    switch (route) {
      case 'local':
        this.#ports.onMount?.(intent.realm);
        this.#ports.palette?.begin?.(intent.realm,true);
        await this.active.goto(intent.pose, job.signal);
        job.check();
        this.#lastIntent = intent;
        break;
      case 'global':
        this.transition('HIDDEN');
        this.#global = true;
        await this.#ports.openGlobalLayer(intent, job.signal);
        job.check();
        break;
      case 'reader':
        this.scheduler?.suspend('reader',true);
        await this.#ports.openRead2D(intent, job.signal);
        job.check();
        break;
      case 'handoff':
        await this.#handoff(intent, job, false);
        job.check();
        break;
    }
    if (['mounted', 'local', 'handoff'].includes(route)) {
      await this.#ports.openInterface(intent, job.signal);
      job.check();
    }
    if (this.#covered) {
      await this.#reveal(job);
      job.check();
    }
    if (this.#background && this.state.startsWith('LIVE_')) this.transition('HIDDEN');
    if (route !== 'global' && route !== 'reader') {
      await this.#ports.restoreFocus(intent, job.signal);
      job.check();
    }
  }
  async #reveal(job) {
    await this.#ports.cover.fadeOut(this.#ports.reducedMotion?.() ? 0 : 160, job.signal);
    job.check();
    this.#covered = false;
    this.#slot?.realm.draw?.();
    this.sharedLedger.flushDeferred();
  }
  async #handoff(intent, job, loading) {
    const ports = this.#ports;
    ports.palette?.begin?.(intent.realm, (!this.active && !this.#covered) || ports.reducedMotion?.());
    if (!loading) {
      this.transition('APPROACH');
      ports.onApproach?.();
      await this.active.approach?.(intent.via, job.signal);
      job.check();
      this.transition('FREEZE');
      if (!this.#covered) {
        const visible = ports.cover.show(ports.captureStill(this.active, { maxEdge: 1024 }), job.signal);
        this.#covered = ports.cover.visible ?? false;
        await visible;
        job.check();
        this.#covered = true;
      }
      this.transition('RELEASE');
      this.#releaseActive();
      this.renderer.renderLists.dispose();
      this.transition('FETCH');
    }
    const bytes = await untilAborted(signal => ports.assetBytes.read(intent.realm, signal), job.signal);
    job.check();
    if (!loading) this.transition('MOUNT');
    let slot = { realm: null, ledger: new ResourceLedger() };
    try {
      slot.realm = await ports.realmModules[intent.realm].mount(bytes, intent.pose, job.signal,
        { ledger: slot.ledger, shared: this.sharedLedger, host: this });
      job.check();
      ports.onMount?.(intent.realm);
      await ports.compileAndDrawFirstFrame(slot.realm, job.signal);
      job.check();
      this.#slot = slot;
      slot = null;
      this.#lastIntent = intent;
      if (!loading) this.transition('REVEAL');
      if (!loading || this.#covered) await this.#reveal(job);
      else this.sharedLedger.flushDeferred();
      job.check();
      this.transition('LIVE_IDLE');
    } finally {
      release(slot);
      if (this.state === 'READ_ONLY') this.sharedLedger.flushDeferred();
    }
  }
}

/** Browser-only ports stay behind the v18 switch. Pure host tests never create a context. */
// r10 trial (?study=blender): desktop only. A phone asking for the study goes straight to the quick-read magazine,
// before any tier choice or study download (location.replace, so Back does not bounce into the study).
const blenderPhone=()=>new URLSearchParams(location.search).get('study')==='blender' &&
  matchMedia('(max-width: 760px), (pointer: coarse) and (max-width: 1100px)').matches;
export async function mountBrowserHost({stage,canvas,onTier,markGPU,openInterface,openDomRoute,openGlobalLayer,closeGlobalLayer,restoreFocus,onIntent,onApproach,onMount}) {
  if(blenderPhone() && /^#?\/?(study)?$/.test(location.hash)) location.replace(location.pathname+location.search+'#/magazine');
  const palette=createPalette(stage.parentElement);
  const reducedMotion=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cover=createCover(stage,palette,reducedMotion,()=>host.active?.draw(),()=>host.scheduler);
  let renderer, gl, scheduler, graphics;
  async function ensureGraphics(tier) {
    [graphics] = await Promise.all([graphics ?? import('./browser-graphics.mjs'),preparePasses(tier)]);
  }
  function openContext() {
    markGPU(true);
    try { return gl=canvas.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'high-performance'}); }
    catch { return null; }
  }
  function lost(event) {
    event.preventDefault();
    host.contextLost({realm:host.active?.id??'study'});
  }
  function applyTier(next) {
    if(next==='read'){
      scheduler?.dispose();scheduler=host.scheduler=null;
      host.monitor?.reset();host.monitor=null;
      host.pipeline?.dispose();host.pipeline=null;
      canvas.removeEventListener('webglcontextlost',lost);
      renderer?.dispose();
      if(gl) {
        gl.getExtension('WEBGL_lose_context')?.loseContext();
        const fresh=canvas.cloneNode(false);
        canvas.replaceWith(fresh);canvas=ports.canvas=host.canvas=fresh;
      }
      gl=renderer=host.renderer=ports.renderer=null;
      onTier(next);return true;
    }
    if(!renderer){
      if(!gl && !openContext())return false;
      try{renderer=new graphics.WebGLRenderer({canvas,context:gl,antialias:false,alpha:false});}
      catch{return false;}
      renderer.toneMapping=graphics.AgXToneMapping;renderer.shadowMap.autoUpdate=false;renderer.info.autoReset=false;
      host.renderer=ports.renderer=renderer;
      host.pipeline=graphics.createTierRenderer(renderer);
      host.monitor=frameMonitor(gl,()=>{const index=grades.indexOf(host.tier);
        if(index>=0 && index<3)void host.changeTier(grades[index+1],false);});
      canvas.addEventListener('webglcontextlost',lost);
      scheduler=host.scheduler=createScheduler({canvas,reduced:reducedMotion,onIdle:()=>host.settled(),
        draw:()=>{
          drawRate?.tick();
          if(host.state==='LIVE_IDLE')host.active?.draw();},
        clock:()=>{if(host.state==='LIVE_IDLE' && host.active) {
          host.period=clockNow();palette.begin(host.active.id,true);
        }}});
    }
    host.monitor.reset();host.pipeline.apply(next);scheduler.setTier(next);onTier(next);return true;
  }
  const debugParam=new URLSearchParams(location.search).get('debug');
  const debug=debugParam!==null;
  const drawRate=debug?createDrawRate():null;
  // Host lifetime: debug attachments (the HUD) end here; dispose() is idempotent and also runs on a final pagehide.
  const lifetime=new AbortController();
  const historyLog=[];
  async function read(url,signal,method) {
    const response=await fetch(url,{signal});
    if (!response.ok) throw Error('Realm asset unavailable: '+response.status);
    return response[method]();
  }
  const room = id => ({async mount(...args) {
    const {roomModule} = await import('../temp/v17-room.realm.mjs');
    return roomModule(id).mount(...args);
  }});
  const ports={canvas,renderer,applyTier,ensureGraphics,palette,period:clockNow(),cover,captureStill,reducedMotion,
    realmModules:{study:{async mount(...args) {
      if (args[0].studyBlender) {
        const {studyBlenderModule} = await import('../study-blender/study-blender.realm.mjs');
        return studyBlenderModule.mount(...args);
      }
      if (args[0].studyC) {
        const {studyCModule} = await import('../study-c/study-c.realm.mjs');
        return studyCModule.mount(...args);
      }
      const {deskModule} = await import('../temp/v17-desk.realm.mjs');
      return deskModule.mount(...args);
    }},conservatory:room('conservatory'),archive:room('archive')},
    assetBytes:{async read(id,signal) {
      if (id !== 'study') {
        const {roomUrl} = await import('../temp/v17-room.realm.mjs');
        return {model:await read(roomUrl,signal,'arrayBuffer')};
      }
      const {studyFit,studyImages,studyModel,studyViews,studyC,studyBlender,studyCModel,studyCScene,studyCBase,studyCLightmap} = await import('../temp/study-assets.mjs');
      if (studyBlender()) {
        // r10: desktop only. Phones never download the study; they go straight to the quick-read magazine
        // (location.replace, so Back does not bounce into the study again).
        if(blenderPhone()){
          location.replace(location.pathname+location.search+'#/magazine');
          throw new DOMException('study-blender: phone goes to the magazine','AbortError');
        }
        const b=import.meta.env.BASE_URL+'v18/study-blender/', narrow=canvas.clientWidth<canvas.clientHeight;
        const q=new URLSearchParams(location.search), clock=clockNow();
        const period=q.get('lp')??(clock.mix>=.5?clock.second:clock.first);
        const [model,setup,lightmap]=await Promise.all([read(b+'study-desktop.glb',signal,'arrayBuffer'),
          read(b+'scene.json',signal,'json'), read(b+'lm-'+period+'.webp',signal,'blob')]);
        return {studyBlender:true,model,setup,lightmap,period,narrow,resourcePath:new URL(b,location.href).href};
      }
      if (studyC()) {
        const [model,setup,lightmap]=await Promise.all([read(studyCModel,signal,'arrayBuffer'), read(studyCScene,signal,'json'), read(studyCLightmap,signal,'blob')]);
        return {studyC:true,model,setup,lightmap,resourcePath:new URL(studyCBase,location.href).href,
          narrow:canvas.clientWidth<canvas.clientHeight};
      }
      const period=clockNow();
      const plate=period.mix>=.5?period.second:period.first;
      const fit=studyFit(canvas);
      const loadImages=(size,job)=>Promise.all(studyImages(plate,size).map(url=>read(url,job,'blob')));
      const [model,setup,images]=await Promise.all([
        read(studyModel,signal,'arrayBuffer'), read(studyViews,signal,'json'), loadImages(fit,signal),
      ]);
      return {model,setup,images,fit,loadImages};
    }},
    compileAndDrawFirstFrame(realm,signal) { signal.throwIfAborted(); realm.draw(); markGPU(false); },
    openInterface,openDomRoute,openGlobalLayer,openRead2D:openGlobalLayer,closeGlobalLayer,restoreFocus,onIntent,onApproach,onMount,
    onRelease:debug ? (old)=>{historyLog.push({realm:old.realm?.id,counts:old.ledger.counts(),
      cover:cover.visible,time:performance.now()}); if(historyLog.length>80)historyLog.shift();} : null,
  };
  const host=getRealmHost(ports);
  host.motionMs=()=>reducedMotion()?0:matchMedia('(max-width: 650px), (pointer: coarse)').matches?550:650;
  host.transition('POSTER'); host.transition('SHELL'); host.transition('PROBE');
  let noWebGL=false;
  host.probe=await probeTier(()=>{const context=openContext();if(!context)noWebGL=true;return context;});
  if(noWebGL)host.faultReason='nowebgl';
  const initial=host.probe.grade;
  host.selectTier(initial);
  if(initial!=='read') await ensureGraphics(initial);
  if(!applyTier(initial)){
    host.faultReason??='nowebgl';
    host.transition('FAILED');host.transition('READ_ONLY');host.tier='read';applyTier('read');
  }
  palette.begin('study',true);
  new ResizeObserver(()=>scheduler?.invalidate()).observe(stage);
  document.addEventListener('visibilitychange',()=>{
    host.monitor?.visibility();host.setHidden(document.hidden);
  });
  window.addEventListener('pageshow',()=>scheduler?.invalidate());
  if (debug) {
    window.__v18Debug.activity=reason=>scheduler?.begin(reason);
    window.__v18Debug.graphics=()=>({buffer:[canvas.width,canvas.height],live:!!renderer,
      shadow:host.active?.scene.children.find(obj=>obj.isDirectionalLight)?.shadow.mapSize.x,
      shadowEnabled:renderer?.shadowMap.enabled, gpuTimer:!!gl?.getExtension('EXT_disjoint_timer_query_webgl2')});
    window.__v18Debug.resources=()=>({released:historyLog.slice(),
      memory:{...renderer?.info.memory}, programs:renderer?.info.programs.length,
      render:{...renderer?.info.render},stills:stage.querySelectorAll('.realm-freeze canvas').length,
      time:performance.now()});
    window.__v18Debug.scene=()=>host.active?.scene??null;
    window.__v18Debug.hud=()=>{
      const windows=host.monitor?.windows;
      return {tier:host.tier,state:host.state,generation:host.diagnostics().generation,realm:host.active?.id??null,
        palette:paletteId(host.active?.id??'study',document.documentElement.dataset.period),
        ledger:host.active?.id?host.diagnostics().ledger:{},stills:stage.querySelectorAll('.realm-freeze canvas').length,
        info:renderer?{geometries:renderer.info.memory.geometries,textures:renderer.info.memory.textures,programs:renderer.info.programs?.length}:null,
        p95:windows?.length?windows[windows.length-1]:null,rafPerSecond:drawRate.perSecond()};
    };
    if(debugParam==='hud')host.hud=attachHud(()=>import('./debug-hud.mjs'),window.__v18Debug.hud,lifetime.signal);
  }
  host.dispose=()=>lifetime.abort();
  window.addEventListener('pagehide',event=>{if(!event.persisted)host.dispose();},{signal:lifetime.signal});
  return host;
}
