# -*- coding: utf-8 -*-
"""Génère les nouvelles pages SK ATELIER (5 services + processus + FAQ) en FR/EN/AR,
la page 404, les sitemaps par langue, et applique les corrections techniques
(canonical, hreflang complet, liens de pied de page) aux pages existantes."""
import os, re, json, importlib.util, datetime, io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://yasserragab90.github.io/sk-atelier/"
TODAY = "2026-12-16"

LANGS = {
    "fr": dict(dir="", prefix="", html_lang="fr", locale="fr_FR", alt="",
               quote="Demander un devis", home="Accueil", services="Services",
               more="Les autres prestations", more_lead="Cinq domaines, un même atelier.",
               site_col="Le site", serv_col="Prestations", process_lbl="Processus",
               faq_lbl="Questions fréquentes", cta_more="Voir la page",
               chip_real="Réalisé · photographie"),
    "en": dict(dir="en/", prefix="../", html_lang="en", locale="en_GB", alt="",
               quote="Request a quote", home="Home", services="Services",
               more="The other services", more_lead="Five fields, one studio.",
               site_col="The site", serv_col="Services", process_lbl="Our process",
               faq_lbl="Questions", cta_more="Open the page",
               chip_real="Completed · photograph"),
    "ar": dict(dir="ar/", prefix="../", html_lang="ar", locale="ar_TN", alt=' dir="rtl"',
               quote="طلب عرض سعر", home="الرئيسية", services="خدماتنا",
               more="الخدمات الأخرى", more_lead="خمسة مجالات، وورشة واحدة.",
               site_col="الموقع", serv_col="الخدمات", process_lbl="مراحل العمل",
               faq_lbl="الأسئلة الشائعة", cta_more="افتح الصفحة",
               chip_real="منفّذ · فوتوغرافيا"),
}

SLUGS = ["service-design-interieur", "service-design-commercial", "service-architecture-3d",
         "service-execution-finitions", "service-construction-gestion", "processus", "faq"]

# liens de contact du bandeau (repris des pages existantes)
CONTACT_LISTS = {
    "fr": """<div class="contact-list">
        <a data-contact="tunisie" href="tel:+21699578018"><span class="lbl">Appeler</span><span class="val ltr" dir="ltr">+216 99 578 018</span></a>
        <a data-contact="email" href="mailto:skatelier26@gmail.com"><span class="lbl">Écrire</span><span class="val ltr">skatelier26@gmail.com</span></a>
        <a data-contact="tunisie" href="https://wa.me/21699578018?text=Bonjour%2C%20j%27ai%20vu%20votre%20site%20et%20j%27aimerais%20un%20devis." target="_blank" rel="noopener noreferrer"><span class="lbl">WhatsApp</span><span class="val ltr" dir="ltr">+216 99 578 018</span></a>
        <div class="row"><span class="lbl">Nabeul &amp; Tunis</span><span class="val">Nabeul &amp; Tunis, Tunisie</span></div>
      </div>""",
    "en": """<div class="contact-list">
        <a data-contact="tunisie" href="tel:+21699578018"><span class="lbl">Call</span><span class="val ltr" dir="ltr">+216 99 578 018</span></a>
        <a data-contact="email" href="mailto:skatelier26@gmail.com"><span class="lbl">Write</span><span class="val ltr">skatelier26@gmail.com</span></a>
        <a data-contact="tunisie" href="https://wa.me/21699578018?text=Bonjour%2C%20j%27ai%20vu%20votre%20site%20et%20j%27aimerais%20un%20devis." target="_blank" rel="noopener noreferrer"><span class="lbl">WhatsApp</span><span class="val ltr" dir="ltr">+216 99 578 018</span></a>
        <div class="row"><span class="lbl">Nabeul &amp; Tunis</span><span class="val">Nabeul &amp; Tunis, Tunisia</span></div>
      </div>""",
    "ar": """<div class="contact-list">
        <a data-contact="tunisie" href="tel:+21699578018"><span class="lbl">اتصال</span><span class="val ltr" dir="ltr">+216 99 578 018</span></a>
        <a data-contact="email" href="mailto:skatelier26@gmail.com"><span class="lbl">مراسلة</span><span class="val ltr">skatelier26@gmail.com</span></a>
        <a data-contact="tunisie" href="https://wa.me/21699578018?text=Bonjour%2C%20j%27ai%20vu%20votre%20site%20et%20j%27aimerais%20un%20devis." target="_blank" rel="noopener noreferrer"><span class="lbl">واتساب</span><span class="val ltr" dir="ltr">+216 99 578 018</span></a>
        <div class="row"><span class="lbl">نابل وتونس</span><span class="val">نابل وتونس، تونس</span></div>
      </div>""",
}

def load(lang):
    spec = importlib.util.spec_from_file_location("c_" + lang, os.path.join(ROOT, "_gen", "c_%s.py" % lang))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def read(p):
    with io.open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()

def write(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True) if os.path.dirname(full) else None
    with io.open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("  wrote", p, len(s))

# ---------------------------------------------------------------- 1. patch existing
def page_url(relpath):
    return BASE + relpath

def patch_existing():
    files = []
    for d in ("", "en/", "ar/"):
        for f in sorted(os.listdir(os.path.join(ROOT, d) if d else ROOT)):
            if f.endswith(".html"):
                files.append(d + f)
    for rel in files:
        lang = "ar" if rel.startswith("ar/") else ("en" if rel.startswith("en/") else "fr")
        p = read(rel)
        orig = p
        # --- hreflang complet (fr, en, ar, x-default) ---
        slug = rel.split("/")[-1]
        alt = (
            '<link rel="alternate" hreflang="fr" href="%s%s">\n'
            '<link rel="alternate" hreflang="en" href="%sen/%s">\n'
            '<link rel="alternate" hreflang="ar" href="%sar/%s">\n'
            '<link rel="alternate" hreflang="x-default" href="%s%s">'
        ) % (BASE, slug, BASE, slug, BASE, slug, BASE, slug)
        p2 = re.sub(r'(?:<link rel="alternate" hreflang="[^"]+" href="[^"]*">\s*)+', alt + "\n", p, count=1)
        if p2 != p:
            p = p2
        # --- canonical ---
        if 'rel="canonical"' not in p:
            canon = '<link rel="canonical" href="%s">' % page_url(rel)
            if '<meta name="theme-color"' in p:
                p = re.sub(r'(<meta name="theme-color"[^>]*>)', r'\1\n' + canon, p, count=1)
            else:
                p = p.replace('<link rel="stylesheet"', canon + '\n<link rel="stylesheet"', 1)
        # --- pied de page : colonne Prestations + Processus/FAQ ---
        if 'class="footer-col footer-col--services"' not in p:
            p = patch_footer(p, lang)
        if p != orig:
            write(rel, p)

def patch_footer(p, lang):
    L = LANGS[lang]
    d = L["dir"]
    serv_items = "".join('<li><a href="%s.html">%s</a></li>' % (s, n) for s, n in load(lang).SERVICES)
    newcol = ('<div class="footer-col footer-col--services">\n'
              '        <h4>%s</h4>\n'
              '        <ul>%s</ul>\n'
              '      </div>\n      ') % (L["serv_col"], serv_items)
    extra = ('<li><a href="%sprocessus.html">%s</a></li>'
             '<li><a href="%sfaq.html">%s</a></li>') % (d, L["process_lbl"], d, L["faq_lbl"])

    m = re.search(r'<div class="footer-top">(.*?)<div class="footer-bottom">', p, re.S)
    if not m:
        return p
    inner = m.group(1)
    cols = re.findall(r'<div class="footer-col">.*?</ul>\s*</div>', inner, re.S)
    if len(cols) < 2:
        return p
    site_col = cols[0]
    site_new = site_col.replace("</ul>", extra + "</ul>", 1) if "processus.html" not in site_col else site_col
    inner_new = inner.replace(site_col, site_new, 1)
    # insérer la nouvelle colonne juste avant la fermeture de .footer-top
    tail = re.search(r'\s*</div>\s*$', inner_new)
    if not tail:
        return p
    inner_new = inner_new[:tail.start()] + "\n      " + newcol + "</div>\n    "
    return p[:m.start(1)] + inner_new + p[m.end(1):]

# ---------------------------------------------------------------- 2. CSS additions
CSS_ADD = """
/* ------------------------------------------------------------------ ajouts
   FAQ, listes de prose et colonne de pied de page « Prestations »
   (pages services, processus et FAQ, décembre 2026) */

.prose ul,.prose ol{margin:18px 0 0;padding-inline-start:20px;display:grid;gap:10px;font-size:16px;line-height:1.8}
.prose li::marker{color:var(--gold)}

.faq{max-width:76ch}
.faq-item{border-bottom:1px solid var(--rule)}
.faq-item summary{
  cursor:pointer;list-style:none;display:flex;justify-content:space-between;align-items:baseline;gap:20px;
  padding:22px 0;font-family:var(--serif);font-weight:400;
  font-size:clamp(19px,1.9vw,24px);line-height:1.35;letter-spacing:.02em;color:var(--charcoal);
}
.faq-item summary::-webkit-details-marker{display:none}
.faq-item summary::after{content:"+";font-family:var(--sans);font-size:19px;line-height:1;color:var(--gold);flex:none}
.faq-item[open] summary::after{content:"\\2013"}
.faq-item summary:hover{color:var(--forest)}
.faq-a{padding-bottom:24px;max-width:66ch;color:#4c4b45;font-size:15.5px;line-height:1.9}
.faq-a p{margin:0}
.faq-a p+p{margin-top:12px}

.footer-col--services ul{gap:8px}
.footer-col--services a{font-size:13.5px}
@media (min-width:1081px){
  .footer-top{grid-template-columns:1.15fr .6fr .8fr .85fr}
}
@media (max-width:560px){
  .faq-item summary{padding:18px 0;gap:14px}
}
"""

def patch_css():
    p = read("assets/css/main.css")
    if "footer-col--services" in p:
        return
    write("assets/css/main.css", p.rstrip() + "\n" + CSS_ADD)

# ---------------------------------------------------------------- 3. blocks
def eyebrow_num(n):
    return '<p class="eyebrow"><span class="num">%02d</span></p>' % n

def r_quality(b, n, L):
    _, title, lead, items = b
    lead_html = '<p class="lead" style="margin-top:14px">%s</p>' % lead if lead else ""
    grid = "".join('<div class="q-item"><h4>%s</h4><p>%s</p></div>' % (h, t) for h, t in items)
    return ('<div class="section-head"><div>%s<h2>%s</h2>%s</div></div>\n    '
            '<div class="quality">%s</div>') % (eyebrow_num(n), title, lead_html, grid)

def r_split(b, n, L):
    _, title, body, img, chip, alt, w, h = b
    return ('<div class="split split--media">\n'
            '      <div class="media-frame">\n'
            '        <img src="%sassets/img/%s" alt="%s" loading="lazy" width="%d" height="%d">\n'
            '        <span class="chip">%s</span>\n'
            '      </div>\n'
            '      <div class="prose">%s</div>\n'
            '    </div>') % (L["prefix"], img, alt, w, h, chip, body)

def r_process(b, n, L):
    _, title, lead, steps = b
    lead_html = '<p class="lead" style="margin-top:14px">%s</p>' % lead if lead else ""
    grid = "".join('<div class="step"><span class="n">%02d</span><div><h4>%s</h4><p>%s</p></div></div>'
                   % (i + 1, h, t) for i, (h, t) in enumerate(steps))
    return ('<div class="section-head"><div>%s<h2>%s</h2>%s</div></div>\n    '
            '<div class="process">%s</div>') % (eyebrow_num(n), title, lead_html, grid)

def r_prose(b, n, L):
    _, title, body = b
    return '<div class="prose"><h2>%s</h2>%s</div>' % (title, body)

def r_notice(b, n, L):
    return '<p class="notice">%s</p>' % b[1]

def r_faq(b, n, L):
    _, title, lead, items = b
    lead_html = '<p class="lead" style="margin-top:14px">%s</p>' % lead if lead else ""
    out = ['<div class="section-head"><div>%s<h2>%s</h2>%s</div></div>' % (eyebrow_num(n), title, lead_html),
           '<div class="faq">']
    for q, a in items:
        out.append('<details class="faq-item"><summary>%s</summary><div class="faq-a">%s</div></details>' % (q, a))
    out.append("</div>")
    return "\n    ".join(out)

def r_cta(b, n, L):
    _, title, text = b
    return ('<section class="section section--forest">\n  <div class="wrap">\n    <div class="band">\n'
            '      <div>\n        <h2>%s</h2>\n        <p>%s</p>\n'
            '        <p style="margin-top:26px"><a class="btn btn--ghost" href="devis.html">%s <span class="arrow">\u2192</span></a></p>\n'
            '      </div>\n      %s\n    </div>\n  </div>\n</section>') % (title, text, L["quote"], CONTACT_LISTS[L["html_lang"]])

RENDER = {"quality": r_quality, "split": r_split, "process": r_process,
          "prose": r_prose, "notice": r_notice, "faq": r_faq}

# ---------------------------------------------------------------- 4. head + page
def build_head(c, L, slug, schema):
    d = L["dir"]
    url = BASE + d + slug + ".html"
    alt = (
        '<link rel="alternate" hreflang="fr" href="%s%s.html">\n'
        '<link rel="alternate" hreflang="en" href="%sen/%s.html">\n'
        '<link rel="alternate" hreflang="ar" href="%sar/%s.html">\n'
        '<link rel="alternate" hreflang="x-default" href="%s%s.html">'
    ) % (BASE, slug, BASE, slug, BASE, slug, BASE, slug)
    p = L["prefix"]
    h = ['<!doctype html>',
         '<html lang="%s"%s>' % (L["html_lang"], L["alt"]),
         '<head>',
         '<meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width, initial-scale=1">',
         '<title>%s</title>' % c["title"],
         '<meta name="description" content="%s">' % c["desc"],
         '<meta name="theme-color" content="#1C3A2E">',
         '<link rel="canonical" href="%s">' % url,
         '<meta property="og:type" content="website">',
         '<meta property="og:title" content="%s">' % c["title"],
         '<meta property="og:description" content="%s">' % c["desc"],
         '<!-- URL ABSOLUES PROVISOIRES : base https://yasserragab90.github.io/sk-atelier/ -->',
         '<meta property="og:url" content="%s">' % url,
         '<meta property="og:image" content="%sassets/img/og-image.jpg">' % BASE,
         '<meta property="og:image:width" content="1200">',
         '<meta property="og:image:height" content="630">',
         '<meta property="og:image:type" content="image/jpeg">',
         '<meta property="og:image:alt" content="SK ATELIER">',
         '<meta property="og:locale" content="%s">' % L["locale"],
         '<meta name="twitter:card" content="summary_large_image">',
         '<link rel="icon" href="%sassets/img/favicon-32.png" sizes="32x32" type="image/png">' % p,
         '<link rel="icon" href="%sassets/img/favicon-16.png" sizes="16x16" type="image/png">' % p,
         '<link rel="icon" href="%sassets/img/favicon.ico" sizes="any">' % p,
         '<link rel="apple-touch-icon" href="%sassets/img/apple-touch-icon-180.png">' % p,
         '<link rel="stylesheet" href="%sassets/css/main.css">' % p,
         '<!-- HREFLANG — base provisoire, à remplacer par le domaine réel -->',
         alt,
         '<script type="application/ld+json">',
         json.dumps(schema, ensure_ascii=False, indent=2),
         '</script>',
         '</head>']
    return "\n".join(h)

def breadcrumb(L, slug, name):
    d = L["dir"]
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": L["home"], "item": BASE + d + "index.html"},
        {"@type": "ListItem", "position": 2, "name": L["services"], "item": BASE + d + "services.html"},
        {"@type": "ListItem", "position": 3, "name": name, "item": BASE + d + slug + ".html"}]}

def schema_for(c, L, slug):
    graph = []
    if c.get("schema_type"):
        graph.append({
            "@type": c["schema_type"], "@id": BASE + L["dir"] + slug + ".html + '#service'",
            "name": c["schema_name"], "description": c["schema_desc"],
            "provider": {"@type": "HomeAndConstructionBusiness", "name": "SK ATELIER",
                         "telephone": "+216 99 578 018", "email": "skatelier26@gmail.com"},
            "areaServed": ["Nabeul", "Tunis", "Tunisie"], "url": BASE + L["dir"] + slug + ".html"})
    if slug == "faq":
        qa = [{"@type": "Question", "name": q,
               "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a).strip()}}
              for q, a in load(L["html_lang"]).FAQ_ITEMS]
        graph.append({"@type": "FAQPage", "mainEntity": qa})
    if slug in SLUGS and slug not in ("processus", "faq"):
        graph.append(breadcrumb(L, slug, c["schema_name"]))
    elif slug == "processus":
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": L["home"], "item": BASE + L["dir"] + "index.html"},
            {"@type": "ListItem", "position": 2, "name": L["process_lbl"], "item": BASE + L["dir"] + slug + ".html"}]})
    else:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": L["home"], "item": BASE + L["dir"] + "index.html"},
            {"@type": "ListItem", "position": 2, "name": L["faq_lbl"], "item": BASE + L["dir"] + slug + ".html"}]})
    return {"@context": "https://schema.org", "@graph": graph}

def build_page(lang, slug):
    L = LANGS[lang]
    c = load(lang).PAGES[slug]
    src = read(L["dir"] + "services.html")
    header = extract_header(src, slug, lang)
    footer = extract_footer(src)
    body = ['<main id="main">',
            '<section class="page-head">\n  <div class="wrap">\n    <p class="eyebrow">%s</p>\n    <h1>%s</h1>\n    <p class="lead">%s</p>\n  </div>\n</section>'
            % (c["eyebrow"], c["h1"], c["lead"])]
    n = 0
    tone = 0
    for b in c["blocks"]:
        if b[0] == "cta":
            body.append(r_cta(b, n, L))
            continue
        if b[0] in ("quality", "process", "faq"):
            n += 1
        inner = RENDER[b[0]](b, n, L)
        if b[0] == "notice":
            body.append('<section class="section section--tight">\n  <div class="wrap">\n    %s\n  </div>\n</section>' % inner)
            continue
        t = "ivory" if tone % 2 == 0 else "beige"
        tone += 1
        body.append('<section class="section section--%s">\n  <div class="wrap">\n    %s\n  </div>\n</section>' % (t, inner))
    # les autres prestations (sauf pages processus/faq)
    if slug.startswith("service-"):
        others = [(s, nm) for s, nm in load(lang).SERVICES if s != slug]
        cards = "".join('<a class="card" href="%s.html"><div class="card-body"><h3>%s</h3>'
                        '<span class="more">%s \u2192</span></div></a>' % (s, nm, L["cta_more"]) for s, nm in others)
        body.append('<section class="section section--beige">\n  <div class="wrap">\n'
                    '    <div class="section-head"><div><p class="eyebrow"><span class="num">%02d</span></p>'
                    '<h2>%s</h2><p class="lead" style="margin-top:14px">%s</p></div></div>\n'
                    '    <div class="cards cards--proj">%s</div>\n  </div>\n</section>'
                    % (n + 1, L["more"], L["more_lead"], cards))
    body.append("</main>")
    page = "\n".join([build_head(c, L, slug, schema_for(c, L, slug)), "<body>", header,
                      "\n".join(body), footer])
    write(L["dir"] + slug + ".html", page)

def extract_header(src, slug, lang):
    i = src.index('<a class="skip"')
    j = src.index("</header>") + len("</header>")
    header = src[i:j]
    header = header.replace(' aria-current="page"', "")
    L = LANGS[lang]
    if lang == "fr":
        block = ('<a href="#" aria-current="true">FR</a>\n        <span class="sep">/</span>\n'
                 '        <a href="en/%s.html" hreflang="en">EN</a>\n        <span class="sep">/</span>\n'
                 '        <a href="ar/%s.html" hreflang="ar">العربية</a>') % (slug, slug)
    elif lang == "en":
        block = ('<a href="../%s.html" hreflang="fr">FR</a>\n        <span class="sep">/</span>\n'
                 '        <a href="#" aria-current="true">EN</a>\n        <span class="sep">/</span>\n'
                 '        <a href="../ar/%s.html" hreflang="ar">العربية</a>') % (slug, slug)
    else:
        block = ('<a href="../%s.html" hreflang="fr">FR</a>\n        <span class="sep">/</span>\n'
                 '        <a href="../en/%s.html" hreflang="en">EN</a>\n        <span class="sep">/</span>\n'
                 '        <a href="#" aria-current="true">العربية</a>') % (slug, slug)
    header = re.sub(r'(<div class="lang"[^>]*>).*?(</div>)', lambda m: m.group(1) + "\n        " + block + "\n      " + m.group(2),
                    header, flags=re.S)
    return header

def extract_footer(src):
    k = src.index("<footer")
    return src[k:]

# ---------------------------------------------------------------- 5. 404
def build_404():
    css = BASE + "assets/css/main.css"
    p = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page introuvable · SK ATELIER</title>
<meta name="robots" content="noindex, follow">
<meta name="theme-color" content="#1C3A2E">
<!-- Page 404 servie par GitHub Pages pour toute adresse absente.
     Les liens sont absolus : l'adresse demandee peut etre n'importe quoi.
     A remplacer par le domaine reel le jour ou il arrive. -->
<link rel="icon" href="__BASE__assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="__BASE__assets/img/favicon.ico" sizes="any">
<link rel="stylesheet" href="__CSS__">
</head>
<body>
<main id="main">
<section class="page-head">
  <div class="wrap">
    <p class="eyebrow">404</p>
    <h1>Cette page n'existe pas, ou plus.</h1>
    <p class="lead">Le lien est peut-être ancien, ou l'adresse mal recopiée. Voici le chemin le plus court pour revenir.</p>
  </div>
</section>
<section class="section section--ivory">
  <div class="wrap">
    <div class="split">
      <div class="prose">
        <h2>Revenir au site</h2>
        <ul>
          <li><a href="__BASE__index.html">Accueil</a></li>
          <li><a href="__BASE__services.html">Services</a></li>
          <li><a href="__BASE__portfolio.html">Portfolio</a></li>
          <li><a href="__BASE__contact.html">Contact</a></li>
          <li><a href="__BASE__devis.html">Demander un devis</a></li>
        </ul>
      </div>
      <div class="prose" lang="en">
        <h2>Back to the site</h2>
        <ul>
          <li><a href="__BASE__en/index.html">Home (English)</a></li>
          <li><a href="__BASE__en/services.html">Services</a></li>
          <li><a href="__BASE__en/contact.html">Contact</a></li>
        </ul>
        <h2 lang="ar" dir="rtl" style="margin-top:34px">العودة إلى الموقع</h2>
        <ul lang="ar" dir="rtl">
          <li><a href="__BASE__ar/index.html">الرئيسية (بالعربية)</a></li>
          <li><a href="__BASE__ar/services.html">خدماتنا</a></li>
          <li><a href="__BASE__ar/contact.html">اتصل بنا</a></li>
        </ul>
      </div>
    </div>
  </div>
</section>
</main>
</body>
</html>
"""
    p = p.replace("__BASE__", BASE).replace("__CSS__", css)
    write("404.html", p)

# ---------------------------------------------------------------- 6. sitemaps
def build_sitemaps():
    # brief.html et reply-kit.html sont des pages de travail, pas des pages
    # publiques : elles restent hors du plan du site
    pages = [f for f in sorted(os.listdir(ROOT))
             if f.endswith(".html") and f not in ("404.html", "brief.html", "reply-kit.html")]
    def entry(slug, lang):
        d = LANGS[lang]["dir"]
        lines = ['  <url>', '    <loc>%s%s%s</loc>' % (BASE, d, slug), '    <lastmod>%s</lastmod>' % TODAY]
        for lg in ("fr", "en", "ar"):
            if os.path.exists(os.path.join(ROOT, LANGS[lg]["dir"] + slug)):
                lines.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s%s%s"/>' % (lg, BASE, LANGS[lg]["dir"], slug))
        lines.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>' % (BASE, slug))
        lines.append('  </url>')
        return "\n".join(lines)
    head = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!-- Base provisoire : https://yasserragab90.github.io/sk-atelier/\n'
            '     À remplacer partout par le domaine réel le jour où il arrive. -->\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n')
    for lang in ("fr", "en", "ar"):
        body = "\n".join(entry(s, lang) for s in pages)
        write("sitemap-%s.xml" % lang, head + body + "\n</urlset>\n")
    idx = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!-- Index des sitemaps : un plan par langue. -->',
           '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for lang in ("fr", "en", "ar"):
        idx.append('  <sitemap>')
        idx.append('    <loc>%ssitemap-%s.xml</loc>' % (BASE, lang))
        idx.append('    <lastmod>%s</lastmod>' % TODAY)
        idx.append('  </sitemap>')
    idx.append("</sitemapindex>")
    write("sitemap.xml", "\n".join(idx) + "\n")

if __name__ == "__main__":
    print("== patch existing pages ==")
    patch_existing()
    print("== css ==")
    patch_css()
    print("== new pages ==")
    for lang in ("fr", "en", "ar"):
        for slug in SLUGS:
            build_page(lang, slug)
    print("== 404 ==")
    build_404()
    print("== sitemaps ==")
    build_sitemaps()
    print("done")
