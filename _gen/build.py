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

Les donnees sont dans _data/ : site.json (langues, date), portfolio.json
(la page portfolio) et projects/ (un fichier par projet). Un fichier par
projet parce que l'editeur en ligne (admin/) ecrit un projet a la fois : une
faute de saisie ne peut abimer qu'un projet, pas les dix-neuf.
L'ossature des pages (head, en-tete, pied de page, bandeau de contact) est
dans _gen/templates/.
"""
import io, json, os, re, sys, html, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TPL_DIR = os.path.join(HERE, "templates")
DATA_DIR = os.path.join(ROOT, "_data")
SITE_FILE = os.path.join(DATA_DIR, "site.json")
PORTFOLIO_FILE = os.path.join(DATA_DIR, "portfolio.json")
PROJECTS_DIR = os.path.join(DATA_DIR, "projects")

# Le site est servi depuis un sous-dossier GitHub Pages. L'editeur en ligne
# ecrit des chemins absolus (public_folder de admin/config.yml) ; ici on les
# ramene a la forme relative utilisee partout : assets/img/x.jpg, que le
# prefixe de langue complete ensuite.
BASE_PATH = "/sk-atelier/"

def load_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)

def load_data():
    """site.json + portfolio.json + un fichier par projet.

    L'ordre du portfolio vient du champ `order` de chaque projet (0 passe en
    tete, ce qui met un projet neuf devant), puis du slug a egalite.
    """
    projects = [load_json(os.path.join(PROJECTS_DIR, n))
                for n in sorted(os.listdir(PROJECTS_DIR)) if n.endswith(".json")]
    projects.sort(key=lambda p: (p.get("order", 0), p["slug"]))
    return {"site": load_json(SITE_FILE),
            "portfolio": load_json(PORTFOLIO_FILE),
            "projects": projects}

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

def media(path):
    """chemin d'image ramene a la forme du site : assets/img/x.jpg"""
    if not path:
        return ""
    p = str(path)
    if p.startswith(BASE_PATH):
        return p[len(BASE_PATH):]
    return p[1:] if p.startswith("/") else p

def img_size(rel):
    """Largeur et hauteur lues dans le fichier image, sans dependance : un
    JPEG (marqueur SOFn) ou un PNG (bloc IHDR). Sert quand la donnee ne les
    porte pas, pour que l'editeur en ligne n'ait pas a les saisir."""
    try:
        with io.open(os.path.join(ROOT, media(rel)), "rb") as f:
            head = f.read(32)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                return (int.from_bytes(head[16:20], "big"),
                        int.from_bytes(head[20:24], "big"))
            if head[:2] != b"\xff\xd8":
                return None
            f.seek(2)
            while True:
                if f.read(1) != b"\xff":
                    continue
                marker = f.read(1)
                while marker == b"\xff":
                    marker = f.read(1)
                if not marker:
                    return None
                m = marker[0]
                if m == 0xd8 or m == 0x01 or 0xd0 <= m <= 0xd7:
                    continue
                length = int.from_bytes(f.read(2), "big")
                if 0xc0 <= m <= 0xcf and m not in (0xc4, 0xc8, 0xcc):
                    f.read(1)  # precision
                    h = int.from_bytes(f.read(2), "big")
                    w = int.from_bytes(f.read(2), "big")
                    return w, h
                f.seek(length - 2, 1)
    except (IOError, OSError):
        return None

def dims(obj):
    """(largeur, hauteur) : la donnee d'abord, le fichier image ensuite."""
    w, h = obj.get("w"), obj.get("h")
    if w and h:
        return w, h
    got = img_size(obj.get("img"))
    if not got:
        raise SystemExit("Dimensions introuvables pour %s : renseigner w et h."
                         % obj.get("img"))
    return got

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
    w, h = dims(c)
    cat = (' data-cat="%s"' % " ".join(c["cats"])) if c.get("cats") else ""
    return ('<a class="card" href="%s"%s>\n'
            '  <div class="card-media"><img src="%s%s" alt="%s" loading="lazy" width="%d" height="%d"></div>\n'
            '  <div class="card-body"><span class="card-label">%s</span><h3>%s</h3><p>%s</p></div>\n'
            '</a>') % (c["href"], cat, L["prefix"], media(c["img"]), esc(c["alt"]),
                       w, h, txt(c["label"]), txt(c["title"]), txt(c["text"]))

def render_figure(lang, f):
    L = LANGS[lang]
    w, h = dims(f)
    cat = (' data-cat="%s"' % " ".join(f["cats"])) if f.get("cats") else ""
    cap = f.get("cap") or (f["label"] + " \u2014 " + f["title"])
    return ('<figure%s>\n'
            '  <button class="shot" type="button" data-full="%s%s" data-alt="%s" data-caption="%s">\n'
            '    <img src="%s%s" alt="%s" loading="lazy" width="%d" height="%d">\n'
            '  </button>\n'
            '  <figcaption><span class="g-label">%s</span><span class="g-title">%s</span></figcaption>\n'
            '</figure>') % (cat, L["prefix"], media(f["img"]), esc(f["alt"]), esc(cap),
                            L["prefix"], media(f["img"]), esc(f["alt"]), w, h,
                            txt(f["label"]), txt(f["title"]))

def section_head(num, h2, lead, extra=""):
    lead_html = ('<p class="lead" style="margin-top:14px">%s</p>' % txt(lead)) if lead else ""
    num_html = ('<p class="eyebrow"><span class="num">%s</span></p>' % num) if num else ""
    return '<div class="section-head"><div>%s<h2>%s</h2>%s</div>%s</div>' % (num_html, txt(h2), lead_html, extra)

# ------------------------------------------------------------------ video
def video_src(url):
    """YouTube ou Vimeo -> (adresse d'integration, None).
    Tout autre lien -> (None, le lien tel quel) : on n'integre que ce qu'on
    sait integrer, le reste s'ouvre dans un onglet."""
    u = (url or "").strip()
    m = re.match(r"^https?://(?:www\.)?(?:youtube\.com/watch\?(?:[^#]*&)?v=|"
                 r"youtu\.be/|youtube\.com/shorts/|youtube\.com/embed/)"
                 r"([A-Za-z0-9_-]{6,})", u)
    if m:
        return "https://www.youtube-nocookie.com/embed/%s" % m.group(1), None
    m = re.match(r"^https?://(?:www\.)?vimeo\.com/(?:video/)?(\d+)", u)
    if m:
        return "https://player.vimeo.com/video/%s?dnt=1" % m.group(1), None
    return None, u

VIDEO_LABEL = {"fr": "Vid\u00e9o", "en": "Video", "ar": "\u0641\u064a\u062f\u064a\u0648"}
VIDEO_LINK = {"fr": "Voir la vid\u00e9o", "en": "Watch the video",
              "ar": "\u0634\u0627\u0647\u062f \u0627\u0644\u0641\u064a\u062f\u064a\u0648"}

def render_video(proj, lang):
    """Bloc video du projet, s'il y en a une. Un projet sans video ne rend
    rien du tout : la page reste exactement celle d'aujourd'hui."""
    v = proj.get("video") or {}
    url = (v.get("url") or "").strip()
    if not url:
        return ""
    cap = ((v.get("caption") or {}).get(lang) or "").strip()
    src, plain = video_src(url)
    if src:
        inner = ('<div class="media-frame" style="aspect-ratio:16/9">\n'
                 '      <iframe src="%s" title="%s" loading="lazy" allowfullscreen\n'
                 '        allow="accelerometer; autoplay; clipboard-write; encrypted-media; '
                 'gyroscope; picture-in-picture; web-share"\n'
                 '        referrerpolicy="strict-origin-when-cross-origin"></iframe>\n'
                 '    </div>' % (esc(src), esc(cap or VIDEO_LABEL[lang])))
        note = ('\n    <p class="small" style="margin-top:14px">%s</p>' % txt(cap)) if cap else ""
    else:
        inner = ('<p><a class="btn" href="%s" target="_blank" rel="noopener noreferrer">'
                 '%s <span class="arrow">\u2192</span></a></p>'
                 % (esc(plain), esc(cap or VIDEO_LINK[lang])))
        note = ""
    return ('<section class="section section--ivory" style="padding-top:0">\n  <div class="wrap">\n'
            '    <p class="eyebrow">%s</p>\n    %s%s\n  </div>\n</section>'
            % (txt(VIDEO_LABEL[lang]), inner, note))

# ------------------------------------------------------------------ pages projet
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
                       % (L["prefix"], media(d["href"]), txt(d["label"])))
        elif "process" in b:
            pr = b["process"]
            st = (' style="%s"' % pr["style"]) if pr.get("style") else ""
            steps = "".join('<div class="step"><span class="n">%02d</span><div><h4>%s</h4><p>%s</p></div></div>'
                            % (i + 1, esc(s["h"]), esc(s["p"])) for i, s in enumerate(pr["steps"]))
            out.append('        <div class="process"%s>%s</div>' % (st, steps))
    return "\n".join(out)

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
            % ((L["prefix"], media(p["hero"]["img"]), esc(p["hero"]["alt"]))
               + dims(p["hero"])),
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

    vid = render_video(proj, lang)
    if vid:
        parts.append(vid)

    g = p.get("gallery")
    if g and g.get("figures"):
        figs = "".join(render_figure(lang, f) for f in g["figures"])
        head = section_head(g["num"], g["h2"], g["lead"]) if g.get("h2") else ""
        inner = (head + "\n    " if head else "") + '<div class="%s">%s</div>' % (g.get("cls", "gallery"), figs)
        parts.append('<section class="section section--%s">\n  <div class="wrap">\n    %s\n  </div>\n</section>'
                     % (g.get("tone", "beige"), inner))

    nx = p["next"]
    cards = "".join(render_card(lang, c) for c in nx["cards"])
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
        "alt": p["card"]["alt"][lang]}) for p in data["projects"] if "card" in p)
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
    gen.TODAY = load_json(SITE_FILE)["lastmod"]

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
    data = load_data()
    written = []
    print("== pages projet ==")
    for proj in data["projects"]:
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
