import { useState } from 'react';

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';
type Pair = { chain_id?: string; base_token?: string; price_usd?: number | null; liquidity_usd?: number | null; volume_24h_usd?: number | null; data_quality: string; url?: string };
export default function App() {
  const [query,setQuery]=useState('SOL');
  const [pairs,setPairs]=useState<Pair[]>([]);
  const [balance,setBalance]=useState<number | null>(null);
  const [message,setMessage]=useState('Connect to the API to begin.');
  const [busy,setBusy]=useState(false);
  async function scan(e: React.FormEvent) {
    e.preventDefault(); setBusy(true); setMessage('Fetching live provider data…');
    try { const r=await fetch(`${API}/api/scanner/search?q=${encodeURIComponent(query)}`); if(!r.ok) throw new Error(await r.text()); const d=await r.json(); setPairs(d.pairs); setMessage(`Received ${d.count} pairs from ${d.source}.`); }
    catch(err) { setMessage(`Market data unavailable: ${String(err)}`); setPairs([]); } finally { setBusy(false); }
  }
  async function loadAccount() { try { const r=await fetch(`${API}/api/paper-trading/account`); if(!r.ok) throw new Error(await r.text()); const d=await r.json(); setBalance(d.virtual_balance_usd); } catch { setBalance(null); } }
  return <main className="shell">
    <header><div><div className="eyebrow">INTELLIGENCE • RESEARCH • SIMULATION</div><h1>NEXARA <span>AI</span></h1><p>Digital asset research terminal</p></div><div className="badge">● PAPER MODE ONLY</div></header>
    <section className="cards"><article><small>VIRTUAL BALANCE</small><strong>{balance===null?'—':`$${balance.toFixed(2)}`}</strong><button onClick={loadAccount}>Refresh account</button></article><article><small>MARKET DATA</small><strong>DexScreener</strong><p>Public provider • live lookup</p></article><article><small>EXECUTION</small><strong>Disabled</strong><p>No wallet or real orders</p></article></section>
    <section className="panel"><div className="section-head"><div><small>MARKET SCANNER</small><h2>Discover trading pairs</h2></div><span className="live">● PROVIDER CONNECTED ON DEMAND</span></div>
      <form onSubmit={scan}><input value={query} onChange={e=>setQuery(e.target.value)} aria-label="Token search" placeholder="Token name or symbol"/><button disabled={busy}>{busy?'Scanning…':'Scan market'}</button></form><p className="status">{message}</p>
      <div className="table-wrap"><table><thead><tr><th>ASSET</th><th>CHAIN</th><th>PRICE USD</th><th>LIQUIDITY</th><th>24H VOLUME</th><th>DATA</th></tr></thead><tbody>{pairs.map((p,i)=><tr key={p.url||i}><td>{p.base_token||'Unknown'}</td><td>{p.chain_id||'—'}</td><td>{p.price_usd===null||p.price_usd===undefined?'—':`$${p.price_usd}`}</td><td>{p.liquidity_usd===null||p.liquidity_usd===undefined?'—':`$${p.liquidity_usd.toLocaleString()}`}</td><td>{p.volume_24h_usd===null||p.volume_24h_usd===undefined?'—':`$${p.volume_24h_usd.toLocaleString()}`}</td><td><span className={p.data_quality==='complete'?'good':'warn'}>{p.data_quality}</span></td></tr>)}</tbody></table>{pairs.length===0&&<div className="empty">No results yet. Search a token to request current provider data.</div>}</div>
    </section>
    <footer>NEXARA AI • Scores are heuristic, not probabilities. Crypto assets are high risk. No profits are guaranteed.</footer>
  </main>;
}