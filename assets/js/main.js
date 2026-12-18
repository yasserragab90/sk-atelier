/* SK ATELIER — interactions légères, sans dépendance externe */
(function () {
  "use strict";

  var doc = document;
  var html = doc.documentElement;
  var lang = html.getAttribute("lang") || "fr";

  var TEXT = {
    fr: {
      mail: "Demande de devis — SK ATELIER",
      wa: "Bonjour SK ATELIER, je souhaite un devis.",
      fields: { nom: "Nom", tel: "Téléphone", email: "E-mail", pays: "Pays", ville: "Ville", bien: "Type de bien", projet: "Type de projet", surface: "Surface", debut: "Début souhaité", budget: "Budget estimé", services: "Services souhaités" },
      status: {
        wa: "WhatsApp s'ouvre dans un nouvel onglet, avec votre message déjà rédigé. Si rien ne se passe, appelez le +216 99 578 018 ou écrivez à sk.atelier.architecture@gmail.com.",
        mail: "Votre application de messagerie s'ouvre avec le message déjà rédigé. Si rien ne se passe, écrivez à sk.atelier.architecture@gmail.com.",
        ok: "Merci, votre demande est partie. Nous vous répondons rapidement.",
        error: "L'envoi n'a pas abouti. Réessayez, ou écrivez à sk.atelier.architecture@gmail.com."
      }
    },
    en: {
      mail: "Quote request — SK ATELIER",
      wa: "Hello SK ATELIER, I would like a quote.",
      fields: { nom: "Name", tel: "Phone", email: "Email", pays: "Country", ville: "Town", bien: "Type of property", projet: "Type of project", surface: "Floor area", debut: "Preferred start", budget: "Estimated budget", services: "Services" },
      status: {
        wa: "WhatsApp opens in a new tab with your message already written. If nothing happens, call +216 99 578 018 or write to sk.atelier.architecture@gmail.com.",
        mail: "Your mail app opens with the message already written. If nothing happens, write to sk.atelier.architecture@gmail.com.",
        ok: "Thank you, your request has gone through. We will come back to you shortly.",
        error: "The message did not go through. Try again, or write to sk.atelier.architecture@gmail.com."
      }
    },
    ar: {
      mail: "طلب عرض سعر — SK ATELIER",
      wa: "مرحبًا SK ATELIER، أرغب في عرض سعر.",
      fields: { nom: "الاسم", tel: "الهاتف", email: "البريد الإلكتروني", pays: "البلد", ville: "المدينة", bien: "نوع العقار", projet: "نوع المشروع", surface: "المساحة", debut: "موعد البدء", budget: "الميزانية التقديرية", services: "الخدمات المطلوبة" },
      status: {
        wa: "يُفتح واتساب في تبويب جديد، والرسالة معدّة مسبقًا. إن لم يحدث شيء، اتصل بنا على \u2066+216 99 578 018\u2069 أو اكتب إلينا على \u2066sk.atelier.architecture@gmail.com\u2069.",
        mail: "يُفتح تطبيق البريد لديك والرسالة معدّة مسبقًا. إن لم يحدث شيء، اكتب إلينا على \u2066sk.atelier.architecture@gmail.com\u2069.",
        ok: "شكرًا، أُرسل طلبك. نعود إليك قريبًا.",
        error: "لم يتم الإرسال. أعد المحاولة، أو اكتب إلينا على \u2066sk.atelier.architecture@gmail.com\u2069."
      }
    }
  };
  var T = TEXT[lang] || TEXT.fr;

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

  /* ---- formulaire de devis ------------------------------------------------
     UN SEUL ENDROIT À RENSEIGNER pour recevoir les demandes côté serveur.
     Collez ici l'URL du service de formulaire (Formspree, Netlify Forms,
     Basin, un script PHP…), par exemple :

         var FORM_ENDPOINT = "https://formspree.io/f/xxxxxxxx";

     Tant que la valeur reste vide, la page n'envoie rien à personne : le
     bouton principal prépare un message WhatsApp, l'option secondaire
     prépare un e-mail, et c'est le visiteur qui envoie le message.
     ---------------------------------------------------------------------- */
  var FORM_ENDPOINT = "";

  var form = doc.getElementById("devis-form");
  if (form) {
    var to = form.getAttribute("data-mailto") || "";
    var waNumber = form.getAttribute("data-wa") || "";
    var status = doc.getElementById("devis-status");
    var submitBtn = form.querySelector('button[type="submit"]');
    var FIELDS = ["nom", "tel", "email", "message", "consent"];

    function value(name) {
      var f = form.elements[name];
      return f ? String(f.value || "").trim() : "";
    }

    function isOk(name) {
      if (name === "nom") return value("nom").length >= 2;
      if (name === "tel") return value("tel").replace(/\D/g, "").length >= 6;
      if (name === "email") {
        var m = value("email");
        return !m || /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(m);
      }
      if (name === "message") return value("message").length >= 2;
      if (name === "consent") {
        var c = form.elements["consent"];
        return !!(c && c.checked);
      }
      return true;
    }

    function mark(name, bad) {
      var box = doc.getElementById("err-" + name);
      var f = form.elements[name];
      if (box) box.hidden = !bad;
      if (f) {
        if (bad) f.setAttribute("aria-invalid", "true");
        else f.removeAttribute("aria-invalid");
      }
    }

    function validate() {
      var first = "";
      FIELDS.forEach(function (name) {
        var bad = !isOk(name);
        mark(name, bad);
        if (bad && !first) first = name;
      });
      if (first) {
        var f = form.elements[first];
        if (f && f.focus) f.focus();
      }
      return !first;
    }

    function showStatus(msg, bad) {
      if (!status) return;
      status.textContent = msg;
      status.hidden = false;
      status.className = "form-note" + (bad ? " is-error" : "");
    }

    function draft() {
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
      return lines.join("\n");
    }

    function openWhatsApp() {
      var url = "https://wa.me/" + waNumber + "?text=" + encodeURIComponent(draft());
      window.open(url, "_blank", "noopener");
      showStatus(T.status.wa, false);
    }

    function openMail() {
      var href = "mailto:" + to +
        "?subject=" + encodeURIComponent(T.mail) +
        "&body=" + encodeURIComponent(draft());
      window.location.href = href;
      showStatus(T.status.mail, false);
    }

    function postToEndpoint() {
      if (submitBtn) submitBtn.disabled = true;
      fetch(FORM_ENDPOINT, {
        method: "POST",
        body: new FormData(form),
        headers: { "Accept": "application/json" }
      }).then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        form.reset();
        FIELDS.forEach(function (n) { mark(n, false); });
        showStatus(T.status.ok, false);
      }).catch(function () {
        showStatus(T.status.error, true);
      }).then(function () {
        if (submitBtn) submitBtn.disabled = false;
      });
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!validate()) return;
      if (FORM_ENDPOINT) { postToEndpoint(); return; }
      openWhatsApp();
    });

    var mailBtn = doc.getElementById("devis-mail");
    if (mailBtn) {
      mailBtn.addEventListener("click", function () {
        if (!validate()) return;
        openMail();
      });
    }

    /* le message d'erreur disparaît dès que le champ est corrigé */
    FIELDS.forEach(function (name) {
      var f = form.elements[name];
      if (!f) return;
      f.addEventListener(name === "consent" ? "change" : "input", function () {
        if (f.getAttribute("aria-invalid") === "true") mark(name, !isOk(name));
      });
      f.addEventListener("blur", function () {
        if (f.getAttribute("aria-invalid") === "true") mark(name, !isOk(name));
      });
    });
  }
})();


/* sélecteur WhatsApp : fermer au clic extérieur et à Échap */
(function () {
  "use strict";
  var pickers = document.querySelectorAll(".wa-picker");
  if (!pickers.length) return;
  document.addEventListener("click", function (e) {
    for (var i = 0; i < pickers.length; i++) {
      if (pickers[i].open && !pickers[i].contains(e.target)) pickers[i].open = false;
    }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    for (var i = 0; i < pickers.length; i++) {
      if (pickers[i].open) {
        pickers[i].open = false;
        var s = pickers[i].querySelector("summary");
        if (s) s.focus();
      }
    }
  });
})();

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
