// API client for the Kyzen FastAPI backend.
//
// Base URL: same origin if frontend is served from FastAPI (/app/), otherwise
// localhost:8000. Set window.KYZEN_API_BASE before this loads to override.
//
// Tenant ID is read from localStorage and sent as X-Tenant-ID on every call.

const API = (() => {
  const sameOrigin = location.origin;
  const base = (window.KYZEN_API_BASE || sameOrigin).replace(/\/$/, '');
  const v1 = base + '/api/v1';

  function getTenant() {
    try { return localStorage.getItem('kyzen:tenant_id') || ''; } catch (e) { return ''; }
  }
  function setTenant(id) {
    try { localStorage.setItem('kyzen:tenant_id', id); } catch (e) {}
  }
  function clearTenant() {
    try { localStorage.removeItem('kyzen:tenant_id'); } catch (e) {}
  }

  // Pull a readable message out of a (possibly null) JSON error body.
  // Handles plain {message}, FastAPI {detail: "..."} and {detail: [{loc, msg}]}.
  function extractErrorMessage(data, fallback) {
    if (data && typeof data === 'object') {
      if (typeof data.message === 'string') return data.message;
      if (typeof data.detail === 'string') return data.detail;
      if (Array.isArray(data.detail)) {
        return data.detail
          .map(d => (d && d.msg ? `${d.msg} (${(d.loc || []).join('.')})` : JSON.stringify(d)))
          .join('; ');
      }
    } else if (typeof data === 'string' && data) {
      return data;
    }
    return fallback;
  }

  async function call(path, opts = {}) {
    const url = path.startsWith('http') ? path : v1 + path;
    const headers = Object.assign(
      { 'Content-Type': 'application/json' },
      opts.headers || {}
    );
    const tenant = getTenant();
    if (tenant && !opts.skipTenant) headers['X-Tenant-ID'] = tenant;

    const res = await fetch(url, {
      method: opts.method || 'GET',
      headers,
      body: opts.body ? JSON.stringify(opts.body) : undefined,
    });

    const ct = res.headers.get('content-type') || '';
    let data = null;
    if (ct.includes('application/json')) {
      data = await res.json().catch(() => null);
    } else {
      data = await res.text().catch(() => null);
    }

    if (!res.ok) {
      const msg = extractErrorMessage(data, res.statusText || `HTTP ${res.status}`);
      const err = new Error(msg);
      err.status = res.status;
      err.data = data;
      throw err;
    }
    return data;
  }

  // ── Health ──────────────────────────────────────────────
  const health = () => call('/health'.replace('/api/v1', ''), { skipTenant: true })
    .catch(() => fetch(base + '/health').then(r => r.json()));

  // ── Tenants (admin) ────────────────────────────────────
  const tenants = {
    list: () => call('/tenants', { skipTenant: true }),
    get: (id) => call('/tenants/' + id, { skipTenant: true }),
    create: (payload) => call('/tenants', { method: 'POST', body: payload, skipTenant: true }),
    update: (id, payload) => call('/tenants/' + id, { method: 'PATCH', body: payload, skipTenant: true }),
  };

  // ── Clients ────────────────────────────────────────────
  const clients = {
    list: ({ search, limit = 100, offset = 0 } = {}) => {
      const q = new URLSearchParams();
      if (search) q.set('search', search);
      q.set('limit', limit); q.set('offset', offset);
      return call('/clients?' + q.toString());
    },
    get: (id) => call('/clients/' + id),
    create: (payload) => call('/clients', { method: 'POST', body: payload }),
    update: (id, payload) => call('/clients/' + id, { method: 'PATCH', body: payload }),
    delete: (id) => call('/clients/' + id, { method: 'DELETE' }),
    importCsv: async (file) => {
      const fd = new FormData();
      fd.append('file', file);
      const headers = {};
      const tenant = getTenant();
      if (tenant) headers['X-Tenant-ID'] = tenant;
      const res = await fetch(v1 + '/clients/import', {
        method: 'POST', headers, body: fd,
      });
      const data = await res.json().catch(() => null);
      if (!res.ok) {
        const err = new Error(extractErrorMessage(data, `HTTP ${res.status}`));
        err.status = res.status; err.data = data;
        throw err;
      }
      return data;
    },
  };

  // ── Deadline engine ────────────────────────────────────
  const deadlines = {
    list: ({ client_id, status, category, due_before, due_after, limit = 100, offset = 0 } = {}) => {
      const q = new URLSearchParams();
      if (client_id) q.set('client_id', client_id);
      if (status) q.set('status', status);
      if (category) q.set('category', category);
      if (due_before) q.set('due_before', due_before);
      if (due_after) q.set('due_after', due_after);
      q.set('limit', limit); q.set('offset', offset);
      return call('/deadlines?' + q.toString());
    },
    get: (id) => call('/deadlines/' + id),
    create: (payload) => call('/deadlines', { method: 'POST', body: payload }),
    update: (id, payload) => call('/deadlines/' + id, { method: 'PATCH', body: payload }),
    complete: (id) => call('/deadlines/' + id + '/complete', { method: 'POST' }),
    waive: (id) => call('/deadlines/' + id + '/waive', { method: 'POST' }),
    generate: ({ fiscal_year, client_ids }) =>
      call('/deadlines/generate', { method: 'POST', body: { fiscal_year, client_ids: client_ids || null } }),
  };

  const templates = {
    list: ({ category, limit = 100 } = {}) => {
      const q = new URLSearchParams();
      if (category) q.set('category', category);
      q.set('limit', limit);
      return call('/deadline-templates?' + q.toString());
    },
    seedDefaults: () => call('/deadline-templates/seed-defaults', { method: 'POST' }),
  };

  // ── WhatsApp ────────────────────────────────────────────
  const whatsapp = {
    listMessages: ({ client_id, direction, status, limit = 100, offset = 0 } = {}) => {
      const q = new URLSearchParams();
      if (client_id) q.set('client_id', client_id);
      if (direction) q.set('direction', direction);
      if (status) q.set('status', status);
      q.set('limit', limit); q.set('offset', offset);
      return call('/whatsapp/messages?' + q.toString());
    },
    sendText: (payload) => call('/whatsapp/send', { method: 'POST', body: payload }),
    sendTemplate: (payload) => call('/whatsapp/send-template', { method: 'POST', body: payload }),
    listAccounts: () => call('/whatsapp/accounts'),
    listTemplates: () => call('/whatsapp/templates'),
  };

  // ── Local vault ─────────────────────────────────────────
  // Upload uses multipart, so it bypasses the JSON helper above.
  const vault = {
    list: ({ client_id, category, fiscal_year, search, limit = 100, offset = 0 } = {}) => {
      const q = new URLSearchParams();
      if (client_id) q.set('client_id', client_id);
      if (category) q.set('category', category);
      if (fiscal_year) q.set('fiscal_year', fiscal_year);
      if (search) q.set('search', search);
      q.set('limit', limit); q.set('offset', offset);
      return call('/local-vault?' + q.toString());
    },
    stats: () => call('/local-vault/stats'),
    get: (id) => call('/local-vault/' + id),
    update: (id, payload) => call('/local-vault/' + id, { method: 'PATCH', body: payload }),
    delete: (id) => call('/local-vault/' + id, { method: 'DELETE' }),
    downloadUrl: (id) => v1 + '/local-vault/' + id + '/download',
    upload: async ({ client_id, file, category, fiscal_year, period, notes }) => {
      const fd = new FormData();
      fd.append('client_id', client_id);
      fd.append('file', file);
      if (category) fd.append('category', category);
      if (fiscal_year) fd.append('fiscal_year', fiscal_year);
      if (period) fd.append('period', period);
      if (notes) fd.append('notes', notes);
      const headers = {};
      const tenant = getTenant();
      if (tenant) headers['X-Tenant-ID'] = tenant;
      const res = await fetch(v1 + '/local-vault/upload', {
        method: 'POST', headers, body: fd,
      });
      const data = await res.json().catch(() => null);
      if (!res.ok) {
        const err = new Error(extractErrorMessage(data, `HTTP ${res.status}`));
        err.status = res.status; err.data = data;
        throw err;
      }
      return data;
    },
  };

  return {
    base, getTenant, setTenant, clearTenant,
    call, health,
    tenants, clients, deadlines, templates, whatsapp, vault,
  };
})();
