'use strict';
/* SK ATELIER — لوحة الإدارة
   Panneau d'administration du site : publier un projet et ses photos.

   Le site est statique (GitHub Pages) : il n'y a pas de serveur pour recevoir
   un formulaire. La page écrit donc directement dans le dépôt, par l'API
   GitHub, avec une clé fine-grained limitée à ce dépôt et conservée dans le
   navigateur du téléphone (localStorage). Rien n'est envoyé ailleurs qu'à
   api.github.com, et aucun script extérieur n'est chargé ici. */

const CFG = {
  owner: 'yasserragab90',
  repo: 'sk-atelier',
  branch: 'main',
  dataPath: '_data/projects.json',
  sitePath: '_data/site.json',
  site: 'https://yasserragab90.github.io/sk-atelier/',
  api: 'https://api.github.com',
  tokenKey: 'skat.admin.token',
  maxPhotos: 12
};

/* ---------------------------------------------------------------- textes */
const MONTHS = {
  fr: ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'],
  en: ['January','February','March','April','May','June','July','August','September','October','November','December'],
  ar: ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
};

const T = {
  fr: {
    types: {
      interieur: 'Design intérieur',
      commercial: 'Design commercial',
      concept3d: 'Visualisation 3D',
      execution: 'Exécution et finitions',
      architecture: 'Architecture'
    },
    metaType: 'Type', metaPlace: 'Lieu', metaStatus: 'Statut', metaDate: 'Reçu',
    statusConcept: 'Concept · non réalisé', statusRealised: 'Réalisé',
    chipConcept: 'Concept 3D · non réalisé', chipRealised: 'Réalisé · photographie',
    noticeConcept: "Cette image est une visualisation 3D produite par l'atelier. Ce projet n'a pas été photographié : il est présenté à l'état de concept, jamais comme un espace livré.",
    noticeConceptPlural: "Ces images sont des visualisations 3D produites par l'atelier. Ce projet n'a pas été photographié : il est présenté à l'état de concept, jamais comme un espace livré.",
    noticeRealised: "Toutes les images de cette page sont des photographies prises sur place, dans l'espace livré. Aucune n'est une image de synthèse.",
    source: 'Source', sourceNote: d => "Images transmises par l'atelier le " + d + '.',
    nextEyebrow: 'Continuer', nextH2: 'Autres projets', proseH2: 'Le projet',
    cta: { h2: 'Un lieu à repenser ?', p: 'Nous étudions les appartements, villas, commerces et bureaux à Nabeul, à Tunis et alentour.' },
    title: (n, t) => n + ' : ' + t + ' | SK ATELIER'
  },
  en: {
    types: {
      interieur: 'Interior design',
      commercial: 'Commercial design',
      concept3d: '3D visualisation',
      execution: 'Execution and finishing',
      architecture: 'Architecture'
    },
    metaType: 'Type', metaPlace: 'Location', metaStatus: 'Status', metaDate: 'Received',
    statusConcept: 'Concept · not built', statusRealised: 'Completed',
    chipConcept: '3D concept · not built', chipRealised: 'Completed · photograph',
    noticeConcept: 'This image is a 3D visualisation produced by the studio. The project has not been photographed: it is shown as a concept, never as a completed space.',
    noticeConceptPlural: 'These images are 3D visualisations produced by the studio. The project has not been photographed: it is shown as a concept, never as a completed space.',
    noticeRealised: 'Every image on this page is a photograph taken on site, in the completed space. None is computer-generated.',
    source: 'Source', sourceNote: d => 'Images sent by the studio on ' + d + '.',
    nextEyebrow: 'Continue', nextH2: 'Other projects', proseH2: 'The project',
    cta: { h2: 'A space to rethink?', p: 'We take on flats, villas, shops and offices in Nabeul, Tunis and around.' },
    title: (n, t) => n + ': ' + t + ' | SK ATELIER'
  },
  ar: {
    types: {
      interieur: 'تصميم داخلي',
      commercial: 'تصميم تجاري',
      concept3d: 'تصور ثلاثي الأبعاد',
      execution: 'تنفيذ وتشطيبات',
      architecture: 'هندسة معمارية'
    },
    metaType: 'النوع', metaPlace: 'المكان', metaStatus: 'الحالة', metaDate: 'الاستلام',
    statusConcept: 'تصور · غير منفّذ', statusRealised: 'منفّذ',
    chipConcept: 'تصور ثلاثي الأبعاد · غير منفّذ', chipRealised: 'منفّذ · فوتوغرافيا',
    noticeConcept: 'هذه الصورة تصور ثلاثي الأبعاد من إنتاج الورشة. لم يُصوَّر هذا المشروع: يُقدَّم في مرحلة التصور، وليس كمساحة منفّذة.',
    noticeConceptPlural: 'هذه الصور تصورات ثلاثية الأبعاد من إنتاج الورشة. لم يُصوَّر هذا المشروع: يُقدَّم في مرحلة التصور، وليس كمساحة منفّذة.',
    noticeRealised: 'كل الصور في هذه الصفحة فوتوغرافية، التُقطت في عين المكان داخل المساحة المنفّذة. لا يوجد فيها أي تصور رقمي.',
    source: 'المصدر', sourceNote: d => 'صور أرسلتها الورشة في ' + d + '.',
    nextEyebrow: 'تابع', nextH2: 'مشاريع أخرى', proseH2: 'المشروع',
    cta: { h2: 'مكان يحتاج إعادة تفكير؟', p: 'ندرس الشقق والفلل والمحلات والمكاتب في نابل وتونس والضواحي.' },
    title: (n, t) => n + ': ' + t + ' | SK ATELIER'
  }
};

const TYPE_CATS = {
  interieur: ['interieur'],
  commercial: ['commercial', 'interieur'],
  concept3d: ['concept'],
  execution: ['realise'],
  architecture: ['architecture']
};

const TYPE_ORDER = ['interieur', 'commercial', 'concept3d', 'execution', 'architecture'];

/* ---------------------------------------------------------------- état */
const S = {
  token: '',
  view: 'boot',
  data: null,
  photos: [],
  form: {
    name: { ar: '', fr: '', en: '' },
    place: { ar: '', fr: '', en: '' },
    desc: { ar: '', fr: '', en: '' },
    type: 'interieur',
    status: 'concept'
  },
  run: [],
  current: null,
  edit: null,
  site: null,
  log: null,
  openCommit: null,
  undo: null,
  pendingCover: null,
  files: null,
  result: null,
  error: '',
  notice: ''
};

const $ = sel => document.querySelector(sel);
const view = () => $('#view');

/* ---------------------------------------------------------------- outils */
function esc(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function todayParts() {
  const d = new Date();
  return { y: d.getFullYear(), m: d.getMonth(), d: d.getDate(), iso: d.toISOString().slice(0, 10) };
}

function longDate(lang) {
  const t = todayParts();
  return t.d + ' ' + MONTHS[lang][t.m] + ' ' + t.y;
}

function slugify(s) {
  return String(s || '')
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '')
    .slice(0, 60);
}

function uid() { return Math.random().toString(36).slice(2, 9); }

function bytesToB64(u8) {
  let s = '';
  const CH = 0x8000;
  for (let i = 0; i < u8.length; i += CH) s += String.fromCharCode.apply(null, u8.subarray(i, i + CH));
  return btoa(s);
}

function b64ToUtf8(b64) {
  const bin = atob(String(b64).replace(/\s/g, ''));
  const u8 = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  return new TextDecoder('utf-8').decode(u8);
}

function utf8ToB64(str) { return bytesToB64(new TextEncoder().encode(str)); }

/* ---------------------------------------------------------------- API */
class ApiError extends Error {
  constructor(status, message, path) { super(message); this.status = status; this.path = path; }
}

async function api(path, opts) {
  opts = opts || {};
  const headers = { 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' };
  if (S.token) headers['Authorization'] = 'Bearer ' + S.token;
  const res = await fetch(CFG.api + path, {
    method: opts.method || 'GET',
    headers,
    body: opts.body ? JSON.stringify(opts.body) : undefined
  });
  if (!res.ok) {
    let msg = '';
    try { msg = (await res.json()).message || ''; } catch (e) { /* pas de corps */ }
    throw new ApiError(res.status, msg, path);
  }
  return res.status === 204 ? null : res.json();
}

function apiErrorText(err) {
  if (err && err.status === 401) return 'المفتاح مش مقبول. اعمل مفتاح جديد وارجع تحدّثه.';
  if (err && err.status === 403) return 'المفتاح مالوش صلاحية الكتابة على المخزن. اتأكد إن Contents = Read and write.';
  if (err && err.status === 404) return 'مش لاقي المخزن أو الملف. اتأكد إن المفتاح متاح له sk-atelier.';
  if (err && err.status === 409) return 'الملف اتغيّر من ناحية تانية. ارجع وجرب تاني.';
  if (err && err.status === 422) return 'جيت هاب رفض الطلب. جرّب تاني، ولو اتكرر قول لي.';
  if (err instanceof TypeError) return 'النت مش واصل. جرّب تاني لما الشبكة ترجع.';
  return 'حصل خطأ: ' + ((err && err.message) || 'غير معروف');
}

/* ---------------------------------------------------------------- photos */
function loadImage(file) {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => { URL.revokeObjectURL(url); resolve(img); };
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error('decode')); };
    img.src = url;
  });
}

/* recadre au centre dans le rapport demandé, puis réduit : c'est le cadre que
   le site applique de toute façon en CSS, mais ici on le voit avant de publier */
function cropTo(img, W, H, quality) {
  const sw = img.naturalWidth || img.width;
  const sh = img.naturalHeight || img.height;
  const target = W / H;
  let cw = sw, ch = sh, cx = 0, cy = 0;
  if (sw / sh > target) { cw = Math.round(sh * target); cx = Math.round((sw - cw) / 2); }
  else { ch = Math.round(sw / target); cy = Math.round((sh - ch) / 2); }
  const canvas = document.createElement('canvas');
  canvas.width = W; canvas.height = H;
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(img, cx, cy, cw, ch, 0, 0, W, H);
  return new Promise(resolve => canvas.toBlob(b => resolve(b), 'image/jpeg', quality));
}

async function addPhotos(files) {
  const failed = [];
  for (const file of files) {
    if (S.photos.length >= CFG.maxPhotos) break;
    try {
      const img = await loadImage(file);
      const preview = await cropTo(img, 600, 750, 0.72);
      S.photos.push({ id: uid(), file, preview: URL.createObjectURL(preview) });
    } catch (e) {
      failed.push(file.name);
    }
  }
  return failed;
}

/* ---------------------------------------------------------------- projet */
/* le français est la langue de travail de l'atelier : une page anglaise
   reçoit le texte français plutôt que l'arabe, et l'arabe reste l'arabe */
const CHAIN = { ar: ['ar', 'fr', 'en'], fr: ['fr', 'ar', 'en'], en: ['en', 'fr', 'ar'] };

function textFor(lang) {
  const f = S.form;
  const pick = k => {
    for (const l of CHAIN[lang]) {
      const v = (f[k][l] || '').trim();
      if (v) return v;
    }
    return '';
  };
  return { name: pick('name'), place: pick('place'), desc: pick('desc') };
}

function nextSlug(data) {
  let base = slugify(S.form.name.fr) || slugify(S.form.name.en) || '';
  /* « Projet de test » ne doit pas donner « projet-projet-de-test » */
  base = base.replace(/^projet-/, '').replace(/^projet$/, '');
  if (!base) base = todayParts().iso.replace(/-/g, '');
  let slug = 'projet-' + base;
  const taken = new Set((data.projects || []).map(p => p.slug));
  if (!taken.has(slug)) return slug;
  let i = 2;
  while (taken.has(slug + '-' + i)) i++;
  return slug + '-' + i;
}

function paragraphs(text) {
  return String(text || '').split(/\n{2,}|\r\n\r\n/).map(s => s.trim()).filter(Boolean);
}

function firstSentence(text) {
  const clean = String(text || '').replace(/\s+/g, ' ').trim();
  if (!clean) return '';
  const m = clean.match(/^(.{40,160}?[.!؟?])\s/);
  return m ? m[1] : clean.slice(0, 160);
}

function nextCards(data, lang, excludeSlug) {
  return (data.projects || [])
    .filter(p => p.slug !== excludeSlug && p.card)
    .slice(0, 2)
    .map(p => ({
      href: p.slug + '.html',
      img: p.card.img,
      alt: p.card.alt[lang],
      w: p.card.w, h: p.card.h,
      label: p.card.label[lang],
      title: p.card.title[lang],
      text: p.card.text[lang]
    }));
}

function buildProject(data, slug) {
  const realised = S.form.status === 'realise';
  const type = S.form.type;
  const photos = S.photos.length;
  const card = {
    img: 'assets/img/' + slug + '-1-sm.jpg',
    w: 800, h: 1000,
    cats: (TYPE_CATS[type] || []).concat(realised ? ['realise'] : []),
    label: {}, title: {}, text: {}, alt: {}
  };
  const pages = {};

  for (const lang of ['fr', 'en', 'ar']) {
    const t = T[lang];
    const c = textFor(lang);
    const typeLabel = t.types[type];
    const statusLabel = realised ? t.statusRealised : t.statusConcept;
    const chip = realised ? t.chipRealised : t.chipConcept;
    const date = longDate(lang);
    const paras = paragraphs(c.desc);
    const lead = paras[0] || c.name;

    card.label[lang] = realised ? t.statusRealised : typeLabel;
    card.title[lang] = c.name;
    card.text[lang] = firstSentence(c.desc);
    card.alt[lang] = c.name + ' — ' + c.place;

    const prose = [{ h2: t.proseH2, style: 'margin-top:0' }].concat(paras.map(p => ({ p: esc(p) })));

    const figures = [];
    for (let i = 1; i < photos; i++) {
      figures.push({
        img: 'assets/img/' + slug + '-' + (i + 1) + '.jpg',
        alt: c.name + ' — ' + c.place,
        w: 1600, h: 1200,
        label: chip,
        title: photos > 2 ? c.name + ' · ' + (i + 1) : c.name
      });
    }

    pages[lang] = {
      title: t.title(c.name, typeLabel),
      desc: firstSentence(c.desc) || lead,
      eyebrow: typeLabel + ' · ' + c.place,
      h1: c.name,
      lead: lead,
      meta: [
        { k: t.metaType, v: typeLabel },
        { k: t.metaPlace, v: c.place },
        { k: t.metaStatus, v: statusLabel },
        { k: t.metaDate, v: date }
      ],
      meta_cls: 'meta meta--four',
      hero: { img: 'assets/img/' + slug + '-1.jpg', alt: c.name + ' — ' + c.place, w: 1600, h: 1000 },
      chip: chip,
      notice: realised ? t.noticeRealised : (photos > 1 ? t.noticeConceptPlural : t.noticeConcept),
      prose: prose,
      aside: [
        { eyebrow: t.source },
        { note: t.sourceNote(date) }
      ],
      gallery: figures.length ? { num: null, h2: null, lead: null, tone: 'beige', cls: 'gallery gallery--two', figures: figures } : null,
      next: { eyebrow: t.nextEyebrow, h2: t.nextH2, style: 'cards--proj', cards: nextCards(data, lang, slug) },
      cta: t.cta
    };
  }

  return { slug: slug, card: card, pages: pages };
}

async function buildImages(slug, onStep) {
  const files = [];
  for (let i = 0; i < S.photos.length; i++) {
    const img = await loadImage(S.photos[i].file);
    if (i === 0) {
      files.push({ path: 'assets/img/' + slug + '-1.jpg', blob: await cropTo(img, 1600, 1000, 0.82) });
      files.push({ path: 'assets/img/' + slug + '-1-sm.jpg', blob: await cropTo(img, 800, 1000, 0.8) });
    } else {
      files.push({ path: 'assets/img/' + slug + '-' + (i + 1) + '.jpg', blob: await cropTo(img, 1600, 1200, 0.8) });
    }
    onStep && onStep(i + 1, S.photos.length);
  }
  return files;
}

/* ---------------------------------------------------------------- publication */
function runStep(key, state) {
  const step = S.run.find(s => s.key === key);
  if (step) step.state = state;
  renderRun();
}

function renderRun() {
  const list = $('#run-list');
  if (!list) return;
  list.innerHTML = S.run.map(s => {
    const mark = s.state === 'done' ? '✓' : s.state === 'on' ? '·' : '';
    return '<li class="' + (s.state || '') + '"><span class="dot">' + mark + '</span><span>' + esc(s.label) + '</span></li>';
  }).join('');
  const total = S.run.length;
  const done = S.run.filter(s => s.state === 'done').length;
  const bar = $('#run-bar');
  if (bar) bar.style.width = Math.round((done / total) * 100) + '%';
}

async function publish() {
  S.view = 'publishing';
  S.error = '';
  S.run = [
    { key: 'read', label: 'بنقرا المشاريع الموجودة', state: 'on' },
    { key: 'prepare', label: 'بنجهز الصور', state: '' },
    { key: 'upload', label: 'بنرفع الصور', state: '' },
    { key: 'write', label: 'بنكتب بيانات المشروع', state: '' },
    { key: 'commit', label: 'بننشر على الموقع', state: '' }
  ];
  render();

  try {
    const contents = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/contents/' + CFG.dataPath + '?ref=' + CFG.branch);
    const data = JSON.parse(b64ToUtf8(contents.content));
    const ref = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/ref/heads/' + CFG.branch);
    const head = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/commits/' + ref.object.sha);
    runStep('read', 'done');

    const slug = nextSlug(data);
    const project = buildProject(data, slug);
    runStep('prepare', 'on');
    const images = await buildImages(slug, (i, n) => {
      const s = S.run.find(x => x.key === 'prepare');
      if (s) { s.label = 'بنجهز الصور (' + i + '/' + n + ')'; renderRun(); }
    });
    runStep('prepare', 'done');

    runStep('upload', 'on');
    const tree = [];
    for (let i = 0; i < images.length; i++) {
      const f = images[i];
      const b64 = bytesToB64(new Uint8Array(await f.blob.arrayBuffer()));
      const blob = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/blobs', {
        method: 'POST', body: { content: b64, encoding: 'base64' }
      });
      tree.push({ path: f.path, mode: '100644', type: 'blob', sha: blob.sha });
      const s = S.run.find(x => x.key === 'upload');
      if (s) { s.label = 'بنرفع الصور (' + (i + 1) + '/' + images.length + ')'; renderRun(); }
    }
    runStep('upload', 'done');

    runStep('write', 'on');
    data.projects.unshift(project);
    data.site = data.site || {};
    data.site.lastmod = todayParts().iso;
    const jsonB64 = utf8ToB64(JSON.stringify(data, null, 2) + '\n');
    const dataBlob = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/blobs', {
      method: 'POST', body: { content: jsonB64, encoding: 'base64' }
    });
    tree.push({ path: CFG.dataPath, mode: '100644', type: 'blob', sha: dataBlob.sha });
    runStep('write', 'done');

    runStep('commit', 'on');
    const newTree = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/trees', {
      method: 'POST', body: { base_tree: head.tree.sha, tree: tree }
    });
    const name = textFor('fr').name || textFor('ar').name;
    const commit = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/commits', {
      method: 'POST',
      body: {
        message: 'مشروع جديد: ' + name + '\n\nالصور وبيانات المشروع.' + panelBody(slug),
        tree: newTree.sha,
        parents: [ref.object.sha]
      }
    });
    await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/refs/heads/' + CFG.branch, {
      method: 'PATCH', body: { sha: commit.sha, force: false }
    });
    runStep('commit', 'done');

    S.result = {
      slug: slug,
      page: CFG.site + slug + '.html',
      commit: 'https://github.com/' + CFG.owner + '/' + CFG.repo + '/commit/' + commit.sha
    };
    S.view = 'done';
    render();
  } catch (err) {
    S.error = apiErrorText(err);
    S.view = 'failed';
    render();
  }
}

/* ------------------------------------------------ écrire la donnée seule */
function panelBody(slug) {
  return '\n\nDepuis /admin.' + (slug ? '\nSlug: ' + slug : '');
}

async function commitData(mutate, message, files, slug) {
  S.view = 'publishing';
  S.error = '';
  S.run = [
    { key: 'read', label: 'بنقرا المشاريع', state: 'on' },
    { key: 'write', label: 'بنكتب التعديل', state: '' },
    { key: 'commit', label: 'بننشر على الموقع', state: '' }
  ];
  if (files && files.length) S.run.splice(1, 0, { key: 'upload', label: 'بنرفع الصورة', state: '' });
  render();
  try {
    const contents = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/contents/' + CFG.dataPath + '?ref=' + CFG.branch);
    const data = JSON.parse(b64ToUtf8(contents.content));
    mutate(data);
    data.site = data.site || {};
    data.site.lastmod = todayParts().iso;
    runStep('read', 'done');

    const ref = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/ref/heads/' + CFG.branch);
    const head = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/commits/' + ref.object.sha);

    const entries = [];
    if (files && files.length) {
      runStep('upload', 'on');
      for (const f of files) {
        const b64 = bytesToB64(new Uint8Array(await f.blob.arrayBuffer()));
        const up = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/blobs', {
          method: 'POST', body: { content: b64, encoding: 'base64' }
        });
        entries.push({ path: f.path, mode: '100644', type: 'blob', sha: up.sha });
      }
      runStep('upload', 'done');
    }

    runStep('write', 'on');
    const blob = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/blobs', {
      method: 'POST', body: { content: utf8ToB64(JSON.stringify(data, null, 2) + '\n'), encoding: 'base64' }
    });
    entries.push({ path: CFG.dataPath, mode: '100644', type: 'blob', sha: blob.sha });
    const tree = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/trees', {
      method: 'POST', body: { base_tree: head.tree.sha, tree: entries }
    });
    runStep('write', 'done');
    runStep('commit', 'on');
    const commit = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/commits', {
      method: 'POST', body: { message: message + panelBody(slug), tree: tree.sha, parents: [ref.object.sha] }
    });
    await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/refs/heads/' + CFG.branch, {
      method: 'PATCH', body: { sha: commit.sha, force: false }
    });
    runStep('commit', 'done');
    S.data = data;
    S.view = S.current ? 'project' : 'home';
    S.notice = 'اتحفظ. الموقع بيتحدث في خلال دقيقة.';
    render();
  } catch (err) {
    S.error = apiErrorText(err);
    S.view = S.current ? 'project' : 'home';
    render();
  }
}

function nameOf(slug) {
  const p = projectBySlug(S.data, slug);
  const t = p && p.card && p.card.title;
  return (t && (t.ar || t.fr || t.en)) || slug;
}

/* remettre le fichier de données dans l'état d'avant un commit du panneau.
   Le contenu vient du commit parent : c'est un nouveau commit, l'historique
   reste entier et rien n'est perdu. */
async function doUndo() {
  const target = S.undo && S.undo.sha;
  if (!target) return;
  S.view = 'publishing';
  S.error = '';
  S.run = [
    { key: 'read', label: 'بنقرا النسخة اللي قبل التعديل', state: 'on' },
    { key: 'write', label: 'بنجهز ملف المشاريع', state: '' },
    { key: 'commit', label: 'بنرجّع على الموقع', state: '' }
  ];
  render();
  try {
    const c = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/commits/' + target);
    const parent = (c.parents && c.parents[0] && c.parents[0].sha) || null;
    if (!parent) throw new ApiError(422, 'no parent');
    const old = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/contents/' + CFG.dataPath + '?ref=' + parent);
    const text = b64ToUtf8(old.content);
    JSON.parse(text); /* on vérifie que c'est bien du JSON avant d'écrire */
    runStep('read', 'done');
    runStep('write', 'on');

    const ref = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/ref/heads/' + CFG.branch);
    const head = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/commits/' + ref.object.sha);
    const blob = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/blobs', {
      method: 'POST', body: { content: utf8ToB64(text), encoding: 'base64' }
    });
    const tree = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/trees', {
      method: 'POST',
      body: { base_tree: head.tree.sha, tree: [{ path: CFG.dataPath, mode: '100644', type: 'blob', sha: blob.sha }] }
    });
    runStep('write', 'done');
    runStep('commit', 'on');
    const msg = 'رجوع عن التعديل: ' + ((S.undo && S.undo.message) || '') + '\n\nDepuis /admin.';
    const commit = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/commits', {
      method: 'POST', body: { message: msg, tree: tree.sha, parents: [ref.object.sha] }
    });
    await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/refs/heads/' + CFG.branch, {
      method: 'PATCH', body: { sha: commit.sha, force: false }
    });
    runStep('commit', 'done');

    S.data = JSON.parse(text);
    S.undo = null;
    S.log = null;
    S.view = 'log';
    S.notice = 'رجعت لحالها قبل التعديل ده. الموقع بيتحدث في خلال دقيقة.';
    render();
    loadLog();
  } catch (err) {
    S.error = apiErrorText(err);
    S.view = 'undo';
    render();
  }
}

/* remplacer la couverture : nouveaux noms de fichiers, pour que les
   navigateurs ne gardent pas l'ancienne image en cache */
function pickCover() {
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = 'image/*';
  input.onchange = async () => {
    const file = input.files && input.files[0];
    if (!file) return;
    const slug = S.current;
    view().innerHTML = '<div class="page"><h1>بنجهز الصورة…</h1></div>';
    try {
      const img = await loadImage(file);
      const hero = await cropTo(img, 1600, 1000, 0.82);
      const card = await cropTo(img, 800, 1000, 0.8);
      const stamp = Date.now().toString(36);
      const base = 'assets/img/' + slug + '-cover-' + stamp;
      const files = [
        { path: base + '.jpg', blob: hero },
        { path: base + '-sm.jpg', blob: card }
      ];
      commitData(data => {
        const q = data.projects.find(x => x.slug === slug);
        if (!q) return;
        q.card = q.card || {};
        q.card.img = base + '-sm.jpg';
        q.card.w = 800; q.card.h = 1000;
        for (const lang of ['fr', 'en', 'ar']) {
          const page = (q.pages || {})[lang];
          if (!page) continue;
          page.hero = page.hero || {};
          page.hero.img = base + '.jpg';
          page.hero.w = 1600; page.hero.h = 1000;
        }
      }, 'تغيير صورة الغلاف: ' + nameOf(slug), files, slug);
    } catch (err) {
      S.error = 'الصورة دي مش مفتوحة. جرّب صورة تانية.';
      S.view = 'project';
      render();
    }
  };
  input.click();
}

/* enregistrer _data/site.json : mêmes étapes que la donnée des projets,
   sur un autre fichier */
async function saveContacts() {
  const s = S.site;
  const bad = [];
  if (!/^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$/.test(s.email || '')) bad.push('البريد الإلكتروني');
  for (const key of Object.keys(s.contacts || {})) {
    const c = s.contacts[key];
    const d = derive(c.display);
    const digits = (c.display || '').replace(/[^\d]/g, '');
    if (!/^\s*\+/.test(c.display || '') || digits.length < 8 || digits.length > 15) {
      bad.push('الرقم — ' + c.label.ar);
      continue;
    }
    c.tel = d.tel;
    c.whatsapp = d.whatsapp;
  }
  for (const key of ['markets', 'address', 'tagline']) {
    const t = s[key] || {};
    for (const lang of ['fr', 'en', 'ar']) {
      if (!String(t[lang] || '').trim()) bad.push(key + ' — ' + lang.toUpperCase());
    }
  }
  if (bad.length) {
    S.error = 'راجع: ' + bad.join(' · ') + '. الرقم لازم يبدأ بـ + ويكون بين ٨ و١٥ رقم.';
    render();
    return;
  }
  S.view = 'publishing';
  S.error = '';
  S.run = [
    { key: 'read', label: 'بنقرا البيانات', state: 'done' },
    { key: 'write', label: 'بنكتب بيانات التواصل', state: 'on' },
    { key: 'commit', label: 'بننشر على الموقع', state: '' }
  ];
  render();
  try {
    const ref = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/ref/heads/' + CFG.branch);
    const head = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/commits/' + ref.object.sha);
    const blob = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/blobs', {
      method: 'POST', body: { content: utf8ToB64(JSON.stringify(s, null, 2) + '\n'), encoding: 'base64' }
    });
    const tree = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/trees', {
      method: 'POST', body: { base_tree: head.tree.sha, tree: [{ path: CFG.sitePath, mode: '100644', type: 'blob', sha: blob.sha }] }
    });
    runStep('write', 'done');
    runStep('commit', 'on');
    const commit = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/commits', {
      method: 'POST', body: { message: 'بيانات التواصل اتعدلت' + panelBody(''), tree: tree.sha, parents: [ref.object.sha] }
    });
    await api('/repos/' + CFG.owner + '/' + CFG.repo + '/git/refs/heads/' + CFG.branch, {
      method: 'PATCH', body: { sha: commit.sha, force: false }
    });
    runStep('commit', 'done');
    S.view = 'home';
    S.notice = 'اتحفظ. الموقع بيتحدث في خلال دقيقة.';
    render();
  } catch (err) {
    S.error = apiErrorText(err);
    S.view = 'contacts';
    render();
  }
}

function projectBySlug(data, slug) {
  return (data.projects || []).find(p => p.slug === slug) || null;
}

/* ---------------------------------------------------------------- rendu */
function dock(primary, secondary) {
  const p = primary ? '<button class="btn btn--solid" type="button" data-action="' + primary.action + '"' +
    (primary.disabled ? ' disabled' : '') + '>' + esc(primary.label) + '</button>' : '';
  const s = secondary ? '<button class="btn btn--second" type="button" data-action="' +
    secondary.action + '">' + esc(secondary.label) + '</button>' : '';
  return '<div class="dock">' + p + s + '</div>';
}

function stepBar(n) {
  let html = '<div class="steps">';
  for (let i = 1; i <= 4; i++) html += '<span class="' + (i <= n ? 'on' : '') + '"></span>';
  html += '</div><p class="steps-label">خطوة ' + n + ' من 4</p>';
  return html;
}

function renderGate() {
  return '<div class="page">' +
    '<p class="eyebrow">البداية</p>' +
    '<h1>اربط اللوحة بحسابك</h1>' +
    '<p class="lead">اللوحة بتحفظ التعديلات في جيت هاب على طول، من غير سيرفر. محتاجة مفتاح واحد بيتعمل مرة واحدة، ويفضل على الموبايل بتاعك انت بس.</p>' +
    '<div class="sheet">' +
      '<h2>هات المفتاح من جيت هاب</h2>' +
      '<ol class="small steps-gate">' +
        '<li>افتح جيت هاب من الزرار اللي تحت.</li>' +
        '<li>تحت خالص في الإعدادات:<span class="path" dir="ltr">Settings → Developer settings → Personal access tokens → Fine-grained tokens</span>وبعدين اضغط <b dir="ltr">Generate new token</b></li>' +
        '<li>الاسم <b>SK ATELIER admin</b>، والصلاحية <b>سنة</b>.</li>' +
        '<li><span class="path" dir="ltr">Repository access → Only select repositories → sk-atelier</span></li>' +
        '<li><span class="path" dir="ltr">Repository permissions → Contents → Read and write</span>وبعدين اضغط <b dir="ltr">Generate token</b></li>' +
        '<li>انسخ المفتاح اللي هيظهر (بيظهر مرة واحدة بس) والصقه تحت.</li>' +
      '</ol>' +
      '<a class="btn" href="https://github.com/settings/personal-access-tokens/new" target="_blank" rel="noopener noreferrer">افتح جيت هاب</a>' +
    '</div>' +
    '<div class="field field--ltr">' +
      '<label for="tok"><span>المفتاح</span><span class="opt">github_pat_…</span></label>' +
      '<input id="tok" type="password" autocomplete="off" spellcheck="false" placeholder="github_pat_…">' +
      '<span class="hint">المفتاح بيتحفظ في المتصفح بتاعك بس، ومش بيتبعت لحاجة غير جيت هاب.</span>' +
    '</div>' +
    (S.error ? '<p class="warn">' + esc(S.error) + '</p>' : '') +
    dock({ action: 'connect', label: 'دخول' }) +
  '</div>';
}

function renderHome() {
  const projects = (S.data && S.data.projects) || [];
  const rows = projects.map(p => {
    const c = p.card || {};
    const img = c.img ? '<img src="../' + esc(c.img) + '" alt="" loading="lazy">' : '';
    const title = (c.title && (c.title.fr || c.title.ar)) || p.slug;
    const label = (c.label && (c.label.fr || c.label.ar)) || '';
    const state = p.hidden ? ' · مخفي' : '';
    return '<button class="proj" type="button" data-action="open-project" data-slug="' + esc(p.slug) + '">' +
      '<div class="thumb">' + img + '</div><div class="txt">' +
      '<span class="tag">' + esc(label) + state + '</span><b>' + esc(title) + '</b>' +
      '<small dir="ltr">' + esc(p.slug) + '.html</small></div><span class="chev">›</span></button>';
  }).join('');

  return '<div class="page">' +
    '<p class="eyebrow">المشاريع</p>' +
    '<h1>' + projects.length + ' مشروع على الموقع</h1>' +
    '<p class="lead">تقدر تضيف مشروع جديد بصوره من هنا. باقي التعديلات هتيجي بعدين، واحدة واحدة.</p>' +
    '<div class="sheet" style="padding-block:6px">' + (rows || '<p class="small">مفيش مشاريع مقروءة.</p>') + '</div>' +
    '<p style="margin:0 0 4px"><button class="btn--link" type="button" data-action="open-contacts">بيانات التواصل ›</button></p>' +
    '<p style="margin:0 0 8px"><button class="btn--link" type="button" data-action="open-log">آخر التعديلات ›</button></p>' +
    (S.notice ? '<p class="note">' + esc(S.notice) + '</p>' : '') +
    dock({ action: 'new', label: 'مشروع جديد' }) +
  '</div>';
}

function renderProject() {
  const list = (S.data && S.data.projects) || [];
  const i = list.findIndex(p => p.slug === S.current);
  const p = i >= 0 ? list[i] : null;
  if (!p) { S.view = 'home'; return renderHome(); }
  const c = p.card || {};
  const img = c.img ? '<img src="../' + esc(c.img) + '" alt="" loading="lazy">' : '';
  const title = (c.title && (c.title.fr || c.title.ar)) || p.slug;
  const label = (c.label && (c.label.fr || c.label.ar)) || '';
  const hidden = !!p.hidden;

  return '<div class="page">' +
    '<p class="eyebrow">المشروع</p>' +
    '<h1>' + esc(title) + '</h1>' +
    '<p class="small" dir="ltr">' + esc(p.slug) + '.html</p>' +
    '<div class="sheet" style="display:flex;gap:16px;align-items:center">' +
      '<div class="thumb" style="width:72px;height:90px;flex:none;background:var(--beige);overflow:hidden">' + img + '</div>' +
      '<div><span class="tag">' + esc(label) + '</span>' +
      '<p class="small" style="margin:6px 0 0">' + (hidden ? 'مخفي: مش ظاهر على الموقع' : 'ظاهر على الموقع') + '</p>' +
      '<p class="small" style="margin:2px 0 0">ترتيبه في البورتفوليو: ' + (i + 1) + ' من ' + list.length + '</p></div>' +
    '</div>' +
    '<div class="sheet">' +
      '<h2>البيانات</h2>' +
      '<p class="small" style="margin-bottom:12px">الاسم، والسطر اللي في البورتفوليو، والمكان، والنوع.</p>' +
      '<button class="btn" type="button" data-action="edit-project">تعديل البيانات</button>' +
    '</div>' +
    '<div class="sheet">' +
      '<h2>الترتيب</h2>' +
      '<p class="small" style="margin-bottom:12px">الترتيب هو ترتيب الكروت في صفحة البورتفوليو. الأول هو اللي فوق.</p>' +
      '<div style="display:flex;gap:10px">' +
        '<button class="btn" type="button" data-action="move" data-dir="-1"' + (i === 0 ? ' disabled' : '') + '>قدّم</button>' +
        '<button class="btn" type="button" data-action="move" data-dir="1"' + (i === list.length - 1 ? ' disabled' : '') + '>أخّر</button>' +
      '</div>' +
    '</div>' +
    '<div class="sheet">' +
      '<h2>الظهور</h2>' +
      '<p class="small" style="margin-bottom:12px">' + (hidden
        ? 'المشروع مخفي: صفحته اتشالت من الموقع ومش موجود في البورتفوليو. البيانات والصور لسه محفوظة.'
        : 'لو خفيته، صفحته بتتشال من الموقع ومش بيظهر في البورتفوليو، وتقدر ترجّعه في أي وقت.') + '</p>' +
      '<button class="btn" type="button" data-action="toggle-hidden">' + (hidden ? 'رجّعه للموقع' : 'اخفيه من الموقع') + '</button>' +
    '</div>' +
    '<div class="sheet">' +
      '<h2>الغلاف</h2>' +
      '<p class="small" style="margin-bottom:12px">الصورة الأولى اللي بتظهر في البورتفوليو وفي رأس الصفحة.</p>' +
      '<button class="btn" type="button" data-action="pick-cover">غيّر صورة الغلاف</button>' +
    '</div>' +
    '<div class="sheet">' +
      '<h2>المسح</h2>' +
      '<p class="small" style="margin-bottom:12px">يمسح المشروع من الموقع. الصور تفضل محفوظة، وتقدر ترجّعه من السجل.</p>' +
      '<button class="btn" type="button" data-action="delete-1">امسح المشروع</button>' +
    '</div>' +
    (S.error ? '<p class="warn">' + esc(S.error) + '</p>' : '') +
    (S.notice ? '<p class="note">' + esc(S.notice) + '</p>' : '') +
    dock({ action: 'back-home', label: 'رجوع' }) +
  '</div>';
}

function arDigits(n) {
  return String(n).replace(/[0-9]/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
}

async function loadLog() {
  try {
    const commits = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/commits?sha=' + CFG.branch + '&per_page=40');
    S.log = commits.filter(c => (c.commit.message || '').indexOf('Depuis /admin') !== -1).slice(0, 12);
  } catch (err) {
    S.error = apiErrorText(err);
    S.log = [];
  }
  render();
}

function shortDate(iso) {
  const d = new Date(iso);
  const h = d.getHours();
  const suffix = h < 12 ? 'ص' : 'م';
  const h12 = h % 12 === 0 ? 12 : h % 12;
  const mm = String(d.getMinutes()).padStart(2, '0');
  return arDigits(d.getDate()) + ' ' + MONTHS.ar[d.getMonth()] + ' ' + arDigits(d.getFullYear()) +
    ' · ' + arDigits(h12) + ':' + arDigits(mm) + ' ' + suffix;
}

/* ---------------------------------------------- modification d'un projet */
const PLACE_KEYS = { fr: ['Lieu'], en: ['Location'], ar: ['المكان'] };

function inferType(p) {
  const cats = (p.card && p.card.cats) || [];
  if (cats.indexOf('concept') !== -1) return 'concept3d';
  if (cats.indexOf('execution') !== -1) return 'execution';
  if (cats.indexOf('commercial') !== -1) return 'commercial';
  if (cats.indexOf('architecture') !== -1) return 'architecture';
  return 'interieur';
}

function inferStatus(p) {
  const cats = (p.card && p.card.cats) || [];
  return cats.indexOf('realise') !== -1 ? 'realise' : 'concept';
}

function placeOf(p, lang) {
  const meta = (p.pages && p.pages[lang] && p.pages[lang].meta) || [];
  const hit = meta.find(m => PLACE_KEYS[lang].indexOf(m.k) !== -1);
  return hit ? hit.v : '';
}

function startEdit() {
  const p = projectBySlug(S.data, S.current);
  if (!p) return;
  const e = { name: {}, place: {}, text: {}, type: inferType(p), status: inferStatus(p) };
  for (const lang of ['fr', 'en', 'ar']) {
    e.name[lang] = (p.card && p.card.title && p.card.title[lang]) || '';
    e.text[lang] = (p.card && p.card.text && p.card.text[lang]) || '';
    e.place[lang] = placeOf(p, lang);
  }
  S.edit = e;
  S.error = '';
  S.notice = '';
  S.view = 'edit';
  render();
}

function saveEdit() {
  const slug = S.current;
  const e = S.edit;
  commitData(data => {
    const q = data.projects.find(x => x.slug === slug);
    if (!q) return;
    const realised = e.status === 'realise';
    q.card = q.card || {};
    /* un projet « réalisé » n'est plus un concept : les deux filtres du
       portfolio ne doivent pas se contredire */
    const base = (q.card.cats || []).filter(c => c !== 'concept' && c !== 'realise');
    const tcats = (TYPE_CATS[e.type] || []).filter(c => c !== 'realise' && !(realised && c === 'concept'));
    q.card.cats = Array.from(new Set(base.concat(tcats).concat(realised ? ['realise'] : [])));

    for (const lang of ['fr', 'en', 'ar']) {
      const t = T[lang];
      q.card.label = q.card.label || {};
      q.card.title = q.card.title || {};
      q.card.text = q.card.text || {};
      q.card.label[lang] = realised ? t.statusRealised : t.types[e.type];

      const name = (e.name[lang] || '').trim();
      if (name) {
        q.card.title[lang] = name;
        const page = (q.pages || {})[lang];
        if (page) {
          const oldH1 = page.h1 || '';
          page.h1 = name;
          /* le titre de l'onglet ne suit que s'il était bâti sur l'ancien h1 */
          if (oldH1 && (page.title || '').indexOf(oldH1) === 0) {
            page.title = name + page.title.slice(oldH1.length);
          }
        }
      }
      const text = (e.text[lang] || '').trim();
      if (text) q.card.text[lang] = text;

      const place = (e.place[lang] || '').trim();
      const page = (q.pages || {})[lang];
      if (page) {
        if (place) {
          const m = (page.meta || []).find(x => PLACE_KEYS[lang].indexOf(x.k) !== -1);
          if (m) m.v = place;
        }
        page.chip = realised ? t.chipRealised : t.chipConcept;
        const sm = (page.meta || []).find(x => x.k === t.metaStatus);
        if (sm) sm.v = realised ? t.statusRealised : t.statusConcept;
        const many = page.gallery && page.gallery.figures && page.gallery.figures.length > 1;
        page.notice = realised ? t.noticeRealised : (many ? t.noticeConceptPlural : t.noticeConcept);
      }
    }
  }, 'تعديل مشروع: ' + nameOf(slug), null, slug);
}

function renderEdit() {
  const e = S.edit;
  if (!e) { S.view = 'project'; return renderProject(); }
  const chipsType = TYPE_ORDER.map(k =>
    '<button class="chip-btn" type="button" data-action="edit-type" data-value="' + k + '" aria-pressed="' +
    (e.type === k) + '">' + esc(T.ar.types[k]) + '</button>').join('');
  const chipsStatus = [['concept', 'تصور 3D'], ['realise', 'منفّذ']].map(([k, label]) =>
    '<button class="chip-btn" type="button" data-action="edit-status" data-value="' + k + '" aria-pressed="' +
    (e.status === k) + '">' + label + '</button>').join('');

  const field = (kind, lang, label, ltr) =>
    '<div class="field' + (ltr ? ' field--ltr' : '') + '">' +
    '<label for="e-' + kind + '-' + lang + '"><span>' + esc(label) + '</span></label>' +
    '<input id="e-' + kind + '-' + lang + '" data-edit="' + kind + '.' + lang + '" value="' + esc(e[kind][lang] || '') + '">' +
    '</div>';

  return '<div class="page">' +
    '<p class="eyebrow">تعديل</p>' +
    '<h1>تعديل المشروع</h1>' +
    '<p class="lead">بتعدّل الاسم، والسطر اللي بيظهر في البورتفوليو، والمكان، والنوع. النصوص الطويلة في صفحة المشروع زي ما هي.</p>' +
    '<div class="sheet">' +
      field('name', 'ar', 'الاسم بالعربي') +
      field('text', 'ar', 'السطر في البورتفوليو (بالعربي)') +
      field('place', 'ar', 'المكان') +
      '<details class="lang"><summary>الفرنسي والإنجليزي</summary><div class="body">' +
        field('name', 'fr', 'Nom en français', true) +
        field('text', 'fr', 'Ligne du portfolio (français)', true) +
        field('place', 'fr', 'Lieu', true) +
        field('name', 'en', 'Name in English', true) +
        field('text', 'en', 'Portfolio line (English)', true) +
        field('place', 'en', 'Location', true) +
      '</div></details>' +
    '</div>' +
    '<div class="sheet">' +
      '<h2>النوع</h2><div class="chips">' + chipsType + '</div>' +
      '<h2 style="margin-top:22px">الحالة</h2><div class="chips">' + chipsStatus + '</div>' +
      '<p class="small" style="margin-top:14px">لو غيّرت الحالة، الموقع بيغيّر التنبيه اللي تحت الصورة معاها.</p>' +
    '</div>' +
    dock({ action: 'save-edit', label: 'احفظ' }, { action: 'back-project', label: 'رجوع' }) +
  '</div>';
}

function renderUndo() {
  const u = S.undo || {};
  const who = u.slug ? nameOf(u.slug) : '';
  return '<div class="page">' +
    '<p class="eyebrow">تأكيد</p>' +
    '<h1' + (who ? ' class="name"' : '') + '>' + (who ? '«' + esc(who) + '»' : 'ترجّع اللي قبل التعديل ده؟') + '</h1>' +
    (who ? '<p class="lead">ترجّع اللي قبل التعديل ده؟</p>' : '') +
    '<div class="sheet"><p style="margin:0 0 6px" class="small">التعديل:</p>' +
      '<p style="margin:0;font-family:var(--serif);font-size:18px">' + esc(u.message || '') + '</p>' +
      '<p class="small" style="margin:12px 0 0">' + esc(shortDate(u.date || new Date().toISOString())) + '</p></div>' +
    '<div class="sheet"><p style="margin:0">هيرجع ملف المشاريع زي ما كان قبل التعديل ده بالظبط.' +
      ' يعني الاسم والصور والترتيب والحالة بيرجعوا لحالهم اللي كانوا عليه ساعتها.</p>' +
      '<p class="small" style="margin:12px 0 0">أي تعديل عملته بعده على نفس الملف هيترجع كمان. ' +
      'الصور اللي اترفعت قبل كده بتفضل محفوظة في المخزن ومش بتتمسح.</p></div>' +
    (S.error ? '<p class="warn">' + esc(S.error) + '</p>' : '') +
    dock({ action: 'do-undo', label: 'أيوه، رجّع' }, { action: 'cancel-undo', label: 'لا' }) +
  '</div>';
}

function renderDelete(step) {
  const name = nameOf(S.current);
  if (step === 1) {
    return '<div class="page">' +
      '<p class="eyebrow">مسح</p>' +
      '<h1>تمسح «' + esc(name) + '»؟</h1>' +
      '<p class="lead">المشروع هيختفي من البورتفوليو، وصفحته هتتشال من الموقع.</p>' +
      '<p class="small">تقدر ترجّعه بعد كده من «آخر التعديلات» لو غيرت رأيك.</p>' +
      dock({ action: 'delete-2', label: 'أيوه، امسح' }, { action: 'back-project', label: 'لا' }) +
    '</div>';
  }
  return '<div class="page">' +
    '<p class="eyebrow">تأكيد أخير</p>' +
    '<h1 class="name">«' + esc(name) + '»</h1>' +
    '<div class="sheet"><p style="margin:0">الصفحة هتتشال من الموقع، والصور هتفضل محفوظة في المخزن.</p></div>' +
    '<p class="small">مش هيتأثر أي مشروع تاني.</p>' +
    (S.error ? '<p class="warn">' + esc(S.error) + '</p>' : '') +
    dock({ action: 'delete-go', label: 'امسح خلاص' }, { action: 'back-project', label: 'لا' }) +
  '</div>';
}

/* tel: et wa.me se déduisent du numéro affiché : une seule chose à taper,
   donc aucune façon de les faire diverger */
function derive(display) {
  const plus = /^\s*\+/.test(display || '');
  const digits = String(display || '').replace(/[^\d]/g, '');
  return {
    tel: digits ? (plus ? '+' + digits : digits) : '',
    whatsapp: digits
  };
}

function txt(key, lang, label, multiline, ltr) {
  const table = (S.site && S.site[key]) || {};
  const v = table[lang] || '';
  const cls = 'field' + (ltr ? ' field--ltr' : '');
  return '<div class="' + cls + '">' +
    '<label><span>' + esc(label) + '</span><span class="opt">' + lang.toUpperCase() + '</span></label>' +
    (multiline
      ? '<textarea data-text="' + key + '.' + lang + '">' + esc(v) + '</textarea>'
      : '<input data-text="' + key + '.' + lang + '" value="' + esc(v) + '">') +
    '</div>';
}

function renderContacts() {
  if (!S.site) return '<div class="page"><h1>بنقرا البيانات…</h1></div>';
  const c = S.site.contacts || {};
  const block = key => {
    const k = c[key];
    if (!k) return '';
    return '<div class="sheet">' +
      '<h2>' + esc(k.label.ar) + '</h2>' +
      '<p class="small" style="margin-bottom:14px">الاسم اللي بيظهر جنب الرقم في الموقع: «' + esc(k.label.ar) + '» — ثابت، مش بيتغير من هنا.</p>' +
      '<div class="field field--ltr"><label><span>الرقم زي ما بيظهر في الموقع</span><span class="opt">بتبدأ بـ +</span></label>' +
        '<input data-site="' + key + '.display" value="' + esc(k.display) + '" dir="ltr" inputmode="tel"></div>' +
      '<p class="derived">الاتصال: <span dir="ltr">' + esc(derive(k.display).tel) + '</span></p>' +
      '<p class="derived">واتساب: <span dir="ltr">' + esc(derive(k.display).whatsapp) + '</span></p>' +
      '<p class="small" style="margin:0">الاتنين بيتحسبوا من الرقم اللي فوق، مش بيتكتبوا هنا.</p>' +
    '</div>';
  };
  return '<div class="page">' +
    '<p class="eyebrow">بيانات التواصل</p>' +
    '<h1>بيانات التواصل</h1>' +
    '<p class="lead">الأرقام دي بتتغير في كل صفحات الموقع مرة واحدة: الفوتر، وأزرار الاتصال، وواتساب، ونموذج طلب السعر.</p>' +
    '<div class="sheet">' +
      '<h2>البريد الإلكتروني</h2>' +
      '<div class="field field--ltr"><label><span>Email</span></label>' +
        '<input data-site="email" value="' + esc(S.site.email || '') + '" dir="ltr"></div>' +
    '</div>' +
    block('tunisie') + block('egypte') +
    '<div class="sheet">' +
      '<h2>نصوص قصيرة في كل الصفحات</h2>' +
      '<p class="small" style="margin-bottom:14px">السطر اللي تحت اللوجو في الفوتر، وسطر المكان، والجملة اللي بتعرّف الورشة.</p>' +
      txt('markets', 'ar', 'سطر المكان', false) +
      txt('address', 'ar', 'العنوان', false) +
      txt('tagline', 'ar', 'الجملة التعريفية', true) +
      '<details class="lang"><summary>الفرنسي والإنجليزي</summary><div class="body">' +
        txt('markets', 'fr', 'Ligne des villes', false, true) +
        txt('address', 'fr', 'Adresse', false, true) +
        txt('tagline', 'fr', 'Phrase de présentation', true, true) +
        txt('markets', 'en', 'Cities line', false, true) +
        txt('address', 'en', 'Address', false, true) +
        txt('tagline', 'en', 'Intro sentence', true, true) +
      '</div></details>' +
    '</div>' +
    '<p class="note">بعد الحفظ، الموقع بيتحدث في خلال دقيقة. لو رقم غلط، ارجع من «آخر التعديلات».</p>' +
    (S.error ? '<p class="warn">' + esc(S.error) + '</p>' : '') +
    dock({ action: 'save-contacts', label: 'احفظ' }, { action: 'back-home', label: 'رجوع' }) +
  '</div>';
}

function renderLog() {
  if (S.log === null) return '<div class="page"><h1>بنقرا السجل…</h1></div>';
  const rows = S.log.map(c => {
    const first = (c.commit.message || '').split('\n')[0];
    const open = S.openCommit === c.sha;
    let files = '';
    if (open) {
      if (S.files === null) files = '<p class="small">بنقرا الملفات…</p>';
      else if (!S.files.length) files = '<p class="small">الكوميت ده مش لامس أي ملف.</p>';
      else files = '<ul class="files">' + S.files.map(f =>
        '<li><span dir="ltr">' + esc(f.filename) + '</span>' +
        '<em>' + (f.status === 'added' ? 'جديد' : f.status === 'removed' ? 'اتشال' : 'اتغير') +
        (f.additions || f.deletions ? ' <span dir="ltr">+' + (f.additions || 0) + ' −' + (f.deletions || 0) + '</span>' : '') + '</em></li>').join('') + '</ul>';
    }
    return '<div class="commit">' +
      '<div class="commit-row">' +
        '<button type="button" class="commit-head" data-action="open-commit" data-sha="' + esc(c.sha) + '">' +
          '<span class="commit-msg">' + esc(first) + '</span>' +
          '<span class="commit-meta">' + esc(shortDate(c.commit.author.date)) + '</span>' +
        '</button>' +
        '<button type="button" class="undo" data-action="ask-undo" data-sha="' + esc(c.sha) + '">رجوع</button>' +
      '</div>' + files + '</div>';
  }).join('');

  return '<div class="page">' +
    '<p class="eyebrow">السجل</p>' +
    '<h1>آخر التعديلات</h1>' +
    '<p class="lead">كل تعديل من اللوحة بيتسجل في جيت هاب. القائمة للعرض بس — تقدر تشوف كل كوميت لامس إيه.</p>' +
    (S.log.length ? '<div class="sheet" style="padding-block:2px">' + rows + '</div>'
                  : '<div class="sheet"><p class="small" style="margin:0">مفيش تعديلات من اللوحة لسه.</p></div>') +
    (S.notice ? '<p class="note">' + esc(S.notice) + '</p>' : '') +
    (S.error ? '<p class="warn">' + esc(S.error) + '</p>' : '') +
    dock({ action: 'back-home', label: 'رجوع' }) +
  '</div>';
}

function renderPhotos() {
  const grid = S.photos.map((p, i) =>
    '<div class="ph"><img src="' + p.preview + '" alt="">' +
    (i === 0 ? '<span class="cover">الغلاف</span>' : '') +
    '<button type="button" data-action="del-photo" data-id="' + p.id + '" aria-label="امسح الصورة">×</button></div>'
  ).join('');
  const add = S.photos.length < CFG.maxPhotos
    ? '<button class="add-photo" type="button" data-action="pick-photos"><span class="plus">+</span>أضف صور</button>' : '';

  return '<div class="page">' + stepBar(1) +
    '<h1>صور المشروع</h1>' +
    '<p class="lead">اختار الصور من الألبوم. أول صورة هي اللي هتظهر في البورتفوليو وفي رأس الصفحة.</p>' +
    '<div class="grid-photos">' + grid + add + '</div>' +
    '<p class="small">الصور بتتصغّر على الموبايل قبل الرفع، وبيتشال منها مكان التصوير والبيانات المخفية. أقصى عدد ' + CFG.maxPhotos + ' صورة.</p>' +
    (S.notice ? '<p class="warn">' + esc(S.notice) + '</p>' : '') +
    dock(
      { action: 'step-details', label: 'التالي', disabled: S.photos.length === 0 },
      { action: 'back-home', label: 'رجوع' }
    ) +
  '</div>';
}

function langBlock(kind, lang, label, placeholder, required) {
  const val = S.form[kind][lang] || '';
  const ltr = lang !== 'ar' ? ' field--ltr' : '';
  return '<div class="field' + ltr + '">' +
    '<label for="' + kind + '-' + lang + '"><span>' + esc(label) + '</span>' +
    '<span class="opt">' + (required ? 'مطلوب' : 'اختياري') + '</span></label>' +
    '<input id="' + kind + '-' + lang + '" data-bind="' + kind + '.' + lang + '" value="' + esc(val) + '" placeholder="' + esc(placeholder) + '">' +
  '</div>';
}

function renderDetails() {
  const chipsType = TYPE_ORDER.map(k =>
    '<button class="chip-btn" type="button" data-action="set-type" data-value="' + k + '" aria-pressed="' +
    (S.form.type === k) + '">' + esc(T.ar.types[k]) + '</button>').join('');
  const chipsStatus = [['concept', 'تصور 3D'], ['realise', 'منفّذ']].map(([k, label]) =>
    '<button class="chip-btn" type="button" data-action="set-status" data-value="' + k + '" aria-pressed="' +
    (S.form.status === k) + '">' + label + '</button>').join('');

  return '<div class="page">' + stepBar(2) +
    '<h1>اسم المشروع ومكانه</h1>' +
    '<p class="lead">الاسم بالفرنسي هو اللي بيبقى رابط الصفحة، فخليه قصير.</p>' +
    '<div class="sheet">' +
      langBlock('name', 'ar', 'الاسم بالعربي', 'فيلا المروج', true) +
      '<details class="lang"><summary>الاسم بالفرنسي والإنجليزي</summary><div class="body">' +
        langBlock('name', 'fr', 'Nom en français', 'Villa à La Marsa', false) +
        langBlock('name', 'en', 'Name in English', 'Villa in La Marsa', false) +
      '</div></details>' +
      langBlock('place', 'ar', 'المكان', 'نابل', true) +
      '<details class="lang"><summary>المكان بالفرنسي والإنجليزي</summary><div class="body">' +
        langBlock('place', 'fr', 'Lieu en français', 'Nabeul', false) +
        langBlock('place', 'en', 'Location in English', 'Nabeul', false) +
      '</div></details>' +
    '</div>' +
    '<div class="sheet">' +
      '<h2>النوع</h2>' +
      '<div class="chips">' + chipsType + '</div>' +
      '<h2 style="margin-top:22px">الحالة</h2>' +
      '<div class="chips">' + chipsStatus + '</div>' +
      '<p class="small" style="margin-top:14px">«تصور 3D» معناها الصور تصميم مش تصوير. الموقع بيكتب تنبيه واضح بده تحت الصورة.</p>' +
    '</div>' +
    dock(
      { action: 'step-text', label: 'التالي', disabled: !canLeaveDetails() },
      { action: 'back-photos', label: 'رجوع' }
    ) +
  '</div>';
}

function canLeaveDetails() {
  return !!S.form.name.ar.trim() && !!S.form.place.ar.trim();
}

function renderText() {
  return '<div class="page">' + stepBar(3) +
    '<h1>وصف المشروع</h1>' +
    '<p class="lead">اكتب بالعربي. سطرين أو تلاتة كفاية. سيب سطر فاضي بين كل فقرة لو عايز أكتر من فقرة.</p>' +
    '<div class="sheet">' +
      '<div class="field"><label for="desc-ar"><span>الوصف بالعربي</span><span class="opt">مطلوب</span></label>' +
      '<textarea id="desc-ar" data-bind="desc.ar" placeholder="شقة في المروج، إعادة توزيع المساحة مع مطبخ مفتوح...">' + esc(S.form.desc.ar) + '</textarea></div>' +
      '<details class="lang"><summary>الوصف بالفرنسي والإنجليزي</summary><div class="body">' +
        '<div class="field field--ltr"><label for="desc-fr"><span>Description en français</span><span class="opt">اختياري</span></label>' +
        '<textarea id="desc-fr" data-bind="desc.fr" placeholder="Un appartement à La Marsa...">' + esc(S.form.desc.fr) + '</textarea></div>' +
        '<div class="field field--ltr"><label for="desc-en"><span>Description in English</span><span class="opt">اختياري</span></label>' +
        '<textarea id="desc-en" data-bind="desc.en" placeholder="A flat in La Marsa...">' + esc(S.form.desc.en) + '</textarea></div>' +
        '<p class="hint">لو سيبتهم فاضيين، الصفحة الفرنسية والإنجليزية هياخدوا نفس النص العربي.</p>' +
      '</div></details>' +
    '</div>' +
    dock(
      { action: 'step-review', label: 'التالي', disabled: !S.form.desc.ar.trim() },
      { action: 'back-details', label: 'رجوع' }
    ) +
  '</div>';
}

function renderReview() {
  const c = textFor('fr');
  const ar = textFor('ar');
  const label = S.form.status === 'realise' ? T.fr.statusRealised : T.fr.types[S.form.type];
  const cover = S.photos[0] ? S.photos[0].preview : '';
  const date = longDate('fr');

  return '<div class="page">' + stepBar(4) +
    '<h1>آخر نظرة قبل النشر</h1>' +
    '<p class="lead">كده هتظهر الكارت في البورتفوليو، وهيتعمل صفحة كاملة للمشروع بثلاث لغات.</p>' +
    '<div class="sheet">' +
      '<p class="preview-cap">كارت البورتفوليو (بالفرنسي)</p>' +
      '<div class="preview-card">' +
        '<div class="media"><img src="' + cover + '" alt=""></div>' +
        '<span class="lbl">' + esc(label) + '</span>' +
        '<h3>' + esc(c.name) + '</h3>' +
        '<p>' + esc(firstSentence(c.desc)) + '</p>' +
      '</div>' +
    '</div>' +
    '<div class="sheet">' +
      '<h2>صفحة المشروع</h2>' +
      '<dl class="meta-rows">' +
        '<dt>العنوان</dt><dd>' + esc(ar.name) + '</dd>' +
        '<dt>المكان</dt><dd>' + esc(ar.place) + '</dd>' +
        '<dt>الرابط</dt><dd dir="ltr">' + esc(nextSlug(S.data)) + '.html</dd>' +
        '<dt>الصور</dt><dd>' + S.photos.length + ' صورة</dd>' +
        '<dt>التاريخ</dt><dd dir="ltr">' + esc(date) + '</dd>' +
      '</dl>' +
    '</div>' +
    '<p class="note">النشر بيحط المشروع أول البورتفوليو. الموقع بيتحدث بعد دقيقة تقريباً.</p>' +
    (S.error ? '<p class="warn">' + esc(S.error) + '</p>' : '') +
    dock(
      { action: 'publish', label: 'انشر' },
      { action: 'back-text', label: 'رجوع' }
    ) +
  '</div>';
}

function renderPublishing() {
  return '<div class="page">' +
    '<h1>بننشر…</h1>' +
    '<p class="lead">سيب الصفحة مفتوحة لحد ما تخلص.</p>' +
    '<div class="progress"><i id="run-bar"></i></div>' +
    '<ul class="steps-run" id="run-list"></ul>' +
  '</div>';
}

function renderDone() {
  const r = S.result || {};
  return '<div class="page">' +
    '<p class="eyebrow">تم</p>' +
    '<h1>المشروع اتنشر</h1>' +
    '<p class="lead">الموقع بيتحدث في خلال دقيقة. بعدها الصفحة والكارت هيبقوا ظاهرين.</p>' +
    '<div class="sheet">' +
      '<a class="btn btn--solid" href="' + esc(r.page) + '" target="_blank" rel="noopener noreferrer">افتح صفحة المشروع</a>' +
      '<p class="small" style="margin:14px 0 0">لو لسه مش ظاهرة، استنى دقيقة وجرّب تاني.</p>' +
    '</div>' +
    '<p class="small">آخر خطوة اتسجلت في جيت هاب: <a href="' + esc(r.commit) + '" target="_blank" rel="noopener noreferrer" dir="ltr">الكوميت</a></p>' +
    dock({ action: 'back-home', label: 'رجوع للمشاريع' }) +
  '</div>';
}

function renderFailed() {
  return '<div class="page">' +
    '<h1>مش اتنشر</h1>' +
    '<p class="warn">' + esc(S.error) + '</p>' +
    '<p class="small">مفيش حاجة اتغيرت على الموقع. الصور والبيانات اللي كتبتها لسه موجودة هنا، فتقدر تجرب تاني.</p>' +
    dock(
      { action: 'publish', label: 'جرّب تاني' },
      { action: 'back-review', label: 'رجوع' }
    ) +
  '</div>';
}

function render() {
  const v = {
    gate: renderGate, home: renderHome, project: renderProject, log: renderLog, edit: renderEdit,
    contacts: renderContacts, undo: renderUndo, delete1: () => renderDelete(1), delete2: () => renderDelete(2),
    photos: renderPhotos, details: renderDetails,
    text: renderText, review: renderReview, publishing: renderPublishing,
    done: renderDone, failed: renderFailed
  }[S.view] || renderGate;
  view().innerHTML = v();
  $('.bar-out').hidden = !S.token;
  if (S.view === 'publishing') renderRun();
}

/* ---------------------------------------------------------------- actions */
async function connect() {
  const input = $('#tok');
  const token = (input && input.value || '').trim();
  if (!token) { S.error = 'الصق المفتاح الأول.'; render(); return; }
  S.error = '';
  S.token = token;
  view().innerHTML = '<div class="page"><h1>بنتأكد من المفتاح…</h1></div>';
  try {
    await api('/repos/' + CFG.owner + '/' + CFG.repo);
    localStorage.setItem(CFG.tokenKey, token);
    await loadHome();
  } catch (err) {
    S.token = '';
    S.error = apiErrorText(err);
    S.view = 'gate';
    render();
  }
}

async function loadHome() {
  view().innerHTML = '<div class="page"><h1>بنقرا المشاريع…</h1></div>';
  try {
    const contents = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/contents/' + CFG.dataPath + '?ref=' + CFG.branch);
    S.data = JSON.parse(b64ToUtf8(contents.content));
    S.view = 'home';
    render();
  } catch (err) {
    S.error = apiErrorText(err);
    S.view = 'gate';
    render();
  }
}

function resetWizard() {
  S.photos = [];
  S.form = { name: { ar: '', fr: '', en: '' }, place: { ar: '', fr: '', en: '' }, desc: { ar: '', fr: '', en: '' }, type: 'interieur', status: 'concept' };
  S.notice = '';
  S.error = '';
}

document.addEventListener('click', async ev => {
  const el = ev.target.closest('[data-action]');
  if (!el) return;
  const action = el.dataset.action;

  if (action === 'signout') {
    localStorage.removeItem(CFG.tokenKey);
    S.token = ''; S.data = null; S.view = 'gate'; S.error = '';
    render();
    return;
  }
  if (action === 'connect') { connect(); return; }
  if (action === 'new') { resetWizard(); S.current = null; S.view = 'photos'; render(); return; }
  if (action === 'open-contacts') {
    S.view = 'contacts'; S.site = null; S.error = '';
    render();
    try {
      const f = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/contents/' + CFG.sitePath + '?ref=' + CFG.branch);
      S.site = JSON.parse(b64ToUtf8(f.content));
    } catch (err) { S.error = apiErrorText(err); S.site = { contacts: {} }; }
    render();
    return;
  }
  if (action === 'save-contacts') { saveContacts(); return; }
  if (action === 'edit-project') { startEdit(); return; }
  if (action === 'back-project') { S.view = 'project'; S.error = ''; render(); return; }
  if (action === 'edit-type') { S.edit.type = el.dataset.value; render(); return; }
  if (action === 'edit-status') { S.edit.status = el.dataset.value; render(); return; }
  if (action === 'save-edit') { saveEdit(); return; }
  if (action === 'delete-1') { S.view = 'delete1'; S.error = ''; render(); return; }
  if (action === 'delete-2') { S.view = 'delete2'; render(); return; }
  if (action === 'delete-go') {
    const slug = S.current;
    commitData(data => {
      data.projects = data.projects.filter(p => p.slug !== slug);
    }, 'مسح مشروع: ' + nameOf(slug), null, slug);
    return;
  }
  if (action === 'pick-cover') { pickCover(); return; }
  if (action === 'ask-undo') {
    const sha = el.dataset.sha;
    const c = (S.log || []).find(x => x.sha === sha);
    const full = c ? (c.commit.message || '') : '';
    const m = full.match(/Slug:\s*([a-z0-9-]+)/);
    S.undo = { sha: sha, message: full.split('\n')[0], date: c ? c.commit.author.date : '', parent: null, slug: m ? m[1] : null };
    S.error = '';
    S.view = 'undo';
    render();
    return;
  }
  if (action === 'cancel-undo') { S.undo = null; S.view = 'log'; render(); return; }
  if (action === 'do-undo') { doUndo(); return; }
  if (action === 'open-log') {
    S.view = 'log'; S.log = null; S.openCommit = null; S.files = null; S.error = '';
    render();
    loadLog();
    return;
  }
  if (action === 'open-commit') {
    const sha = el.dataset.sha;
    if (S.openCommit === sha) { S.openCommit = null; S.files = null; render(); return; }
    S.openCommit = sha; S.files = null; render();
    try {
      const c = await api('/repos/' + CFG.owner + '/' + CFG.repo + '/commits/' + sha);
      S.files = c.files || [];
    } catch (err) { S.error = apiErrorText(err); S.files = []; }
    render();
    return;
  }
  if (action === 'open-project') { S.current = el.dataset.slug; S.error = ''; S.notice = ''; S.view = 'project'; render(); return; }
  if (action === 'move') {
    const dir = parseInt(el.dataset.dir, 10);
    const slug = S.current;
    commitData(data => {
      const i = data.projects.findIndex(p => p.slug === slug);
      const j = i + dir;
      if (i < 0 || j < 0 || j >= data.projects.length) return;
      const tmp = data.projects[i];
      data.projects[i] = data.projects[j];
      data.projects[j] = tmp;
    }, 'ترتيب المشاريع: ' + nameOf(slug) + (dir < 0 ? ' قدّم مكانه' : ' اتحرك لتحت'), null, slug);
    return;
  }
  if (action === 'toggle-hidden') {
    const slug = S.current;
    const p = projectBySlug(S.data, slug);
    const hide = !(p && p.hidden);
    commitData(data => {
      const q = data.projects.find(x => x.slug === slug);
      if (!q) return;
      if (hide) q.hidden = true; else delete q.hidden;
    }, hide ? 'إخفاء مشروع: ' + nameOf(slug) : 'رجوع مشروع للموقع: ' + nameOf(slug), null, slug);
    return;
  }
  if (action === 'pick-photos') { $('#file-input') && $('#file-input').click(); return; }
  if (action === 'del-photo') {
    S.photos = S.photos.filter(p => p.id !== el.dataset.id);
    render();
    return;
  }
  if (action === 'set-type') { S.form.type = el.dataset.value; render(); return; }
  if (action === 'set-status') { S.form.status = el.dataset.value; render(); return; }
  if (action === 'step-details') { S.view = 'details'; render(); return; }
  if (action === 'step-text') { S.view = 'text'; render(); return; }
  if (action === 'step-review') { S.view = 'review'; render(); return; }
  if (action === 'back-photos') { S.view = 'photos'; render(); return; }
  if (action === 'back-details') { S.view = 'details'; render(); return; }
  if (action === 'back-text') { S.view = 'text'; render(); return; }
  if (action === 'back-review') { S.view = 'review'; render(); return; }
  if (action === 'back-home') { S.view = 'home'; S.current = null; render(); return; }
  if (action === 'publish') { publish(); return; }
});

document.addEventListener('input', ev => {
  const el = ev.target;
  if (el.dataset && el.dataset.text && S.site) {
    const [key, lang] = el.dataset.text.split('.');
    S.site[key] = S.site[key] || {};
    S.site[key][lang] = el.value;
    return;
  }
  if (el.dataset && el.dataset.site && S.site) {
    const [key, field] = el.dataset.site.split('.');
    if (key === 'email') { S.site.email = el.value; return; }
    if (!S.site.contacts[key]) return;
    S.site.contacts[key][field] = el.value;
    if (field === 'display') {
      const d = derive(el.value);
      const box = el.closest('.sheet');
      if (box) {
        const spans = box.querySelectorAll('.derived span');
        if (spans[0]) spans[0].textContent = d.tel;
        if (spans[1]) spans[1].textContent = d.whatsapp;
      }
    }
    return;
  }
  if (el.dataset && el.dataset.edit && S.edit) {
    const [kind, lang] = el.dataset.edit.split('.');
    S.edit[kind][lang] = el.value;
    return;
  }
  if (el.dataset && el.dataset.bind) {
    const [kind, lang] = el.dataset.bind.split('.');
    S.form[kind][lang] = el.value;
    const primary = document.querySelector('.dock .btn--solid');
    if (primary) {
      if (S.view === 'details') primary.disabled = !canLeaveDetails();
      if (S.view === 'text') primary.disabled = !S.form.desc.ar.trim();
    }
  }
});

/* le sélecteur de photos est recréé à chaque rendu : on délègue au document */
document.addEventListener('change', async ev => {
  if (ev.target.id !== 'file-input') return;
  const files = Array.from(ev.target.files || []);
  if (!files.length) return;
  S.notice = '';
  view().innerHTML = '<div class="page"><h1>بنجهز الصور…</h1></div>';
  const failed = await addPhotos(files);
  S.notice = failed.length ? 'الصور دي مش مفتوحة: ' + failed.join('، ') : '';
  render();
});

/* un champ fichier caché, présent sur l'écran photos */
const fileInput = document.createElement('input');
fileInput.type = 'file';
fileInput.id = 'file-input';
fileInput.accept = 'image/*';
fileInput.multiple = true;
fileInput.style.display = 'none';
document.body.appendChild(fileInput);

/* ---------------------------------------------------------------- départ */
(function boot() {
  S.token = localStorage.getItem(CFG.tokenKey) || '';
  if (S.token) loadHome();
  else { S.view = 'gate'; render(); }
})();
