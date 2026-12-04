import musicUrl from './assets/wood-desk-loop.mp3?url';
import cardUrl from './assets/sfx01_card_lift.wav?url';
import pageUrl from './assets/sfx02_page_turn.wav?url';
import drawerUrl from './assets/sfx03_drawer_slide.wav?url';
import clothUrl from './assets/sfx04_cloth_drop.wav?url';
import tagUrl from './assets/sfx05_tag_land.wav?url';

const preferenceKey = 'v11:sound:1';
const defaults = { muted: false, musicOn: true, effectsOn: true, musicVolume: 7, effectsVolume: 35 };
const urls = { music: musicUrl, card: cardUrl, now: pageUrl, make: drawerUrl, interest: clothUrl, person: tagUrl };
const effects = ['card', 'now', 'make', 'interest', 'person'];
const musicFadeSeconds = .28;
const validVolume = value => Number.isInteger(value) && value >= 0 && value <= 100;

function readPreferences() {
  try {
    const saved = JSON.parse(localStorage.getItem(preferenceKey));
    const settings = { ...defaults };
    for (const [key, fallback] of Object.entries(defaults)) {
      const value = saved?.[key];
      if (typeof fallback === 'boolean' ? typeof value === 'boolean' : validVolume(value)) settings[key] = value;
    }
    return settings;
  } catch {
    return { ...defaults };
  }
}

let preferences = readPreferences();
let snapshot = { ...preferences, access: 'idle', music: 'idle', effects: 'idle' };
const listeners = new Set();
const buffers = new Map();
const loading = new Set();
const failures = new Set();

let context;
let musicGain;
let effectsGain;
let wanted = false;
let unlockedThisVisit = false;
let resumePending = false;
let resumeFailed = false;
let pageAway = false;
let musicVoice;
let musicOffset = 0;
let activeCue;
let shortVoice;
let lastShortAt = -Infinity;

function publish(changes) {
  if (Object.entries(changes).every(([key, value]) => snapshot[key] === value)) return;
  snapshot = { ...snapshot, ...changes };
  for (const listener of listeners) listener();
}

const visible = () => !pageAway && !document.hidden;
const accessible = () => wanted && visible() && context?.state === 'running';
const musicEnabled = () => !preferences.muted && preferences.musicOn && preferences.musicVolume > 0;
const effectsEnabled = () => !preferences.muted && preferences.effectsOn && preferences.effectsVolume > 0;

function loadBuffer(id) {
  if (buffers.has(id) || loading.has(id) || failures.has(id)) return;
  const audio = context;
  loading.add(id);
  fetch(urls[id]).then(response => {
    if (!response.ok) throw new Error('Audio resource failed');
    return response.arrayBuffer();
  }).then(data => audio.decodeAudioData(data)).then(buffer => {
    buffers.set(id, buffer);
  }).catch(() => {
    failures.add(id);
  }).finally(() => {
    loading.delete(id);
    synchronize();
  });
}

function stopMusic() {
  if (!musicVoice) return;
  const { source, gain, started, offset } = musicVoice;
  musicVoice = null;
  const now = context.currentTime;
  const end = now + musicFadeSeconds;
  const currentLevel = Math.min(1, Math.max(0, (now - started) / musicFadeSeconds));
  musicOffset = (offset + Math.max(0, end - started)) % source.buffer.duration;
  gain.gain.cancelScheduledValues(now);
  gain.gain.setValueAtTime(currentLevel, now);
  gain.gain.linearRampToValueAtTime(0, end);
  try { source.stop(end); } catch {}
}

function startMusic() {
  const source = context.createBufferSource();
  source.buffer = buffers.get('music');
  source.loop = true;
  const gain = context.createGain();
  source.connect(gain);
  gain.connect(musicGain);
  source.onended = () => {
    source.disconnect();
    gain.disconnect();
  };
  const now = context.currentTime;
  gain.gain.setValueAtTime(0, now);
  gain.gain.linearRampToValueAtTime(1, now + musicFadeSeconds);
  try {
    source.start(now, musicOffset);
    musicVoice = { source, gain, started: now, offset: musicOffset };
  } catch {
    source.disconnect();
    gain.disconnect();
    failures.add('music');
  }
}

function synchronize() {
  if (wanted && context?.state === 'running') {
    unlockedThisVisit = true;
    resumeFailed = false;
  }
  const canPlay = accessible();
  if (!canPlay || !musicEnabled()) stopMusic();
  if (canPlay && musicEnabled() && !failures.has('music')) {
    if (!buffers.has('music')) loadBuffer('music');
    else if (!musicVoice) startMusic();
  }
  if (canPlay && effectsEnabled()) for (const cue of effects) loadBuffer(cue);

  const trackStatus = (enabled, ready, failed) => {
    if (!wanted) return 'idle';
    if (!enabled) return 'off';
    if (!canPlay) return resumeFailed ? 'error' : visible() ? 'loading' : 'paused';
    if (failed) return 'error';
    return ready ? 'ready' : 'loading';
  };
  publish({
    access: !wanted ? 'idle' : resumeFailed ? 'error' : context?.state === 'running' ? 'unlocked' : 'loading',
    music: musicVoice ? 'playing' : trackStatus(musicEnabled(), false, failures.has('music')),
    effects: trackStatus(effectsEnabled(), effects.every(id => buffers.has(id)), effects.some(id => failures.has(id))),
  });
}

function resumeAudio() {
  if (!wanted || !visible() || !context || resumePending || context.state === 'running') {
    synchronize();
    return;
  }
  resumePending = true;
  context.resume().catch(() => { resumeFailed = true; }).finally(() => {
    resumePending = false;
    synchronize();
  });
  synchronize();
}

function enable() {
  wanted = true;
  resumeFailed = false;
  failures.clear();
  try {
    if (!context || context.state === 'closed') {
      const Audio = window.AudioContext || window.webkitAudioContext;
      if (!Audio) throw new Error('Web Audio unavailable');
      context = new Audio();
      musicGain = context.createGain();
      effectsGain = context.createGain();
      musicGain.gain.value = preferences.musicVolume / 100;
      effectsGain.gain.value = preferences.effectsVolume / 100;
      musicGain.connect(context.destination);
      effectsGain.connect(context.destination);
      context.addEventListener('statechange', synchronize);
    }
    resumeAudio();
  } catch {
    resumeFailed = true;
    synchronize();
  }
}

function setPreference(key, value) {
  if (!Object.hasOwn(defaults, key)) return;
  if (typeof defaults[key] === 'boolean' ? typeof value !== 'boolean' : !validVolume(value)) return;
  if (preferences[key] === value) return;
  preferences = { ...preferences, [key]: value };
  try { localStorage.setItem(preferenceKey, JSON.stringify(preferences)); } catch { /* Preferences are optional. */ }

  if (context && context.state !== 'closed') {
    const now = context.currentTime;
    musicGain.gain.setTargetAtTime(preferences.musicVolume / 100, now, .012);
    effectsGain.gain.setTargetAtTime(preferences.effectsVolume / 100, now, .012);
  }
  if (!effectsEnabled()) cancelCue(undefined, true);
  publish(preferences);
  synchronize();
}

export function cancelCue(ticket, immediate = false) {
  if (ticket && ticket !== activeCue) return;
  activeCue = undefined;
  if (!shortVoice) return;
  const { source, gain, fading } = shortVoice;
  if (fading && !immediate) return;
  const now = context.currentTime;
  if (immediate && now >= (shortVoice.stopAt ?? Infinity)) return;
  const stopAt = now + (immediate ? 0 : .03);
  shortVoice.stopAt = stopAt;
  shortVoice.fading = true;
  gain.gain.cancelScheduledValues(now);
  gain.gain.setValueAtTime(immediate ? 0 : 1, now);
  if (!immediate) gain.gain.linearRampToValueAtTime(0, stopAt);
  source.stop(stopAt);
}

export function beginCue(id) {
  cancelCue();
  if (!effects.includes(id) || !accessible() || !effectsEnabled()) return undefined;
  const cue = { id, consumed: false };
  activeCue = cue;
  return cue;
}

export function playCue(ticket) {
  if (!ticket || ticket !== activeCue || ticket.consumed) return;
  ticket.consumed = true;
  if (!accessible() || !effectsEnabled() || !buffers.has(ticket.id)) return;
  const now = context.currentTime;
  if (now - lastShortAt < .12) return;
  if (shortVoice && (!shortVoice.fading || shortVoice.stopAt > now)) return;
  const source = context.createBufferSource();
  const gain = context.createGain();
  source.buffer = buffers.get(ticket.id);
  source.connect(gain);
  gain.connect(effectsGain);
  const voice = { source, gain };
  source.onended = () => {
    if (shortVoice === voice) shortVoice = undefined;
    source.disconnect();
    gain.disconnect();
  };
  try {
    source.start(now);
    lastShortAt = now;
    shortVoice = voice;
  } catch {
    source.disconnect();
    gain.disconnect();
    failures.add(ticket.id);
    synchronize();
  }
}

function syncVisibility() {
  if (!visible()) cancelCue(undefined, true);
  if (visible() && unlockedThisVisit && (musicEnabled() || effectsEnabled()) && !resumeFailed) resumeAudio();
  else synchronize();
}

document.addEventListener('visibilitychange', syncVisibility);
window.addEventListener('pagehide', () => { pageAway = true; syncVisibility(); });
window.addEventListener('pageshow', () => { pageAway = false; syncVisibility(); });
window.addEventListener('popstate', () => cancelCue());

export const siteAudio = {
  subscribe(listener) {
    listeners.add(listener);
    return () => listeners.delete(listener);
  },
  getSnapshot: () => snapshot,
  enable,
  setPreference,
};

