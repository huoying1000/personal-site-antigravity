import { useSyncExternalStore } from 'react';
import { lightingStore } from './lighting-store.js';
import { daylight } from './lighting-presets.js';
import './lighting-control.css';

export default function LightingControl() {
  const { mode, time } = useSyncExternalStore(lightingStore.subscribe, lightingStore.getSnapshot);
  return (
    <label className="lighting-control" data-lighting-mode={mode} data-lighting-time={time}>
      <span>光照</span>
      <select aria-label="场景光照" value={mode === 'afternoon' ? 'day' : mode} onChange={event => lightingStore.setMode(event.currentTarget.value)}>
        <option value="auto">随时间{mode === 'auto' ? ` ${time}` : ''}</option>
        {
          [...daylight.slice(1), daylight[0]].map(period =>
            <option key={period.id} value={period.id === 'afternoon' ? 'day' : period.id}>
              {period.label} {period.time}
            </option>)
        }
      </select>
    </label>
  );
}
