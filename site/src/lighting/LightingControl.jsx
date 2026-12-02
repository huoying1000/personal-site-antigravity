import { useSyncExternalStore } from 'react';
import { lightingStore } from './lighting-store.js';
import './lighting-control.css';

export default function LightingControl() {
  const { mode, time } = useSyncExternalStore(lightingStore.subscribe, lightingStore.getSnapshot);
  return (
    <label className="lighting-control" data-lighting-mode={mode} data-lighting-time={time}>
      <span>光照</span>
      <select aria-label="场景光照" value={mode} onChange={event => lightingStore.setMode(event.currentTarget.value)}>
        <option value="auto">随时间{mode === 'auto' ? ` ${time}` : ''}</option>
        <option value="day">日光 15:30</option>
        <option value="night">夜灯 22:00</option>
      </select>
    </label>
  );
}
