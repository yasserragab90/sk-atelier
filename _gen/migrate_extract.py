# -*- coding: utf-8 -*-
"""Migration, une seule fois : sort le contenu des pages ecrites a la main
(14 pages projet x 3 langues + 3 pages portfolio) vers _data/projects.json,
et fabrique les gabarits partages (_gen/templates/) a partir de services.html.

Ce script n'est PAS lance par le build. Il documente d'ou vient le JSON et
permet de refaire l'extraction si besoin. Le build, lui, ne lit que
_data/projects.json + _gen/templates/.
"""
import io, json, os, re, html, sys

ROOT = "/tmp/build"
LANGDIR = {"fr": "", "en": "en/", "ar": "ar/"}

def read(p):
    with io.open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()

def write(p, s):
    full = os.path.join(ROOT, p)
    d = os.path.dirname(full)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with io.open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("   wrote %-46s %6d o" % (p, len(s)))

def un(s):
    """entites -> texte brut (le build re-echappe a l'ecriture)"""
    return html.unescape(s)

def norm(path):
    """chemin d'image ramene a la racine du site (assets/...), le prefixe
    ../ est rajoute par le build pour en/ et ar/"""
    assert path.startswith("assets/") or path.startswith("../assets/"), path
    return path[3:] if path.startswith("../") else path

# ---------------------------------------------------------------- gabarits
def build_templates():
    """en-tete, pied de page et fin de page, pris sur services.html (la page
    canonique), avec des jetons a la place du nom de page."""
    print("== gabarits ==")
    for lang, d in LANGDIR.items():
        up = "../" if d else ""
        src = read(d + "services.html")
        header = src[src.index('<a class="skip"'):src.index("</header>") + len("</header>")]

        def langblock(m):
            b = m.group(0)
            for pre in ('href="%s"' % up, 'href="%s' % up):
                pass
            b = b.replace('href="%sservices.html"' % up, 'href="{{prefix}}{{slug}}.html"')
            b = b.replace('href="%sen/services.html"' % up, 'href="{{prefix}}en/{{slug}}.html"')
            b = b.replace('href="%sar/services.html"' % up, 'href="{{prefix}}ar/{{slug}}.html"')
            assert "services.html" not in b, b
            return b
        header = re.sub(r'<div class="lang"[^>]*>.*?</div>', langblock, header, flags=re.S)
        assert header.count("{{slug}}") == 4, header.count("{{slug}}")
        # tout le reste est deja relatif a la langue de la page : on le garde tel quel
        write("_gen/templates/header.%s.html" % lang, header + "\n")

        k = src.index("<footer")
        f = src[k:src.index("</footer>") + len("</footer>")]
        write("_gen/templates/footer.%s.html" % lang, f + "\n")

        tail = src[src.index("</footer>") + len("</footer>"):]
        write("_gen/templates/tail.%s.html" % lang, tail)

# ---------------------------------------------------------------- briques
def blocks_prose(inner):
    """sequence h2 / p / blockquote du bloc .prose"""
    out = []
    for m in re.finditer(r'<h2([^>]*)>(.*?)</h2>|<p>(.*?)</p>|<blockquote class="quote">(.*?)</blockquote>', inner, re.S):
        if m.group(2) is not None:
            st = re.search(r'style="([^"]*)"', m.group(1))
            b = {"h2": un(m.group(2))}
            if st:
                b["style"] = st.group(1)
            out.append(b)
        elif m.group(3) is not None:
            out.append({"p": un(m.group(3))})
        else:
            q = m.group(4)
            cite = re.search(r'<cite>(.*?)</cite>', q, re.S)
            body = q[:cite.start()] if cite else q
            blk = {"quote": un(body)}
            if cite:
                blk["cite"] = un(cite.group(1))
            out.append(blk)
    return out

def blocks_aside(inner):
    out = []
    pat = re.compile(r'<p class="eyebrow"([^>]*)>|<p class="small"([^>]*)>|<div class="process"([^>]*)>')
    i = 0
    while True:
        m = pat.search(inner, i)
        if not m:
            break
        if m.group(1) is not None:
            j = inner.index("</p>", m.end())
            b = {"eyebrow": un(inner[m.end():j])}
            st = re.search(r'style="([^"]*)"', m.group(1))
            if st:
                b["style"] = st.group(1)
            out.append(b); i = j + 4
        elif m.group(2) is not None:
            j = inner.index("</p>", m.end())
            b = {"note": un(inner[m.end():j])}
            st = re.search(r'style="([^"]*)"', m.group(2))
            if st:
                b["style"] = st.group(1)
            out.append(b); i = j + 4
        else:
            body, end = div_block(inner, m.start())
            steps = []
            for st_ in re.finditer(r'<div class="step"><span class="n">(\d+)</span><div><h4>(.*?)</h4><p>(.*?)</p></div></div>',
                                   body, re.S):
                steps.append({"h": un(st_.group(2)), "p": un(st_.group(3))})
            b = {"process": {"steps": steps}}
            st = re.search(r'style="([^"]*)"', m.group(3))
            if st:
                b["process"]["style"] = st.group(1)
            out.append(b); i = end
    return out


def div_block(s, start):
    """contenu du <div ...> qui commence a start, avec ses div imbriques"""
    i = s.index(">", start) + 1
    depth = 1
    for m in re.finditer(r'<div\b|</div>', s[i:]):
        depth += 1 if m.group(0).startswith("<div") else -1
        if depth == 0:
            return s[i:i + m.start()], i + m.end()
    raise ValueError("div non ferme")

def cards_block(s):
    m = re.search(r'<div class="cards (cards--\w+)">', s)
    inner, _ = div_block(s, m.start())
    return m.group(1), inner

FIG = re.compile(
    r'<figure( data-cat="([^"]*)")?>\s*'
    r'<button class="shot" type="button" data-full="([^"]*)" data-alt="([^"]*)" data-caption="([^"]*)">\s*'
    r'<img src="([^"]*)" alt="([^"]*)" loading="lazy" width="(\d+)" height="(\d+)">\s*'
    r'</button>\s*'
    r'<figcaption><span class="g-label">([^<]*)</span><span class="g-title">(.*?)</span></figcaption>\s*'
    r'</figure>', re.S)

def figures(inner):
    out = []
    for m in FIG.finditer(inner):
        _dc, cats, src, alt, cap, imgsrc, imgalt, w, h, label, title = m.groups()
        assert src == imgsrc and alt == imgalt, (src, imgsrc)
        f = {"img": norm(src), "alt": un(alt), "w": int(w), "h": int(h),
             "label": un(label), "title": un(title)}
        if cats:
            f["cats"] = cats.split()
        if un(cap) != un(label) + " \u2014 " + un(title):
            f["cap"] = un(cap)
        out.append(f)
    return out

CARD = re.compile(
    r'<a class="card" href="([^"]*)"(?: data-cat="([^"]*)")?>\s*'
    r'<div class="card-media"><img src="([^"]*)" alt="([^"]*)" loading="lazy" width="(\d+)" height="(\d+)"></div>\s*'
    r'<div class="card-body"><span class="card-label">([^<]*)</span><h3>(.*?)</h3><p>(.*?)</p></div>\s*'
    r'</a>', re.S)

def cards(inner):
    out = []
    for m in CARD.finditer(inner):
        href, cats, img, alt, w, h, label, title, text = m.groups()
        c = {"href": href, "img": norm(img), "alt": un(alt), "w": int(w), "h": int(h),
             "label": un(label), "title": un(title), "text": un(text)}
        if cats:
            c["cats"] = cats.split()
        out.append(c)
    return out

def head_bits(p):
    t = re.search(r'<title>(.*?)</title>', p, re.S).group(1)
    d = re.search(r'<meta name="description" content="(.*?)">', p, re.S).group(1)
    og = re.search(r'<meta property="og:title" content="(.*?)">', p, re.S).group(1)
    ogd = re.search(r'<meta property="og:description" content="(.*?)">', p, re.S).group(1)
    return un(t), un(d), un(og), un(ogd)

ARROWS = {}

VARIANTS = {}

def build_common_templates():
    """bandeau de contact des pages projet (une version par variante rencontree)
    et bandeau de la page portfolio, plus la lightbox."""
    print("== gabarits communs ==")
    slugs = [f[:-5] for f in sorted(os.listdir(ROOT)) if f.startswith("projet") and f.endswith(".html")]
    for lang, d in LANGDIR.items():
        blocks = {}
        for slug in slugs:
            src = read(d + slug + ".html")
            i = src.index('<section class="section section--forest">')
            j = src.index("</section>", i) + len("</section>")
            cta = src[i:j]
            h = re.search(r'<h2>(.*?)</h2>', cta, re.S)
            body = cta[:h.start(1)] + "{{h2}}" + cta[h.end(1):]
            pp = re.search(r'<h2>\{\{h2\}\}</h2>\s*<p>(.*?)</p>', body, re.S)
            body = body[:pp.start(1)] + "{{p}}" + body[pp.end(1):]
            blocks.setdefault(body, []).append(slug)
        # les variantes les plus frequentes d'abord : a, b, c...
        order = sorted(blocks.items(), key=lambda kv: (-len(kv[1]), kv[0]))
        VARIANTS[lang] = {}
        for k, (body, who) in enumerate(order):
            letter = "abcdefg"[k]
            for slug in who:
                VARIANTS[lang][slug] = letter
            write("_gen/templates/cta-%s.%s.html" % (letter, lang), body + "\n")
            print("   %s %s : %d page(s) %s" % (lang, letter, len(who), ", ".join(who[:3]) + ("..." if len(who) > 3 else "")))
        # portfolio
        src = read(d + "portfolio.html")
        i = src.index('<section class="section section--forest">')
        j = src.index("</section>", i) + len("</section>")
        cta = src[i:j]
        h = re.search(r'<h2>(.*?)</h2>', cta, re.S)
        cta = cta[:h.start(1)] + "{{h2}}" + cta[h.end(1):]
        pp = re.search(r'<h2>\{\{h2\}\}</h2>\s*<p>(.*?)</p>', cta, re.S)
        cta = cta[:pp.start(1)] + "{{p}}" + cta[pp.end(1):]
        write("_gen/templates/cta-portfolio.%s.html" % lang, cta + "\n")
        # lightbox : on garde la version traduite quand elle existe
        dialogs = {}
        for slug in slugs:
            src = read(d + slug + ".html")
            i = src.index("<dialog")
            j = src.index("</dialog>", i) + len("</dialog>")
            dialogs.setdefault(src[i:j], []).append(slug)
        best = sorted(dialogs.items(), key=lambda kv: (-len(kv[1]), kv[0]))[0][0]
        for dlg in dialogs:
            if 'aria-label="Fermer"' not in dlg:
                best = dlg
        write("_gen/templates/dialog.%s.html" % lang, best + "\n")

# ---------------------------------------------------------------- projets
def extract_project(lang, slug):
    p = read(LANGDIR[lang] + slug + ".html")
    main = p[p.index('<main id="main">'):p.index("</main>")]
    secs = [x for x in re.split(r'(?=<section )', main) if x.startswith('<section ')]
    # la derniere "section" contient la lightbox apres </section>
    page = {}
    page["title"], page["desc"], page["og_title"], page["og_desc"] = head_bits(p)

    navm = re.search(r'<nav class="nav"[^>]*>.*?</nav>', p, re.S)
    page["nav_current"] = None
    if navm:
        cur = re.search(r'<a href="([a-z0-9-]+)\.html" aria-current="page">', navm.group(0))
        if cur:
            page["nav_current"] = cur.group(1)
    ph = secs[0]
    page["eyebrow"] = un(re.search(r'<p class="eyebrow">(.*?)</p>', ph, re.S).group(1))
    page["h1"] = un(re.search(r'<h1>(.*?)</h1>', ph, re.S).group(1))
    page["lead"] = un(re.search(r'<p class="lead">(.*?)</p>', ph, re.S).group(1))

    hero = secs[1]
    page["meta"] = []
    for m in re.finditer(r'<div><span class="k"([^>]*)>(.*?)</span><span class="v([^"]*)"([^>]*)>(.*?)</span></div>',
                         hero, re.S):
        item = {"k": un(m.group(2)), "v": un(m.group(5))}
        cls = ("v" + m.group(3)).strip()
        if cls != "v":
            item["vcls"] = cls
        dr = re.search(r'dir="([^"]*)"', m.group(4))
        if dr:
            item["vdir"] = dr.group(1)
        page["meta"].append(item)
    page["meta_cls"] = re.search(r'<div class="(meta[^"]*)"', hero).group(1)
    mf = re.search(r'<div class="media-frame"[^>]*>\s*<img src="([^"]*)" alt="([^"]*)" width="(\d+)" height="(\d+)">\s*'
                   r'<span class="chip[^"]*">(.*?)</span>', hero, re.S)
    page["hero"] = {"img": norm(mf.group(1)), "alt": un(mf.group(2)), "w": int(mf.group(3)), "h": int(mf.group(4))}
    page["chip"] = un(mf.group(5))
    nt = re.search(r'<p class="notice"[^>]*>(.*?)</p>', hero, re.S)
    page["notice"] = un(nt.group(1)) if nt else None
    split_inner, _ = div_block(hero, hero.index('<div class="split"'))
    prose_inner, prose_end = div_block(split_inner, split_inner.index('<div class="prose">'))
    aside_inner, _ = div_block(split_inner, split_inner.index("<div>", prose_end))
    page["prose"] = blocks_prose(prose_inner)
    page["aside"] = blocks_aside(aside_inner)

    page["gallery"] = None
    page["next"] = None
    for s in secs[2:]:
        if 'class="cards' in s:
            head = re.search(r'<div class="section-head"><div><p class="eyebrow">(.*?)</p><h2>(.*?)</h2>', s, re.S)
            style, inner = cards_block(s)
            page["next"] = {"eyebrow": un(head.group(1)), "h2": un(head.group(2)),
                            "style": style, "cards": cards(inner)}
        elif 'class="gallery' in s:
            head = re.search(r'<p class="eyebrow"><span class="num">(\d+)</span></p><h2>(.*?)</h2>'
                             r'(?:<p class="lead"[^>]*>(.*?)</p>)?', s, re.S)
            gal = {"num": head.group(1) if head else None,
                   "h2": un(head.group(2)) if head else None,
                   "lead": (un(head.group(3)) if head.group(3) else None) if head else None,
                   "tone": "beige" if "section--beige" in s.split(">")[0] else "ivory",
                   "cls": re.search(r'<div class="(gallery[^"]*)"', s).group(1),
                   "figures": figures(s)}
            page["gallery"] = gal
        elif "section--forest" in s:
            cta = re.search(r'<h2>(.*?)</h2>\s*<p>(.*?)</p>', s, re.S)
            page["cta"] = {"h2": un(cta.group(1)), "p": un(cta.group(2))}
    assert page["next"], slug
    assert "cta" in page, slug
    return page

def build_projects():
    print("== projets ==")
    slugs = [f[:-5] for f in sorted(os.listdir(ROOT)) if f.startswith("projet") and f.endswith(".html")]
    # ordre du portfolio (grille des concepts)
    pf = read("portfolio.html")
    _st, grid = cards_block(pf)
    order = [c["href"][:-5] for c in cards(grid)]
    slugs = [s for s in order] + ["projet"]
    assert sorted(slugs) == sorted(set(slugs)), slugs
    projects = []
    for slug in slugs:
        rec = {"slug": slug, "pages": {}}
        for lang in ("fr", "en", "ar"):
            rec["pages"][lang] = extract_project(lang, slug)
        # carte : celle de la grille du portfolio (fr) + les traductions des pages
        c = next(c for c in cards(grid) if c["href"] == slug + ".html") if slug != "projet" else None
        if c:
            rec["card"] = {k: c[k] for k in ("img", "w", "h")}
            rec["card"]["cats"] = c.get("cats", [])
            for lang in ("fr", "en", "ar"):
                p = read(LANGDIR[lang] + "portfolio.html")
                _st, g = cards_block(p)
                cc = next(x for x in cards(g) if x["href"] == slug + ".html")
                rec["card"].setdefault("label", {})[lang] = cc["label"]
                rec["card"].setdefault("title", {})[lang] = cc["title"]
                rec["card"].setdefault("text", {})[lang] = cc["text"]
                rec["card"].setdefault("alt", {})[lang] = cc["alt"]
                assert norm(cc["img"]) == rec["card"]["img"], (slug, lang)
        projects.append(rec)
        print("   %-28s %s" % (slug, "grille" if c else "page seule"))
    return projects

# ---------------------------------------------------------------- portfolio
def extract_portfolio(lang):
    p = read(LANGDIR[lang] + "portfolio.html")
    main = p[p.index('<main id="main">'):p.index("</main>")]
    out = {}
    out["title"], out["desc"], out["og_title"], out["og_desc"] = head_bits(p)
    ph = main[main.index('<section class="page-head">'):main.index("</section>")]
    out["eyebrow"] = un(re.search(r'<p class="eyebrow">(.*?)</p>', ph, re.S).group(1))
    out["h1"] = un(re.search(r'<h1>(.*?)</h1>', ph, re.S).group(1))
    out["lead"] = un(re.search(r'<p class="lead">(.*?)</p>', ph, re.S).group(1))
    out["filters_label"] = un(re.search(r'<div class="filters" role="group" aria-label="([^"]*)">', main).group(1))
    out["filters"] = [{"key": k, "label": un(lbl), "pressed": pr}
                      for k, pr, lbl in re.findall(r'<button class="filter" type="button" data-filter="([^"]*)" aria-pressed="(\w+)">([^<]*)</button>', main)]
    secs = [x for x in re.split(r'(?=<section )', main) if x.startswith('<section ')][2:]
    for s in secs:
        head = re.search(r'<p class="eyebrow"><span class="num">(\d+)</span></p><h2>(.*?)</h2>'
                         r'(?:<p class="lead"[^>]*>(.*?)</p>)?', s, re.S)
        if "section--forest" in s:
            cta = re.search(r'<h2>(.*?)</h2>\s*<p>(.*?)</p>', s, re.S)
            out["cta"] = {"h2": un(cta.group(1)), "p": un(cta.group(2))}
            continue
        key = "realised" if 'class="gallery"' in s and 'class="cards' not in s else (
            "concepts" if 'class="cards' in s else "extras")
        blk = {"num": head.group(1) if head else None,
               "h2": un(head.group(2)) if head else None,
               "lead": (un(head.group(3)) if head.group(3) else None) if head else None,
               "tone": "ivory" if "section--ivory" in s.split(">")[0] else "beige"}
        nt = re.search(r'<p class="notice"([^>]*)>(.*?)</p>', s, re.S)
        if nt:
            st = re.search(r'style="([^"]*)"', nt.group(1))
            blk["notice"] = un(nt.group(2))
            if st:
                blk["notice_style"] = st.group(1)
        g = re.search(r'<div class="(gallery[^"]*)"', s)
        if g:
            blk["cls"] = g.group(1)
        if "realised" == key:
            btn = re.search(r'<a class="btn" href="([^"]*)">(.*?) <span class="arrow">', s, re.S)
            blk["cta_href"], blk["cta_label"] = btn.group(1), un(btn.group(2))
            blk["figures"] = figures(s)
        if key == "extras":
            blk["figures"] = figures(s)
        out[key] = blk
    return out

def main():
    if not os.path.isdir(os.path.join(ROOT, "_gen", "templates")):
        os.makedirs(os.path.join(ROOT, "_gen", "templates"))
    build_templates()
    build_common_templates()
    projects = build_projects()
    for proj in projects:
        for lang in ("fr", "en", "ar"):
            proj["pages"][lang]["cta_variant"] = VARIANTS[lang][proj["slug"]]
    print("== portfolio ==")
    portfolio = {}
    for lang in ("fr", "en", "ar"):
        portfolio[lang] = extract_portfolio(lang)
        print("   %s ok" % lang)
    data = {"site": {"base": "https://yasserragab90.github.io/sk-atelier/",
                     "lastmod": "2026-12-16",
                     "languages": ["fr", "en", "ar"]},
            "portfolio": portfolio,
            "projects": projects}
    write("_data/projects.json", json.dumps(data, ensure_ascii=False, indent=1, sort_keys=False) + "\n")
    print("   %d projets, %d pages projet" % (len(projects), len(projects) * 3))

if __name__ == "__main__":
    main()
