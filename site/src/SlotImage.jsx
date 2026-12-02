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
  if (stage >= 2) {
    return (
      <span className={`slot-image slot-image--fallback ${className}`.trim()} style={style} role="img" aria-label={label}>
        <span className="slot-image-mark" aria-hidden="true" />
      </span>
    );
  }
  let file = slot.file || `images/slots/${slotId}.svg`;
  if (stage === 1) file = `images/slots/${slotId}.svg`;
  const src = import.meta.env.BASE_URL.replace(/\/$/, '') + '/' + file.replace(/^\//, '');
  return (
    <img
      className={`slot-image ${className}`.trim()}
      style={style}
      src={src}
      alt={label}
      loading={eager ? 'eager' : 'lazy'}
      decoding="async"
      draggable="false"
      onError={() => setStage(current => current + 1)}
    />
  );
}
