import { useRef, useSyncExternalStore } from 'react';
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

const galleryOptions = [
  { id: 'auto', label: '随时间' },
  ...daylight.slice(1),
  daylight[0],
];

export function GalleryHours({label = "书房时段"}) {
  const { mode } = useSyncExternalStore(lightingStore.subscribe, lightingStore.getSnapshot);
  const selected = mode === 'day' ? 'afternoon' : mode;
  const buttons = useRef([]);
  function select(id) {
    lightingStore.setMode(id === 'afternoon' ? 'day' : id);
  }
  function navigate(event, index) {
    const last = galleryOptions.length - 1;
    const destination = {
      Home: 0, End: last,
      ArrowLeft: index === 0 ? last : index-1, ArrowUp: index === 0 ? last : index-1,
      ArrowRight: index === last ? 0 : index+1, ArrowDown: index === last ? 0 : index+1,
    }[event.key];
    if (destination === undefined) return;
    event.preventDefault();
    buttons.current[destination].focus();
    select(galleryOptions[destination].id);
  }
  return <div className="gallery-hours">
    <div className="gallery-hours-options" role="radiogroup" aria-label={label}>
      {galleryOptions.map(({id,label},index)=><button key={id} type="button" role="radio"
        aria-checked={selected===id} tabIndex={selected===id?0:-1}
        ref={button=>{buttons.current[index]=button;}} onKeyDown={event=>navigate(event,index)}
        onClick={()=>select(id)}>{label}</button>)}
    </div>
    <span className="gallery-announce" role="status">{selected==='auto'?''
      : '已切换至'+galleryOptions.find(option=>option.id===selected)?.label}</span>
  </div>;
}
