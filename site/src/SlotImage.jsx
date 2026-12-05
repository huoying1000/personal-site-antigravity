import React, { useState } from 'react';
import slots from './image-slots.json';
import './slots.css';

/**
 * A guarded image slot: manifest-driven src, lazy loading, and two-step fallback.
 * Replacing an image is a data change (slot.file), not a component change.
 */
export default function SlotImage({ slotId, ratio, className = '', eager = false, alt }) {
  const slot = slots[slotId];
  const [stage, setStage] = useState(0);
  if (!slot) return null;
  const cssRatio = ratio || slot.ratio || '4:3';
  const style = { aspectRatio: cssRatio.replace(':', ' / ') };
  const label = alt || slot.alt || '';
  const index = Array.from(slotId).reduce((sum, char) => (31 * sum + char.charCodeAt(0)) >>> 0, 0);
  const mount = ['tape', 'brass', 'corners'][index % 3];
  style['--print-tilt'] = ['-.9deg', '-.4deg', '.5deg', '.8deg'][index % 4];
  const file = stage === 0 && slot.file ? slot.file : fileFallback(slotId);
  const src = import.meta.env.BASE_URL.replace(/\/$/, '') + '/' + file.replace(/^\//, '');
  return (
    <span className={`slot-image ${className}`.trim()} style={style} data-mount={mount}>
      {stage >= 2 ? (
        <span className="slot-print slot-image--fallback" role="img" aria-label={label}>
          <span className="slot-image-mark" aria-hidden="true" />
          <span aria-hidden="true">{label}</span>
        </span>
      ) : (
        <img className="slot-print" src={src} alt={label} loading={eager ? 'eager' : 'lazy'}
          decoding="async" draggable="false"
          onError={() => setStage(stage === 0 && slot.file && slot.file !== fileFallback(slotId) ? 1 : 2)} />
      )}
      <i className="slot-fastener" aria-hidden="true" />
    </span>
  );
}

function fileFallback(slotId) {
  return `images/slots/${slotId}.svg`;
}
