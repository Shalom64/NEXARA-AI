import { useEffect, useState } from 'react';

const DEFAULT_API = import.meta.env.VITE_API_URL || 'https://nexara-ai-api.onrender.com';
type Pair = { chain_id?: string; base_token?: string; price_usd?: number | null; liquidity_usd?: number | null; volume_24h_usd?: number | null; data_quality: string; url?: string };
type InstallPromptEvent = Event & { prompt: () => Promise<void>; userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }> };
const savedApi = () => { try { return localStorage.getItem('nexara_api_url') ?? DEFAULT_API; } catch { return DEFAULT_API; } };
const cleanApi = (value: string) => value.trim().replace(/\/+$/, '');

export default function App() {
  const [query,setQuery]=useState('SOL');
  const [pairs,setPairs]=useState<Pair[]>([]);
  const [balance,setBalance]=useState<number | null>(null);
  const [message,setMessage]=useState('Set your HTTPS backend address below to connect live data.');
  const [busy,setBusy]=useState(false);
  const [apiUrl,setApiUrl]=useState(savedApi);
  const [apiDraft,setApiDraft]=useState(savedApi);
  const [apiStatus,setApiStatus]=useState<'unknown'|'checking'|'online'|'offline'>('unknown');
  const [installPrompt,setInstallPrompt]=useState<InstallPromptEvent | null>(null);
  const [installHelp,setInstallHelp]=useState(false);

  useEffect(() => {
    const handler = (event: Event) => { event.preventDefault(); setInstallPrompt(event as InstallPromptEvent); };
    const installed = () => { setInstallPrompt(null); setInstallHelp(false); };
    window.addEventListener('beforeinstallprompt', handler);
    window.addEventListener('appinstalled', installed);
    return () => { window.removeEventListener('beforeinstallprompt', handler); window.removeEventListener('appinstalled', installed); };
  }, []);

  async function installApp() {
    if (!installPrompt) { setInstallHelp(true); return; }
    await installPrompt.prompt();
    const choice = await installPrompt.userChoice;
    if (choice.outcome === 'accepted') setInstallPrompt(null);
  }
  function saveApi(e: React.FormEvent) {
    e.preventDefault();
    const value = cleanApi(apiDraft);
    if (value && !/^https:\/\//i.test(value)) { setMessage('For security, the backend address must start with https://'); return; }
    try { localStorage.setItem('nexara_api_url', value); } catch {}
    setApiUrl(value); setApiStatus('unknown'); setPairs([]); setBalance(null);
    setMessage(value ? 'Backend address saved. Test the connection before scanning.' : 'Backend address cleared. Live data is disconnected.');
  }
  async function testConnection() {
    if (!apiUrl) { setApiStatus('offline'); setMessage('No backend address configured. Deploy the API and paste its HTTPS address above.'); return; }
    setApiStatus('checking');
    try {
      const r = await fetch(`${apiUrl}/health`);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const d = await r.json();
      if (d.status !== 'ok') throw new Error('Unexpected health response');
      setApiStatus('online'); setMessage('Backend connected. Paper-trading API is reachable.');
      await loadAccount();
    } catch (err) { setApiStatus('offline'); setMessage(`Backend connection failed: ${String(err)}. Check the URL, HTTPS and backend CORS settings.`); }
  }
  async function scan(e: React.FormEvent) {
    e.preventDefault();
    if (!apiUrl) { setMessage('Configure and test your HTTPS backend address first.'); return; }
    setBusy(true); setMessage('Fetching live provider data…');
    try {
      const r=await fetch(`${apiUrl}/api/scanner/search?q=${encodeURIComponent(query)}`);
      if(!r.ok) throw new Error(`HTTP ${r.status}: ${await r.text()}`);
      const d=await r.json(); setPairs(d.pairs); setMessage(`Received ${d.count} pairs from ${d.source}.`);
    } catch(err) { setMessage(`Market data unavailable: ${String(err)}`); setPairs([]); }
    finally { setBusy(false); }
  }
  async function loadAccount() {
    if (!apiUrl) return;
    try {
      const r=await fetch(`${apiUrl}/api/paper-trading/account`);
      if(!r.ok) throw new Error(`HTTP ${r.status}`);
      const d=await r.json(); setBalance(d.virtual_balance_usd);
    } catch { setBalance(null); }
  }

  return <main className="shell">
    <header><div><div className="eyebrow">INTELLIGENCE • RESEARCH • SIMULATION</div><h1>NEXARA <span>AI</span></h1><p>Digital asset research terminal</p></div><div className="badge">● PAPER MODE ONLY</div></header>
    <section className="install-card"><div><strong>Take NEXARA AI with you</strong><p>Install the dashboard on your Android home screen for an app-like experience.</p></div><button onClick={installApp}>Install app</button>{installHelp&&<p className="status">In Chrome, open the ⋮ menu and choose “Install app” or “Add to Home screen”.</p>}</section>
    <section className="panel"><div className="section-head"><div><small>CONNECTION SETTINGS</small><h2>Connect your backend</h2></div><span className={apiStatus==='online'?'good':apiStatus==='offline'?'warn':'live'}>● {apiStatus.toUpperCase()}</span></div>
      <form onSubmit={saveApi}><input value={apiDraft} onChange={e=>setApiDraft(e.target.value)} aria-label="Backend HTTPS URL" placeholder="https://your-nexara-api.example.com" inputMode="url"/><button type="submit">Save URL</button><button type="button" onClick={testConnection} disabled={apiStatus==='checking'}>{apiStatus==='checking'?'Testing…':'Test connection'}</button></form>
      <p className="status">Use the public HTTPS URL of your deployed NEXARA FastAPI backend. This setting is saved on this device. Do not enter passwords or API secrets here.</p>
    </section>
    <section className="cards"><article><small>VIRTUAL BALANCE</small><strong>{balance===null?'—':`$${balance.toFixed(2)}`}</strong><button onClick={loadAccount} disabled={!apiUrl}>Refresh account</button></article><article><small>MARKET DATA</small><strong>DexScreener</strong><p>Public provider • live lookup</p></article><article><small>EXECUTION</small><strong>Disabled</strong><p>No wallet or real orders</p></article></section>
    <section className="panel"><div className="section-head"><div><small>MARKET SCANNER</small><h2>Discover trading pairs</h2></div><span className="live">● LIVE LOOKUP</span></div>
      <form onSubmit={scan}><input value={query} onChange={e=>setQuery(e.target.value)} aria-label="Token search" placeholder="Token name or symbol"/><button disabled={busy||!apiUrl}>{busy?'Scanning…':'Scan market'}</button></form><p className="status">{message}</p>
      <div className="table-wrap"><table><thead><tr><th>ASSET</th><th>CHAIN</th><th>PRICE USD</th><th>LIQUIDITY</th><th>24H VOLUME</th><th>DATA</th></tr></thead><tbody>{pairs.map((p,i)=><tr key={p.url||i}><td>{p.base_token||'Unknown'}</td><td>{p.chain_id||'—'}</td><td>{p.price_usd===null||p.price_usd===undefined?'—':`$${p.price_usd}`}</td><td>{p.liquidity_usd===null||p.liquidity_usd===undefined?'—':`$${p.liquidity_usd.toLocaleString()}`}</td><td>{p.volume_24h_usd===null||p.volume_24h_usd===undefined?'—':`$${p.volume_24h_usd.toLocaleString()}`}</td><td><span className={p.data_quality==='complete'?'good':'warn'}>{p.data_quality}</span></td></tr>)}</tbody></table>{pairs.length===0&&<div className="empty">No results yet. Connect the backend and search a token for current provider data.</div>}</div>
    </section>
    <footer>NEXARA AI • Scores are heuristic, not probabilities. Crypto assets are high risk. No profits are guaranteed.</footer>
  </main>;
}
