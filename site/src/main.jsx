import React from 'react';
import { createRoot } from 'react-dom/client';
import App from './App.jsx';
import './design-tokens.css';
import './style.css';
import './redesign-theme.css';
import './reader/reader-desk.css';
import './gallery-secondary.css';

createRoot(document.getElementById('root')).render(<App />);
