import React from 'react';
import { createRoot } from 'react-dom/client';
import App, {RealmApp} from './App.jsx';
import './design-tokens.css';
import './style.css';
import './redesign-theme.css';
import './reader/reader-desk.css';
import './gallery-secondary.css';

const v18=new URLSearchParams(location.search).get('v18')==='1';
if (v18) history.scrollRestoration='manual';
const root=createRoot(document.getElementById('root'));
if (v18 && /^(?:#\/?(?:study|conservatory|archive|magazine)?)?$/.test(location.hash)) {
  for (const font of ['F2-400','F6-400','F4-400i']) {
    const sheet=document.createElement('link');
    sheet.rel='stylesheet';
    sheet.href=import.meta.env.BASE_URL+'fonts/'+font+'.css';
    document.head.append(sheet);
  }
  const markGPU=pending=>{
    try {
      if(pending)sessionStorage.setItem('v18:gpu-init-pending','1');
      else sessionStorage.removeItem('v18:gpu-init-pending');
    } catch { /* Storage is optional. */ }
  };
  const mountHost=async ports=>(await import('./realms/host/realm-host.mjs')).mountBrowserHost({...ports,markGPU});
  root.render(<RealmApp mountHost={mountHost}/>);
} else root.render(<App />);
