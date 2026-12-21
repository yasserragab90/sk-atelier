# -*- coding: utf-8 -*-
"""Build du site SK ATELIER.

    python3 _gen/build.py            # ecrit les pages dans le depot
    python3 _gen/build.py --out DIR  # ecrit ailleurs (pour comparer)
    python3 _gen/build.py --check    # construit dans un dossier temporaire
                                     # et compare avec le depot, sans rien ecrire

Ce que le build ecrit, et rien d'autre :
    - les 14 pages projet x 3 langues (42 pages)
    - les 3 pages portfolio
    - les 7 pages service x 3 langues (21 pages), le 404 et les 4 sitemaps
      (via _gen/gen.py, qui garde le texte des prestations dans c_fr/c_en/c_ar.py)

Ce que le build ne touche pas : index, a-propos, contact, devis, brief,
reply-kit. Ces pages restent ecrites a la main.

Les donnees des projets sont dans _data/projects.json.
L'ossature des pages (head, en-tete, pied de page, bandeau de contact) est
dans _gen/templates/.
"""
import io, json, os, re, sys, html, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TPL_DIR = os.path.join(HERE, "templates")
DATA_FILE = os.path.join(ROOT, "_data", "projects.json")

# ------------------------------------------------------- coordonnées
SITE_FILE = os.path.join(ROOT, "_data", "site.json")
PHONE_RE = re.compile(r"\+\d[\d\s]{6,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
WA_RE = re.compile(r'https://wa\.me/\d+')

def load_site():
    with io.open(SITE_FILE, encoding="utf-8") as f:
        return json.load(f)

def inject_contacts(out_dir):
    """Réécrit les liens de contact marqués data-contact depuis _data/site.json.

    Aucun libellé n'est touché : seule l'adresse du lien et le numéro affiché
    changent. Un lien tel: ou wa.me sans marque, ou une marque inconnue, arrête
    le build : mieux vaut une erreur qu'un ancien numéro laissé en place.
    """
    site = load_site()
    contacts = site["contacts"]
    email = site["email"]
    anchor = re.compile(r'<a\b[^>]*data-contact="([a-z]+)"[^>]*>.*?</a>', re.S)
    touched = 0

    text_re = re.compile(r'(<(p|span)\b[^>]*data-site-text="([a-z]+)"[^>]*>)(.*?)(</\2>)', re.S)

    def escape_like(value, old):
        if "&amp;" in old or "&lt;" in old:
            return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return value

    for d in ("", "en/", "ar/"):
        base = os.path.join(out_dir, d) if d else out_dir
        if not os.path.isdir(base):
            continue
        lang = {"": "fr", "en/": "en", "ar/": "ar"}[d]
        for f in sorted(os.listdir(base)):
            if not f.endswith(".html"):
                continue
            path = os.path.join(base, f)
            src = io.open(path, encoding="utf-8").read()
            orig = src

            def text_repl(m):
                key = m.group(3)
                table = site.get(key)
                if not isinstance(table, dict) or lang not in table:
                    raise SystemExit("textes : clé « %s » absente de _data/site.json (%s%s)" % (key, d, f))
                return m.group(1) + escape_like(table[lang], m.group(4)) + m.group(5)

            src = text_re.sub(text_repl, src)

            def ig_repl(m):
                whole = m.group(0)
                cut = whole.index(">") + 1
                tag, inner = whole[:cut], whole[cut:]
                tag = re.sub(r'href="https://www\.instagram\.com/[^"]*"',
                             'href="https://www.instagram.com/%s"' % site["instagram"], tag)
                return tag + re.sub(r"@[A-Za-z0-9_.]+", "@" + site["instagram"], inner)

            src = re.sub(r'<a\b[^>]*data-instagram="1"[^>]*>.*?</a>', ig_repl, src, flags=re.S)

            # 1. tout lien de contact non marqué fait échouer le build
            for m in re.finditer(r'<a\b[^>]*href="(tel:[^"]+|https://wa\.me/[^"]+)"[^>]*>', src):
                if "data-contact" not in m.group(0):
                    raise SystemExit("coord : lien de contact sans data-contact dans %s%s : %s"
                                     % (d, f, m.group(0)[:90]))

            def repl(m):
                whole = m.group(0)
                key = m.group(1)
                cut = whole.index(">") + 1
                tag, inner = whole[:cut], whole[cut:]
                if key == "email":
                    tag = re.sub(r'href="mailto:[^"]*"', 'href="mailto:%s"' % email, tag)
                    return tag + MAIL_RE.sub(email, inner)
                c = contacts.get(key)
                if not c:
                    raise SystemExit("coord : marque inconnue « %s » dans %s%s" % (key, d, f))
                tag = re.sub(r'href="tel:[^"]*"', 'href="tel:%s"' % c["tel"], tag)
                tag = WA_RE.sub("https://wa.me/%s" % c["whatsapp"], tag)
                return tag + PHONE_RE.sub(c["display"], inner)

            src = anchor.sub(repl, src)

            # 2. le formulaire de devis envoie vers le contact principal
            prim = contacts[site.get("primary", "tunisie")]
            src = re.sub(r'data-wa="\d+"', 'data-wa="%s"' % prim["whatsapp"], src)
            src = re.sub(r'data-mailto="[^"]*"', 'data-mailto="%s"' % email, src)

            if src != orig:
                io.open(path, "w", encoding="utf-8", newline="\n").write(src)
                touched += 1
    print("  coordonnées : %d fichiers mis à jour" % touched)

# ------------------------------------------------------------------ gen.py
def _load_gen():
    spec = importlib.util.spec_from_file_location("gen", os.path.join(HERE, "gen.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

gen = _load_gen()
LANGS = gen.LANGS
BASE = gen.BASE

# ------------------------------------------------------------------ outils
def esc(s):
    """texte brut -> HTML sur"""
    if s is None:
        return ""
    s = str(s)
    # l'apostrophe n'a pas besoin d'etre echappee en HTML : on la garde telle
    # quelle, c'est ce que le site ecrit deja partout
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;").replace("\xa0", "&nbsp;"))

def frag(s):
    """fragment HTML deja ecrit dans les donnees : on ne l'echappe pas"""
    if s is None:
        return ""
    return str(s).replace("\xa0", "&nbsp;")

def txt(s):
    """champ de contenu : s'il porte un peu de balisage (un <span> pour une
    expression latine dans une phrase arabe, par exemple), on le laisse tel
    quel ; sinon on l'echappe comme du texte"""
    if s is None:
        return ""
    s = str(s)
    return frag(s) if "<" in s else esc(s)

def read_tpl(name):
    with io.open(os.path.join(TPL_DIR, name), encoding="utf-8") as f:
        return f.read()

def render(tpl, vars):
    out = tpl
    for k, v in vars.items():
        out = out.replace("{{%s}}" % k, v)
    left = re.findall(r"\{\{[a-z_]+\}\}", out)
    assert not left, left
    return out

def write_file(out_dir, rel, s):
    full = os.path.join(out_dir, rel)
    d = os.path.dirname(full)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with io.open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    return rel

# ------------------------------------------------------------------ head
COMMENT_LONG = """<!-- URL ABSOLUES PROVISOIRES \u2014 base : https://yasserragab90.github.io/sk-atelier/
     Le site est servi depuis ce sous-dossier GitHub Pages.
     \u00c0 REMPLACER le jour o\u00f9 le domaine r\u00e9el arrive : og:url, og:image et ses
     dimensions ci-dessous, les liens hreflang plus bas, puis sitemap.xml et robots.txt. -->"""
COMMENT_SHORT = "<!-- URL ABSOLUES PROVISOIRES : base https://yasserragab90.github.io/sk-atelier/ -->"
HREFLANG_LONG = """<!-- HREFLANG \u2014 URL absolues, base provisoire (sous-dossier GitHub Pages).
     \u00c0 REMPLACER par le domaine r\u00e9el, ici et dans sitemap.xml / robots.txt. -->"""
HREFLANG_SHORT = "<!-- HREFLANG \u2014 base provisoire, \u00e0 remplacer par le domaine r\u00e9el -->"

def build_head(lang, slug, title, desc, og_title=None, og_desc=None, comment="long", ldjson=""):
    L = LANGS[lang]
    tpl = read_tpl("head.html")
    if ldjson:
        tpl = tpl.replace("{{ldjson}}", ldjson)
    else:
        tpl = tpl.replace("\n{{ldjson}}", "")
    v = {
        "lang": L["html_lang"], "dir_attr": L["alt"],
        "title": esc(title), "desc": esc(desc),
        "og_title": esc(og_title if og_title is not None else title),
        "og_desc": esc(og_desc if og_desc is not None else desc),
        "canonical": BASE + L["dir"] + slug + ".html",
        "base": BASE, "prefix": L["prefix"], "locale": L["locale"], "slug": slug,
        "comment": COMMENT_LONG if comment == "long" else COMMENT_SHORT,
        "hreflang_comment": HREFLANG_LONG if comment == "long" else HREFLANG_SHORT,
    }
    return render(tpl, v).rstrip("\n")

# ------------------------------------------------------------------ ossature
def build_header(lang, slug, current=None):
    """en-tete commun. `current` = nom de page du menu a marquer (portfolio,
    projet...). Les pages service et projet n'en marquent aucune, comme
    aujourd'hui."""
    L = LANGS[lang]
    h = read_tpl("header.%s.html" % lang)
    h = h.replace("{{prefix}}", L["prefix"]).replace("{{slug}}", slug)
    h = h.replace(' aria-current="page"', "")
    if current:
        # seul le menu du haut porte la marque, comme sur le site actuel
        # le lien du menu est relatif a la langue : pas de prefixe ici
        h = h.replace('href="%s.html"' % current,
                      'href="%s.html" aria-current="page"' % current, 1)
    return h

def build_footer(lang):
    L = LANGS[lang]
    return read_tpl("footer.%s.html" % lang).replace("{{prefix}}", L["prefix"])

def build_tail(lang):
    L = LANGS[lang]
    return read_tpl("tail.%s.html" % lang).replace("{{prefix}}", L["prefix"])

def build_cta(lang, cta, variant="a", portfolio=False):
    """bandeau de contact en bas de page ; le bouton devis est dans le gabarit"""
    name = "cta-portfolio.%s.html" % lang if portfolio else "cta-%s.%s.html" % (variant, lang)
    return render(read_tpl(name), {"h2": txt(cta["h2"]), "p": txt(cta["p"])})

def page(lang, slug, head_html, body_html, current=None):
    return "\n".join([head_html.rstrip("\n"), "<body>", build_header(lang, slug, current).rstrip("\n"),
                      body_html, build_footer(lang).rstrip("\n"),
                      build_tail(lang).strip("\n"), ""])

# ------------------------------------------------------------------ briques
def render_card(lang, c):
    L = LANGS[lang]
    cat = (' data-cat="%s"' % " ".join(c["cats"])) if c.get("cats") else ""
    return ('<a class="card" href="%s"%s>\n'
            '  <div class="card-media"><img src="%s%s" alt="%s" loading="lazy" width="%d" height="%d"></div>\n'
            '  <div class="card-body"><span class="card-label">%s</span><h3>%s</h3><p>%s</p></div>\n'
            '</a>') % (c["href"], cat, L["prefix"], c["img"], esc(c["alt"]),
                       c["w"], c["h"], txt(c["label"]), txt(c["title"]), txt(c["text"]))

def render_figure(lang, f):
    L = LANGS[lang]
    cat = (' data-cat="%s"' % " ".join(f["cats"])) if f.get("cats") else ""
    cap = f.get("cap") or (f["label"] + " \u2014 " + f["title"])
    return ('<figure%s>\n'
            '  <button class="shot" type="button" data-full="%s%s" data-alt="%s" data-caption="%s">\n'
            '    <img src="%s%s" alt="%s" loading="lazy" width="%d" height="%d">\n'
            '  </button>\n'
            '  <figcaption><span class="g-label">%s</span><span class="g-title">%s</span></figcaption>\n'
            '</figure>') % (cat, L["prefix"], f["img"], esc(f["alt"]), esc(cap),
                            L["prefix"], f["img"], esc(f["alt"]), f["w"], f["h"],
                            txt(f["label"]), txt(f["title"]))

def section_head(num, h2, lead, extra=""):
    lead_html = ('<p class="lead" style="margin-top:14px">%s</p>' % txt(lead)) if lead else ""
    num_html = ('<p class="eyebrow"><span class="num">%s</span></p>' % num) if num else ""
    return '<div class="section-head"><div>%s<h2>%s</h2>%s</div>%s</div>' % (num_html, txt(h2), lead_html, extra)

# ------------------------------------------------------------------ pages projet
# projets masqués depuis /admin : `hidden: true` dans la donnée. Ils ne sont
# plus générés, plus listés, et leurs pages sont retirées du dépôt au build.
HIDDEN = set()
EXISTING = set()   # slugs présents dans la donnée, masqués compris

def render_prose(p):
    out = []
    for b in p["prose"]:
        if "h2" in b:
            st = (' style="%s"' % b["style"]) if b.get("style") else ""
            out.append("        <h2%s>%s</h2>" % (st, esc(b["h2"])))
        elif "p" in b:
            out.append("        <p>%s</p>" % frag(b["p"]))
        elif "quote" in b:
            cite = ('<cite>%s</cite>' % frag(b["cite"])) if b.get("cite") else ""
            out.append('        <blockquote class="quote">%s%s</blockquote>' % (frag(b["quote"]), cite))
    return "\n".join(out)

def render_aside(p, lang):
    out = []
    for b in p["aside"]:
        if "eyebrow" in b:
            st = (' style="%s"' % b["style"]) if b.get("style") else ""
            out.append('        <p class="eyebrow"%s>%s</p>' % (st, esc(b["eyebrow"])))
        elif "note" in b:
            st = (' style="%s"' % b["style"]) if b.get("style") else ""
            out.append('        <p class="small"%s>%s</p>' % (st, frag(b["note"])))
        elif "doc" in b:
            L = LANGS[lang]
            d = b["doc"]
            out.append('        <p class="small"><a href="%s%s" target="_blank" rel="noopener noreferrer">%s</a></p>'
                       % (L["prefix"], d["href"], txt(d["label"])))
        elif "process" in b:
            pr = b["process"]
            st = (' style="%s"' % pr["style"]) if pr.get("style") else ""
            steps = "".join('<div class="step"><span class="n">%02d</span><div><h4>%s</h4><p>%s</p></div></div>'
                            % (i + 1, esc(s["h"]), esc(s["p"])) for i, s in enumerate(pr["steps"]))
            out.append('        <div class="process"%s>%s</div>' % (st, steps))
    return "\n".join(out)

def _next_ok(card):
    """une carte « autres projets » ne doit pas pointer vers une page qui
    n'existe plus : un projet masqué ou retiré de la donnée est écarté. Les
    cartes qui visent une page écrite à la main (portfolio.html) restent."""
    href = card.get("href", "")
    if not href.startswith("projet"):
        return True
    slug = href[:-5] if href.endswith(".html") else href
    return slug in EXISTING and slug not in HIDDEN

def render_project(proj, lang, data):
    L = LANGS[lang]
    p = proj["pages"][lang]
    parts = []

    parts.append('<main id="main">\n'
                 '<section class="page-head">\n  <div class="wrap">\n'
                 '    <p class="eyebrow">%s</p>\n    <h1>%s</h1>\n    <p class="lead">%s</p>\n'
                 '  </div>\n</section>' % (txt(p["eyebrow"]), txt(p["h1"]), txt(p["lead"])))

    meta = "".join('<div><span class="k">%s</span><span class="%s"%s>%s</span></div>'
                   % (txt(m["k"]), m.get("vcls", "v"),
                      (' dir="%s"' % m["vdir"]) if m.get("vdir") else "", txt(m["v"]))
                   for m in p["meta"])
    hero = ['<section class="section section--ivory" style="padding-top:0">\n  <div class="wrap">',
            '    <div class="%s">%s</div>' % (p.get("meta_cls", "meta meta--four"), meta),
            '    <div class="media-frame" style="aspect-ratio:16/10">',
            '      <img src="%s%s" alt="%s" width="%d" height="%d">'
            % (L["prefix"], p["hero"]["img"], esc(p["hero"]["alt"]), p["hero"]["w"], p["hero"]["h"]),
            '      <span class="chip chip--gold">%s</span>' % txt(p["chip"]),
            '    </div>']
    if p.get("notice"):
        hero.append('    <p class="notice" style="margin-top:clamp(24px,3vw,36px)">%s</p>' % txt(p["notice"]))
    hero += ['    <div class="split" style="margin-top:clamp(36px,4vw,60px)">',
             '      <div class="prose">', render_prose(p), '      </div>',
             '      <div>', render_aside(p, lang), '      </div>',
             '    </div>',
             '  </div>\n</section>']
    parts.append("\n".join(hero))

    g = p.get("gallery")
    if g and g.get("figures"):
        figs = "".join(render_figure(lang, f) for f in g["figures"])
        head = section_head(g["num"], g["h2"], g["lead"]) if g.get("h2") else ""
        inner = (head + "\n    " if head else "") + '<div class="%s">%s</div>' % (g.get("cls", "gallery"), figs)
        parts.append('<section class="section section--%s">\n  <div class="wrap">\n    %s\n  </div>\n</section>'
                     % (g.get("tone", "beige"), inner))

    nx = p["next"]
    cards = "".join(render_card(lang, c) for c in nx["cards"] if _next_ok(c))
    parts.append('<section class="section section--ivory">\n  <div class="wrap">\n'
                 '    <div class="section-head"><div><p class="eyebrow">%s</p><h2>%s</h2></div></div>\n'
                 '    <div class="cards %s">%s</div>\n  </div>\n</section>'
                 % (frag(nx["eyebrow"]), txt(nx["h2"]), nx["style"], cards))

    body = "\n\n".join(parts)
    body += "\n" + build_cta(lang, p["cta"], p.get("cta_variant", "a")).rstrip("\n")
    body += "\n" + read_tpl("dialog.%s.html" % lang).rstrip("\n")
    body += "\n</main>"

    head_html = build_head(lang, proj["slug"], p["title"], p["desc"],
                           p.get("og_title"), p.get("og_desc"), comment="long")
    return page(lang, proj["slug"], head_html, body, current=p.get("nav_current"))

# ------------------------------------------------------------------ portfolio
def render_portfolio(data, lang):
    L = LANGS[lang]
    pf = data["portfolio"][lang]
    parts = ['<main id="main">\n'
             '<section class="page-head">\n  <div class="wrap">\n'
             '    <p class="eyebrow">%s</p>\n    <h1>%s</h1>\n    <p class="lead">%s</p>\n'
             '  </div>\n</section>' % (txt(pf["eyebrow"]), txt(pf["h1"]), txt(pf["lead"]))]

    btns = "".join('<button class="filter" type="button" data-filter="%s" aria-pressed="%s">%s</button>'
                   % (b["key"], b["pressed"], txt(b["label"])) for b in pf["filters"])
    parts.append('<section class="section section--tight">\n  <div class="wrap">\n'
                 '    <div class="filters" role="group" aria-label="%s">%s</div>\n'
                 '  </div>\n</section>' % (esc(pf["filters_label"]), btns))

    r = pf["realised"]
    btn = ('<p style="margin:0"><a class="btn" href="%s">%s <span class="arrow">\u2192</span></a></p>'
           % (r["cta_href"], txt(r["cta_label"])))
    figs = "".join(render_figure(lang, f) for f in r["figures"])
    parts.append('<section class="section section--%s">\n  <div class="wrap">\n    %s\n'
                 '    <div class="%s">%s</div>\n  </div>\n</section>'
                 % (r["tone"], section_head(r["num"], r["h2"], r["lead"], btn),
                    r.get("cls", "gallery"), figs))

    c = pf["concepts"]
    cards = "".join(render_card(lang, {
        "href": p["slug"] + ".html", "cats": p["card"]["cats"], "img": p["card"]["img"],
        "w": p["card"]["w"], "h": p["card"]["h"], "label": p["card"]["label"][lang],
        "title": p["card"]["title"][lang], "text": p["card"]["text"][lang],
        "alt": p["card"]["alt"][lang]}) for p in data["projects"]
        if "card" in p and p["slug"] not in HIDDEN)
    notice = ""
    if c.get("notice"):
        notice = '\n    <p class="notice" style="%s">%s</p>' % (c.get("notice_style", ""), txt(c["notice"]))
    parts.append('<section class="section section--%s">\n  <div class="wrap">\n    %s%s\n'
                 '    <div class="cards cards--proj">%s</div>\n  </div>\n</section>'
                 % (c["tone"], section_head(c["num"], c["h2"], c["lead"]), notice, cards))

    e = pf["extras"]
    efigs = "".join(render_figure(lang, f) for f in e["figures"])
    parts.append('<section class="section section--%s">\n  <div class="wrap">\n    %s\n'
                 '    <div class="%s">%s</div>\n  </div>\n</section>'
                 % (e["tone"], section_head(e["num"], e["h2"], e["lead"]), e.get("cls", "gallery"), efigs))

    body = "\n\n".join(parts)
    body += "\n" + build_cta(lang, pf["cta"], portfolio=True).rstrip("\n")
    body += "\n" + read_tpl("dialog.%s.html" % lang).rstrip("\n")
    body += "\n</main>"
    head_html = build_head(lang, "portfolio", pf["title"], pf["desc"],
                           pf.get("og_title"), pf.get("og_desc"), comment="long")
    return page(lang, "portfolio", head_html, body, current="portfolio")

# ------------------------------------------------------------------ gen.py
def wire_gen(out_dir):
    """gen.py ecrit les pages service, le 404 et les sitemaps. On lui donne les
    gabarits communs pour qu'il n'y ait qu'une seule source d'en-tete."""
    gen.OUT = out_dir
    gen.TODAY = json.load(io.open(DATA_FILE, encoding="utf-8"))["site"]["lastmod"]

    def _write(p, s):
        write_file(out_dir, p, s)
        print("  %s" % p)
    gen.write = _write

    def _extract_header(src, slug, lang):
        return build_header(lang, slug).rstrip("\n")
    gen.extract_header = _extract_header

    def _extract_footer(src):
        lang = re.search(r'<html lang="(\w\w)"', src).group(1)
        return build_footer(lang).rstrip("\n") + build_tail(lang)
    gen.extract_footer = _extract_footer

    def _build_head(c, L, slug, schema):
        lang = {"": "fr", "en/": "en", "ar/": "ar"}[L["dir"]]
        ld = ('<script type="application/ld+json">\n%s\n</script>'
              % json.dumps(schema, ensure_ascii=False, indent=2)) if schema else ""
        return build_head(lang, slug, c["title"], c["desc"], comment="short", ldjson=ld)
    gen.build_head = _build_head

def build(out_dir):
    data = json.load(io.open(DATA_FILE, encoding="utf-8"))
    HIDDEN.clear()
    HIDDEN.update(p["slug"] for p in data["projects"] if p.get("hidden"))
    EXISTING.clear()
    EXISTING.update(p["slug"] for p in data["projects"])
    if HIDDEN:
        print("== projets masqués : %s ==" % ", ".join(sorted(HIDDEN)))
        if os.path.abspath(out_dir) == os.path.abspath(ROOT):
            for slug in sorted(HIDDEN):
                for lang in data["site"]["languages"]:
                    f = os.path.join(ROOT, LANGS[lang]["dir"] + slug + ".html")
                    if os.path.exists(f):
                        os.remove(f)
                        print("  supprimé %s" % f)
    written = []
    print("== pages projet ==")
    for proj in data["projects"]:
        if proj["slug"] in HIDDEN:
            continue
        for lang in data["site"]["languages"]:
            rel = LANGS[lang]["dir"] + proj["slug"] + ".html"
            written.append(write_file(out_dir, rel, render_project(proj, lang, data)))
            print("  %s" % rel)
    print("== portfolio ==")
    for lang in data["site"]["languages"]:
        rel = LANGS[lang]["dir"] + "portfolio.html"
        written.append(write_file(out_dir, rel, render_portfolio(data, lang)))
        print("  %s" % rel)
    print("== pages service, 404, sitemaps ==")
    wire_gen(out_dir)
    for lang in data["site"]["languages"]:
        for slug in gen.SLUGS:
            gen.build_page(lang, slug)
            written.append(LANGS[lang]["dir"] + slug + ".html")
    # pages de projets retirés de la donnée : on les enlève du dépôt
    if os.path.abspath(out_dir) == os.path.abspath(ROOT):
        for lang in data["site"]["languages"]:
            d = os.path.join(ROOT, LANGS[lang]["dir"]) if LANGS[lang]["dir"] else ROOT
            for f in sorted(os.listdir(d)):
                if not re.match(r"^projet(-[a-z0-9-]+)?\.html$", f):
                    continue
                if f[:-5] not in EXISTING:
                    os.remove(os.path.join(d, f))
                    print("  supprimé %s%s" % (LANGS[lang]["dir"], f))
    inject_contacts(out_dir)
    gen.build_404()
    written.append("404.html")
    gen.build_sitemaps()
    written += ["sitemap.xml", "sitemap-fr.xml", "sitemap-en.xml", "sitemap-ar.xml"]
    return written

def main(argv):
    if "--check" in argv:
        import tempfile, subprocess
        tmp = tempfile.mkdtemp(prefix="sk-build-")
        written = build(tmp)
        print("\n== comparaison avec le depot ==")
        rc = 0
        for rel in written:
            a = os.path.join(tmp, rel)
            b = os.path.join(ROOT, rel)
            if not os.path.exists(b):
                print("  ABSENT dans le depot : %s" % rel); rc = 1; continue
            if io.open(a, encoding="utf-8").read() != io.open(b, encoding="utf-8").read():
                print("  DIFFERE : %s" % rel); rc = 1
        if rc == 0:
            print("  %d fichiers identiques au caractere pres" % len(written))
        return rc
    out = ROOT
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    written = build(out)
    print("\n%d fichiers ecrits dans %s" % (len(written), out))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
