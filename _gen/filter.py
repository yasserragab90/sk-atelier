# -*- coding: utf-8 -*-
"""Filtre de la page portfolio + champs ajoutés au brouillon du formulaire de devis."""
import io, os, re

ROOT = "/tmp/build"

# ------------------------------------------------------------------ JS
def patch_js():
    p = os.path.join(ROOT, "assets/js/main.js")
    s = io.open(p, encoding="utf-8").read()
    if 'name="services"' in s:
        print("js already patched"); return
    # 1. libellés
    s = s.replace(
        'fields: { nom: "Nom", tel: "Téléphone", email: "E-mail", type: "Type de projet", ville: "Ville", surface: "Surface" },',
        'fields: { nom: "Nom", tel: "Téléphone", email: "E-mail", pays: "Pays", ville: "Ville", bien: "Type de bien", projet: "Type de projet", surface: "Surface", debut: "Début souhaité", budget: "Budget estimé", services: "Services souhaités" },')
    s = s.replace(
        'fields: { nom: "Name", tel: "Phone", email: "Email", type: "Project type", ville: "Town", surface: "Floor area" },',
        'fields: { nom: "Name", tel: "Phone", email: "Email", pays: "Country", ville: "Town", bien: "Type of property", projet: "Type of project", surface: "Floor area", debut: "Preferred start", budget: "Estimated budget", services: "Services" },')
    s = s.replace(
        'fields: { nom: "الاسم", tel: "الهاتف", email: "البريد الإلكتروني", type: "نوع المشروع", ville: "المدينة", surface: "المساحة" },',
        'fields: { nom: "الاسم", tel: "الهاتف", email: "البريد الإلكتروني", pays: "البلد", ville: "المدينة", bien: "نوع العقار", projet: "نوع المشروع", surface: "المساحة", debut: "موعد البدء", budget: "الميزانية التقديرية", services: "الخدمات المطلوبة" },')
    # 2. brouillon du message
    old = """    function draft() {
      var lines = [T.wa, ""];
      ["nom", "tel", "email", "type", "ville", "surface"].forEach(function (name) {
        var v = value(name);
        if (v) lines.push(T.fields[name] + ": " + v);
      });
      lines.push("", value("message"));
      return lines.join("\\n");
    }"""
    new = """    function draft() {
      var lines = [T.wa, ""];
      ["nom", "tel", "email", "pays", "ville", "bien", "projet", "surface", "debut", "budget"].forEach(function (name) {
        var v = value(name);
        if (v) lines.push(T.fields[name] + ": " + v);
      });
      var chosen = [];
      var boxes = form.querySelectorAll('input[name="services"]');
      for (var i = 0; i < boxes.length; i++) {
        if (boxes[i].checked) chosen.push(boxes[i].value);
      }
      if (chosen.length) lines.push(T.fields.services + ": " + chosen.join(", "));
      lines.push("", value("message"));
      return lines.join("\\n");
    }"""
    assert old in s, "draft() introuvable"
    s = s.replace(old, new, 1)
    # 3. filtre portfolio
    filt = """
/* filtre de la page portfolio : masque les projets qui ne correspondent pas.
   Le réalisé et les concepts restent séparés par les sections de la page. */
(function () {
  "use strict";
  var bar = document.querySelector(".filters");
  if (!bar) return;
  var items = document.querySelectorAll("[data-cat]");
  var sections = document.querySelectorAll("main .section");
  function apply(f) {
    var i, el, cats;
    for (i = 0; i < items.length; i++) {
      el = items[i];
      cats = " " + (el.getAttribute("data-cat") || "") + " ";
      el.hidden = f !== "all" && cats.indexOf(" " + f + " ") === -1;
    }
    for (i = 0; i < sections.length; i++) {
      var sec = sections[i];
      var inside = sec.querySelectorAll("[data-cat]");
      if (!inside.length) continue;
      var any = false;
      for (var k = 0; k < inside.length; k++) { if (!inside[k].hidden) { any = true; break; } }
      sec.hidden = !any;
    }
  }
  var buttons = bar.querySelectorAll(".filter");
  for (var b = 0; b < buttons.length; b++) {
    buttons[b].addEventListener("click", function () {
      for (var n = 0; n < buttons.length; n++) buttons[n].setAttribute("aria-pressed", "false");
      this.setAttribute("aria-pressed", "true");
      apply(this.getAttribute("data-filter"));
    });
  }
})();
"""
    s = s.rstrip() + "\n" + filt
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("js patched")

# ------------------------------------------------------------------ portfolio
FILTER_LABELS = {
    "fr": [("all", "Tout"), ("realise", "Réalisé"), ("residentiel", "Résidentiel"),
           ("commercial", "Commercial"), ("interieur", "Design intérieur"),
           ("architecture", "Architecture"), ("concept", "Concepts 3D")],
    "en": [("all", "All"), ("realise", "Completed"), ("residentiel", "Residential"),
           ("commercial", "Commercial"), ("interieur", "Interior design"),
           ("architecture", "Architecture"), ("concept", "3D concepts")],
    "ar": [("all", "الكل"), ("realise", "منفّذ"), ("residentiel", "سكني"),
           ("commercial", "تجاري"), ("interieur", "تصميم داخلي"),
           ("architecture", "معماري"), ("concept", "تصورات ثلاثية الأبعاد")],
}
ARIA = {"fr": "Filtrer les projets", "en": "Filter projects", "ar": "تصفية المشاريع"}

CATS = {
    "projet-loft-maamoura": "residentiel interieur concept",
    "projet-villa-maamoura": "residentiel architecture concept",
    "projet-ariana-2": "residentiel architecture concept",
    "projet-villa-tunis": "residentiel architecture concept",
    "projet-villa-grombalia": "residentiel architecture concept",
    "projet-terrasse-grombalia": "residentiel architecture concept",
    "projet-concept-villa": "residentiel architecture concept",
    "projet-cuisine-luxueuse": "residentiel interieur concept",
    "projet-hall-villa": "residentiel interieur concept",
    "projet-sk-creativity": "residentiel interieur concept",
    "projet-chambre-fille": "residentiel interieur concept",
    "projet-hammam-oriental": "residentiel interieur concept",
    "projet-salon-nocturne": "residentiel interieur concept",
}
IMG_CATS = {
    "concept-villa.jpg": "residentiel architecture concept",
    "concept-restaurant.jpg": "commercial interieur concept",
    "concept-bureau.jpg": "commercial interieur concept",
    "concept-clinique.jpg": "commercial interieur concept",
    "ig-etude.jpg": "interieur concept",
}

CSS = """
/* filtre portfolio */
.filters{display:flex;flex-wrap:wrap;gap:10px;margin:0}
.filter{
  font-family:var(--sans);font-size:10.5px;font-weight:500;letter-spacing:.18em;text-transform:uppercase;
  padding:10px 16px;border:1px solid var(--rule);background:transparent;color:var(--forest);
  cursor:pointer;transition:background .25s,color .25s,border-color .25s;
}
.filter:hover{border-color:var(--gold)}
.filter[aria-pressed="true"]{background:var(--forest);color:var(--ivory);border-color:var(--forest)}
[hidden]{display:none!important}
"""

def patch_portfolio():
    for lang in ("fr", "en", "ar"):
        path = os.path.join(ROOT, "portfolio.html" if lang == "fr" else lang + "/portfolio.html")
        s = io.open(path, encoding="utf-8").read()
        if 'class="filters"' in s:
            print("portfolio already patched:", lang); continue
        # barre de filtre après l'en-tête de page
        btns = "".join('<button class="filter" type="button" data-filter="%s" aria-pressed="%s">%s</button>'
                       % (k, "true" if k == "all" else "false", lab) for k, lab in FILTER_LABELS[lang])
        bar = ('<section class="section section--tight">\n  <div class="wrap">\n'
               '    <div class="filters" role="group" aria-label="%s">%s</div>\n'
               '  </div>\n</section>\n\n' % (ARIA[lang], btns))
        m = re.search(r'</section>\s*\n\s*<section class="section', s)
        cut = s.index("</section>", m.start()) + len("</section>")
        s = s[:cut] + "\n\n" + bar + s[cut:].lstrip("\n")
        # catégories des cartes
        for slug, cats in CATS.items():
            s = s.replace('<a class="card" href="%s.html">' % slug,
                          '<a class="card" href="%s.html" data-cat="%s">' % (slug, cats))
        # section « autres concepts » : chaque figure reçoit sa catégorie
        idx = s.find("gallery--two")
        if idx == -1:
            print("  !! gallery--two introuvable", lang)
        else:
            start = s.rfind("<section", 0, idx)
            end = s.find("</section>", idx)
            block = s[start:end]
            def tag(fig):
                inner = fig.group(0)
                for img, cats in IMG_CATS.items():
                    if img in inner:
                        return inner.replace("<figure>", '<figure data-cat="%s">' % cats, 1)
                return inner
            block2 = re.sub(r"<figure>.*?</figure>", tag, block, flags=re.S)
            s = s[:start] + block2 + s[end:]
        # le projet livré (section 01) : ses trois photographies
        first = s.find("<main")
        sec1_start = s.find('<section class="section', first)
        sec1_end = s.find("</section>", sec1_start)
        block = s[sec1_start:sec1_end]
        if "data-cat" not in block:
            block2 = block.replace("<figure>", '<figure data-cat="realise commercial interieur">')
            s = s[:sec1_start] + block2 + s[sec1_end:]
        io.open(path, "w", encoding="utf-8", newline="\n").write(s)
        print("portfolio patched:", lang)
    p = os.path.join(ROOT, "assets/css/main.css")
    css = io.open(p, encoding="utf-8").read()
    if ".filters" not in css:
        io.open(p, "w", encoding="utf-8", newline="\n").write(css.rstrip() + "\n" + CSS)
        print("css patched")

if __name__ == "__main__":
    patch_js()
    patch_portfolio()
