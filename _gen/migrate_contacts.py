# -*- coding: utf-8 -*-
"""Migration unique : marquer les liens de contact des pages écrites à la main.

Chaque lien tel: ou wa.me reçoit data-contact="tunisie" ou "egypte", et chaque
mailto: data-contact="email". Le build s'appuie ensuite sur ces marques pour
réécrire les numéros depuis _data/site.json, sans jamais toucher aux libellés.
Ne tourne qu'une fois ; le build, lui, ne fait que lire les marques.
"""
import io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEL = {"+21699578018": "tunisie", "+201143986560": "egypte"}
WA = {"21699578018": "tunisie", "201143986560": "egypte"}

def mark(html):
    def tel(m):
        whole, num = m.group(0), m.group(1)
        key = TEL.get(num)
        if not key or "data-contact" in whole:
            return whole
        return whole.replace(' href="tel:', ' data-contact="%s" href="tel:' % key, 1)
    html = re.sub(r'<a\b[^>]*?href="tel:(\+?\d+)"[^>]*>', tel, html)

    def wa(m):
        whole, num = m.group(0), m.group(1)
        key = WA.get(num)
        if not key or "data-contact" in whole:
            return whole
        return whole.replace(' href="https://wa.me/', ' data-contact="%s" href="https://wa.me/' % key, 1)
    html = re.sub(r'<a\b[^>]*?href="https://wa\.me/(\d+)', wa, html)

    def mail(m):
        whole = m.group(0)
        if "data-contact" in whole:
            return whole
        return whole.replace(' href="mailto:', ' data-contact="email" href="mailto:', 1)
    html = re.sub(r'<a\b[^>]*?href="mailto:[^"]+"[^>]*>', mail, html)
    return html

TEXT_MARKS = [
    ('<p class="markets" data-site-text="markets">', '<p class="markets" data-site-text="markets">'),
    ('<p class="desc" data-site-text="tagline">', '<p class="desc" data-site-text="tagline">'),
    ('<span class="muted" data-site-text="address" style="color:rgba(243,237,225,.72);font-size:14px">',
     '<span class="muted" data-site-text="address" style="color:rgba(243,237,225,.72);font-size:14px">'),
]

IG_RE = re.compile(r'<a\b[^>]*href="https://www\.instagram\.com/skatelier1"[^>]*>')

def mark_instagram(html):
    def repl(m):
        whole = m.group(0)
        if "data-instagram" in whole:
            return whole
        return whole.replace(' href="https://www.instagram.com/', ' data-instagram="1" href="https://www.instagram.com/', 1)
    return IG_RE.sub(repl, html)

def mark_texts(html):
    for a, b in TEXT_MARKS:
        html = html.replace(a, b)
    return html

def main():
    n = 0
    for d in ("", "en/", "ar/", "admin/", "_gen/templates/", "_gen/"):
        base = os.path.join(ROOT, d) if d else ROOT
        for f in sorted(os.listdir(base)):
            if not (f.endswith(".html") or (d == "_gen/" and f.endswith(".py"))):
                continue
            p = os.path.join(base, f)
            s = io.open(p, encoding="utf-8").read()
            t = mark_instagram(mark_texts(mark(s)))
            if t != s:
                io.open(p, "w", encoding="utf-8", newline="\n").write(t)
                n += 1
    print("%d fichiers marqués" % n)

if __name__ == "__main__":
    sys.exit(main())
