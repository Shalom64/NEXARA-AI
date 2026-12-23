// Android WebView loads the bundled Vite build from /assets/www/.
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './style.css';

if ('serviceWorker' in navigator && import.meta.env.PROD) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(error => {
      console.error('NEXARA offline support could not be registered:', error);
    });
  });
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode><App /></React.StrictMode>
);
