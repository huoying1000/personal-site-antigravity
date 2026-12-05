import { useEffect, useLayoutEffect, useRef, useState, useSyncExternalStore } from 'react';
import GalleryPoster from '../desk/GalleryPoster.jsx';
import { GalleryHours } from '../lighting/LightingControl.jsx';
import { lightingStore } from '../lighting/lighting-store.js';

const narrow = matchMedia('(max-width: 760px)');
const subscribe = listener => {
  narrow.addEventListener('change', listener);
  return () => narrow.removeEventListener('change', listener);
};
const base = import.meta.env.BASE_URL + 'v17/reader-plates/';
const source = (path, _kind, period, fit) => path + period + (fit === 'narrow' ? '-rim' : '') + '.webp';
const ignoreImageError = () => {};
const effects = {
  predawn: ['steam','lamp'], morning: ['leaves','steam'], noon: ['leaves'],
  afternoon: ['leaves'], dusk: ['leaves','lamp'], night: ['lamp'], late_night: ['lamp'],
};
const masks = Object.fromEntries(
  Object.entries({leaves:'leaf_shadow',steam:'steam',lamp:'lamp_glow'}).map(([effect,mask]) =>
    [effect,new URL(base + mask + '_mask.webp',document.baseURI).href])
);

export default function ReaderDesk({quiet, present}) {
  const { gallery, mode } = useSyncExternalStore(lightingStore.subscribe, lightingStore.getSnapshot);
  const isNarrow = useSyncExternalStore(subscribe, () => narrow.matches);
  const period = gallery.mix >= .5 ? gallery.second : gallery.first;
  const [hidden,setHidden] = useState(() => document.hidden);
  const motionEnabled = !quiet && present && !hidden;
  useEffect(() => {
    const update = () => setHidden(document.hidden);
    document.addEventListener('visibilitychange',update);
    return () => document.removeEventListener('visibilitychange',update);
  }, []);
  return <div className="reader-desk" aria-hidden="true">
    <GalleryPoster base={base} fit={isNarrow ? 'narrow' : 'wide'} clock={gallery} manual={mode !== 'auto'}
      reduced={!motionEnabled} onError={ignoreImageError} mediaPath={source} />
    {motionEnabled && !isNarrow && effects[period].map(effect => <i key={effect} className={`reader-life reader-life--${effect}`}
      style={{'--reader-mask':`url("${masks[effect]}")`}} />)}
  </div>;
}

export function ReaderHours() {
  const [expanded,setExpanded] = useState(false);
  const toggle = useRef(null);
  const options = useRef(null);
  const isNarrow = useSyncExternalStore(subscribe, () => narrow.matches);
  useEffect(() => {
    if (expanded && isNarrow) options.current.querySelector('[aria-checked=true]')?.focus();
  },[expanded,isNarrow]);
  return <div className="reader-hours" data-expanded={expanded}
    onKeyDown={event => {
      if (event.key !== 'Escape' || !expanded || !isNarrow) return;
      event.preventDefault();
      event.stopPropagation();
      setExpanded(false);
      toggle.current.focus();
    }}>
    <button ref={toggle} className="reader-hours-toggle" type="button" aria-label="阅读光照"
      aria-controls="reader-hours-options" aria-expanded={expanded} onClick={() => setExpanded(value => !value)}>◐</button>
    <div id="reader-hours-options" ref={options} hidden={isNarrow && !expanded} onClick={event => {
      if (!isNarrow || !event.target.closest('[role=radio]')) return;
      setExpanded(false);
      toggle.current.focus();
    }}><GalleryHours label="阅读时段" /></div>
  </div>;
}

export function PrintInspect({story,quiet,sourceBox,onClose}) {
  const dialog = useRef(null);
  const dismiss = useRef(null);
  const print = useRef(null);
  const [closing,setClosing] = useState(false);
  useLayoutEffect(() => {
    const element = dialog.current;
    element.showModal();
    // offset dimensions exclude the entrance transform.
    const frame = element.getBoundingClientRect();
    const plate = print.current;
    if (sourceBox && plate.offsetWidth && plate.offsetHeight) {
      const x = sourceBox.left + sourceBox.width / 2 - (frame.left + plate.offsetLeft + plate.offsetWidth / 2);
      const y = sourceBox.top + sourceBox.height / 2 - (frame.top + plate.offsetTop + plate.offsetHeight / 2);
      element.style.setProperty('--print-origin-x', `${x}px`);
      element.style.setProperty('--print-origin-y', `${y}px`);
      element.style.setProperty('--print-origin-scale', Math.min(1,sourceBox.width / plate.offsetWidth));
    }
    dismiss.current.focus({preventScroll:true});
  },[sourceBox]);
  function finishClose() {
    dialog.current.close();
    onClose();
  }
  function close() {
    if (quiet || matchMedia('(prefers-reduced-motion: reduce)').matches) finishClose();
    else setClosing(true);
  }
  return <dialog ref={dialog} className="reader-print-inspect" aria-label="放大查看意象配图"
    data-closing={closing}
    onAnimationEnd={event => { if (event.target === dialog.current && closing) finishClose(); }}
    onCancel={event => { event.preventDefault(); close(); }}
    onKeyDown={event => {
      if (event.key !== 'Escape') return;
      event.preventDefault();
      event.stopPropagation();
      if (!event.repeat) close();
    }}
    onClick={event => { if (event.target === dialog.current) close(); }}>
    <figure ref={print} className="reader-inspect-print">
      <button type="button" className="reader-inspect-image" aria-label="将相纸放回书页" onClick={close}>
        <img src={story.image} alt={story.photoAlt || ''} />
      </button>
      <figcaption><span>PLATE · {story.id}</span>意象配图 · 非本人经历照片</figcaption>
    </figure>
    <button ref={dismiss} className="reader-inspect-close" type="button" onClick={close}>放回书页 ×</button>
  </dialog>;
}
