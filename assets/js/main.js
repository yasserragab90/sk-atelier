/* SK ATELIER — interactions légères, sans dépendance externe */
(function () {
  "use strict";

  var doc = document;
  var html = doc.documentElement;
  var lang = html.getAttribute("lang") || "fr";
  var T = {
    fr: { close: "Fermer", mail: "Demande de devis — SK ATELIER", wa: "Bonjour SK ATELIER, je souhaite un devis." },
    ar: { close: "إغلاق", mail: "طلب عرض سعر — SK ATELIER", wa: "مرحبًا SK ATELIER، أرغب في عرض سعر." }
  }[lang] || { close: "Fermer", mail: "Demande de devis", wa: "Bonjour" };

  /* ---- année dans le pied de page ---- */
  doc.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });

  /* ---- menu mobile : fermer au clic sur un lien ---- */
  doc.querySelectorAll(".menu-panel a").forEach(function (a) {
    a.addEventListener("click", function () {
      var d = a.closest("details");
      if (d) d.open = false;
    });
  });

  /* ---- galerie : visionneuse ---- */
  var lb = doc.getElementById("lightbox");
  if (lb && typeof lb.showModal === "function") {
    var lbImg = lb.querySelector("img");
    var lbCap = lb.querySelector("figcaption");
    doc.querySelectorAll("[data-full]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        lbImg.src = btn.getAttribute("data-full");
        lbImg.alt = btn.getAttribute("data-alt") || "";
        lbCap.textContent = btn.getAttribute("data-caption") || "";
        lb.showModal();
      });
    });
    lb.addEventListener("click", function (e) {
      if (e.target === lb) lb.close();
    });
    var closeBtn = lb.querySelector(".close");
    if (closeBtn) closeBtn.addEventListener("click", function () { lb.close(); });
  }

  /* ---- formulaire de devis : message pré-rempli ---- */
  var form = doc.getElementById("devis-form");
  if (form) {
    var to = form.getAttribute("data-mailto") || "";
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var get = function (n) {
        var f = form.elements[n];
        return f ? String(f.value || "").trim() : "";
      };
      var lines = [
        (lang === "ar" ? "الاسم: " : "Nom: ") + get("nom"),
        (lang === "ar" ? "البريد الإلكتروني: " : "E-mail: ") + get("email"),
        (lang === "ar" ? "الهاتف: " : "Téléphone: ") + get("tel"),
        (lang === "ar" ? "نوع المشروع: " : "Type de projet: ") + get("type"),
        (lang === "ar" ? "المدينة: " : "Ville: ") + get("ville"),
        (lang === "ar" ? "المساحة: " : "Surface: ") + get("surface"),
        "",
        get("message")
      ];
      var subject = T.mail;
      var href = "mailto:" + to +
        "?subject=" + encodeURIComponent(subject) +
        "&body=" + encodeURIComponent(lines.join("\n"));
      window.location.href = href;
      var note = doc.getElementById("devis-status");
      if (note) note.hidden = false;
    });

    var wa = doc.getElementById("devis-wa");
    if (wa) {
      wa.addEventListener("click", function (e) {
        e.preventDefault();
        var get = function (n) {
          var f = form.elements[n];
          return f ? String(f.value || "").trim() : "";
        };
        var txt = T.wa + "\n" +
          (lang === "ar" ? "الاسم: " : "Nom: ") + get("nom") + "\n" +
          (lang === "ar" ? "نوع المشروع: " : "Type de projet: ") + get("type") + "\n" +
          (lang === "ar" ? "المدينة: " : "Ville: ") + get("ville") + "\n" +
          (lang === "ar" ? "المساحة: " : "Surface: ") + get("surface") + "\n\n" + get("message");
        window.open(wa.getAttribute("data-base") + encodeURIComponent(txt), "_blank", "noopener");
      });
    }
  }
})();
