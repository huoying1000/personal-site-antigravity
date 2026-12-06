import { useEffect, useId, useRef, useState, useSyncExternalStore } from 'react';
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

export function GalleryHours({label = "书房时段", onChoose}) {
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
        data-light-option={id} aria-checked={selected===id} tabIndex={selected===id?0:-1}
        ref={button=>{buttons.current[index]=button;}} onKeyDown={event=>navigate(event,index)}
        onClick={()=>{ select(id); onChoose?.(); }}>{label}</button>)}
    </div>
    <span className="gallery-announce" role="status">{selected==='auto'?''
      : '已切换至'+galleryOptions.find(option=>option.id===selected)?.label}</span>
  </div>;
}

export function RealmQuality({value,onChange}) {
  const name=useId();
  return <fieldset className="realm-quality"><legend>画质</legend>
    {Object.entries({cinema:'电影',light:'轻盈',read:'纸本'}).map(([id,title])=>
      <label key={id}><input type="radio" name={name} value={id}
        checked={(value==='lite'?'light':value)===id} onChange={()=>onChange(id)}/>
        <span>{title}</span></label>)}
  </fieldset>;
}

export function RoomHours() {
  const [open, setOpen] = useState(false);
  const id = useId();
  const picker = useRef(null);
  const trigger = useRef(null);

  function close() {
    setOpen(false);
    trigger.current?.focus({ preventScroll: true });
  }

  useEffect(() => {
    if (!open) return;
    const outside = event => {
      if (!picker.current?.contains(event.target)) setOpen(false);
    };
    document.addEventListener('pointerdown', outside);
    return () => document.removeEventListener('pointerdown', outside);
  }, [open]);

  useEffect(() => {
    if (open && trigger.current?.getClientRects().length) {
      picker.current?.querySelector('[aria-checked="true"]')?.focus({ preventScroll: true });
    }
  }, [open]);

  return <div className="room-hours" ref={picker} data-open={open}
    onBlur={event => {
      if (!event.currentTarget.contains(event.relatedTarget)) setOpen(false);
    }}
    onKeyDown={event => {
      if (!open || event.key !== 'Escape') return;
      event.preventDefault();
      event.stopPropagation();
      close();
    }}>
    <button type="button" className="room-hours-trigger" ref={trigger} onClick={() => setOpen(!open)}
      aria-expanded={open} aria-controls={id}>
      <span className="room-clock-icon" aria-hidden="true" /><span className="room-clock-label">光照</span>
    </button>
    <div className="room-hours-panel" id={id}>
      <span className="room-hours-label" aria-hidden="true">光照</span>
      <GalleryHours label="场景光照" onChoose={open ? close : undefined} />
    </div>
  </div>;
}
