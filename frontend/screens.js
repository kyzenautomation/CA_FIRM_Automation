// Connect / tenant picker — shown if no tenant ID in localStorage.

function ConnectScreen({ onConnected }) {
  const [tenants, setTenants] = React.useState(null);
  const [error, setError] = React.useState(null);
  const [manualId, setManualId] = React.useState('');
  const [busy, setBusy] = React.useState(false);

  React.useEffect(() => {
    let abort = false;
    API.tenants.list()
      .then(list => { if (!abort) setTenants(list || []); })
      .catch(err => { if (!abort) setError(err); });
    return () => { abort = true; };
  }, []);

  const pick = (id) => {
    API.setTenant(id);
    onConnected();
  };

  return (
    <div className="auth-shell">
      <div className="auth-form-col">
        <div className="auth-brand-row">
          <div className="sb-logo">K</div>
          <div>
            <div className="sb-name">Kyzen Automation</div>
            <div className="sb-firm">Built for Indian CA firms</div>
          </div>
        </div>
        <div className="auth-form">
          <div style={{ fontSize: 26, fontWeight: 600, letterSpacing: '-0.02em' }}>Connect to your firm</div>
          <div style={{ color: 'var(--ink-3)', marginTop: 4, marginBottom: 24 }}>
            Pick a workspace from your local server, or paste a tenant ID.
          </div>

          <div style={{ fontSize: 11.5, color: 'var(--ink-4)', marginBottom: 6 }}>
            API: <span className="mono">{API.base}</span>
          </div>

          {error && (
            <div className="card" style={{ padding: 14, borderColor: '#fcd9d9', background: '#fef2f2', marginBottom: 16 }}>
              <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--danger)' }}>Could not reach API</div>
              <div style={{ fontSize: 12, color: 'var(--ink-3)', marginTop: 3 }}>
                {error.message}. Make sure FastAPI is running: <span className="mono">uvicorn api.main:app --reload</span>
              </div>
            </div>
          )}

          {tenants && tenants.length > 0 && (
            <div className="col" style={{ gap: 8, marginBottom: 18 }}>
              {tenants.map(t => (
                <div
                  key={t.id}
                  className="card"
                  style={{ padding: 14, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 12 }}
                  onClick={() => pick(t.id)}
                >
                  <div className="avatar md c1">{(t.name || '?').slice(0, 2).toUpperCase()}</div>
                  <div style={{ flex: 1 }}>
                    <div style={{ fontSize: 13.5, fontWeight: 600 }}>{t.name}</div>
                    <div style={{ fontSize: 11.5, color: 'var(--ink-4)' }}>
                      {t.subdomain}.kyzen.in · {t.plan} · {t.status}
                    </div>
                    <div className="mono" style={{ fontSize: 10.5, color: 'var(--ink-5)', marginTop: 2 }}>{t.id}</div>
                  </div>
                  <I.chevR size={16} />
                </div>
              ))}
            </div>
          )}

          {tenants && tenants.length === 0 && (
            <div className="card" style={{ padding: 14, marginBottom: 16, background: 'var(--info-soft)', borderColor: '#bae6fd' }}>
              <div style={{ fontSize: 13, fontWeight: 600 }}>No tenants found</div>
              <div style={{ fontSize: 12, color: 'var(--ink-3)', marginTop: 3 }}>
                Run <span className="mono">python -m scripts.seed_dev_data</span> to create a demo tenant + sample clients.
              </div>
            </div>
          )}

          <div className="field">
            <label>Or paste a tenant ID</label>
            <div className="input-group">
              <input
                className="input mono"
                placeholder="00000000-0000-0000-0000-000000000000"
                value={manualId}
                onChange={e => setManualId(e.target.value)}
              />
            </div>
          </div>
          <button
            className="btn btn-primary lg"
            style={{ marginTop: 12, justifyContent: 'center', width: '100%' }}
            disabled={!manualId.trim() || busy}
            onClick={() => { setBusy(true); pick(manualId.trim()); }}
          >
            Connect <I.chevR size={14} />
          </button>
        </div>
      </div>
      <div className="auth-art-col">
        <div className="auth-art-grid" />
        <div style={{ position: 'relative', zIndex: 1 }}>
          <div style={{ fontSize: 11, fontWeight: 600, letterSpacing: '0.15em', opacity: 0.7, textTransform: 'uppercase' }}>Live preview</div>
        </div>
        <div style={{ position: 'relative', zIndex: 1 }}>
          <div style={{ fontSize: 26, lineHeight: 1.3, fontWeight: 500, letterSpacing: '-0.02em', maxWidth: 480 }}>
            "Our junior staff used to spend 3 days a month chasing documents over WhatsApp. Kyzen does it in 30 minutes."
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginTop: 24 }}>
            <div className="avatar lg c6">KS</div>
            <div>
              <div style={{ fontWeight: 600 }}>CA Ketan Soni</div>
              <div style={{ opacity: 0.7, fontSize: 12.5 }}>Managing Partner · Soni & Co · Ahmedabad</div>
            </div>
          </div>
        </div>
        <div style={{ position: 'relative', zIndex: 1, fontSize: 12, opacity: 0.7 }}>
          You're running this on <span className="mono">{location.host}</span>. Demo data + your live API.
        </div>
      </div>
    </div>
  );
}

// ── Login (visual only — auth module not built yet) ─────────────────────────

function Login({ go }) {
  return (
    <div className="auth-shell">
      <div className="auth-form-col">
        <div className="auth-brand-row">
          <div className="sb-logo">K</div>
          <div>
            <div className="sb-name">Kyzen Automation</div>
            <div className="sb-firm">Built for Indian CA firms</div>
          </div>
        </div>
        <div className="auth-form">
          <div style={{ fontSize: 26, fontWeight: 600, letterSpacing: '-0.02em' }}>Welcome back</div>
          <div style={{ color: 'var(--ink-3)', marginTop: 4, marginBottom: 28 }}>
            Sign in to your firm's workspace
            <span className="badge warn" style={{ marginLeft: 10, fontSize: 10 }}>Auth module — coming soon</span>
          </div>

          <div className="col" style={{ gap: 14 }}>
            <div className="field">
              <label>Firm workspace</label>
              <div className="input-group">
                <input className="input" defaultValue="demo-firm" />
                <span className="prefix" style={{ borderRight: 'none', borderLeft: '1px solid var(--border)' }}>.kyzen.in</span>
              </div>
            </div>
            <div className="field">
              <label>Email</label>
              <input className="input" defaultValue="ca@demo-firm.in" />
            </div>
            <div className="field">
              <label>Password</label>
              <input type="password" className="input" defaultValue="••••••••" />
            </div>
            <button className="btn btn-primary lg" onClick={() => go('dashboard')} style={{ marginTop: 8, justifyContent: 'center' }}>
              Continue to dashboard <I.chevR size={14} />
            </button>
            <div style={{ textAlign: 'center', fontSize: 12.5, color: 'var(--ink-3)', marginTop: 14 }}>
              Want to switch firm? <a style={{ color: 'var(--primary)', fontWeight: 550, cursor: 'pointer' }} onClick={() => { API.clearTenant(); location.reload(); }}>Disconnect</a>
            </div>
          </div>
        </div>
      </div>
      <div className="auth-art-col">
        <div className="auth-art-grid" />
        <div style={{ position: 'relative', zIndex: 1 }}>
          <div style={{ fontSize: 11, fontWeight: 600, letterSpacing: '0.15em', opacity: 0.7, textTransform: 'uppercase' }}>What our firms say</div>
        </div>
        <div style={{ position: 'relative', zIndex: 1 }}>
          <div style={{ fontSize: 26, lineHeight: 1.3, fontWeight: 500, letterSpacing: '-0.02em', maxWidth: 480 }}>
            "We've added 40 new clients without hiring. Kyzen handles document chase, reminders and AI replies for us."
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginTop: 24 }}>
            <div className="avatar lg c6">KS</div>
            <div>
              <div style={{ fontWeight: 600 }}>CA Ketan Soni</div>
              <div style={{ opacity: 0.7, fontSize: 12.5 }}>Managing Partner · Soni & Co · Ahmedabad</div>
            </div>
          </div>
        </div>
        <div style={{ position: 'relative', zIndex: 1, display: 'flex', gap: 28, opacity: 0.8, fontSize: 12 }}>
          <div><div style={{ fontSize: 22, fontWeight: 600 }}>240+</div><div>CA firms</div></div>
          <div><div style={{ fontSize: 22, fontWeight: 600 }}>18,400</div><div>Clients managed</div></div>
          <div><div style={{ fontSize: 22, fontWeight: 600 }}>₹2.1 Cr</div><div>Hours saved / yr</div></div>
        </div>
      </div>
    </div>
  );
}

// ── Dashboard ──────────────────────────────────────────────────────────────

function Dashboard({ go }) {
  const clientsQ = useFetch(() => API.clients.list({ limit: 200 }), []);
  const deadlinesQ = useFetch(() => API.deadlines.list({ limit: 50 }).catch(() => ({ items: [], total: 0 })), []);
  const messagesQ = useFetch(() => API.whatsapp.listMessages({ limit: 10 }).catch(() => ({ items: [], total: 0 })), []);

  const clientCount = clientsQ.data?.total ?? 0;
  const deadlines = deadlinesQ.data?.items || [];
  const messages = messagesQ.data?.items || [];

  // Group deadlines by title + due_date for the "next 10 days" card
  const today = new Date();
  const upcoming = deadlines
    .filter(d => d.status !== 'completed' && d.status !== 'waived')
    .map(d => ({ ...d, due: new Date(d.due_date) }))
    .filter(d => (d.due - today) / (1000*60*60*24) <= 30)
    .sort((a, b) => a.due - b.due)
    .slice(0, 4);

  return (
    <>
      <Topbar
        livePill
        crumbs={['Workspace', 'Dashboard']}
        actions={
          <>
            <div className="segment">
              <button className="on">Today</button>
              <button>Week</button>
              <button>Month</button>
            </div>
            <button className="btn btn-secondary"><I.download size={14} /> Export</button>
            <button className="btn btn-primary" onClick={() => go('clients')}><I.plus size={14} /> New client</button>
          </>
        }
      />
      <div className="page">
        <div className="page-header">
          <div>
            <div className="page-title">Good morning 👋</div>
            <div className="page-subtitle">
              {new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'short', year: 'numeric' })}
              {' · '}
              {clientsQ.loading ? 'Loading clients…'
                : clientsQ.error ? <span style={{ color: 'var(--danger)' }}>API error: {clientsQ.error.message}</span>
                : <>{clientCount} active clients · <span style={{ color: 'var(--success)' }}>All systems operational</span></>}
            </div>
          </div>
        </div>

        <div className="stat-grid">
          <StatCard
            label="Active clients"
            value={clientsQ.loading ? '—' : clientCount}
            trend={{ dir: 'up', v: 'live from /clients' }}
            spark={[20,22,25,24,28,32,36, clientCount || 38]}
            icon={<I.users size={14}/>}
          />
          <StatCard
            label="Open deadlines"
            value={deadlinesQ.loading ? '—' : (deadlinesQ.data?.total ?? 0)}
            trend={{ dir: 'up', v: 'live from /deadlines' }}
            spark={[5,6,8,7,9,12,10, deadlines.length || 4]}
            icon={<I.calendar size={14}/>}
          />
          <StatCard
            label="Messages (recent)"
            value={messagesQ.loading ? '—' : (messagesQ.data?.total ?? 0)}
            trend={{ dir: 'up', v: 'live from /whatsapp' }}
            spark={[40,55,48,70,65,82,75, messages.length * 10 || 90]}
            icon={<I.chat size={14}/>}
          />
          <StatCard
            label="Hours saved"
            value="47.2"
            unit="hrs"
            trend={{ dir: 'up', v: '≈ ₹14,160 / wk · est' }}
            spark={[12,18,20,24,28,32,38,42]}
            icon={<I.sparkles size={14}/>}
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1.55fr 1fr', gap: 16 }}>
          {/* Left col */}
          <div className="col" style={{ gap: 16 }}>
            <div className="card">
              <div className="card-header">
                <div>
                  <div className="card-title">Upcoming deadlines</div>
                  <div className="card-subtitle">
                    {deadlinesQ.loading ? 'Loading…' : `${upcoming.length} in the next 30 days · live from deadline_engine`}
                  </div>
                </div>
                <button className="btn btn-ghost sm" onClick={() => go('calendar')} style={{ marginLeft: 'auto' }}>
                  View calendar <I.chevR size={12} />
                </button>
              </div>
              <div style={{ padding: 4 }}>
                {deadlinesQ.loading && <div style={{ padding: 18 }}><Skel h={56} /></div>}
                {!deadlinesQ.loading && upcoming.length === 0 && (
                  <EmptyState
                    title="No upcoming deadlines"
                    desc="From the Compliance calendar: seed default templates, then run 'Generate FY deadlines' for the current year."
                  />
                )}
                {upcoming.map(row => {
                  const diffDays = Math.round((row.due - today) / (1000*60*60*24));
                  const dStr = row.due.toLocaleDateString('en-IN', { day: '2-digit', month: 'short' });
                  const day = row.due.toLocaleDateString('en-IN', { weekday: 'short' });
                  const sevCls = diffDays <= 3 ? 'warn' : diffDays <= 7 ? 'info' : 'neutral';
                  return (
                    <div key={row.id} style={{ display: 'flex', alignItems: 'center', gap: 14, padding: '14px 16px', borderBottom: '1px solid var(--border)' }}>
                      <div style={{ textAlign: 'center', width: 52, flexShrink: 0 }}>
                        <div style={{ fontSize: 11, color: 'var(--ink-4)', fontWeight: 600 }}>{day.toUpperCase()}</div>
                        <div style={{ fontSize: 18, fontWeight: 600, letterSpacing: '-0.02em' }}>{dStr.split(' ')[0]}</div>
                        <div style={{ fontSize: 10, color: 'var(--ink-4)' }}>{dStr.split(' ')[1]}</div>
                      </div>
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                          <span style={{ fontSize: 13, fontWeight: 550 }}>{row.title}</span>
                          <span className={`badge ${sevCls}`}>{diffDays >= 0 ? `${diffDays} days` : 'overdue'}</span>
                          <span className="badge neutral">{row.category}</span>
                        </div>
                        <div style={{ fontSize: 11.5, color: 'var(--ink-4)' }}>
                          Status: {row.status}
                        </div>
                      </div>
                      <button className="btn btn-secondary sm" onClick={() => go('calendar')}>Open</button>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div className="card-title">Recent WhatsApp activity</div>
                <div className="card-subtitle">live from whatsapp_engine</div>
                <button className="btn btn-ghost sm" style={{ marginLeft: 'auto' }} onClick={() => go('inbox')}>
                  Open inbox <I.chevR size={12}/>
                </button>
              </div>
              <div>
                {messagesQ.loading && <div style={{ padding: 18 }}><Skel h={48}/></div>}
                {!messagesQ.loading && messages.length === 0 && (
                  <EmptyState
                    title="No WhatsApp messages yet"
                    desc="Connect a Meta or Evolution account in Settings → WhatsApp, or run the scheduler to ingest messages."
                  />
                )}
                {messages.slice(0, 5).map(m => (
                  <div key={m.id} style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '10px 16px', borderBottom: '1px solid var(--border)' }}>
                    <div style={{ width: 30, height: 30, borderRadius: 8, background: 'var(--primary-soft)', color: 'var(--primary)', display: 'grid', placeItems: 'center' }}>
                      {m.direction === 'inbound' ? <I.arrow_dr size={14}/> : <I.arrow_up size={14}/>}
                    </div>
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ fontSize: 13, fontWeight: 550, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {m.content || (m.template_name ? `Template: ${m.template_name}` : '(no content)')}
                      </div>
                      <div style={{ fontSize: 11.5, color: 'var(--ink-4)' }}>
                        <span className="mono">{m.wa_phone}</span> · {m.direction} · {m.status}
                      </div>
                    </div>
                    <span className="badge neutral">{m.message_type}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Right col — mock for AI/upgrade */}
          <div className="col" style={{ gap: 16 }}>
            <div className="card">
              <div className="card-header">
                <div className="card-title">Live activity</div>
                <span className="badge warn" style={{ marginLeft: 'auto', fontSize: 10 }}>Preview</span>
              </div>
              <div style={{ padding: '4px 0' }}>
                {MOCK.activity.slice(0, 5).map((a, i) => {
                  const iconMap = { doc: <I.doc size={14}/>, msg: <I.chat size={14}/>, remind: <I.bell size={14}/>, file: <I.check size={14}/> };
                  const colorMap = { doc: 'var(--info)', msg: 'var(--primary)', remind: 'var(--warning)', file: 'var(--success)' };
                  return (
                    <div key={i} style={{ display: 'flex', gap: 10, padding: '10px 16px' }}>
                      <div style={{ width: 26, height: 26, borderRadius: 7, background: 'var(--surface)', color: colorMap[a.type], display: 'grid', placeItems: 'center', flexShrink: 0 }}>{iconMap[a.type]}</div>
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{ fontSize: 12.5, lineHeight: 1.45 }}>{a.text}</div>
                        <div style={{ fontSize: 11, color: 'var(--ink-4)', marginTop: 2 }}>
                          {a.client && <span>{a.client} · </span>}{a.t} · <span style={{ color: 'var(--success)' }}>{a.status}</span>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div className="card-title">AI assistant</div>
                <span className="badge warn" style={{ marginLeft: 'auto', fontSize: 10 }}>ai_brain — TODO</span>
              </div>
              <div className="card-body" style={{ padding: 14 }}>
                <div style={{ fontSize: 12, color: 'var(--ink-3)', marginBottom: 10 }}>
                  Once <span className="mono">ai_brain</span> module ships, this card will show real Claude-powered query stats.
                </div>
                <div className="input-group" style={{ marginTop: 6 }}>
                  <span className="prefix" style={{ color: 'var(--primary)' }}><I.sparkles size={14}/></span>
                  <input className="input" placeholder="Ask anything (preview)" disabled />
                </div>
              </div>
            </div>

            <div className="card" style={{ background: 'linear-gradient(135deg, #1e1b4b, #312e81)', color: 'white', border: 'none' }}>
              <div style={{ padding: 18 }}>
                <div style={{ fontSize: 11, opacity: 0.7, letterSpacing: '0.08em', textTransform: 'uppercase', fontWeight: 600 }}>Pitch deck</div>
                <div style={{ fontSize: 16, fontWeight: 600, marginTop: 8, marginBottom: 4 }}>Show this to a CA</div>
                <div style={{ fontSize: 12.5, opacity: 0.8, lineHeight: 1.5, marginBottom: 14 }}>
                  Click any sidebar item — clients, calendar, inbox are wired to your live FastAPI. Other screens preview the design.
                </div>
                <button className="btn btn-primary sm" style={{ background: 'white', color: '#312e81' }} onClick={() => go('clients')}>
                  Open clients →
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

// ── Clients (live CRUD) ─────────────────────────────────────────────────────

function Clients({ go, setToast }) {
  const [search, setSearch] = React.useState(() => {
    try { return sessionStorage.getItem('kyzen:prefill_clients_search') || ''; }
    catch (e) { return ''; }
  });
  const [selected, setSelected] = React.useState(null);
  const [showAdd, setShowAdd] = React.useState(false);
  const [importing, setImporting] = React.useState(false);
  const fileInputRef = React.useRef(null);
  const q = useFetch(() => API.clients.list({ search: search || undefined, limit: 200 }), [search]);
  const items = (q.data?.items || []).map(MOCK.decorateClient);

  React.useEffect(() => {
    try { sessionStorage.removeItem('kyzen:prefill_clients_search'); } catch (e) {}
  }, []);

  // Auto-open a client modal if sidebar search asked us to
  React.useEffect(() => {
    let pickId = '';
    try { pickId = sessionStorage.getItem('kyzen:prefill_clients_open') || ''; } catch (e) {}
    if (!pickId || q.loading) return;
    const match = items.find(c => c.id === pickId);
    if (match) {
      setSelected(match);
      try { sessionStorage.removeItem('kyzen:prefill_clients_open'); } catch (e) {}
    }
  }, [q.loading, q.data]);

  const handleImportClick = () => {
    if (importing) return;
    fileInputRef.current?.click();
  };

  const handleFileChosen = async (e) => {
    const file = e.target.files?.[0];
    e.target.value = '';  // allow re-picking the same file
    if (!file) return;
    if (!/\.csv$/i.test(file.name)) {
      setToast && setToast('Please select a .csv file');
      return;
    }
    setImporting(true);
    try {
      const r = await API.clients.importCsv(file);
      const errCount = (r.errors || []).length;
      const summary = `Imported ${r.created} of ${r.total_rows}` +
        (r.skipped ? ` · skipped ${r.skipped}` : '') +
        (errCount ? ` · ${errCount} error${errCount === 1 ? '' : 's'}` : '');
      setToast && setToast(summary);
      if (errCount) console.warn('CSV import errors:', r.errors);
      q.refetch();
    } catch (err) {
      setToast && setToast('Import failed: ' + (err.message || 'unknown error'));
    } finally {
      setImporting(false);
    }
  };

  return (
    <>
      <input
        ref={fileInputRef}
        type="file"
        accept=".csv,text/csv"
        style={{ display: 'none' }}
        onChange={handleFileChosen}
      />
      <Topbar
        livePill
        crumbs={['Workspace', 'Clients']}
        actions={
          <>
            <button className="btn btn-secondary" onClick={handleImportClick} disabled={importing}>
              <I.upload size={14}/> {importing ? 'Importing…' : 'Import CSV'}
            </button>
            <button className="btn btn-primary" onClick={() => setShowAdd(true)}><I.plus size={14}/> Add client</button>
          </>
        }
      />
      <div className="page">
        <div className="page-header">
          <div>
            <div className="page-title">Clients</div>
            <div className="page-subtitle">
              {q.loading ? 'Loading…'
                : q.error ? <span style={{ color: 'var(--danger)' }}>API error: {q.error.message}</span>
                : `${q.data?.total ?? items.length} clients in this tenant`}
            </div>
          </div>
          <div className="page-header-actions">
            <div className="input-group" style={{ width: 260 }}>
              <span className="prefix"><I.search size={13}/></span>
              <input
                className="input"
                placeholder="Search name, phone, email, PAN…"
                value={search}
                onChange={e => setSearch(e.target.value)}
              />
            </div>
            <button className="btn btn-secondary" onClick={q.refetch}><I.refresh size={13}/></button>
          </div>
        </div>

        <div className="card" style={{ overflow: 'hidden' }}>
          <table className="table">
            <thead>
              <tr>
                <th style={{ width: 32 }}><span className="check" /></th>
                <th>Client</th>
                <th>Entity</th>
                <th>GSTIN / PAN</th>
                <th>Services</th>
                <th>Onboarded</th>
                <th>Phone</th>
                <th style={{ width: 40 }}></th>
              </tr>
            </thead>
            <tbody>
              {q.loading && (
                Array.from({ length: 5 }).map((_, i) => (
                  <tr key={i}><td colSpan={8}><Skel h={28} /></td></tr>
                ))
              )}
              {!q.loading && items.length === 0 && (
                <tr><td colSpan={8}><EmptyState title="No clients yet" desc="Add a client or seed sample data via python -m scripts.seed_dev_data." /></td></tr>
              )}
              {items.map(c => (
                <tr key={c.id} onClick={() => setSelected(c)} style={{ cursor: 'pointer' }}>
                  <td><span className="check" /></td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <div className={`avatar md ${c.avatar}`}>{c.name.split(' ').map(w => w[0]).slice(0,2).join('').toUpperCase()}</div>
                      <div>
                        <div style={{ fontWeight: 550, fontSize: 13 }}>{c.name}</div>
                        <div style={{ color: 'var(--ink-4)', fontSize: 11.5 }}>{c.email || '—'}</div>
                      </div>
                    </div>
                  </td>
                  <td><span className="badge neutral" style={{ fontSize: 10.5 }}>{c.type}</span></td>
                  <td>
                    <div className="mono" style={{ fontSize: 11.5 }}>{c.gstin}</div>
                    <div className="mono" style={{ fontSize: 11, color: 'var(--ink-4)' }}>{c.pan}</div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', maxWidth: 160 }}>
                      {c.services.slice(0, 3).map(s => <span key={s} className="badge primary" style={{ fontSize: 10 }}>{s}</span>)}
                      {c.services.length === 0 && <span className="muted-2" style={{ fontSize: 11 }}>—</span>}
                    </div>
                  </td>
                  <td style={{ fontSize: 12, color: 'var(--ink-3)' }}>{c.onboarded || '—'}</td>
                  <td className="mono" style={{ fontSize: 12 }}>{c.phone}</td>
                  <td><button className="icon-btn"><I.more size={14}/></button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {selected && <ClientDetail client={selected} close={() => setSelected(null)} go={go} setToast={setToast} onChanged={q.refetch}/>}
      {showAdd && <AddClientModal close={() => setShowAdd(false)} onCreated={() => { setShowAdd(false); q.refetch(); setToast && setToast('Client added'); }}/>}
    </>
  );
}

function ClientDetail({ client, close, setToast, onChanged }) {
  const [tab, setTab] = React.useState('overview');
  const [busy, setBusy] = React.useState(false);
  const remove = async () => {
    if (!confirm('Delete this client? This is a soft delete.')) return;
    setBusy(true);
    try {
      await API.clients.delete(client.id);
      setToast && setToast('Client deleted');
      onChanged && onChanged();
      close();
    } catch (e) {
      alert('Delete failed: ' + e.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={close}>
      <div className="modal xl" onClick={e => e.stopPropagation()} style={{ height: 640 }}>
        <div className="modal-header" style={{ gap: 14, padding: '16px 22px' }}>
          <div className={`avatar lg ${client.avatar}`}>{client.name.split(' ').map(w => w[0]).slice(0,2).join('').toUpperCase()}</div>
          <div>
            <div style={{ fontSize: 17, fontWeight: 600 }}>{client.name}</div>
            <div style={{ fontSize: 12, color: 'var(--ink-3)', display: 'flex', gap: 8, alignItems: 'center' }}>
              <span>{client.type}</span>
              <span className="mono">·</span>
              <span className="mono">{client.gstin}</span>
            </div>
          </div>
          <div style={{ marginLeft: 'auto', display: 'flex', gap: 8 }}>
            <button className="btn btn-secondary sm" disabled={busy}><I.edit size={13}/> Edit</button>
            <button className="btn btn-danger sm" disabled={busy} onClick={remove}><I.trash size={13}/> Delete</button>
            <button className="icon-btn" onClick={close}><I.x size={16}/></button>
          </div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 280px', flex: 1, minHeight: 0 }}>
          <div style={{ padding: '14px 22px 22px', overflowY: 'auto' }}>
            <div className="tabs" style={{ marginBottom: 16 }}>
              {['overview', 'compliance', 'messages', 'documents'].map(t => (
                <div key={t} className={`tab ${tab === t ? 'active' : ''}`} onClick={() => setTab(t)} style={{ textTransform: 'capitalize' }}>{t}</div>
              ))}
            </div>
            {tab === 'overview' && <ClientOverview client={client}/>}
            {tab === 'compliance' && <ClientCompliance clientId={client.id}/>}
            {tab === 'messages' && <ClientMessages clientId={client.id}/>}
            {tab === 'documents' && <ClientDocuments client={client}/>}
          </div>

          <div style={{ borderLeft: '1px solid var(--border)', padding: 18, background: 'var(--bg)', overflowY: 'auto' }}>
            <div style={{ fontSize: 11.5, color: 'var(--ink-4)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 10 }}>Contact</div>
            <Row ic={<I.phone size={12}/>} k="Phone" v={client.phone} mono/>
            <Row ic={<I.mail size={12}/>} k="Email" v={client.email || '—'}/>
            <Row ic={<I.whatsapp size={12}/>} k="WhatsApp" v={client.phone} mono/>
            <hr className="div"/>
            <div style={{ fontSize: 11.5, color: 'var(--ink-4)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 10 }}>Firm details</div>
            <Row k="PAN" v={client.pan} mono />
            <Row k="GSTIN" v={client.gstin} mono />
            <Row k="City" v={client.city || '—'} />
            <Row k="State" v={client.state || '—'} />
            <Row k="Onboarded" v={client.onboarded || '—'} />
          </div>
        </div>
      </div>
    </div>
  );
}

function ClientOverview({ client }) {
  return (
    <div className="col" style={{ gap: 14 }}>
      <div className="grid-3">
        <MiniStat label="Phone" val={client.phone} />
        <MiniStat label="Services" val={client.services.length} />
        <MiniStat label="State" val={client.state || '—'} />
      </div>
      <div>
        <div style={{ fontSize: 11.5, color: 'var(--ink-4)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 8 }}>Services engaged</div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
          {client.services.length === 0 && <span className="muted-2" style={{ fontSize: 12 }}>None — edit client to add services.</span>}
          {client.services.map(s => <span key={s} className="badge primary">{s}</span>)}
        </div>
      </div>
      {client.address && (
        <div>
          <div style={{ fontSize: 11.5, color: 'var(--ink-4)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 8 }}>Address</div>
          <div style={{ fontSize: 13, color: 'var(--ink-2)' }}>{client.address}</div>
        </div>
      )}
    </div>
  );
}

function ClientCompliance({ clientId }) {
  const q = useFetch(() => API.deadlines.list({ client_id: clientId, limit: 50 }), [clientId]);
  if (q.loading) return <Skel h={120} />;
  if (q.error) return <ErrorBox title="Couldn't load deadlines" message={q.error.message} onRetry={q.refetch} />;
  const items = q.data?.items || [];
  if (items.length === 0) return <EmptyState title="No compliance deadlines" desc="Create deadlines for this client from the Compliance calendar."/>;
  return (
    <div className="col" style={{ gap: 10 }}>
      {items.map(d => (
        <div key={d.id} className="card" style={{ padding: 14, display: 'flex', alignItems: 'center', gap: 14 }}>
          <div style={{ fontSize: 13, fontWeight: 600, minWidth: 160 }}>{d.title}</div>
          <span className="badge neutral">{d.category}</span>
          <span className="mono" style={{ fontSize: 12, marginLeft: 'auto' }}>{d.due_date}</span>
          <span className={`badge ${d.status === 'completed' ? 'success' : d.status === 'overdue' ? 'danger' : 'warn'}`}>
            {d.status}
          </span>
        </div>
      ))}
    </div>
  );
}

function ClientMessages({ clientId }) {
  const q = useFetch(() => API.whatsapp.listMessages({ client_id: clientId, limit: 30 }), [clientId]);
  if (q.loading) return <Skel h={120} />;
  if (q.error) return <ErrorBox title="Couldn't load messages" message={q.error.message} onRetry={q.refetch} />;
  const items = q.data?.items || [];
  if (items.length === 0) return <EmptyState title="No WhatsApp messages" desc="Send a template message to start a conversation with this client." />;
  return (
    <div className="col" style={{ gap: 6 }}>
      {items.slice().reverse().map(m => (
        <div key={m.id} style={{ display: 'flex', flexDirection: 'column', alignItems: m.direction === 'inbound' ? 'flex-start' : 'flex-end' }}>
          <div className={`wa-bubble ${m.direction === 'inbound' ? 'in' : 'out'}`}>
            <div style={{ whiteSpace: 'pre-wrap' }}>{m.content || `[${m.message_type}] ${m.template_name || ''}`}</div>
            <span className="wa-time">
              {m.sent_at ? new Date(m.sent_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''}
              {m.direction === 'outbound' && m.status === 'delivered' && <span className="tick">✓✓</span>}
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}

// ── Vault tree helpers (shared by client detail + Docs page) ────────────────

// Categories that nest by period on disk (must mirror backend service).
const VAULT_PERIOD_NESTED = new Set(['gst', 'tds']);

function fmtBytes(b) {
  if (b == null) return '—';
  if (b < 1024) return b + ' B';
  if (b < 1024 * 1024) return (b / 1024).toFixed(1) + ' KB';
  if (b < 1024 * 1024 * 1024) return (b / (1024 * 1024)).toFixed(1) + ' MB';
  return (b / (1024 * 1024 * 1024)).toFixed(2) + ' GB';
}

// Build a nested tree mirroring the on-disk layout for ONE client's docs:
// { fys: { [fy]: { cats: { [category]: { periods: { [period]: [docs] }, files: [docs] } } } }, kyc: [docs] }
function buildClientVaultTree(docs) {
  const out = { fys: {}, kyc: [] };
  docs.forEach(d => {
    if (d.category === 'kyc') {
      out.kyc.push(d);
      return;
    }
    const fy = d.fiscal_year || '_unfiled';
    const cat = d.category || 'misc';
    if (!out.fys[fy]) out.fys[fy] = { cats: {} };
    if (!out.fys[fy].cats[cat]) out.fys[fy].cats[cat] = { periods: {}, files: [] };
    if (VAULT_PERIOD_NESTED.has(cat) && d.period) {
      if (!out.fys[fy].cats[cat].periods[d.period]) out.fys[fy].cats[cat].periods[d.period] = [];
      out.fys[fy].cats[cat].periods[d.period].push(d);
    } else {
      out.fys[fy].cats[cat].files.push(d);
    }
  });
  return out;
}

function downloadDoc(d) {
  fetch(API.vault.downloadUrl(d.id), { headers: { 'X-Tenant-ID': API.getTenant() } })
    .then(r => r.blob())
    .then(b => {
      const u = URL.createObjectURL(b);
      const a = document.createElement('a');
      a.href = u; a.download = d.original_filename;
      document.body.appendChild(a); a.click(); a.remove();
      URL.revokeObjectURL(u);
    });
}

function VaultFileRow({ doc }) {
  const ext = (doc.original_filename.split('.').pop() || '').toLowerCase();
  const extColor = ext === 'pdf' ? '#ef4444'
    : ext === 'zip' ? '#64748b'
    : ['jpg','jpeg','png'].includes(ext) ? '#0ea5e9'
    : ['xlsx','xls'].includes(ext) ? '#10b981' : '#4338ca';
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '7px 10px', borderRadius: 8, fontSize: 12.5 }}
         className="vault-file-row">
      <div style={{ width: 26, height: 26, borderRadius: 5, background: extColor, color: 'white', fontSize: 8, fontWeight: 700, display: 'grid', placeItems: 'center', flexShrink: 0 }}>
        {ext.slice(0, 4).toUpperCase() || 'FILE'}
      </div>
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ fontWeight: 530, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{doc.original_filename}</div>
        <div className="mono" style={{ fontSize: 10.5, color: 'var(--ink-4)' }}>{doc.relative_path}</div>
      </div>
      <div className="mono" style={{ fontSize: 11, color: 'var(--ink-4)' }}>{fmtBytes(doc.size_bytes)}</div>
      <button className="btn btn-ghost sm" onClick={() => downloadDoc(doc)} title="Download">
        <I.download size={12}/>
      </button>
    </div>
  );
}

// Expandable folder block used in client detail's documents tab.
function VaultFolder({ label, count, sub, defaultOpen = false, children, icon }) {
  const [open, setOpen] = React.useState(defaultOpen);
  return (
    <div className="vault-folder">
      <div className="vault-folder-head" onClick={() => setOpen(o => !o)}>
        <span style={{ width: 12, display: 'inline-flex' }}>
          {open ? <I.chevD size={12}/> : <I.chevR size={12}/>}
        </span>
        {icon || <I.folder size={14}/>}
        <span className="vault-folder-label">{label}</span>
        {sub && <span className="muted-2" style={{ fontSize: 11 }}>{sub}</span>}
        <span style={{ marginLeft: 'auto', fontSize: 11, color: 'var(--ink-4)' }}>{count} {count === 1 ? 'file' : 'files'}</span>
      </div>
      {open && <div className="vault-folder-body">{children}</div>}
    </div>
  );
}

// Recursive client-scoped tree (FY → category → period → files + KYC bucket).
function ClientVaultTree({ tree }) {
  const fyKeys = Object.keys(tree.fys).sort().reverse();  // newest FY first
  const hasContent = fyKeys.length > 0 || tree.kyc.length > 0;
  if (!hasContent) return null;

  let totalForFy = (fy) => {
    let n = 0;
    Object.values(tree.fys[fy].cats).forEach(c => {
      n += c.files.length;
      Object.values(c.periods).forEach(p => n += p.length);
    });
    return n;
  };
  let totalForCat = (c) => {
    let n = c.files.length;
    Object.values(c.periods).forEach(p => n += p.length);
    return n;
  };

  return (
    <div className="col" style={{ gap: 4 }}>
      {tree.kyc.length > 0 && (
        <VaultFolder label="KYC" sub="year-agnostic" count={tree.kyc.length} defaultOpen={false} icon={<I.lock size={13}/>}>
          {tree.kyc.map(d => <VaultFileRow key={d.id} doc={d}/>)}
        </VaultFolder>
      )}
      {fyKeys.map(fy => {
        const fyNode = tree.fys[fy];
        const catKeys = Object.keys(fyNode.cats).sort();
        return (
          <VaultFolder key={fy} label={fy === '_unfiled' ? 'Unfiled' : fy} count={totalForFy(fy)} defaultOpen={fyKeys.length <= 2}>
            {catKeys.map(cat => {
              const catNode = fyNode.cats[cat];
              const periodKeys = Object.keys(catNode.periods).sort();
              return (
                <VaultFolder key={cat} label={cat.toUpperCase()} count={totalForCat(catNode)}>
                  {periodKeys.map(p => (
                    <VaultFolder key={p} label={p} count={catNode.periods[p].length}>
                      {catNode.periods[p].map(d => <VaultFileRow key={d.id} doc={d}/>)}
                    </VaultFolder>
                  ))}
                  {catNode.files.map(d => <VaultFileRow key={d.id} doc={d}/>)}
                </VaultFolder>
              );
            })}
          </VaultFolder>
        );
      })}
    </div>
  );
}

function ClientDocuments({ client }) {
  const q = useFetch(() => API.vault.list({ client_id: client.id, limit: 1000 }), [client.id]);
  if (q.loading) return <Skel h={120} />;
  if (q.error) return <ErrorBox title="Couldn't load documents" message={q.error.message} onRetry={q.refetch} />;
  const items = q.data?.items || [];
  if (items.length === 0) {
    return (
      <EmptyState
        title="No documents for this client"
        desc="Upload from the Document vault — files appear here grouped by FY → category, matching the on-disk layout."
      />
    );
  }
  const tree = buildClientVaultTree(items);
  return (
    <div className="col" style={{ gap: 10 }}>
      <div style={{ fontSize: 11.5, color: 'var(--ink-4)' }}>
        {items.length} file{items.length === 1 ? '' : 's'} on disk · grouped by FY → category → period
      </div>
      <ClientVaultTree tree={tree}/>
    </div>
  );
}

function Row({ ic, k, v, mono, success }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '5px 0', fontSize: 12 }}>
      <span style={{ color: 'var(--ink-3)', display: 'flex', alignItems: 'center', gap: 6 }}>{ic}{k}</span>
      <span className={mono ? 'mono' : ''} style={{ fontWeight: 500, color: success ? 'var(--success)' : 'var(--ink)' }}>{v}</span>
    </div>
  );
}

function MiniStat({ label, val, warn }) {
  return (
    <div style={{ background: 'var(--bg)', border: '1px solid var(--border)', borderRadius: 10, padding: '10px 14px' }}>
      <div style={{ fontSize: 11, color: 'var(--ink-4)' }}>{label}</div>
      <div style={{ fontSize: 18, fontWeight: 600, letterSpacing: '-0.02em', color: warn ? 'var(--warning)' : 'var(--ink)' }}>{val}</div>
    </div>
  );
}

function AddClientModal({ close, onCreated }) {
  const [form, setForm] = React.useState({
    name: '', phone: '', email: '', pan: '', gstin: '',
    client_type: 'private_limited', services: [],
  });
  const [busy, setBusy] = React.useState(false);
  const [error, setError] = React.useState(null);
  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));
  const toggleSvc = (s) => setForm(f => ({
    ...f,
    services: f.services.includes(s) ? f.services.filter(x => x !== s) : [...f.services, s]
  }));

  const submit = async () => {
    setError(null); setBusy(true);
    try {
      const payload = { ...form };
      if (!payload.email) delete payload.email;
      if (!payload.pan) delete payload.pan;
      if (!payload.gstin) delete payload.gstin;
      await API.clients.create(payload);
      onCreated && onCreated();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={close}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title">Add new client</div>
          <button className="icon-btn" style={{ marginLeft: 'auto' }} onClick={close}><I.x size={16}/></button>
        </div>
        <div className="modal-body">
          {error && (
            <div style={{ background: 'var(--danger-soft)', border: '1px solid #fecaca', padding: 10, borderRadius: 8, marginBottom: 14, fontSize: 12, color: 'var(--danger)' }}>
              {error.message}
              {error.data && error.data.detail && Array.isArray(error.data.detail) && (
                <ul style={{ marginTop: 4, paddingLeft: 18 }}>
                  {error.data.detail.map((d, i) => <li key={i}>{d.msg} ({d.loc?.join('.')})</li>)}
                </ul>
              )}
            </div>
          )}
          <div className="col" style={{ gap: 14 }}>
            <div className="grid-2">
              <div className="field"><label>Firm / client name *</label><input className="input" value={form.name} onChange={e => set('name', e.target.value)} placeholder="e.g. Acme Industries Pvt Ltd"/></div>
              <div className="field">
                <label>Entity type</label>
                <select className="select" value={form.client_type} onChange={e => set('client_type', e.target.value)}>
                  <option value="individual">Individual</option>
                  <option value="proprietorship">Proprietorship</option>
                  <option value="partnership">Partnership</option>
                  <option value="llp">LLP</option>
                  <option value="private_limited">Private Limited</option>
                  <option value="public_limited">Public Limited</option>
                  <option value="huf">HUF</option>
                  <option value="trust">Trust</option>
                  <option value="society">Society</option>
                </select>
              </div>
            </div>
            <div className="grid-2">
              <div className="field"><label>GSTIN</label><input className="input mono" value={form.gstin} onChange={e => set('gstin', e.target.value.toUpperCase())} placeholder="24XXXXXXXXXXXX"/></div>
              <div className="field"><label>PAN</label><input className="input mono" value={form.pan} onChange={e => set('pan', e.target.value.toUpperCase())} placeholder="AAAAA9999A"/></div>
            </div>
            <div className="grid-2">
              <div className="field"><label>Phone *</label>
                <div className="input-group"><span className="prefix">🇮🇳 +91</span><input className="input" value={form.phone} onChange={e => set('phone', e.target.value)} placeholder="98250 12345"/></div>
              </div>
              <div className="field"><label>Email</label><input className="input" value={form.email} onChange={e => set('email', e.target.value)} placeholder="contact@firm.in"/></div>
            </div>
            <div className="field">
              <label>Services to engage</label>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                {['GST', 'TDS', 'ITR', 'Audit', 'ROC', 'Bookkeeping', 'Payroll'].map(s => {
                  const on = form.services.includes(s);
                  return (
                    <span key={s}
                          className={`badge ${on ? 'primary' : 'neutral'}`}
                          style={{ cursor: 'pointer', padding: '5px 10px' }}
                          onClick={() => toggleSvc(s)}>
                      {on && <I.check size={10}/>} {s}
                    </span>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
        <div className="modal-footer">
          <button className="btn btn-ghost" onClick={close} disabled={busy}>Cancel</button>
          <button className="btn btn-primary" onClick={submit} disabled={busy || !form.name || !form.phone}>
            {busy ? 'Adding…' : 'Add client'}
          </button>
        </div>
      </div>
    </div>
  );
}

// ── Compliance Calendar (live) ──────────────────────────────────────────────

function ComplianceCalendar({ go, setToast }) {
  const [view, setView] = React.useState('month');
  const [cursor, setCursor] = React.useState(() => new Date());
  const [selectedDay, setSelectedDay] = React.useState(null);
  const [seedingBusy, setSeedingBusy] = React.useState(false);
  const [generateOpen, setGenerateOpen] = React.useState(false);
  const [generateBusy, setGenerateBusy] = React.useState(false);
  const [showCustom, setShowCustom] = React.useState(false);
  const [expandedGroups, setExpandedGroups] = React.useState(() => new Set());
  const [expandedDayGroups, setExpandedDayGroups] = React.useState(() => new Set());

  const year = cursor.getFullYear();
  const month = cursor.getMonth();

  const startStr = new Date(year, month, 1).toISOString().slice(0, 10);
  const endStr = new Date(year, month + 1, 0).toISOString().slice(0, 10);

  const q = useFetch(
    () => API.deadlines.list({ due_after: startStr, due_before: endStr, limit: 2000 }),
    [startStr, endStr]
  );
  const templatesQ = useFetch(() => API.templates.list({ limit: 200 }), []);
  const clientsQ = useFetch(() => API.clients.list({ limit: 2000 }), []);
  const items = q.data?.items || [];

  // ── Grouping helpers ──────────────────────────────────────────────────────
  // Two deadlines collapse into the same group when they share (title, due_date).
  // Returns groups sorted by due_date then title.
  const groupDeadlines = (rows) => {
    const map = new Map();
    rows.forEach(d => {
      const key = `${d.title}::${d.due_date}`;
      let g = map.get(key);
      if (!g) {
        g = {
          key,
          title: d.title,
          due_date: d.due_date,
          category: d.category,
          items: [],
          counts: { pending: 0, completed: 0, waived: 0, overdue: 0 },
        };
        map.set(key, g);
      }
      g.items.push(d);
      g.counts[d.status] = (g.counts[d.status] || 0) + 1;
    });
    return Array.from(map.values()).sort((a, b) => {
      if (a.due_date !== b.due_date) return a.due_date < b.due_date ? -1 : 1;
      return a.title.localeCompare(b.title);
    });
  };

  const monthGroups = React.useMemo(() => groupDeadlines(items), [items]);

  const clientsById = React.useMemo(() => {
    const m = {};
    (clientsQ.data?.items || []).forEach(c => { m[c.id] = c; });
    return m;
  }, [clientsQ.data]);

  const toggleGroup = (key) => {
    setExpandedGroups(prev => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key); else next.add(key);
      return next;
    });
  };
  const toggleDayGroup = (key) => {
    setExpandedDayGroups(prev => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key); else next.add(key);
      return next;
    });
  };

  // Render a status cell: single badge if homogeneous, breakdown line if mixed.
  const renderStatusCell = (counts) => {
    const parts = Object.entries(counts).filter(([, n]) => n > 0);
    if (parts.length === 1) {
      const [s, n] = parts[0];
      const cls = s === 'completed' ? 'success' : s === 'overdue' ? 'danger' : 'warn';
      return <span className={`badge ${cls}`}>{s}{n > 1 ? ` · ${n}` : ''}</span>;
    }
    return (
      <span style={{ fontSize: 11.5, color: 'var(--ink-3)' }}>
        {parts.map(([s, n], i) => (
          <React.Fragment key={s}>
            {i > 0 && <span style={{ margin: '0 6px', color: 'var(--ink-5)' }}>·</span>}
            <span style={{
              color: s === 'completed' ? 'var(--success)'
                : s === 'overdue' ? 'var(--danger)'
                : 'var(--warn)',
              fontWeight: 550,
            }}>{n} {s}</span>
          </React.Fragment>
        ))}
      </span>
    );
  };

  // Build month grid
  const firstDow = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const cells = [];
  for (let i = 0; i < firstDow; i++) {
    const d = new Date(year, month, -firstDow + i + 1);
    cells.push({ date: d.getDate(), other: true });
  }
  for (let d = 1; d <= daysInMonth; d++) {
    const dt = new Date(year, month, d);
    const today = new Date(); today.setHours(0,0,0,0);
    cells.push({ date: d, dt, other: false, today: dt.getTime() === today.getTime() });
  }
  while (cells.length < 35) {
    const d = cells.length - daysInMonth - firstDow + 1;
    cells.push({ date: d, other: true });
  }

  const eventsByDay = {};
  items.forEach(it => {
    const day = parseInt(it.due_date.slice(8, 10), 10);
    eventsByDay[day] = eventsByDay[day] || [];
    eventsByDay[day].push(it);
  });

  const cssCat = (c) => ({ gst: 'gst', tds: 'tds', itr: 'itr', roc: 'roc' }[c?.toLowerCase()] || 'custom');

  const seed = async () => {
    setSeedingBusy(true);
    try {
      const r = await API.templates.seedDefaults();
      setToast && setToast(r.message || 'Seeded defaults');
      templatesQ.refetch();
    } catch (e) {
      alert('Seed failed: ' + e.message);
    } finally {
      setSeedingBusy(false);
    }
  };

  const generate = async (fiscalYear) => {
    setGenerateBusy(true);
    try {
      const r = await API.deadlines.generate({ fiscal_year: fiscalYear });
      setToast && setToast(r.message || 'Deadlines generated');
      setGenerateOpen(false);
      q.refetch();
    } catch (e) {
      alert('Generate failed: ' + e.message);
    } finally {
      setGenerateBusy(false);
    }
  };

  const monthName = cursor.toLocaleDateString('en-IN', { month: 'long', year: 'numeric' });

  return (
    <>
      <Topbar
        livePill
        crumbs={['Workspace', 'Compliance calendar']}
        actions={
          <>
            <div className="segment">
              <button className={view === 'month' ? 'on' : ''} onClick={() => setView('month')}>Month</button>
              <button className={view === 'list' ? 'on' : ''} onClick={() => setView('list')}>List</button>
            </div>
            <button className="btn btn-secondary" onClick={seed} disabled={seedingBusy}>
              <I.download size={13}/> {seedingBusy ? 'Seeding…' : 'Seed defaults'}
            </button>
            <button
              className="btn btn-secondary"
              onClick={() => setGenerateOpen(true)}
              disabled={!templatesQ.data?.total}
              title={templatesQ.data?.total ? 'Generate FY deadlines from seeded templates' : 'Seed defaults first'}
            >
              <I.calendar size={13}/> Generate FY deadlines
            </button>
            <button
              className="btn btn-primary"
              onClick={() => setShowCustom(true)}
              title="Create a one-off deadline"
            >
              <I.plus size={13}/> Custom deadline
            </button>
          </>
        }
      />
      <div className="page">
        <div className="page-header">
          <div>
            <div className="page-title">{monthName}</div>
            <div className="page-subtitle">
              {q.loading ? 'Loading…'
                : q.error ? <span style={{ color: 'var(--danger)' }}>API error: {q.error.message}</span>
                : `${q.data?.total ?? items.length} deadlines this month · ${templatesQ.data?.total ?? 0} templates configured`}
            </div>
          </div>
          <div className="page-header-actions">
            <button className="icon-btn" onClick={() => setCursor(new Date(year, month - 1, 1))}><I.chevL size={14}/></button>
            <button className="btn btn-secondary sm" onClick={() => setCursor(new Date())}>Today</button>
            <button className="icon-btn" onClick={() => setCursor(new Date(year, month + 1, 1))}><I.chevR size={14}/></button>
          </div>
        </div>

        {view === 'month' && (
          <div className="cal-grid">
            {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(d => <div key={d} className="cal-dow">{d}</div>)}
            {cells.map((c, i) => {
              const evs = !c.other ? (eventsByDay[c.date] || []) : [];
              const dayGroups = groupDeadlines(evs);
              return (
                <div key={i} className={`cal-day ${c.other ? 'other' : ''} ${c.today ? 'today' : ''}`}>
                  <div className="cal-day-num">{c.date}</div>
                  {dayGroups.slice(0, 4).map((g) => (
                    <span
                      key={g.key}
                      className={`cal-event ${cssCat(g.category)}`}
                      onClick={() => setSelectedDay({ day: c.date, items: evs })}
                      title={`${g.title} — ${g.items.length} client${g.items.length === 1 ? '' : 's'}`}
                    >
                      <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {g.title}
                      </span>
                      {g.items.length > 1 && (
                        <span style={{
                          marginLeft: 6,
                          padding: '0 6px',
                          borderRadius: 8,
                          fontSize: 10.5,
                          fontWeight: 600,
                          background: 'rgba(0,0,0,0.08)',
                        }}>{g.items.length}</span>
                      )}
                    </span>
                  ))}
                  {dayGroups.length > 4 && (
                    <span
                      className="cal-event custom"
                      onClick={() => setSelectedDay({ day: c.date, items: evs })}
                    >+{dayGroups.length - 4} more types</span>
                  )}
                </div>
              );
            })}
          </div>
        )}

        {view === 'list' && (
          <div className="card">
            <table className="table">
              <thead>
                <tr>
                  <th style={{ width: 28 }}></th>
                  <th>Title</th>
                  <th style={{ width: 110 }}>Category</th>
                  <th style={{ width: 90 }}>Clients</th>
                  <th style={{ width: 110 }}>Due</th>
                  <th style={{ width: 220 }}>Status</th>
                </tr>
              </thead>
              <tbody>
                {monthGroups.length === 0 && <tr><td colSpan={6}><EmptyState title="No deadlines" desc="Seed defaults, then click 'Generate FY deadlines' — or add a custom deadline."/></td></tr>}
                {monthGroups.map(g => {
                  const open = expandedGroups.has(g.key);
                  return (
                    <React.Fragment key={g.key}>
                      <tr onClick={() => toggleGroup(g.key)} style={{ cursor: 'pointer' }}>
                        <td>
                          <span style={{
                            display: 'inline-block',
                            transform: open ? 'rotate(90deg)' : 'rotate(0deg)',
                            transition: 'transform 0.12s',
                            color: 'var(--ink-4)',
                          }}>▸</span>
                        </td>
                        <td style={{ fontWeight: 550 }}>{g.title}</td>
                        <td><span className="badge neutral">{g.category}</span></td>
                        <td style={{ fontWeight: 600, color: 'var(--ink-2)' }}>
                          {g.items.length} <span style={{ color: 'var(--ink-4)', fontWeight: 400 }}>client{g.items.length === 1 ? '' : 's'}</span>
                        </td>
                        <td className="mono" style={{ fontSize: 12 }}>{g.due_date}</td>
                        <td>{renderStatusCell(g.counts)}</td>
                      </tr>
                      {open && g.items.map(d => {
                        const cl = clientsById[d.client_id];
                        return (
                          <tr key={d.id} style={{ background: 'var(--surface-2, rgba(0,0,0,0.02))' }}>
                            <td></td>
                            <td colSpan={2} style={{ paddingLeft: 28, fontSize: 12.5 }}>
                              <span style={{ color: 'var(--ink-2)' }}>{cl?.name || '—'}</span>
                              {cl?.phone && <span style={{ marginLeft: 10, color: 'var(--ink-4)', fontSize: 11.5 }}>{cl.phone}</span>}
                              {!cl && (
                                <span className="mono" style={{ color: 'var(--ink-4)', fontSize: 11 }}>{d.client_id?.slice(0, 8)}…</span>
                              )}
                            </td>
                            <td></td>
                            <td className="mono" style={{ fontSize: 11.5, color: 'var(--ink-4)' }}>{d.due_date}</td>
                            <td>
                              <span className={`badge ${d.status === 'completed' ? 'success' : d.status === 'overdue' ? 'danger' : 'warn'}`}>{d.status}</span>
                            </td>
                          </tr>
                        );
                      })}
                    </React.Fragment>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {selectedDay && (() => {
          const dayGroups = groupDeadlines(selectedDay.items);
          return (
            <div className="modal-backdrop" onClick={() => setSelectedDay(null)}>
              <div className="modal lg" onClick={e => e.stopPropagation()}>
                <div className="modal-header">
                  <div>
                    <div className="modal-title">{cursor.toLocaleDateString('en-IN', { day: '2-digit', month: 'long' }).replace(/^\d+/, selectedDay.day)}</div>
                    <div style={{ fontSize: 12, color: 'var(--ink-3)' }}>
                      {selectedDay.items.length} deadline{selectedDay.items.length === 1 ? '' : 's'} · {dayGroups.length} type{dayGroups.length === 1 ? '' : 's'}
                    </div>
                  </div>
                  <button className="icon-btn" style={{ marginLeft: 'auto' }} onClick={() => setSelectedDay(null)}><I.x size={16}/></button>
                </div>
                <div className="modal-body">
                  <table className="table" style={{ fontSize: 12.5 }}>
                    <thead>
                      <tr>
                        <th style={{ width: 24 }}></th>
                        <th>Title</th>
                        <th style={{ width: 90 }}>Category</th>
                        <th style={{ width: 80 }}>Clients</th>
                        <th style={{ width: 200 }}>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {dayGroups.map(g => {
                        const open = expandedDayGroups.has(g.key);
                        return (
                          <React.Fragment key={g.key}>
                            <tr onClick={() => toggleDayGroup(g.key)} style={{ cursor: 'pointer' }}>
                              <td>
                                <span style={{
                                  display: 'inline-block',
                                  transform: open ? 'rotate(90deg)' : 'rotate(0deg)',
                                  transition: 'transform 0.12s',
                                  color: 'var(--ink-4)',
                                }}>▸</span>
                              </td>
                              <td style={{ fontWeight: 550 }}>{g.title}</td>
                              <td><span className="badge neutral">{g.category}</span></td>
                              <td style={{ fontWeight: 600 }}>{g.items.length}</td>
                              <td>{renderStatusCell(g.counts)}</td>
                            </tr>
                            {open && g.items.map(d => {
                              const cl = clientsById[d.client_id];
                              return (
                                <tr key={d.id} style={{ background: 'var(--surface-2, rgba(0,0,0,0.02))' }}>
                                  <td></td>
                                  <td colSpan={2} style={{ paddingLeft: 24 }}>
                                    {cl?.name || <span className="mono" style={{ color: 'var(--ink-4)' }}>{d.client_id?.slice(0, 8)}…</span>}
                                    {cl?.phone && <span style={{ marginLeft: 10, color: 'var(--ink-4)', fontSize: 11.5 }}>{cl.phone}</span>}
                                  </td>
                                  <td></td>
                                  <td>
                                    <span className={`badge ${d.status === 'completed' ? 'success' : d.status === 'overdue' ? 'danger' : 'warn'}`}>{d.status}</span>
                                  </td>
                                </tr>
                              );
                            })}
                          </React.Fragment>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          );
        })()}
      </div>

      {generateOpen && (
        <GenerateDeadlinesModal
          close={() => setGenerateOpen(false)}
          generate={generate}
          busy={generateBusy}
        />
      )}

      {showCustom && (
        <CustomDeadlineModal
          clients={clientsQ.data?.items || []}
          close={() => setShowCustom(false)}
          onCreated={() => {
            setShowCustom(false);
            q.refetch();
            setToast && setToast('Custom deadline created');
          }}
        />
      )}
    </>
  );
}

function GenerateDeadlinesModal({ close, generate, busy }) {
  const fyList = React.useMemo(fyOptions, []);
  const [fy, setFy] = React.useState(fyList[1] || fyList[0]); // default to current FY
  return (
    <div className="modal-backdrop" onClick={close}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title">Generate deadlines for a fiscal year</div>
          <button className="icon-btn" style={{ marginLeft: 'auto' }} onClick={close}><I.x size={16}/></button>
        </div>
        <div className="modal-body">
          <p style={{ fontSize: 12.5, color: 'var(--ink-3)', marginTop: 0 }}>
            Materialises seeded templates into concrete deadlines for every client whose entity type
            qualifies. Safe to re-run — duplicates are skipped automatically.
          </p>
          <div className="field">
            <label>Fiscal year</label>
            <select className="select mono" value={fy} onChange={e => setFy(e.target.value)}>
              {fyList.map(o => <option key={o} value={o}>{o}</option>)}
            </select>
          </div>
        </div>
        <div className="modal-footer">
          <button className="btn btn-ghost" onClick={close} disabled={busy}>Cancel</button>
          <button className="btn btn-primary" onClick={() => generate(fy)} disabled={busy}>
            {busy ? 'Generating…' : 'Generate'}
          </button>
        </div>
      </div>
    </div>
  );
}

function CustomDeadlineModal({ clients, close, onCreated }) {
  const hasClients = clients.length > 0;
  const [form, setForm] = React.useState({
    client_id: clients[0]?.id || '',
    title: '',
    category: 'gst',
    due_date: new Date().toISOString().slice(0, 10),
    notes: '',
  });
  const [busy, setBusy] = React.useState(false);
  const [error, setError] = React.useState(null);
  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const submit = async () => {
    if (!form.client_id || !form.title || !form.due_date) {
      setError(new Error('Please pick a client, enter a title, and choose a due date.'));
      return;
    }
    setBusy(true); setError(null);
    try {
      await API.deadlines.create({
        client_id: form.client_id,
        title: form.title,
        category: form.category,
        due_date: form.due_date,
        notes: form.notes || null,
      });
      onCreated && onCreated();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  };

  if (!hasClients) {
    return (
      <div className="modal-backdrop" onClick={close}>
        <div className="modal" onClick={e => e.stopPropagation()}>
          <div className="modal-header">
            <div className="modal-title">New custom deadline</div>
            <button className="icon-btn" style={{ marginLeft: 'auto' }} onClick={close}><I.x size={16}/></button>
          </div>
          <div className="modal-body">
            <div style={{ background: 'var(--warn-soft, #fef3c7)', border: '1px solid #fde68a', padding: 14, borderRadius: 8, fontSize: 13, color: 'var(--ink-2)' }}>
              You need at least one client before you can create a deadline. Add a client from
              the <strong>Clients</strong> page, then come back here.
            </div>
          </div>
          <div className="modal-footer">
            <button className="btn btn-primary" onClick={close}>OK</button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="modal-backdrop" onClick={close}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title">New custom deadline</div>
          <button className="icon-btn" style={{ marginLeft: 'auto' }} onClick={close}><I.x size={16}/></button>
        </div>
        <div className="modal-body">
          {error && (
            <div style={{ background: 'var(--danger-soft)', border: '1px solid #fecaca', padding: 10, borderRadius: 8, marginBottom: 14, fontSize: 12, color: 'var(--danger)' }}>
              {error.message}
            </div>
          )}
          <div className="col" style={{ gap: 14 }}>
            <div className="field">
              <label>Client *</label>
              <select className="select" value={form.client_id} onChange={e => set('client_id', e.target.value)}>
                {clients.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <div className="field">
              <label>Title *</label>
              <input className="input" value={form.title} onChange={e => set('title', e.target.value)} placeholder="e.g. GSTR-9 Reconciliation"/>
            </div>
            <div className="grid-2">
              <div className="field">
                <label>Category</label>
                <select className="select" value={form.category} onChange={e => set('category', e.target.value)}>
                  <option value="gst">GST</option>
                  <option value="itr">ITR</option>
                  <option value="tds">TDS</option>
                  <option value="roc">ROC</option>
                  <option value="mca">MCA</option>
                  <option value="pf">PF</option>
                  <option value="esi">ESI</option>
                  <option value="other">Other</option>
                </select>
              </div>
              <div className="field">
                <label>Due date *</label>
                <input className="input mono" type="date" value={form.due_date} onChange={e => set('due_date', e.target.value)}/>
              </div>
            </div>
            <div className="field">
              <label>Notes <span className="muted-2" style={{ fontWeight: 400 }}>(optional)</span></label>
              <textarea className="textarea" value={form.notes} onChange={e => set('notes', e.target.value)}/>
            </div>
          </div>
        </div>
        <div className="modal-footer">
          <button className="btn btn-ghost" onClick={close} disabled={busy}>Cancel</button>
          <button className="btn btn-primary" onClick={submit} disabled={busy || !form.client_id || !form.title || !form.due_date}>
            {busy ? 'Creating…' : 'Create deadline'}
          </button>
        </div>
      </div>
    </div>
  );
}

// ── WhatsApp Inbox (live messages) ──────────────────────────────────────────

function WhatsAppInbox({ go }) {
  const clientsQ = useFetch(() => API.clients.list({ limit: 200 }), []);
  const messagesQ = useFetch(() => API.whatsapp.listMessages({ limit: 200 }), []);
  const accountsQ = useFetch(() => API.whatsapp.listAccounts(), []);
  const [activeId, setActiveId] = React.useState(null);

  const clientMap = {};
  (clientsQ.data?.items || []).forEach((c, i) => { clientMap[c.id] = MOCK.decorateClient(c, i); });

  const messages = messagesQ.data?.items || [];
  // Group messages by client_id (or by phone if no client)
  const groups = {};
  messages.forEach(m => {
    const k = m.client_id || ('p_' + m.wa_phone);
    groups[k] = groups[k] || { key: k, client: m.client_id ? clientMap[m.client_id] : null, phone: m.wa_phone, msgs: [] };
    groups[k].msgs.push(m);
  });
  const conversations = Object.values(groups).map(g => {
    g.msgs.sort((a, b) => new Date(a.created_at) - new Date(b.created_at));
    g.last = g.msgs[g.msgs.length - 1];
    return g;
  }).sort((a, b) => new Date(b.last?.created_at || 0) - new Date(a.last?.created_at || 0));

  const active = activeId ? conversations.find(c => c.key === activeId) : conversations[0];
  React.useEffect(() => {
    if (!activeId && conversations[0]) setActiveId(conversations[0].key);
  }, [conversations.length]);

  const account = accountsQ.data?.[0];

  return (
    <>
      <Topbar
        livePill
        crumbs={['Workspace', 'WhatsApp inbox']}
        actions={
          <>
            {account ? (
              <span className="badge success"><span className="b-dot"/> Connected · +{account.display_phone_number}</span>
            ) : (
              <span className="badge warn">No WhatsApp account</span>
            )}
            <button className="btn btn-secondary"><I.bot size={13}/> Automations</button>
          </>
        }
      />
      <div style={{ flex: 1, display: 'grid', gridTemplateColumns: '300px 1fr 280px', minHeight: 0, overflow: 'hidden' }}>
        {/* Chat list */}
        <div style={{ borderRight: '1px solid var(--border)', display: 'flex', flexDirection: 'column', background: 'var(--bg-elev)' }}>
          <div style={{ padding: 12, borderBottom: '1px solid var(--border)' }}>
            <div className="input-group">
              <span className="prefix"><I.search size={13}/></span>
              <input className="input" placeholder="Search chats"/>
            </div>
          </div>
          <div style={{ overflowY: 'auto', flex: 1 }}>
            {messagesQ.loading && <div style={{ padding: 16 }}><Skel h={48}/></div>}
            {!messagesQ.loading && conversations.length === 0 && (
              <EmptyState title="No conversations" desc="Once messages arrive via webhook, they'll appear here grouped by client."/>
            )}
            {conversations.map((g, i) => {
              const name = g.client?.name || `+${g.phone}`;
              const avatar = g.client?.avatar || `c${(i % 7) + 1}`;
              return (
                <div key={g.key} className={`wa-chatlist-row ${active?.key === g.key ? 'active' : ''}`} onClick={() => setActiveId(g.key)}>
                  <div className={`avatar ${avatar}`}>{name.split(' ').map(w => w[0]).slice(0, 2).join('').toUpperCase()}</div>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                      <span style={{ fontSize: 13, fontWeight: 550, flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{name}</span>
                      <span style={{ fontSize: 10.5, color: 'var(--ink-4)' }}>
                        {g.last?.created_at ? new Date(g.last.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''}
                      </span>
                    </div>
                    {g.client?.type && <div style={{ fontSize: 11, color: 'var(--ink-4)' }}>{g.client.type}</div>}
                    <div style={{ fontSize: 12, color: 'var(--ink-3)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {g.last?.content || g.last?.template_name || `[${g.last?.message_type}]`}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Conversation */}
        <div style={{ display: 'flex', flexDirection: 'column', minHeight: 0, background: '#efeae2', position: 'relative' }}>
          <div style={{
            position: 'absolute', inset: 0,
            backgroundImage: 'radial-gradient(circle, rgba(0,0,0,.04) 1px, transparent 1px)',
            backgroundSize: '20px 20px',
            pointerEvents: 'none'
          }}/>
          {active ? (
            <>
              <div style={{ padding: '10px 16px', background: 'var(--bg-elev)', borderBottom: '1px solid var(--border)', display: 'flex', alignItems: 'center', gap: 10, position: 'relative', zIndex: 1 }}>
                <div className={`avatar md ${active.client?.avatar || 'c1'}`}>
                  {(active.client?.name || active.phone).split(' ').map(w => w[0]).slice(0,2).join('').toUpperCase()}
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: 13.5, fontWeight: 600 }}>{active.client?.name || `+${active.phone}`}</div>
                  <div style={{ fontSize: 11.5, color: 'var(--ink-4)' }}>
                    {active.client?.type ? `${active.client.type} · ` : ''}
                    <span className="mono">+{active.phone}</span>
                  </div>
                </div>
                <button className="icon-btn" onClick={messagesQ.refetch}><I.refresh size={15}/></button>
              </div>

              <div style={{ flex: 1, overflowY: 'auto', padding: '14px 18px', display: 'flex', flexDirection: 'column', gap: 8, position: 'relative', zIndex: 1 }}>
                {active.msgs.map((m) => (
                  <div key={m.id} style={{ display: 'flex', flexDirection: 'column', alignItems: m.direction === 'inbound' ? 'flex-start' : 'flex-end' }}>
                    <div className={`wa-bubble ${m.direction === 'inbound' ? 'in' : 'out'}`}>
                      <div style={{ whiteSpace: 'pre-wrap' }}>{m.content || `[${m.message_type}] ${m.template_name || ''}`}</div>
                      <span className="wa-time">
                        {m.sent_at ? new Date(m.sent_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''}
                        {m.direction === 'outbound' && m.status === 'delivered' && <span className="tick">✓✓</span>}
                      </span>
                    </div>
                  </div>
                ))}
              </div>

              <div style={{ padding: 10, background: 'var(--bg-elev)', borderTop: '1px solid var(--border)', display: 'flex', alignItems: 'center', gap: 8, position: 'relative', zIndex: 1 }}>
                <button className="icon-btn"><I.paperclip size={16}/></button>
                <input className="input" placeholder="Type a message…" style={{ flex: 1 }}/>
                <button className="btn btn-wa"><I.send size={13}/></button>
              </div>
            </>
          ) : (
            <div style={{ position: 'relative', zIndex: 1, height: '100%', display: 'grid', placeItems: 'center' }}>
              <EmptyState title="No conversation selected" desc="Pick a chat from the left or wait for an inbound message." />
            </div>
          )}
        </div>

        {/* Context panel */}
        <div style={{ borderLeft: '1px solid var(--border)', overflowY: 'auto', padding: 16, background: 'var(--bg-elev)' }}>
          <div style={{ fontSize: 11.5, color: 'var(--ink-4)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 8 }}>Client</div>
          {active?.client ? (
            <>
              <div style={{ fontSize: 13, fontWeight: 550 }}>{active.client.name}</div>
              <div style={{ fontSize: 11.5, color: 'var(--ink-4)', marginBottom: 12 }}>{active.client.type}</div>
              <Row k="Phone" v={active.client.phone} mono/>
              <Row k="GSTIN" v={active.client.gstin} mono/>
              <Row k="PAN" v={active.client.pan} mono/>
              <hr className="div"/>
              <div style={{ fontSize: 11.5, color: 'var(--ink-4)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 8 }}>Services</div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
                {active.client.services.length === 0 && <span className="muted-2" style={{ fontSize: 11.5 }}>—</span>}
                {active.client.services.map(s => <span key={s} className="badge primary">{s}</span>)}
              </div>
            </>
          ) : (
            <div style={{ fontSize: 12, color: 'var(--ink-3)' }}>
              {active ? 'This conversation is not yet linked to a client.' : 'Select a chat to see context.'}
            </div>
          )}
        </div>
      </div>
    </>
  );
}

// ── Automations / Docs / Analytics / Billing / Settings (mock preview) ─────

function Automations({ go }) {
  return (
    <>
      <Topbar crumbs={['Workspace', 'Automations']} actions={<>
        <button className="btn btn-secondary"><I.refresh size={13}/> Run history</button>
        <button className="btn btn-primary"><I.plus size={13}/> New automation</button>
      </>}/>
      <div className="page">
        <PreviewBanner>
          Automations module is wired into the deadline_engine scheduler — this UI shows the planned design. Toggling has no live effect yet.
        </PreviewBanner>
        <div className="page-header">
          <div><div className="page-title">Automations</div><div className="page-subtitle">7 active rules · preview data</div></div>
        </div>
        <div className="grid-3" style={{ marginBottom: 18 }}>
          <StatCard label="Runs this month" value="8,612" trend={{ dir: 'up', v: '+12% vs Aug' }} spark={[30,45,38,52,62,75,82,90]} icon={<I.zap size={14}/>}/>
          <StatCard label="Avg success rate" value="95.8%" trend={{ dir: 'up', v: '+0.4pp' }} spark={[88,91,92,90,94,93,95,96]} icon={<I.check size={14}/>}/>
          <StatCard label="Hrs saved / wk" value="47.2" trend={{ dir: 'up', v: '≈ ₹14,160' }} spark={[12,18,20,24,28,32,38,42]} icon={<I.clock size={14}/>}/>
        </div>
        <div className="card">
          <table className="table">
            <thead><tr><th>Automation</th><th>Trigger</th><th>Scope</th><th>Runs (30d)</th><th>Success</th><th>Status</th></tr></thead>
            <tbody>
              {MOCK.automationRules.map(r => (
                <tr key={r.name} style={{ cursor: 'pointer' }}>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <div style={{ width: 30, height: 30, borderRadius: 8, background: 'var(--primary-soft)', color: 'var(--primary)', display: 'grid', placeItems: 'center' }}><I.bot size={15}/></div>
                      <div style={{ fontWeight: 550, fontSize: 13 }}>{r.name}</div>
                    </div>
                  </td>
                  <td style={{ fontSize: 12, color: 'var(--ink-3)' }}>{r.trig}</td>
                  <td style={{ fontSize: 12, color: 'var(--ink-3)' }}>{r.scope}</td>
                  <td className="mono" style={{ fontSize: 12, fontWeight: 550 }}>{r.runs.toLocaleString()}</td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                      <div className="progress" style={{ width: 60 }}>
                        <div className="progress-fill" style={{ width: `${r.success}%`, background: r.success > 95 ? 'var(--success)' : r.success > 90 ? 'var(--primary)' : 'var(--warning)' }}/>
                      </div>
                      <span className="mono" style={{ fontSize: 11.5 }}>{r.success}%</span>
                    </div>
                  </td>
                  <td><span className={`toggle ${r.on ? 'on' : ''}`}/></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}

function Docs({ go, setToast }) {
  const [showUpload, setShowUpload] = React.useState(false);
  // Folder path the user has descended into. Levels:
  //   {} = root (list of clients)
  //   { client_id }
  //   { client_id, kyc: true }
  //   { client_id, fiscal_year }
  //   { client_id, fiscal_year, category }
  //   { client_id, fiscal_year, category, period }
  const [path, setPath] = React.useState({});
  const [search, setSearch] = React.useState(() => {
    try { return sessionStorage.getItem('kyzen:prefill_docs_search') || ''; }
    catch (e) { return ''; }
  });
  React.useEffect(() => {
    try { sessionStorage.removeItem('kyzen:prefill_docs_search'); } catch (e) {}
  }, []);

  // When searching, ignore the folder path and pull from the server.
  // Otherwise, pull everything (with limit) and build the tree client-side.
  const docsQ = useFetch(
    () => API.vault.list({
      search: search || undefined,
      limit: search ? 200 : 2000,
    }),
    [search]
  );
  const statsQ = useFetch(() => API.vault.stats(), [docsQ.data?.total]);
  const clientsQ = useFetch(() => API.clients.list({ limit: 1000 }), []);
  const clientMap = {};
  (clientsQ.data?.items || []).forEach(c => { clientMap[c.id] = c; });

  const items = docsQ.data?.items || [];
  const stats = statsQ.data;

  const onDelete = async (doc) => {
    if (!confirm(`Delete "${doc.original_filename}"? File will be moved to _trash/.`)) return;
    try {
      await API.vault.delete(doc.id);
      setToast && setToast('Deleted');
      docsQ.refetch();
    } catch (e) {
      alert('Delete failed: ' + e.message);
    }
  };

  // Derive what the upload modal should pre-fill from the current folder.
  // If the path doesn't specify a slot, leave it for the user to pick.
  const uploadInitial = React.useMemo(() => {
    if (!path.client_id) return null;
    const init = { client_id: path.client_id };
    if (path.kyc) init.category = 'kyc';
    else {
      if (path.fiscal_year) init.fiscal_year = path.fiscal_year;
      if (path.category) init.category = path.category;
      if (path.period) init.period = path.period;
    }
    return init;
  }, [path]);

  // Group items by client → tree (only used when NOT searching).
  const tree = React.useMemo(() => {
    if (search) return null;
    const byClient = {};
    items.forEach(d => {
      if (!byClient[d.client_id]) byClient[d.client_id] = [];
      byClient[d.client_id].push(d);
    });
    return byClient;
  }, [items, search]);

  // Compute what to render at this folder depth.
  let levelBody;
  if (search) {
    levelBody = (
      <VaultSearchResults items={items} loading={docsQ.loading} clientMap={clientMap} onDelete={onDelete} setPath={setPath} setSearch={setSearch}/>
    );
  } else if (!path.client_id) {
    // Root — list clients that have docs (or all clients, with 0 if empty).
    const allClients = clientsQ.data?.items || [];
    levelBody = (
      <VaultClientGrid
        clients={allClients}
        docsByClient={tree || {}}
        loading={docsQ.loading || clientsQ.loading}
        onEnter={(cid) => setPath({ client_id: cid })}
      />
    );
  } else {
    const clientDocs = (tree && tree[path.client_id]) || [];
    const cTree = buildClientVaultTree(clientDocs);
    levelBody = (
      <VaultFolderLevel
        path={path} tree={cTree} setPath={setPath}
        client={clientMap[path.client_id]}
        onDelete={onDelete}
      />
    );
  }

  return (
    <>
      <Topbar
        livePill
        crumbs={['Workspace', 'Document vault']}
        actions={
          <>
            <button className="btn btn-secondary" onClick={() => docsQ.refetch()}><I.refresh size={13}/></button>
            <button
              className="btn btn-primary"
              onClick={() => setShowUpload(true)}
              disabled={!clientsQ.data?.items?.length}
              title={uploadInitial ? 'Upload into the current folder (pre-filled)' : 'Upload a document'}
            >
              <I.upload size={13}/> Upload{uploadInitial ? ' here' : ''}
            </button>
          </>
        }
      />
      <div className="page">
        <div className="page-header">
          <div>
            <div className="page-title">Document vault</div>
            <div className="page-subtitle">
              {statsQ.loading ? 'Loading…' : (
                <>
                  {stats?.total_documents ?? 0} documents · {fmtBytes(stats?.total_size_bytes || 0)} on disk ·
                  {' '}<span className="mono" style={{ fontSize: 11.5 }}>{stats?.vault_root}</span>
                </>
              )}
            </div>
          </div>
          <div className="page-header-actions">
            <div className="input-group" style={{ width: 260 }}>
              <span className="prefix"><I.search size={13}/></span>
              <input
                className="input"
                placeholder="Search filename, notes…"
                value={search}
                onChange={e => setSearch(e.target.value)}
              />
            </div>
          </div>
        </div>

        {!search && (
          <div style={{ marginBottom: 10 }}>
            <VaultBreadcrumb
              path={path}
              client={path.client_id ? clientMap[path.client_id] : null}
              setPath={setPath}
            />
          </div>
        )}

        <div className="card" style={{ padding: 14, minHeight: 240 }}>
          {levelBody}
        </div>
      </div>

      {showUpload && (
        <UploadModal
          clients={clientsQ.data?.items || []}
          initial={uploadInitial}
          close={() => setShowUpload(false)}
          onUploaded={() => { setShowUpload(false); docsQ.refetch(); statsQ.refetch(); setToast && setToast('Uploaded'); }}
        />
      )}
    </>
  );
}

// ── Document vault — sub-views ──────────────────────────────────────────────

function VaultBreadcrumb({ path, client, setPath }) {
  const crumbs = [{ label: 'All clients', onClick: () => setPath({}) }];
  if (client) {
    crumbs.push({
      label: client.name,
      onClick: () => setPath({ client_id: client.id }),
    });
  } else if (path.client_id) {
    // Client deleted or not loaded yet — still show something
    crumbs.push({
      label: path.client_id.slice(0, 8) + '…',
      onClick: () => setPath({ client_id: path.client_id }),
    });
  }
  if (path.kyc) {
    crumbs.push({ label: 'KYC', onClick: () => setPath({ client_id: path.client_id, kyc: true }) });
  }
  if (path.fiscal_year) {
    crumbs.push({
      label: path.fiscal_year,
      onClick: () => setPath({ client_id: path.client_id, fiscal_year: path.fiscal_year }),
    });
  }
  if (path.category) {
    crumbs.push({
      label: path.category.toUpperCase(),
      onClick: () => setPath({ client_id: path.client_id, fiscal_year: path.fiscal_year, category: path.category }),
    });
  }
  if (path.period) {
    crumbs.push({
      label: path.period,
      onClick: () => {/* already there */},
    });
  }

  return (
    <div className="vault-crumbs">
      {crumbs.map((c, i) => {
        const last = i === crumbs.length - 1;
        return (
          <React.Fragment key={i}>
            {i > 0 && <span className="sep"><I.chevR size={11}/></span>}
            <span className={`crumb ${last ? 'current' : ''}`} onClick={last ? undefined : c.onClick}>
              {i === 0 ? <I.folder size={12} style={{ marginRight: 4, verticalAlign: -2 }}/> : null}
              {c.label}
            </span>
          </React.Fragment>
        );
      })}
    </div>
  );
}

function VaultClientGrid({ clients, docsByClient, loading, onEnter }) {
  if (loading) {
    return (
      <div className="vault-browser-grid">
        {Array.from({ length: 6 }).map((_, i) => <Skel key={i} h={58}/>)}
      </div>
    );
  }
  if (!clients.length) {
    return <EmptyState title="No clients yet" desc="Add a client first — every document must belong to a client."/>;
  }
  // Sort clients with docs first, then alphabetically.
  const sorted = clients.slice().sort((a, b) => {
    const da = (docsByClient[a.id] || []).length;
    const db = (docsByClient[b.id] || []).length;
    if (db !== da) return db - da;
    return a.name.localeCompare(b.name);
  });
  return (
    <div className="vault-browser-grid">
      {sorted.map(c => {
        const count = (docsByClient[c.id] || []).length;
        return (
          <div key={c.id} className="vault-tile" onClick={() => onEnter(c.id)}>
            <div className="vault-tile-icon"><I.folder size={16}/></div>
            <div className="vault-tile-body">
              <div className="vault-tile-title">{c.name}</div>
              <div className="vault-tile-sub">{count} {count === 1 ? 'file' : 'files'}</div>
            </div>
            <I.chevR size={14} style={{ color: 'var(--ink-4)' }}/>
          </div>
        );
      })}
    </div>
  );
}

// Renders the current folder level for a single client.
function VaultFolderLevel({ path, tree, setPath, client, onDelete }) {
  const Tile = ({ label, sub, onClick, icon }) => (
    <div className="vault-tile" onClick={onClick}>
      <div className="vault-tile-icon">{icon || <I.folder size={16}/>}</div>
      <div className="vault-tile-body">
        <div className="vault-tile-title">{label}</div>
        {sub != null && <div className="vault-tile-sub">{sub}</div>}
      </div>
      <I.chevR size={14} style={{ color: 'var(--ink-4)' }}/>
    </div>
  );

  // Helper renderers per depth.
  // Depth 1: client only — show FYs + KYC bucket.
  if (!path.kyc && !path.fiscal_year) {
    const fyKeys = Object.keys(tree.fys).sort().reverse();
    const empty = fyKeys.length === 0 && tree.kyc.length === 0;
    if (empty) {
      return (
        <EmptyState
          title="No documents for this client yet"
          desc='Click "Upload here" — the form will be pre-filled for this client.'
        />
      );
    }
    return (
      <div className="vault-browser-grid">
        {tree.kyc.length > 0 && (
          <Tile
            label="KYC"
            sub={`${tree.kyc.length} files · year-agnostic`}
            icon={<I.lock size={16}/>}
            onClick={() => setPath({ client_id: path.client_id, kyc: true })}
          />
        )}
        {fyKeys.map(fy => {
          let n = 0;
          Object.values(tree.fys[fy].cats).forEach(c => {
            n += c.files.length;
            Object.values(c.periods).forEach(p => n += p.length);
          });
          return (
            <Tile
              key={fy}
              label={fy === '_unfiled' ? 'Unfiled' : fy}
              sub={`${n} ${n === 1 ? 'file' : 'files'}`}
              onClick={() => setPath({ client_id: path.client_id, fiscal_year: fy })}
            />
          );
        })}
      </div>
    );
  }

  // KYC special leaf
  if (path.kyc) {
    if (tree.kyc.length === 0) {
      return <EmptyState title="No KYC files" desc='Click "Upload here" — the form will be set to KYC for this client.'/>;
    }
    return (
      <div className="col" style={{ gap: 4 }}>
        {tree.kyc.map(d => <VaultFileRowWithDelete key={d.id} doc={d} onDelete={onDelete}/>)}
      </div>
    );
  }

  // Depth 2: FY chosen — show categories.
  const fyNode = tree.fys[path.fiscal_year];
  if (!fyNode) {
    return <EmptyState title="Folder is empty" desc='Nothing has been uploaded here yet.'/>;
  }
  if (!path.category) {
    const catKeys = Object.keys(fyNode.cats).sort();
    return (
      <div className="vault-browser-grid">
        {catKeys.map(cat => {
          const c = fyNode.cats[cat];
          let n = c.files.length;
          Object.values(c.periods).forEach(p => n += p.length);
          return (
            <Tile
              key={cat}
              label={cat.toUpperCase()}
              sub={`${n} ${n === 1 ? 'file' : 'files'}`}
              onClick={() => setPath({ client_id: path.client_id, fiscal_year: path.fiscal_year, category: cat })}
            />
          );
        })}
      </div>
    );
  }

  // Depth 3: Category chosen — periods (if any) + direct files.
  const catNode = fyNode.cats[path.category];
  if (!catNode) {
    return <EmptyState title="Folder is empty" desc='Nothing has been uploaded here yet.'/>;
  }
  if (!path.period) {
    const periodKeys = Object.keys(catNode.periods).sort();
    const isPeriodNested = VAULT_PERIOD_NESTED.has(path.category);
    return (
      <div className="col" style={{ gap: 14 }}>
        {isPeriodNested && periodKeys.length > 0 && (
          <div className="vault-browser-grid">
            {periodKeys.map(p => (
              <Tile
                key={p}
                label={p}
                sub={`${catNode.periods[p].length} ${catNode.periods[p].length === 1 ? 'file' : 'files'}`}
                onClick={() => setPath({ client_id: path.client_id, fiscal_year: path.fiscal_year, category: path.category, period: p })}
              />
            ))}
          </div>
        )}
        {catNode.files.length > 0 && (
          <div className="col" style={{ gap: 4 }}>
            <div style={{ fontSize: 11, color: 'var(--ink-4)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em', marginTop: 4 }}>Files</div>
            {catNode.files.map(d => <VaultFileRowWithDelete key={d.id} doc={d} onDelete={onDelete}/>)}
          </div>
        )}
        {catNode.files.length === 0 && periodKeys.length === 0 && (
          <EmptyState title="Folder is empty" desc='Nothing has been uploaded here yet.'/>
        )}
      </div>
    );
  }

  // Depth 4: Period chosen — files only.
  const periodFiles = catNode.periods[path.period] || [];
  if (periodFiles.length === 0) {
    return <EmptyState title="Folder is empty" desc='Nothing has been uploaded here yet.'/>;
  }
  return (
    <div className="col" style={{ gap: 4 }}>
      {periodFiles.map(d => <VaultFileRowWithDelete key={d.id} doc={d} onDelete={onDelete}/>)}
    </div>
  );
}

function VaultFileRowWithDelete({ doc, onDelete }) {
  const ext = (doc.original_filename.split('.').pop() || '').toLowerCase();
  const extColor = ext === 'pdf' ? '#ef4444'
    : ext === 'zip' ? '#64748b'
    : ['jpg','jpeg','png'].includes(ext) ? '#0ea5e9'
    : ['xlsx','xls'].includes(ext) ? '#10b981' : '#4338ca';
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px 10px', borderRadius: 8, fontSize: 12.5 }}
         className="vault-file-row">
      <div style={{ width: 28, height: 28, borderRadius: 5, background: extColor, color: 'white', fontSize: 8, fontWeight: 700, display: 'grid', placeItems: 'center', flexShrink: 0 }}>
        {ext.slice(0, 4).toUpperCase() || 'FILE'}
      </div>
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ fontWeight: 530, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{doc.original_filename}</div>
        <div className="mono" style={{ fontSize: 10.5, color: 'var(--ink-4)' }}>{doc.relative_path}</div>
      </div>
      <div className="mono" style={{ fontSize: 11, color: 'var(--ink-4)' }}>{fmtBytes(doc.size_bytes)}</div>
      <div style={{ fontSize: 11, color: 'var(--ink-4)' }}>
        {new Date(doc.created_at).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: '2-digit' })}
      </div>
      <button className="btn btn-ghost sm" onClick={() => downloadDoc(doc)} title="Download">
        <I.download size={12}/>
      </button>
      <button className="btn btn-ghost sm" onClick={() => onDelete(doc)} title="Delete">
        <I.trash size={12}/>
      </button>
    </div>
  );
}

function VaultSearchResults({ items, loading, clientMap, onDelete, setPath, setSearch }) {
  if (loading) {
    return <div className="col" style={{ gap: 6 }}>{Array.from({ length: 4 }).map((_, i) => <Skel key={i} h={32}/>)}</div>;
  }
  if (items.length === 0) {
    return <EmptyState title="No matching documents" desc="Try a different filename, FY, or notes term."/>;
  }
  return (
    <div className="col" style={{ gap: 4 }}>
      <div style={{ fontSize: 11.5, color: 'var(--ink-4)', marginBottom: 6 }}>
        {items.length} match{items.length === 1 ? '' : 'es'} · click any file to jump to its folder
      </div>
      {items.map(d => (
        <div key={d.id} className="vault-file-row"
             style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px 10px', borderRadius: 8, fontSize: 12.5, cursor: 'pointer' }}
             onClick={() => {
               setSearch('');
               // Jump straight to the file's folder
               if (d.category === 'kyc') {
                 setPath({ client_id: d.client_id, kyc: true });
               } else {
                 setPath({
                   client_id: d.client_id,
                   fiscal_year: d.fiscal_year || '_unfiled',
                   category: d.category,
                   period: VAULT_PERIOD_NESTED.has(d.category) && d.period ? d.period : undefined,
                 });
               }
             }}>
          <I.doc size={14} style={{ color: 'var(--ink-3)', flexShrink: 0 }}/>
          <div style={{ flex: 1, minWidth: 0 }}>
            <div style={{ fontWeight: 530, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{d.original_filename}</div>
            <div className="mono" style={{ fontSize: 10.5, color: 'var(--ink-4)' }}>
              {clientMap[d.client_id]?.name || d.client_id.slice(0, 8)} · {d.relative_path}
            </div>
          </div>
          <span className="badge primary" style={{ fontSize: 10, textTransform: 'uppercase' }}>{d.category}</span>
          <button className="btn btn-ghost sm" onClick={(e) => { e.stopPropagation(); downloadDoc(d); }} title="Download">
            <I.download size={12}/>
          </button>
          <button className="btn btn-ghost sm" onClick={(e) => { e.stopPropagation(); onDelete(d); }} title="Delete">
            <I.trash size={12}/>
          </button>
        </div>
      ))}
    </div>
  );
}

// Indian FY runs April–March. Apr–Dec → current year, Jan–Mar → previous year as start.
function fyForDate(d) {
  const y = d.getFullYear();
  const start = d.getMonth() >= 3 ? y : y - 1;
  return `${start}-${(start + 1).toString().slice(2)}`;
}

// Build a dropdown range: 3 past + current + 1 future, most-recent first.
function fyOptions() {
  const now = new Date();
  const baseYear = now.getMonth() >= 3 ? now.getFullYear() : now.getFullYear() - 1;
  const out = [];
  for (let offset = 1; offset >= -3; offset--) {
    const start = baseYear + offset;
    out.push(`${start}-${(start + 1).toString().slice(2)}`);
  }
  return out;
}

// Indian FY month order — April first. Full names so the on-disk folder reads
// "January" rather than "Jan" (period is used as a folder name for GST).
const GST_MONTHS = [
  'April', 'May', 'June', 'July', 'August', 'September',
  'October', 'November', 'December', 'January', 'February', 'March',
];

const TDS_QUARTERS = [
  ['Q1', 'Quarter 1 (Apr–Jun)'],
  ['Q2', 'Quarter 2 (Jul–Sep)'],
  ['Q3', 'Quarter 3 (Oct–Dec)'],
  ['Q4', 'Quarter 4 (Jan–Mar)'],
];

function UploadModal({ clients, close, onUploaded, initial }) {
  // `initial` carries the folder context from the Document vault breadcrumb so
  // the form arrives pre-filled at the right client / FY / category / period.
  const init = initial || {};
  const initialFy = init.category === 'kyc'
    ? ''
    : (init.fiscal_year && init.fiscal_year !== '_unfiled' ? init.fiscal_year : fyForDate(new Date()));
  const [form, setForm] = React.useState({
    client_id: init.client_id || clients[0]?.id || '',
    category: init.category || 'gst',
    fiscal_year: initialFy,
    period: init.period || '',
    notes: '',
  });
  const [file, setFile] = React.useState(null);
  const [busy, setBusy] = React.useState(false);
  const [error, setError] = React.useState(null);
  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const isKyc = form.category === 'kyc';
  const prefilled = !!init.client_id;

  // Clear period whenever category changes — month/quarter options aren't interchangeable.
  const onCategoryChange = (newCat) => {
    setForm(f => ({
      ...f,
      category: newCat,
      period: '',
      // KYC doesn't carry a fiscal year; restore current FY when leaving KYC.
      fiscal_year: newCat === 'kyc' ? '' : (f.fiscal_year || fyForDate(new Date())),
    }));
  };

  const submit = async () => {
    if (!file || !form.client_id) return;
    setBusy(true); setError(null);
    try {
      await API.vault.upload({
        client_id: form.client_id,
        file,
        category: form.category,
        fiscal_year: isKyc ? null : (form.fiscal_year || null),
        period: isKyc ? null : (form.period || null),
        notes: form.notes || null,
      });
      onUploaded && onUploaded();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  };

  const fyList = React.useMemo(fyOptions, []);

  return (
    <div className="modal-backdrop" onClick={close}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title">Upload document</div>
          <button className="icon-btn" style={{ marginLeft: 'auto' }} onClick={close}><I.x size={16}/></button>
        </div>
        <div className="modal-body">
          {error && (
            <div style={{ background: 'var(--danger-soft)', border: '1px solid #fecaca', padding: 10, borderRadius: 8, marginBottom: 14, fontSize: 12, color: 'var(--danger)' }}>
              {error.message}
              {error.data && error.data.detail && Array.isArray(error.data.detail) && (
                <ul style={{ marginTop: 4, paddingLeft: 18 }}>
                  {error.data.detail.map((d, i) => <li key={i}>{d.msg} ({d.loc?.join('.')})</li>)}
                </ul>
              )}
            </div>
          )}

          {prefilled && (
            <div style={{
              background: 'var(--primary-soft)', border: '1px solid #d2d4ff',
              padding: '10px 12px', borderRadius: 8, marginBottom: 14,
              fontSize: 12, color: 'var(--primary-ink)', display: 'flex', alignItems: 'center', gap: 8
            }}>
              <I.sparkles size={13}/>
              <span>Pre-filled from the current folder — change any field below if needed.</span>
            </div>
          )}

          <div className="col" style={{ gap: 14 }}>
            <div className="field">
              <label>File *</label>
              <div style={{
                border: '2px dashed var(--border-strong)', borderRadius: 10, padding: 16,
                background: file ? 'var(--success-soft)' : 'var(--surface)',
                display: 'flex', alignItems: 'center', gap: 10, cursor: 'pointer'
              }}
                onClick={() => document.getElementById('vault-file-input').click()}>
                <input id="vault-file-input" type="file" style={{ display: 'none' }} onChange={e => setFile(e.target.files[0])}/>
                <I.upload size={18} style={{ color: file ? 'var(--success)' : 'var(--ink-3)' }}/>
                <div style={{ flex: 1, fontSize: 13 }}>
                  {file ? (
                    <>
                      <div style={{ fontWeight: 550 }}>{file.name}</div>
                      <div style={{ fontSize: 11.5, color: 'var(--ink-3)' }}>
                        {(file.size / 1024).toFixed(1)} KB · {file.type || 'unknown type'}
                      </div>
                    </>
                  ) : (
                    <>
                      <div style={{ fontWeight: 550 }}>Click to choose file</div>
                      <div style={{ fontSize: 11.5, color: 'var(--ink-4)' }}>PDF, images, Excel, ZIP — anything.</div>
                    </>
                  )}
                </div>
              </div>
            </div>

            <div className="field">
              <label>Client *</label>
              <select className="select" value={form.client_id} onChange={e => set('client_id', e.target.value)}>
                {clients.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>

            <div className="grid-2">
              <div className="field">
                <label>Category</label>
                <select className="select" value={form.category} onChange={e => onCategoryChange(e.target.value)}>
                  <option value="gst">GST</option>
                  <option value="tds">TDS</option>
                  <option value="itr">ITR</option>
                  <option value="audit">Audit</option>
                  <option value="roc">ROC</option>
                  <option value="bank">Bank</option>
                  <option value="invoices">Invoices</option>
                  <option value="payroll">Payroll</option>
                  <option value="kyc">KYC</option>
                  <option value="correspondence">Correspondence</option>
                  <option value="misc">Misc</option>
                </select>
              </div>
              {!isKyc && (
                <div className="field">
                  <label>Fiscal year</label>
                  <select className="select mono" value={form.fiscal_year} onChange={e => set('fiscal_year', e.target.value)}>
                    <option value="">— none —</option>
                    {fyList.map(fy => <option key={fy} value={fy}>{fy}</option>)}
                  </select>
                </div>
              )}
            </div>

            {isKyc ? (
              <div style={{ background: 'var(--surface-2, #f6f7fb)', border: '1px solid var(--border)', borderRadius: 8, padding: '10px 12px', fontSize: 12, color: 'var(--ink-3)' }}>
                KYC documents are stored directly under the client folder (no fiscal year), since the same documents apply every year.
              </div>
            ) : form.category === 'gst' ? (
              <div className="field">
                <label>Period <span className="muted-2" style={{ fontWeight: 400 }}>(month)</span></label>
                <select className="select" value={form.period} onChange={e => set('period', e.target.value)}>
                  <option value="">— select month —</option>
                  {GST_MONTHS.map(m => <option key={m} value={m}>{m}</option>)}
                </select>
              </div>
            ) : form.category === 'tds' ? (
              <div className="field">
                <label>Period <span className="muted-2" style={{ fontWeight: 400 }}>(quarter)</span></label>
                <select className="select" value={form.period} onChange={e => set('period', e.target.value)}>
                  <option value="">— select quarter —</option>
                  {TDS_QUARTERS.map(([k, label]) => <option key={k} value={k}>{label}</option>)}
                </select>
              </div>
            ) : (
              <div className="field">
                <label>Period <span className="muted-2" style={{ fontWeight: 400 }}>(optional)</span></label>
                <input className="input" value={form.period} onChange={e => set('period', e.target.value)} placeholder="e.g. Aug 2025, Q2"/>
              </div>
            )}

            <div className="field">
              <label>Notes <span className="muted-2" style={{ fontWeight: 400 }}>(optional)</span></label>
              <textarea className="textarea" value={form.notes} onChange={e => set('notes', e.target.value)} placeholder="Anything to remember about this file"/>
            </div>
          </div>
        </div>
        <div className="modal-footer">
          <button className="btn btn-ghost" onClick={close} disabled={busy}>Cancel</button>
          <button className="btn btn-primary" onClick={submit} disabled={busy || !file || !form.client_id}>
            {busy ? 'Uploading…' : <>Upload <I.upload size={12}/></>}
          </button>
        </div>
      </div>
    </div>
  );
}

function Analytics({ go }) {
  return (
    <>
      <Topbar crumbs={['Workspace', 'Analytics']} actions={<>
        <div className="segment"><button>Week</button><button className="on">Month</button><button>Quarter</button></div>
        <button className="btn btn-secondary"><I.download size={13}/> Export PDF</button>
      </>}/>
      <div className="page">
        <PreviewBanner>
          Analytics aggregates from all modules. Will activate as billing + AI brain land.
        </PreviewBanner>
        <div className="page-header">
          <div><div className="page-title">Analytics & reports</div><div className="page-subtitle">Preview data</div></div>
        </div>
        <div className="stat-grid">
          <StatCard label="Compliance rate" value="98.4%" trend={{ dir: 'up', v: '+0.9pp' }} spark={[92,93,95,94,96,97,97,98]} icon={<I.check size={14}/>}/>
          <StatCard label="Avg response time" value="11 min" trend={{ dir: 'up', v: '-4 min (AI)' }} spark={[28,25,22,20,18,15,13,11]} icon={<I.clock size={14}/>}/>
          <StatCard label="MRR" value="₹18.2L" trend={{ dir: 'up', v: '+₹42k' }} spark={[14,15,16,16,17,17,18,18]} icon={<I.trending size={14}/>}/>
          <StatCard label="Active automations" value="7/9" trend={{ dir: 'up', v: '2 off by choice' }} spark={[5,5,6,6,6,7,7,7]} icon={<I.zap size={14}/>}/>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1fr', gap: 16 }}>
          <div className="card">
            <div className="card-header"><div className="card-title">Filings throughput</div><div className="card-subtitle">Last 12 months</div></div>
            <div className="card-body"><BarChart/></div>
          </div>
          <div className="card">
            <div className="card-header"><div className="card-title">AI resolution funnel</div></div>
            <div className="card-body">
              <Funnel steps={[
                { label: 'Incoming queries (30d)', n: 1842, pct: 100 },
                { label: 'AI auto-answered', n: 1614, pct: 87.6 },
                { label: 'Client satisfied', n: 1508, pct: 81.9 },
                { label: 'Escalated to staff', n: 228, pct: 12.4 },
              ]}/>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

function BarChart() {
  const months = ['Oct','Nov','Dec','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep'];
  const data = months.map((_, i) => ({
    gst: 80 + (i * 3) + (i === 6 ? 30 : 0),
    tds: 30 + (i * 2),
    itr: (i === 6 || i === 9 || i === 10) ? 140 : 20 + i,
  }));
  const max = Math.max(...data.map(d => d.gst + d.tds + d.itr));
  return (
    <div style={{ height: 220, display: 'flex', alignItems: 'flex-end', gap: 8, padding: '10px 0 20px' }}>
      {data.map((d, i) => {
        const tot = d.gst + d.tds + d.itr;
        const h = (tot / max) * 180;
        return (
          <div key={i} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <div style={{ width: '60%', height: h, display: 'flex', flexDirection: 'column-reverse', borderRadius: '4px 4px 0 0', overflow: 'hidden' }}>
              <div style={{ background: '#4338ca', height: `${d.gst/tot*100}%` }}/>
              <div style={{ background: '#86198f', height: `${d.tds/tot*100}%` }}/>
              <div style={{ background: '#047857', height: `${d.itr/tot*100}%` }}/>
            </div>
            <div style={{ fontSize: 10.5, color: 'var(--ink-4)', marginTop: 6 }}>{months[i]}</div>
          </div>
        );
      })}
    </div>
  );
}

function Funnel({ steps }) {
  return (
    <div className="col" style={{ gap: 10 }}>
      {steps.map((s, i) => (
        <div key={i}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12.5, marginBottom: 4 }}>
            <span>{s.label}</span>
            <span className="mono" style={{ fontWeight: 600 }}>{s.n.toLocaleString()} <span className="muted-2" style={{ fontWeight: 400 }}>({s.pct}%)</span></span>
          </div>
          <div style={{ height: 10, background: 'var(--surface)', borderRadius: 4, overflow: 'hidden' }}>
            <div style={{ height: '100%', width: `${s.pct}%`, background: 'linear-gradient(90deg, var(--primary), var(--primary-2))' }}/>
          </div>
        </div>
      ))}
    </div>
  );
}

function Billing({ go }) {
  return (
    <>
      <Topbar crumbs={['Workspace', 'Billing']} actions={<>
        <button className="btn btn-secondary"><I.download size={13}/> Export</button>
        <button className="btn btn-primary"><I.plus size={13}/> New invoice</button>
      </>}/>
      <div className="page">
        <PreviewBanner>
          Billing module (Razorpay + invoice + Tally push) is on the roadmap — preview data shown.
        </PreviewBanner>
        <div className="page-header">
          <div><div className="page-title">Billing</div><div className="page-subtitle">Sample data</div></div>
        </div>
        <div className="stat-grid">
          <StatCard label="Collected" value="₹14.6L" trend={{ dir: 'up', v: '+₹1.8L' }} spark={[60,70,85,90,110,120,140,146]} icon={<I.check size={14}/>}/>
          <StatCard label="Outstanding" value="₹3.6L" trend={{ dir: 'down', v: '-₹40k' }} spark={[50,48,46,44,42,40,38,36]} icon={<I.clock size={14}/>}/>
          <StatCard label="Overdue" value="₹68k" trend={{ dir: 'up', v: 'auto follow-ups' }} spark={[20,25,30,35,40,50,60,68]} icon={<I.alert size={14}/>}/>
          <StatCard label="Avg days to pay" value="6.2" unit="d" trend={{ dir: 'up', v: '-2.1 days' }} spark={[12,11,10,9,8,7,7,6]} icon={<I.trending size={14}/>}/>
        </div>
        <div className="card">
          <table className="table">
            <thead><tr><th>Invoice</th><th>Client</th><th>Issued</th><th>Due</th><th>Amount</th><th>Razorpay</th><th>Status</th></tr></thead>
            <tbody>
              {MOCK.invoices.map((r, i) => (
                <tr key={i}>
                  <td className="mono" style={{ fontSize: 12, fontWeight: 550 }}>{r[0]}</td>
                  <td style={{ fontSize: 13 }}>{r[1]}</td>
                  <td style={{ fontSize: 12, color: 'var(--ink-3)' }}>{r[2]}</td>
                  <td style={{ fontSize: 12, color: 'var(--ink-3)' }}>{r[3]}</td>
                  <td className="mono" style={{ fontWeight: 600 }}>{r[4]}</td>
                  <td style={{ fontSize: 11.5, color: 'var(--ink-3)' }}>{r[5]}</td>
                  <td>
                    {r[6] === 'paid' && <span className="badge success"><I.check size={10}/> Paid</span>}
                    {r[6] === 'sent' && <span className="badge info">Sent</span>}
                    {r[6] === 'overdue' && <span className="badge danger"><I.alert size={10}/> {r[7]}d overdue</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}

function Settings({ go, tenant, onTenantChange }) {
  const [tab, setTab] = React.useState('firm');
  const accountsQ = useFetch(() => API.whatsapp.listAccounts().catch(() => []), [tab]);

  return (
    <>
      <Topbar crumbs={['Workspace', 'Settings']}/>
      <div className="page">
        <div className="page-header"><div><div className="page-title">Settings</div><div className="page-subtitle">Workspace, team, integrations</div></div></div>
        <div style={{ display: 'grid', gridTemplateColumns: '220px 1fr', gap: 24 }}>
          <div className="col" style={{ gap: 2 }}>
            {[
              ['firm', 'Firm profile', <I.building size={14}/>],
              ['team', 'Team & roles', <I.users size={14}/>],
              ['integrations', 'Integrations', <I.link size={14}/>],
              ['whatsapp', 'WhatsApp', <I.whatsapp size={14}/>],
              ['ai', 'AI & data', <I.sparkles size={14}/>],
              ['billing', 'Plan & billing', <I.tag size={14}/>],
              ['security', 'Security', <I.lock size={14}/>],
            ].map(([id, label, ic]) => (
              <div key={id} className={`sb-item ${tab === id ? 'active' : ''}`} onClick={() => setTab(id)} style={{ fontSize: 13 }}>
                {ic} {label}
              </div>
            ))}
          </div>
          <div className="card">
            {tab === 'firm' && <SettingsFirm tenant={tenant} onTenantChange={onTenantChange}/>}
            {tab === 'whatsapp' && (
              <div className="card-body">
                <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 6 }}>WhatsApp connection</div>
                <div style={{ fontSize: 12, color: 'var(--ink-3)', marginBottom: 16 }}>Linked numbers from <span className="mono">whatsapp_engine</span>.</div>
                {accountsQ.loading && <Skel h={48}/>}
                {!accountsQ.loading && (accountsQ.data || []).length === 0 && (
                  <EmptyState title="No WhatsApp account" desc="POST to /api/v1/whatsapp/accounts to connect Meta or Evolution."/>
                )}
                {(accountsQ.data || []).map(a => (
                  <div key={a.id} style={{ display: 'flex', alignItems: 'center', gap: 14, padding: 14, background: 'var(--success-soft)', border: '1px solid var(--success)', borderRadius: 10, marginBottom: 8 }}>
                    <div style={{ width: 40, height: 40, borderRadius: 10, background: 'var(--wa)', display: 'grid', placeItems: 'center', color: 'white' }}><I.whatsapp size={20}/></div>
                    <div>
                      <div style={{ fontSize: 13, fontWeight: 600 }}>+{a.display_phone_number} · {a.is_active ? 'Active' : 'Disabled'}</div>
                      <div style={{ fontSize: 11.5, color: 'var(--ink-3)' }}>{a.provider} · phone_number_id: <span className="mono">{a.phone_number_id}</span></div>
                    </div>
                    <span className="badge success" style={{ marginLeft: 'auto' }}><I.check size={10}/> Connected</span>
                  </div>
                ))}
              </div>
            )}
            {tab === 'team' && <div className="card-body"><PreviewBanner>Team & roles will activate when the auth module ships.</PreviewBanner><EmptyState title="No team yet" desc="The auth module will manage staff invites + per-client assignments."/></div>}
            {tab === 'integrations' && <div className="card-body">
              <PreviewBanner>Integrations preview — connection flows ship with each module.</PreviewBanner>
              <div className="col" style={{ gap: 10 }}>
                {[
                  ['TallyPrime', 'Sync client masters, push vouchers', false, '#dc2626'],
                  ['Google Drive', 'Document storage', false, '#0ea5e9'],
                  ['Razorpay', 'Invoice payment links', false, '#0d47a1'],
                  ['GST Portal (via API)', 'ARN fetch & filing status', false, '#4338ca'],
                  ['ClearTax', 'ITR filing handoff', false, '#059669'],
                ].map(([n, d, on, c]) => (
                  <div key={n} style={{ display: 'flex', alignItems: 'center', padding: 12, border: '1px solid var(--border)', borderRadius: 10, gap: 12 }}>
                    <div style={{ width: 36, height: 36, borderRadius: 8, background: c, color: 'white', display: 'grid', placeItems: 'center', fontSize: 11, fontWeight: 700 }}>{n[0]}</div>
                    <div style={{ flex: 1 }}>
                      <div style={{ fontSize: 13, fontWeight: 550 }}>{n}</div>
                      <div style={{ fontSize: 11.5, color: 'var(--ink-4)' }}>{d}</div>
                    </div>
                    <button className="btn btn-secondary sm">Connect</button>
                  </div>
                ))}
              </div>
            </div>}
            {(tab === 'ai' || tab === 'billing' || tab === 'security') && (
              <div className="card-body"><EmptyState title={`${tab[0].toUpperCase()+tab.slice(1)} settings`} desc="Coming with the corresponding module."/></div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}

function SettingsFirm({ tenant, onTenantChange }) {
  const [form, setForm] = React.useState({
    name: tenant?.name || '', contact_email: tenant?.contact_email || '',
    contact_phone: tenant?.contact_phone || '', whatsapp_number: tenant?.whatsapp_number || '',
  });
  const [busy, setBusy] = React.useState(false);
  React.useEffect(() => {
    setForm({
      name: tenant?.name || '', contact_email: tenant?.contact_email || '',
      contact_phone: tenant?.contact_phone || '', whatsapp_number: tenant?.whatsapp_number || '',
    });
  }, [tenant?.id]);

  const save = async () => {
    if (!tenant?.id) return;
    setBusy(true);
    try {
      const updated = await API.tenants.update(tenant.id, form);
      onTenantChange && onTenantChange(updated);
    } catch (e) {
      alert('Save failed: ' + e.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="card-body">
      <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 6 }}>Firm profile</div>
      <div style={{ fontSize: 12, color: 'var(--ink-3)', marginBottom: 16 }}>
        Tenant ID: <span className="mono">{tenant?.id}</span> · Subdomain: <span className="mono">{tenant?.subdomain}.kyzen.in</span>
      </div>
      <div className="col" style={{ gap: 14, maxWidth: 640 }}>
        <div className="grid-2">
          <div className="field"><label>Firm name</label><input className="input" value={form.name} onChange={e => setForm(f => ({ ...f, name: e.target.value }))}/></div>
          <div className="field"><label>Contact email</label><input className="input" value={form.contact_email} onChange={e => setForm(f => ({ ...f, contact_email: e.target.value }))}/></div>
        </div>
        <div className="grid-2">
          <div className="field"><label>Contact phone</label><input className="input mono" value={form.contact_phone || ''} onChange={e => setForm(f => ({ ...f, contact_phone: e.target.value }))}/></div>
          <div className="field"><label>WhatsApp number</label><input className="input mono" value={form.whatsapp_number || ''} onChange={e => setForm(f => ({ ...f, whatsapp_number: e.target.value }))}/></div>
        </div>
        <div className="row" style={{ justifyContent: 'flex-end', marginTop: 6 }}>
          <button className="btn btn-secondary" onClick={() => { API.clearTenant(); location.reload(); }}>Disconnect tenant</button>
          <button className="btn btn-primary" onClick={save} disabled={busy}>{busy ? 'Saving…' : 'Save changes'}</button>
        </div>
      </div>
    </div>
  );
}

Object.assign(window, {
  ConnectScreen, Login,
  Dashboard, Clients, ComplianceCalendar, WhatsAppInbox,
  Automations, Docs, Analytics, Billing, Settings,
});
