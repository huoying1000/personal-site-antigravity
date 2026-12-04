import React from 'react';
import './first-visit.css';

export default function FirstVisitCard({ marker, title, summary, date, status, onOpen, control }) {
  return <div className="first-visit-card">
    <button type="button" ref={control} data-first-visit={marker} onClick={onOpen}>
      <strong>{title}</strong><span className="letter-seal" aria-hidden="true">↗</span>
    </button>
    {date && <p className="first-visit-meta"><time dateTime={date}>{date}</time><span>{status}</span></p>}
    <p>{summary}</p>
  </div>;
}
