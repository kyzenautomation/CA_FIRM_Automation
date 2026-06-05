// Top-level App + JumpMenu (flow map) for demoing the prototype.

function App() {
  const initialScreen = (() => {
    try { return localStorage.getItem('kyzen:screen') || 'dashboard'; } catch (e) { return 'dashboard'; }
  })();

  const [hasTenant, setHasTenant] = React.useState(!!API.getTenant());
  const [tenant, setTenant] = React.useState(null);
  const [tenantError, setTenantError] = React.useState(null);
  const [screen, setScreen] = React.useState(initialScreen);
  const [toast, setToast] = React.useState(null);
  const [counts, setCounts] = React.useState({});

  const go = React.useCallback((s) => {
    setScreen(s);
    try { localStorage.setItem('kyzen:screen', s); } catch (e) {}
    if (typeof window !== 'undefined') window.scrollTo(0, 0);
  }, []);

  React.useEffect(() => { window.kyzenGo = go; }, [go]);

  // Toast auto-dismiss
  React.useEffect(() => {
    if (toast) {
      const t = setTimeout(() => setToast(null), 3000);
      return () => clearTimeout(t);
    }
  }, [toast]);

  // Load tenant info once a tenant ID is set
  React.useEffect(() => {
    if (!hasTenant) return;
    let abort = false;
    API.tenants.get(API.getTenant())
      .then(t => { if (!abort) { setTenant(t); setTenantError(null); } })
      .catch(err => {
        if (!abort) {
          setTenantError(err);
          if (err.status === 404) {
            // stale tenant id, force re-pick
            API.clearTenant();
            setHasTenant(false);
          }
        }
      });
    return () => { abort = true; };
  }, [hasTenant]);

  // Sidebar counts (refreshed when relevant pages are active)
  React.useEffect(() => {
    if (!hasTenant || !tenant) return;
    Promise.all([
      API.clients.list({ limit: 1 }).catch(() => null),
      API.deadlines.list({ limit: 1, status: 'pending' }).catch(() => null),
      API.whatsapp.listMessages({ limit: 1, direction: 'inbound' }).catch(() => null),
    ]).then(([c, d, m]) => {
      setCounts({
        clients: c?.total ?? null,
        deadlines: d?.total ?? null,
        unread: m?.total ?? null,
      });
    });
  }, [hasTenant, tenant?.id, screen]);

  // ── Connect (tenant picker) ──
  if (!hasTenant) {
    return <ConnectScreen onConnected={() => setHasTenant(true)} />;
  }

  // While loading tenant info, show light shell
  if (!tenant && !tenantError) {
    return (
      <div style={{ height: '100vh', display: 'grid', placeItems: 'center', color: 'var(--ink-3)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div className="sb-logo">K</div>
          <div>Loading workspace…</div>
        </div>
      </div>
    );
  }

  if (tenantError) {
    return (
      <div style={{ height: '100vh', display: 'grid', placeItems: 'center', padding: 24 }}>
        <div className="card" style={{ padding: 24, maxWidth: 520 }}>
          <div style={{ fontSize: 16, fontWeight: 600, color: 'var(--danger)' }}>Could not load tenant</div>
          <div style={{ fontSize: 13, color: 'var(--ink-3)', marginTop: 6 }}>{tenantError.message}</div>
          <div className="row" style={{ marginTop: 14, justifyContent: 'flex-end' }}>
            <button className="btn btn-secondary" onClick={() => location.reload()}>Retry</button>
            <button className="btn btn-primary" onClick={() => { API.clearTenant(); location.reload(); }}>Switch tenant</button>
          </div>
        </div>
      </div>
    );
  }

  // Auth screens render standalone
  if (screen === 'login') {
    return (
      <>
        <Login go={go} />
        <JumpMenu screen={screen} go={go} />
      </>
    );
  }

  const Page =
    screen === 'dashboard' ? Dashboard :
    screen === 'clients' ? Clients :
    screen === 'calendar' ? ComplianceCalendar :
    screen === 'inbox' ? WhatsAppInbox :
    screen === 'automations' ? Automations :
    screen === 'docs' ? Docs :
    screen === 'analytics' ? Analytics :
    screen === 'billing' ? Billing :
    screen === 'settings' ? Settings :
    screen === 'team' ? Settings :
    Dashboard;

  return (
    <div className="app">
      <Sidebar screen={screen} go={go} counts={counts} tenantName={tenant.name} />
      <main className="main">
        <Page
          go={go}
          setToast={setToast}
          tenant={tenant}
          onTenantChange={setTenant}
        />
      </main>
      {toast && (
        <div className="toast">
          <I.check size={14} style={{ color: 'var(--success)' }}/>
          <span>{toast}</span>
        </div>
      )}
      <JumpMenu screen={screen} go={go} />
    </div>
  );
}

// Floating flow-map FAB so reviewers can hop between screens
function JumpMenu({ screen, go }) {
  const [open, setOpen] = React.useState(false);
  const groups = [
    { label: 'Live (wired to API)', items: [
      ['dashboard', 'Dashboard'],
      ['clients', 'Clients'],
      ['calendar', 'Compliance calendar'],
      ['inbox', 'WhatsApp inbox'],
      ['settings', 'Settings'],
    ]},
    { label: 'Preview (mock data)', items: [
      ['automations', 'Automations'],
      ['docs', 'Document vault'],
      ['analytics', 'Analytics'],
      ['billing', 'Billing'],
    ]},
    { label: 'Auth (visual)', items: [
      ['login', 'Login screen'],
    ]},
  ];
  return (
    <>
      <button className={`jump-fab ${open ? 'open' : ''}`} onClick={() => setOpen(o => !o)} title="Jump to screen">
        {open ? <I.x size={16}/> : <I.grid size={16}/>}
        <span>{open ? 'Close' : 'Flow map'}</span>
      </button>
      {open && (
        <div className="jump-panel">
          <div className="jump-header">
            <div>
              <div style={{ fontSize: 13, fontWeight: 650 }}>Kyzen — flow map</div>
              <div style={{ fontSize: 11, color: 'var(--ink-4)' }}>
                {API.base.replace(/^https?:\/\//, '')} · tenant {API.getTenant()?.slice(0, 8)}…
              </div>
            </div>
            <button className="icon-btn" onClick={() => setOpen(false)}><I.x size={14}/></button>
          </div>
          {groups.map(g => (
            <div key={g.label} className="jump-group">
              <div className="jump-group-label">{g.label}</div>
              {g.items.map(([id, label]) => (
                <div
                  key={id}
                  className={`jump-item ${screen === id ? 'active' : ''}`}
                  onClick={() => { go(id); setOpen(false); }}
                >
                  <span>{label}</span>
                  {screen === id && <I.check size={12}/>}
                </div>
              ))}
            </div>
          ))}
          <div className="jump-footer">
            <button className="jump-reset" onClick={() => { try{localStorage.clear();}catch(e){} location.reload(); }}>
              <I.refresh size={11}/> Reset (clear tenant + screen)
            </button>
          </div>
        </div>
      )}
    </>
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
