import { createRoot } from 'react-dom/client';
import MagazineView from './MagazineView.jsx';
import FaultPage, { InAppHint } from './FaultPage.jsx';
const q = new URLSearchParams(location.search);
const kind = q.get('fault');
if (q.get('y')) sessionStorage.setItem('v18:magazine:scroll:1', JSON.stringify({ y: +q.get('y'), hash: '#/magazine' }));
const accent = q.get('accent') || '#2f3e5c';
createRoot(document.getElementById('r')).render(kind
  ? <FaultPage kind={kind} onAction={a => console.log('action', a)} />
  : <><MagazineView initialMode={q.get('mode') || 'section'} accent={accent} peopleHref="#/people" peopleCount={155} onBack={() => {}} onRetry3d={() => {}} />{q.get('inapp') && <InAppHint />}</>);
