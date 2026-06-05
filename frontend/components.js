// Sidebar, Topbar, Sparkline, shared utility components.

function Sidebar({ screen, go, counts, tenantName }) {
  const Item = ({ id, icon, label, count, dot }) => (
    <div className={`sb-item ${screen === id ? 'active' : ''}`} onClick={() => go(id)}>
      {icon}
      <span>{label}</span>
      {count != null && <span className="count">{count}</span>}
      {dot && <span className="dot" />}
    </div>
  );

  // ── Global search (clients + docs) ─────────────────────────────────────
  const [q, setQ] = React.useState('');
  const [open, setOpen] = React.useState(false);
  const [results, setResults] = React.useState({ clients: [], docs: [], loading: false });
  const boxRef = React.useRef(null);
  const debRef = React.useRef(null);

  React.useEffect(() => {
    if (debRef.current) clearTimeout(debRef.current);
    const term = q.trim();
    if (term.length < 2) {
      setResults({ clients: [], docs: [], loading: false });
      return;
    }
    setResults(r => ({ ...r, loading: true }));
    debRef.current = setTimeout(async () => {
      const [cs, ds] = await Promise.all([
        API.clients.list({ search: term, limit: 6 }).catch(() => ({ items: [] })),
        API.vault.list({ search: term, limit: 6 }).catch(() => ({ items: [] })),
      ]);
      setResults({
        clients: cs?.items || [],
        docs: ds?.items || [],
        loading: false,
      });
    }, 260);
    return () => debRef.current && clearTimeout(debRef.current);
  }, [q]);

  React.useEffect(() => {
    function onDoc(e) {
      if (boxRef.current && !boxRef.current.contains(e.target)) setOpen(false);
    }
    document.addEventListener('mousedown', onDoc);
    return () => document.removeEventListener('mousedown', onDoc);
  }, []);

  const pickClient = (c) => {
    try { sessionStorage.setItem('kyzen:prefill_clients_search', c.name || ''); } catch (e) {}
    try { sessionStorage.setItem('kyzen:prefill_clients_open', c.id); } catch (e) {}
    setOpen(false); setQ('');
    go('clients');
  };
  const pickDocs = (term) => {
    try { sessionStorage.setItem('kyzen:prefill_docs_search', term); } catch (e) {}
    setOpen(false); setQ('');
    go('docs');
  };

  return (
    <aside className="sidebar">
      <div className="sb-brand">
        <div className="sb-logo">K</div>
        <div style={{ minWidth: 0, flex: 1 }}>
          <div className="sb-name">Kyzen</div>
          <div className="sb-firm" title={tenantName}>{tenantName || 'Loading…'}</div>
        </div>
        <div style={{ color: 'var(--ink-4)' }}><I.chevD size={14} /></div>
      </div>

      <div className="sb-search" ref={boxRef} style={{ position: 'relative' }}>
        <I.search size={14} />
        <input
          placeholder="Search clients, docs…"
          value={q}
          onChange={e => { setQ(e.target.value); setOpen(true); }}
          onFocus={() => setOpen(true)}
          onKeyDown={e => {
            if (e.key === 'Escape') { setOpen(false); setQ(''); }
            if (e.key === 'Enter' && q.trim().length >= 2) {
              if (results.clients[0]) pickClient(results.clients[0]);
              else if (results.docs[0]) pickDocs(q.trim());
            }
          }}
        />
        <kbd>⌘K</kbd>
        {open && q.trim().length >= 2 && (
          <div className="sb-search-results">
            {results.loading && (
              <div className="sb-search-empty">Searching…</div>
            )}
            {!results.loading && results.clients.length === 0 && results.docs.length === 0 && (
              <div className="sb-search-empty">No matches for "{q.trim()}"</div>
            )}
            {results.clients.length > 0 && (
              <div className="sb-search-group">
                <div className="sb-search-group-label">Clients</div>
                {results.clients.map(c => (
                  <div key={c.id} className="sb-search-item" onClick={() => pickClient(c)}>
                    <I.users size={12}/>
                    <span className="sb-search-title">{c.name}</span>
                    <span className="sb-search-meta mono">{c.phone || c.gstin || ''}</span>
                  </div>
                ))}
              </div>
            )}
            {results.docs.length > 0 && (
              <div className="sb-search-group">
                <div className="sb-search-group-label">Documents</div>
                {results.docs.map(d => (
                  <div key={d.id} className="sb-search-item" onClick={() => pickDocs(q.trim())}>
                    <I.doc size={12}/>
                    <span className="sb-search-title">{d.original_filename}</span>
                    <span className="sb-search-meta">{d.category}{d.fiscal_year ? ' · ' + d.fiscal_year : ''}</span>
                  </div>
                ))}
                <div className="sb-search-more" onClick={() => pickDocs(q.trim())}>
                  Open all results in Document vault →
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="sb-section">
        <div className="sb-nav">
          <Item id="dashboard" icon={<I.home size={16} />} label="Dashboard" />
          <Item id="clients" icon={<I.users size={16} />} label="Clients" count={counts?.clients ?? null} />
          <Item id="calendar" icon={<I.calendar size={16} />} label="Compliance calendar" dot={counts?.deadlines > 0} />
          <Item id="inbox" icon={<I.chat size={16} />} label="WhatsApp inbox" count={counts?.unread || null} />
          <Item id="automations" icon={<I.bot size={16} />} label="Automations" />
          <Item id="docs" icon={<I.folder size={16} />} label="Document vault" />
          <Item id="analytics" icon={<I.chart size={16} />} label="Analytics" />
        </div>
      </div>

      <div className="sb-section">
        <div className="sb-section-label">Workspace</div>
        <div className="sb-nav">
          <Item id="team" icon={<I.briefcase size={16} />} label="Team" />
          <Item id="settings" icon={<I.settings size={16} />} label="Settings" />
        </div>
      </div>

      <div className="sb-footer">
        <div className="sb-user" onClick={() => go('settings')}>
          <div className="avatar c1">CA</div>
          <div className="sb-user-info">
            <div className="sb-user-name">Demo user</div>
            <div className="sb-user-role">Partner · CA</div>
          </div>
          <div style={{ color: 'var(--ink-4)' }}><I.chevR size={14} /></div>
        </div>
      </div>
    </aside>
  );
}

function Topbar({ crumbs, actions, livePill }) {
  return (
    <div className="topbar">
      <div className="crumbs">
        {crumbs.map((c, i) => (
          <React.Fragment key={i}>
            {i > 0 && <span className="sep"><I.chevR size={12} /></span>}
            <span className={i === crumbs.length - 1 ? 'current' : ''}>{c}</span>
          </React.Fragment>
        ))}
        {livePill && <span className="live-pill" style={{ marginLeft: 10 }}>Live</span>}
      </div>
      <div className="topbar-actions">
        {actions}
        <button className="icon-btn" title="Refresh" onClick={() => location.reload()}><I.refresh size={16} /></button>
        <button className="icon-btn" title="Notifications"><I.bell size={16} /><span className="badge-dot" /></button>
        <button className="icon-btn" title="Settings" onClick={() => window.kyzenGo && window.kyzenGo('settings')}><I.settings size={16} /></button>
      </div>
    </div>
  );
}

function Sparkline({ data, color = 'var(--primary)', w = 70, h = 22 }) {
  if (!data || data.length < 2) return null;
  const max = Math.max(...data); const min = Math.min(...data);
  const pts = data.map((v, i) => {
    const x = (i / (data.length - 1)) * w;
    const y = h - ((v - min) / (max - min || 1)) * (h - 2) - 1;
    return `${x},${y}`;
  }).join(' ');
  return (
    <svg width={w} height={h} style={{ display: 'block' }}>
      <polyline points={pts} fill="none" stroke={color} strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function StatCard({ label, value, unit, trend, spark, icon }) {
  return (
    <div className="stat">
      <div className="stat-label">{icon} {label}</div>
      <div className="stat-value">{value}{unit && <span style={{ fontSize: 14, color: 'var(--ink-3)', marginLeft: 4, fontWeight: 500 }}>{unit}</span>}</div>
      {trend && (
        <div className={`stat-trend ${trend.dir}`}>
          {trend.dir === 'up' ? <I.arrow_up size={12}/> : <I.arrow_dr size={12}/>}
          {trend.v}
        </div>
      )}
      {spark && (
        <div className="stat-spark">
          <Sparkline data={spark} color={trend?.dir === 'down' ? 'var(--danger)' : 'var(--success)'} w={72} h={24} />
        </div>
      )}
    </div>
  );
}

function PreviewBanner({ children }) {
  return (
    <div className="preview-banner">
      <I.sparkles size={14} />
      <span>{children}</span>
    </div>
  );
}

function EmptyState({ title, desc, icon }) {
  return (
    <div className="empty">
      <div className="empty-icon">{icon || <I.inbox size={22}/>}</div>
      <div className="empty-title">{title}</div>
      <div className="empty-desc">{desc}</div>
    </div>
  );
}

function Skel({ w = '100%', h = 14, style }) {
  return <div className="skel" style={{ width: w, height: h, ...(style || {}) }} />;
}

function ErrorBox({ title, message, onRetry }) {
  return (
    <div className="card" style={{ padding: 24, borderColor: '#fcd9d9', background: '#fef2f2' }}>
      <div style={{ fontSize: 13.5, fontWeight: 600, color: 'var(--danger)' }}>{title || 'Something went wrong'}</div>
      <div style={{ fontSize: 12.5, color: 'var(--ink-3)', marginTop: 4 }}>{message}</div>
      {onRetry && <button className="btn btn-secondary sm" style={{ marginTop: 10 }} onClick={onRetry}><I.refresh size={12}/> Retry</button>}
    </div>
  );
}

// Hook: load data from an async fn, with loading/error/refetch state.
function useFetch(fn, deps) {
  const [state, setState] = React.useState({ loading: true, data: null, error: null });
  const run = React.useCallback(async () => {
    setState(s => ({ ...s, loading: true, error: null }));
    try {
      const data = await fn();
      setState({ loading: false, data, error: null });
    } catch (err) {
      setState({ loading: false, data: null, error: err });
    }
  }, deps || []);
  React.useEffect(() => { run(); }, [run]);
  return { ...state, refetch: run };
}

Object.assign(window, {
  Sidebar, Topbar, Sparkline, StatCard,
  PreviewBanner, EmptyState, Skel, ErrorBox, useFetch,
});
