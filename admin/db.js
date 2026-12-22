'use strict';
/* SK ATELIER — couche de données du panneau.

   Deux dos, une seule interface. Tout l'écran au-dessus appelle DB.* et ne
   sait pas lequel est branché :

   - « github »   (défaut) : la donnée vit dans _data/*.json du dépôt, écrite
                    par l'API GitHub avec une clé fine-grained gardée dans le
                    navigateur. C'est le fonctionnement d'origine.
   - « supabase » : la donnée vit dans la base du studio. Le site reste
                    statique : le job de synchronisation recopie la base dans
                    les mêmes fichiers _data/*.json, que le build lit sans
                    rien savoir de tout ça.

   Le dos se choisit tout seul : une URL Supabase enregistrée = Supabase. */

const DB = (function () {

  const SB_KEY = 'skat.admin.sb';           /* {url, anon} */
  const SESSION_KEY = 'skat.admin.session'; /* {access, refresh, email} */
  const LANGS = ['fr', 'en', 'ar'];

  /* ------------------------------------------------------- configuration */
  function sbConfig() {
    try { return JSON.parse(localStorage.getItem(SB_KEY) || 'null'); } catch (e) { return null; }
  }
  function sbSetConfig(cfg) {
    if (cfg) localStorage.setItem(SB_KEY, JSON.stringify(cfg));
    else localStorage.removeItem(SB_KEY);
  }
  function session() {
    try { return JSON.parse(localStorage.getItem(SESSION_KEY) || 'null'); } catch (e) { return null; }
  }
  function setSession(s) {
    if (s) localStorage.setItem(SESSION_KEY, JSON.stringify(s));
    else localStorage.removeItem(SESSION_KEY);
  }
  function mode() {
    const cfg = sbConfig();
    return cfg && cfg.url && cfg.anon ? 'supabase' : 'github';
  }

  /* ============================================================== Supabase */
  function sbBase() { return sbConfig().url.replace(/\/+$/, ''); }

  async function sbFetch(path, opts) {
    opts = opts || {};
    const cfg = sbConfig();
    const s = session();
    const headers = Object.assign({
      apikey: cfg.anon,
      Authorization: 'Bearer ' + ((s && s.access) || cfg.anon)
    }, opts.headers || {});
    if (opts.body !== undefined && !opts.raw) headers['Content-Type'] = 'application/json';
    const res = await fetch(sbBase() + path, {
      method: opts.method || 'GET',
      headers: headers,
      body: opts.body === undefined ? undefined : (opts.raw ? opts.body : JSON.stringify(opts.body))
    });
    if (res.status === 401 && !opts.retried && (await sbRefresh())) {
      return sbFetch(path, Object.assign({}, opts, { retried: true }));
    }
    if (!res.ok) {
      let msg = '';
      try { msg = (await res.json()).message || ''; } catch (e) { /* pas de corps */ }
      throw new ApiError(res.status, msg, path);
    }
    if (res.status === 204) return null;
    const text = await res.text();
    return text ? JSON.parse(text) : null;
  }

  async function sbRefresh() {
    const s = session();
    if (!s || !s.refresh) return false;
    const cfg = sbConfig();
    const res = await fetch(sbBase() + '/auth/v1/token?grant_type=refresh_token', {
      method: 'POST',
      headers: { apikey: cfg.anon, 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: s.refresh })
    });
    if (!res.ok) { setSession(null); return false; }
    const j = await res.json();
    setSession({
      access: j.access_token,
      refresh: j.refresh_token,
      email: (j.user && j.user.email) || s.email,
      id: (j.user && j.user.id) || s.id || null
    });
    return true;
  }

  async function signIn(email, password) {
    const cfg = sbConfig();
    const res = await fetch(sbBase() + '/auth/v1/token?grant_type=password', {
      method: 'POST',
      headers: { apikey: cfg.anon, 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: email, password: password })
    });
    if (!res.ok) {
      let j = {};
      try { j = await res.json(); } catch (e) { /* rien */ }
      throw new ApiError(res.status, j.error_description || j.msg || 'signin', '/auth');
    }
    const j = await res.json();
    setSession({
      access: j.access_token,
      refresh: j.refresh_token,
      email: (j.user && j.user.email) || email,
      id: (j.user && j.user.id) || null
    });
    return j.user || {};
  }

  async function signOut() {
    const s = session();
    if (mode() === 'supabase' && s && s.access) {
      try {
        await fetch(sbBase() + '/auth/v1/logout', {
          method: 'POST',
          headers: { apikey: sbConfig().anon, Authorization: 'Bearer ' + s.access }
        });
      } catch (e) { /* on efface quand même */ }
    }
    setSession(null);
  }

  /* -------------------------------------------------- lignes <-> données */

  /* lignes -> l'objet que lit tout l'écran (même forme que projects.json) */
  function rowsToData(site, projects, texts) {
    const byProject = {};
    for (const t of texts) (byProject[t.project_id] = byProject[t.project_id] || {})[t.lang] = t;

    const list = projects.slice().sort((a, b) =>
      (a.position - b.position) || String(a.slug).localeCompare(String(b.slug)));

    const out = list.map(function (p) {
      const langs = byProject[p.id] || {};
      const item = { slug: p.slug };
      if (p.has_card !== false) {
        const card = { img: p.card_img, w: p.card_w, h: p.card_h, cats: p.card_cats || [] };
        ['label', 'title', 'text', 'alt'].forEach(function (field) {
          const block = {};
          LANGS.forEach(function (lang) {
            const t = langs[lang];
            if (t && t[field] !== null && t[field] !== undefined) block[lang] = t[field];
          });
          card[field] = block;
        });
        item.card = card;
      }
      const pages = {};
      LANGS.forEach(function (lang) {
        const t = langs[lang];
        if (t && t.page && Object.keys(t.page).length) pages[lang] = t.page;
      });
      item.pages = pages;
      if (p.hidden) item.hidden = true;
      return item;
    });

    return {
      site: (site && site.build) || {},
      portfolio: (site && site.portfolio) || {},
      projects: out
    };
  }

  /* données -> lignes (mêmes règles que _gen/sb_migrate.py) */
  function inferType(cats) {
    cats = cats || [];
    if (cats.indexOf('concept') !== -1) return 'concept3d';
    if (cats.indexOf('execution') !== -1) return 'execution';
    if (cats.indexOf('commercial') !== -1) return 'commercial';
    if (cats.indexOf('architecture') !== -1) return 'architecture';
    return 'interieur';
  }
  function inferStatus(cats) {
    return (cats || []).indexOf('realise') !== -1 ? 'realise' : 'concept';
  }
  function val(block, lang) {
    const v = (block || {})[lang];
    return v === undefined ? null : v;
  }

  function dataToRows(data) {
    const projects = [];
    const texts = [];
    (data.projects || []).forEach(function (p, position) {
      const card = p.card || {};
      const cats = card.cats || [];
      projects.push({
        slug: p.slug,
        position: position,
        hidden: !!p.hidden,
        has_card: 'card' in p,
        type: inferType(cats),
        status: inferStatus(cats),
        card_img: card.img === undefined ? null : card.img,
        card_w: card.w === undefined ? null : card.w,
        card_h: card.h === undefined ? null : card.h,
        card_cats: cats
      });
      LANGS.forEach(function (lang) {
        const page = (p.pages || {})[lang];
        if (!page) return;
        texts.push({
          slug: p.slug,
          lang: lang,
          label: val(card.label, lang),
          title: val(card.title, lang),
          text: val(card.text, lang),
          alt: val(card.alt, lang),
          page: page
        });
      });
    });
    return { projects: projects, texts: texts };
  }

  function siteToRow(data) {
    return {
      id: 'sk',
      email: data.email || '',
      instagram: data.instagram || '',
      primary_contact: data.primary || 'tunisie',
      contacts: data.contacts || {},
      markets: data.markets || {},
      address: data.address || {},
      tagline: data.tagline || {}
    };
  }

  function rowToSite(row) {
    return {
      email: row.email || '',
      instagram: row.instagram || '',
      primary: row.primary_contact || 'tunisie',
      contacts: row.contacts || {},
      markets: row.markets || {},
      address: row.address || {},
      tagline: row.tagline || {}
    };
  }

  /* ------------------------------------------------------------- lectures */
  async function sbReadSiteRow() {
    const rows = (await sbFetch('/rest/v1/site?select=*&id=eq.sk')) || [];
    if (!rows.length) throw new ApiError(500, 'site-row-missing', '/site');
    return rows[0];
  }

  async function readProjects() {
    if (mode() === 'supabase') {
      const site = await sbReadSiteRow();
      const projects = (await sbFetch('/rest/v1/projects?select=*&order=position.asc,slug.asc')) || [];
      const texts = (await sbFetch('/rest/v1/project_texts?select=*')) || [];
      return rowsToData(site, projects, texts);
    }
    return ghReadProjects();
  }

  async function readSite() {
    if (mode() === 'supabase') return rowToSite(await sbReadSiteRow());
    return ghReadSite();
  }

  /* ------------------------------------------------------------- écriture */
  async function writeProjects(data, meta) {
    if (mode() === 'supabase') return sbWriteProjects(data, meta);
    return ghWriteProjects(data, meta);
  }

  async function writeSite(data, meta) {
    if (mode() === 'supabase') {
      await sbFetch('/rest/v1/site?on_conflict=id', {
        method: 'POST',
        headers: { Prefer: 'resolution=merge-duplicates,return=minimal' },
        body: [siteToRow(data)]
      });
      await revision(meta);
      return data;
    }
    return ghWriteSite(data, meta);
  }

  async function sbWriteProjects(data, meta) {
    if (meta && meta.files && meta.files.length) await upload(meta.files, meta.slug);
    const rows = dataToRows(data);
    const saved = await sbFetch('/rest/v1/projects?on_conflict=slug', {
      method: 'POST',
      headers: { Prefer: 'resolution=merge-duplicates,return=representation' },
      body: rows.projects
    });
    const ids = {};
    (saved || []).forEach(function (r) { ids[r.slug] = r.id; });

    /* un projet retiré de la donnée disparaît de la base */
    const known = Object.keys(ids);
    const all = (await sbFetch('/rest/v1/projects?select=id,slug')) || [];
    for (const row of all) {
      if (known.indexOf(row.slug) === -1) {
        await sbFetch('/rest/v1/projects?id=eq.' + row.id, { method: 'DELETE' });
      }
    }

    const texts = rows.texts.map(function (t) {
      const q = Object.assign({}, t);
      q.project_id = ids[q.slug];
      delete q.slug;
      return q;
    });
    if (texts.length) {
      await sbFetch('/rest/v1/project_texts?on_conflict=project_id,lang', {
        method: 'POST',
        headers: { Prefer: 'resolution=merge-duplicates,return=minimal' },
        body: texts
      });
    }

    /* seul le bloc « build » bouge ici : les coordonnées ne sont pas touchées */
    if (data.site) {
      await sbFetch('/rest/v1/site?id=eq.sk', { method: 'PATCH', body: { build: data.site } });
    }

    await revision(meta);
    return data;
  }

  async function revision(meta) {
    meta = meta || {};
    await sbFetch('/rest/v1/revisions', {
      method: 'POST',
      headers: { Prefer: 'return=minimal' },
      body: [{
        actor: (session() && session().email) || null,
        action: meta.action || 'write',
        message: meta.message || '',
        slug: meta.slug || null,
        snapshot: meta.snapshot || {}
      }]
    });
  }

  /* qui suis-je dans la table des éditeurs ? null = pas approuvé */
  async function myRole() {
    if (mode() !== 'supabase') return 'github';
    const s = session();
    if (!s || !s.id) return null;
    const rows = (await sbFetch('/rest/v1/editors?select=role&user_id=eq.' + encodeURIComponent(s.id))) || [];
    return rows.length ? rows[0].role : null;
  }

  /* ------------------------------------------------------------- journal */
  async function readLog(limit) {
    limit = limit || 12;
    if (mode() === 'supabase') {
      const rows = (await sbFetch('/rest/v1/revisions?select=id,at,actor,action,message,slug&order=at.desc&limit=' + limit)) || [];
      return rows.map(function (r) {
        return { sha: String(r.id), id: r.id, date: r.at, message: r.message, action: r.action, actor: r.actor, files: [] };
      });
    }
    return ghReadLog(limit);
  }

  async function readRevision(id) {
    const rows = (await sbFetch('/rest/v1/revisions?select=*&id=eq.' + encodeURIComponent(id))) || [];
    return rows.length ? rows[0] : null;
  }

  /* remettre la donnée dans l'état d'avant une écriture : on réécrit les
     lignes concernées et on journalise le retour, rien n'est effacé */
  async function undo(revId, message) {
    if (mode() !== 'supabase') return null;
    const rev = await readRevision(revId);
    if (!rev) throw new ApiError(404, 'revision-missing', '/revisions');
    const snap = rev.snapshot || {};

    if (snap.created) {
      const data = await readProjects();
      data.projects = (data.projects || []).filter(function (p) { return p.slug !== snap.created; });
      data.site = data.site || {};
      data.site.lastmod = todayParts().iso;
      await sbWriteProjects(data, {
        action: 'undo',
        message: message,
        slug: snap.created,
        snapshot: { created: snap.created }
      });
      return data;
    }

    if (snap.project) {
      const data = await readProjects();
      const slug = snap.project.slug;
      const idx = data.projects.findIndex(function (p) { return p.slug === slug; });
      if (idx === -1) data.projects.push(snap.project);
      else data.projects[idx] = snap.project;
      data.site = data.site || {};
      data.site.lastmod = todayParts().iso;
      await sbWriteProjects(data, {
        action: 'undo',
        message: message,
        slug: slug,
        snapshot: { project: data.projects[idx] || snap.project }
      });
      return data;
    }

    if (snap.site) {
      await sbFetch('/rest/v1/site?on_conflict=id', {
        method: 'POST',
        headers: { Prefer: 'resolution=merge-duplicates,return=minimal' },
        body: [siteToRow(snap.site)]
      });
      await revision({ action: 'undo', message: message, snapshot: { site: snap.site } });
      return null;
    }

    throw new ApiError(422, 'revision-empty', '/revisions');
  }

  /* ------------------------------------------------------------- photos */
  async function upload(files, slug) {
    if (mode() !== 'supabase') return ghUpload(files);
    for (const f of files) {
      const name = f.path.replace(/^assets\/img\//, '');
      const key = (slug ? slug + '/' : '') + name;
      const cfg = sbConfig();
      const s = session();
      const res = await fetch(sbBase() + '/storage/v1/object/photos/' + encodeURI(key), {
        method: 'POST',
        headers: {
          apikey: cfg.anon,
          Authorization: 'Bearer ' + ((s && s.access) || cfg.anon),
          'Content-Type': (f.blob && f.blob.type) || 'image/jpeg',
          'x-upsert': 'true'
        },
        body: await f.blob.arrayBuffer()
      });
      if (!res.ok) throw new ApiError(res.status, 'upload', key);
    }
    return [];
  }

  /* ================================================================ GitHub */
  function ghHeaders() {
    return {
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28',
      Authorization: 'Bearer ' + S.token
    };
  }

  async function ghCall(path, opts) {
    opts = opts || {};
    const res = await fetch(CFG.api + path, {
      method: opts.method || 'GET',
      headers: ghHeaders(),
      body: opts.body ? JSON.stringify(opts.body) : undefined
    });
    if (!res.ok) {
      let msg = '';
      try { msg = (await res.json()).message || ''; } catch (e) { /* pas de corps */ }
      throw new ApiError(res.status, msg, path);
    }
    return res.status === 204 ? null : res.json();
  }

  async function ghReadFile(path) {
    const f = await ghCall('/repos/' + CFG.owner + '/' + CFG.repo + '/contents/' + path + '?ref=' + CFG.branch);
    return { data: JSON.parse(b64ToUtf8(f.content)), sha: f.sha };
  }

  async function ghReadProjects() {
    return (await ghReadFile(CFG.dataPath)).data;
  }
  async function ghReadSite() {
    return (await ghReadFile(CFG.sitePath)).data;
  }

  /* un seul commit : les photos puis le fichier de données */
  async function ghCommit(path, data, message, files) {
    const ref = await ghCall('/repos/' + CFG.owner + '/' + CFG.repo + '/git/ref/heads/' + CFG.branch);
    const head = await ghCall('/repos/' + CFG.owner + '/' + CFG.repo + '/git/commits/' + ref.object.sha);
    const entries = [];
    for (const f of (files || [])) {
      const b64 = bytesToB64(new Uint8Array(await f.blob.arrayBuffer()));
      const up = await ghCall('/repos/' + CFG.owner + '/' + CFG.repo + '/git/blobs', {
        method: 'POST', body: { content: b64, encoding: 'base64' }
      });
      entries.push({ path: f.path, mode: '100644', type: 'blob', sha: up.sha });
    }
    const blob = await ghCall('/repos/' + CFG.owner + '/' + CFG.repo + '/git/blobs', {
      method: 'POST', body: { content: utf8ToB64(jsonText(data)), encoding: 'base64' }
    });
    entries.push({ path: path, mode: '100644', type: 'blob', sha: blob.sha });
    const tree = await ghCall('/repos/' + CFG.owner + '/' + CFG.repo + '/git/trees', {
      method: 'POST', body: { base_tree: head.tree.sha, tree: entries }
    });
    const commit = await ghCall('/repos/' + CFG.owner + '/' + CFG.repo + '/git/commits', {
      method: 'POST', body: { message: message, tree: tree.sha, parents: [ref.object.sha] }
    });
    await ghCall('/repos/' + CFG.owner + '/' + CFG.repo + '/git/refs/heads/' + CFG.branch, {
      method: 'PATCH', body: { sha: commit.sha, force: false }
    });
    return commit;
  }

  async function ghWriteProjects(data, meta) {
    const commit = await ghCommit(CFG.dataPath, data, meta.message, meta.files);
    return { data: data, commit: commit };
  }

  async function ghWriteSite(data, meta) {
    const commit = await ghCommit(CFG.sitePath, data, meta.message, null);
    return { data: data, commit: commit };
  }

  async function ghUpload(files) {
    const out = [];
    for (const f of files) {
      const b64 = bytesToB64(new Uint8Array(await f.blob.arrayBuffer()));
      const up = await ghCall('/repos/' + CFG.owner + '/' + CFG.repo + '/git/blobs', {
        method: 'POST', body: { content: b64, encoding: 'base64' }
      });
      out.push({ path: f.path, mode: '100644', type: 'blob', sha: up.sha });
    }
    return out;
  }

  async function ghReadLog(limit) {
    const list = await ghCall('/repos/' + CFG.owner + '/' + CFG.repo + '/commits?sha=' + CFG.branch + '&per_page=' + limit);
    return (list || []).map(function (c) {
      return { sha: c.sha, date: c.commit.author.date, message: c.commit.message, files: [] };
    });
  }

  /* le JSON s'écrit avec l'indentation du dépôt : un petit diff, pas un fichier
     entier réécrit à chaque fois */
  function jsonText(data) {
    return JSON.stringify(data, null, 1) + '\n';
  }

  return {
    mode: mode,
    sbConfig: sbConfig,
    sbSetConfig: sbSetConfig,
    session: session,
    setSession: setSession,
    signIn: signIn,
    signOut: signOut,
    rowsToData: rowsToData,
    dataToRows: dataToRows,
    readProjects: readProjects,
    readSite: readSite,
    writeProjects: writeProjects,
    writeSite: writeSite,
    myRole: myRole,
    readLog: readLog,
    readRevision: readRevision,
    undo: undo,
    upload: upload,
    jsonText: jsonText
  };
})();
