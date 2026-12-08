import { useId, useLayoutEffect, useRef, useState, useSyncExternalStore } from 'react';
import { siteAudio } from './site-audio.js';
import readCopy from '../read/read-copy.v1.json';
import './sound-control.css';

// A sound that cannot load never opens a page: the switch only says so (read-copy audio.unavailable).
const audioUnavailable = { title: readCopy.audio.unavailable, 'aria-disabled': 'true' };
const descriptions = {
  idle: '等你开启声音',
  loading: '正在准备',
  playing: '正在播放',
  ready: '可以播放',
  paused: '已暂停',
  off: '已静音',
  error: '暂时不可用',
};

export default function SoundControl() {
  const state = useSyncExternalStore(siteAudio.subscribe, siteAudio.getSnapshot);
  const [open, setOpen] = useState(false);
  const trigger = useRef(null);
  const panelElement = useRef(null);
  const panel = useId();
  useLayoutEffect(() => {
    if (!open) return;
    const align = () => {
      const element = panelElement.current;
      if (!element) return;
      element.style.setProperty('--audio-panel-shift', '0px');
      const { left, right } = element.getBoundingClientRect();
      const offset = left < 12 ? 12 - left : Math.min(0, window.innerWidth - 12 - right);
      element.style.setProperty('--audio-panel-shift', String(offset) + 'px');
    };
    align();
    window.addEventListener('resize', align);
    return () => window.removeEventListener('resize', align);
  }, [open]);
  const retry = state.access === 'error' || state.music === 'error' || state.effects === 'error';
  const close = () => {
    setOpen(false);
    trigger.current?.focus({ preventScroll: true });
  };
  const togglePanel = () => {
    if (state.access === 'idle') siteAudio.enable();
    setOpen(value => !value);
  };

  return <div className="sound-control" data-audio-panel-open={open}
    onKeyDown={event => {
      if (!open || event.key !== 'Escape') return;
      event.preventDefault();
      event.stopPropagation();
      close();
    }}>
    <button ref={trigger} type="button" className="sound-trigger" aria-expanded={open}
      aria-controls={open ? panel : undefined} onClick={togglePanel} data-audio-toggle {...(retry ? audioUnavailable : {})}>
      {state.access === 'idle' ? '开启声音' : state.muted ? '声音已静音' : '声音'}
    </button>
    {open && <div className="sound-panel" ref={panelElement} id={panel} role="group" aria-label="声音设置">
      <div className="sound-panel-heading">
        <strong>声音设置</strong>
        <button type="button" onClick={close} aria-label="收起声音设置">收起</button>
      </div>
      <label className="sound-check"><input data-audio-mute type="checkbox" checked={state.muted}
        onChange={event => siteAudio.setPreference('muted', event.target.checked)} /> 总静音</label>
      <div className="sound-channel">
        <label className="sound-check"><input data-audio-music type="checkbox" checked={state.musicOn}
          onChange={event => siteAudio.setPreference('musicOn', event.target.checked)} /> 背景音乐</label>
        <span data-audio-music-status={state.music} role="status">{descriptions[state.music]}</span>
        <label className="sound-slider">音乐音量<input data-audio-music-volume type="range" min="0" max="100" value={state.musicVolume}
          onChange={event => siteAudio.setPreference('musicVolume', Number(event.target.value))} /> <output>{state.musicVolume}%</output></label>
      </div>
      <div className="sound-channel">
        <label className="sound-check"><input data-audio-effects type="checkbox" checked={state.effectsOn}
          onChange={event => siteAudio.setPreference('effectsOn', event.target.checked)} /> 物件音效</label>
        <span data-audio-effects-status={state.effects} role="status">{state.effects === 'error' && state.access === 'unlocked' ? '有音效未加载' : descriptions[state.effects]}</span>
        <label className="sound-slider">音效音量<input data-audio-effects-volume type="range" min="0" max="100" value={state.effectsVolume}
          onChange={event => siteAudio.setPreference('effectsVolume', Number(event.target.value))} /> <output>{state.effectsVolume}%</output></label>
      </div>
      {retry && <button type="button" data-audio-retry onClick={siteAudio.enable}>重试声音</button>}
      <a href={import.meta.env.BASE_URL + 'audio-credits.html'} target="_blank" rel="noopener">音频来源</a>
    </div>}
  </div>;
}

