# -*- coding: utf-8 -*-
"""Ajoute le bloc des cinq prestations sur services.html et sur la page d'accueil."""
import io, os, re, importlib.util

ROOT = "/tmp/build"

def load(lang):
    spec = importlib.util.spec_from_file_location("c_" + lang, os.path.join(ROOT, "_gen", "c_%s.py" % lang))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

TXT = {
    "fr": dict(eyebrow="Prestations", h2="Les cinq domaines de l'atelier",
               lead="Chaque domaine a sa page : ce qu'elle comprend, son déroulé, ses livrables, et ce que l'atelier fait lui-même.",
               more="Voir la page", links=("processus.html", "Les étapes d'un projet", "faq.html", "Questions fréquentes"),
               desc=["Plans, matières, mobilier et lumière pour les logements.",
                     "Restaurants, boutiques, bureaux et cliniques.",
                     "Volumes, plans, façades et visualisation.",
                     "Réalisation, rénovation et agencement sur mesure.",
                     "Entreprise générale, planning et contrôle qualité."]),
    "en": dict(eyebrow="Services", h2="The studio's five fields",
               lead="Each one has its page: what it covers, how it runs, what you receive, and what the studio does itself.",
               more="Open the page", links=("processus.html", "The stages of a project", "faq.html", "Frequently asked questions"),
               desc=["Plans, materials, furniture and light for homes.",
                     "Restaurants, shops, offices and clinics.",
                     "Volumes, plans, façades and visualisation.",
                     "Building, renovation and bespoke fit-out.",
                     "General contracting, programme and quality control."]),
    "ar": dict(eyebrow="الخدمات", h2="مجالات الورشة الخمسة",
               lead="لكل مجال صفحته: ما تشمله، ومسار العمل فيه، وما تحصلون عليه، وما تنجزه الورشة بنفسها.",
               more="افتح الصفحة", links=("processus.html", "مراحل المشروع", "faq.html", "الأسئلة الشائعة"),
               desc=["مخططات وخامات وأثاث وإضاءة للمساكن.",
                     "مطاعم ومحلات ومكاتب وعيادات.",
                     "كتل ومخططات وواجهات وتصور.",
                     "تنفيذ وتجديد وتجهيز حسب المقاس.",
                     "مقاولة عامة وجدول زمني ومراقبة جودة."]),
}

def block(lang, tone, top_rule):
    T = TXT[lang]
    cards = "".join(
        '<a class="card" href="%s.html"><div class="card-body"><h3>%s</h3><p>%s</p>'
        '<span class="more">%s \u2192</span></div></a>' % (slug, name, T["desc"][i], T["more"])
        for i, (slug, name) in enumerate(load(lang).SERVICES))
    style = ' style="border-top:1px solid var(--rule)"' if top_rule else ""
    return ('<section class="section section--%s"%s>\n  <div class="wrap">\n'
            '    <div class="section-head"><div><p class="eyebrow">%s</p><h2>%s</h2>'
            '<p class="lead" style="margin-top:14px">%s</p></div></div>\n'
            '    <div class="cards cards--proj">%s</div>\n'
            '    <p class="small" style="margin-top:clamp(24px,3vw,36px)">'
            '<a href="%s">%s</a> \u00b7 <a href="%s">%s</a></p>\n'
            '  </div>\n</section>\n\n'
            % (tone, style, T["eyebrow"], T["h2"], T["lead"], cards,
               T["links"][0], T["links"][1], T["links"][2], T["links"][3]))

def run():
    for lang in ("fr", "en", "ar"):
        d = "" if lang == "fr" else lang + "/"
        # --- services.html : juste après l'en-tête de page
        p = os.path.join(ROOT, d + "services.html")
        s = io.open(p, encoding="utf-8").read()
        if "cards--proj" in s.split("<main", 1)[1].split("</section>", 2)[0]:
            print("services deja fait", lang)
        else:
            m = re.search(r'<section class="page-head">.*?</section>', s, re.S)
            cut = m.end()
            s = s[:cut] + "\n\n" + block(lang, "ivory", False) + s[cut:].lstrip("\n")
            io.open(p, "w", encoding="utf-8", newline="\n").write(s)
            print("services.html", lang)
        # --- index.html : après la section des trois niveaux
        p = os.path.join(ROOT, d + "index.html")
        s = io.open(p, encoding="utf-8").read()
        if "section-des-cinq" in s or 'cards--proj"><a class="card" href="service-' in s:
            print("index deja fait", lang); continue
        i = s.find('<div class="levels">')
        if i == -1:
            print("  !! levels introuvable", lang); continue
        j = s.index("</section>", i) + len("</section>")
        s = s[:j] + "\n\n" + block(lang, "beige", True) + s[j:].lstrip("\n")
        io.open(p, "w", encoding="utf-8", newline="\n").write(s)
        print("index.html", lang)

if __name__ == "__main__":
    run()
