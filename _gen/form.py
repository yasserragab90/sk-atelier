# -*- coding: utf-8 -*-
"""Étend le formulaire de devis (pays, type de bien, type de projet, début,
budget, services, notice de confidentialité) dans les trois langues."""
import io, re, os

ROOT = "/tmp/build"

FORMS = {}

FORMS["fr"] = """<form id="devis-form" class="form" data-mailto="sk.atelier.architecture@gmail.com" data-wa="21699578018" novalidate>
          <div class="field">
            <label for="nom">Nom et prénom</label>
            <input id="nom" name="nom" type="text" placeholder="Prénom et nom" autocomplete="name" required aria-describedby="err-nom">
            <p class="field-error" id="err-nom" hidden>Indiquez votre nom et votre prénom.</p>
          </div>
          <div class="field">
            <label for="email">E-mail <span class="opt">(facultatif)</span></label>
            <input id="email" name="email" type="email" placeholder="vous@exemple.com" autocomplete="email" dir="ltr" aria-describedby="err-email">
            <p class="field-error" id="err-email" hidden>Vérifiez cette adresse e-mail.</p>
          </div>
          <div class="field">
            <label for="tel">Téléphone</label>
            <input id="tel" name="tel" type="tel" placeholder="+216 …" autocomplete="tel" dir="ltr" required aria-describedby="err-tel">
            <p class="field-error" id="err-tel" hidden>Indiquez un numéro de téléphone joignable.</p>
          </div>
          <div class="field">
            <label for="pays">Pays</label>
            <select id="pays" name="pays"><option value="Tunisie">Tunisie</option><option value="Égypte">Égypte</option><option value="Émirats arabes unis">Émirats arabes unis</option><option value="Autre">Autre</option></select>
          </div>
          <div class="field">
            <label for="ville">Ville</label>
            <input id="ville" name="ville" type="text" placeholder="Nabeul, Tunis…" autocomplete="address-level2">
          </div>
          <div class="field">
            <label for="bien">Type de bien</label>
            <select id="bien" name="bien"><option value="Appartement">Appartement</option><option value="Villa">Villa</option><option value="Maison">Maison</option><option value="Commerce ou boutique">Commerce ou boutique</option><option value="Restaurant ou café">Restaurant ou café</option><option value="Bureau">Bureau</option><option value="Clinique">Clinique</option><option value="Autre">Autre</option></select>
          </div>
          <div class="field">
            <label for="projet">Type de projet</label>
            <select id="projet" name="projet"><option value="Aménagement et décoration">Aménagement et décoration</option><option value="Rénovation">Rénovation</option><option value="Construction neuve">Construction neuve</option><option value="Extension">Extension</option><option value="Étude et plans">Étude et plans</option><option value="Autre">Autre</option></select>
          </div>
          <div class="field">
            <label for="surface">Surface (m²)</label>
            <input id="surface" name="surface" type="text" inputmode="numeric" placeholder="120">
          </div>
          <div class="field">
            <label for="debut">Début souhaité</label>
            <select id="debut" name="debut"><option value="Dès que possible">Dès que possible</option><option value="Dans les 3 mois">Dans les 3 mois</option><option value="Dans les 6 mois">Dans les 6 mois</option><option value="Pas encore défini">Pas encore défini</option></select>
          </div>
          <div class="field">
            <label for="budget">Budget estimé <span class="opt">(facultatif)</span></label>
            <input id="budget" name="budget" type="text" placeholder="Facultatif">
          </div>
          <div class="field field--full">
            <label for="services-1">Services souhaités</label>
            <div class="checks" id="services-1">
              <label class="check"><input type="checkbox" name="services" value="Design intérieur"> <span>Design intérieur</span></label>
              <label class="check"><input type="checkbox" name="services" value="Design commercial"> <span>Design commercial</span></label>
              <label class="check"><input type="checkbox" name="services" value="Architecture et 3D"> <span>Architecture et 3D</span></label>
              <label class="check"><input type="checkbox" name="services" value="Exécution et finitions"> <span>Exécution et finitions</span></label>
              <label class="check"><input type="checkbox" name="services" value="Construction et gestion de projet"> <span>Construction et gestion</span></label>
            </div>
          </div>
          <div class="field field--full">
            <label for="message">Votre message</label>
            <textarea id="message" name="message" placeholder="Le lieu, l'usage, ce que vous aimeriez changer…" required aria-describedby="err-message"></textarea>
            <p class="field-error" id="err-message" hidden>Dites-nous en quelques mots ce que vous avez en tête.</p>
          </div>
          <div class="field--full">
            <div class="consent">
              <input id="consent" name="consent" type="checkbox" required aria-describedby="err-consent">
              <label for="consent" style="font-family:inherit;font-size:13px;letter-spacing:0;text-transform:none;color:#4c4b45">J'accepte que ces informations soient utilisées pour me recontacter au sujet de mon projet.</label>
            </div>
            <p class="field-error" id="err-consent" hidden>Merci de cocher cette case : sans elle, nous ne pouvons pas vous répondre.</p>
          </div>
          <div class="field--full form-actions">
            <button class="btn btn--solid" type="submit">Envoyer sur WhatsApp <span class="arrow">→</span></button>
            <button class="btn" type="button" id="devis-mail">Envoyer par e-mail</button>
          </div>
          <div class="field--full">
            <p class="form-note">Le bouton principal prépare votre message et l'ouvre dans WhatsApp : c'est vous qui l'envoyez. L'option e-mail ouvre votre application de messagerie. Aucune donnée n'est envoyée à un serveur depuis cette page, et rien n'y est conservé. Les informations servent uniquement à répondre à votre demande. Les photos et les plans s'ajoutent dans WhatsApp, ou en pièce jointe de l'e-mail.</p>
            <p class="form-note" id="devis-status" role="status" aria-live="polite" hidden></p>
          </div>
        </form>"""

FORMS["en"] = """<form id="devis-form" class="form" data-mailto="sk.atelier.architecture@gmail.com" data-wa="21699578018" novalidate>
          <div class="field">
            <label for="nom">Full name</label>
            <input id="nom" name="nom" type="text" placeholder="First and last name" autocomplete="name" required aria-describedby="err-nom">
            <p class="field-error" id="err-nom" hidden>Please give your first and last name.</p>
          </div>
          <div class="field">
            <label for="email">Email <span class="opt">(optional)</span></label>
            <input id="email" name="email" type="email" placeholder="you@example.com" autocomplete="email" dir="ltr" aria-describedby="err-email">
            <p class="field-error" id="err-email" hidden>Check this email address.</p>
          </div>
          <div class="field">
            <label for="tel">Phone</label>
            <input id="tel" name="tel" type="tel" placeholder="+216 …" autocomplete="tel" dir="ltr" required aria-describedby="err-tel">
            <p class="field-error" id="err-tel" hidden>Please give a phone number we can reach you on.</p>
          </div>
          <div class="field">
            <label for="pays">Country</label>
            <select id="pays" name="pays"><option value="Tunisia">Tunisia</option><option value="Egypt">Egypt</option><option value="United Arab Emirates">United Arab Emirates</option><option value="Other">Other</option></select>
          </div>
          <div class="field">
            <label for="ville">Town</label>
            <input id="ville" name="ville" type="text" placeholder="Nabeul, Tunis…" autocomplete="address-level2">
          </div>
          <div class="field">
            <label for="bien">Type of property</label>
            <select id="bien" name="bien"><option value="Flat">Flat</option><option value="Villa">Villa</option><option value="House">House</option><option value="Shop">Shop</option><option value="Restaurant or café">Restaurant or café</option><option value="Office">Office</option><option value="Clinic">Clinic</option><option value="Other">Other</option></select>
          </div>
          <div class="field">
            <label for="projet">Type of project</label>
            <select id="projet" name="projet"><option value="Layout and decoration">Layout and decoration</option><option value="Renovation">Renovation</option><option value="New build">New build</option><option value="Extension">Extension</option><option value="Study and plans">Study and plans</option><option value="Other">Other</option></select>
          </div>
          <div class="field">
            <label for="surface">Floor area (m²)</label>
            <input id="surface" name="surface" type="text" inputmode="numeric" placeholder="120">
          </div>
          <div class="field">
            <label for="debut">Preferred start</label>
            <select id="debut" name="debut"><option value="As soon as possible">As soon as possible</option><option value="Within 3 months">Within 3 months</option><option value="Within 6 months">Within 6 months</option><option value="Not decided yet">Not decided yet</option></select>
          </div>
          <div class="field">
            <label for="budget">Estimated budget <span class="opt">(optional)</span></label>
            <input id="budget" name="budget" type="text" placeholder="Optional">
          </div>
          <div class="field field--full">
            <label for="services-1">Services you are interested in</label>
            <div class="checks" id="services-1">
              <label class="check"><input type="checkbox" name="services" value="Interior design"> <span>Interior design</span></label>
              <label class="check"><input type="checkbox" name="services" value="Commercial design"> <span>Commercial design</span></label>
              <label class="check"><input type="checkbox" name="services" value="Architecture and 3D"> <span>Architecture and 3D</span></label>
              <label class="check"><input type="checkbox" name="services" value="Execution and finishing"> <span>Execution and finishing</span></label>
              <label class="check"><input type="checkbox" name="services" value="Construction and project management"> <span>Construction and management</span></label>
            </div>
          </div>
          <div class="field field--full">
            <label for="message">Your message</label>
            <textarea id="message" name="message" placeholder="The place, its use, what you would like to change…" required aria-describedby="err-message"></textarea>
            <p class="field-error" id="err-message" hidden>Tell us in a few words what you have in mind.</p>
          </div>
          <div class="field--full">
            <div class="consent">
              <input id="consent" name="consent" type="checkbox" required aria-describedby="err-consent">
              <label for="consent" style="font-family:inherit;font-size:13px;letter-spacing:0;text-transform:none;color:#4c4b45">I agree that this information may be used to contact me about my project.</label>
            </div>
            <p class="field-error" id="err-consent" hidden>Please tick this box: without it we cannot answer you.</p>
          </div>
          <div class="field--full form-actions">
            <button class="btn btn--solid" type="submit">Send on WhatsApp <span class="arrow">→</span></button>
            <button class="btn" type="button" id="devis-mail">Send by email</button>
          </div>
          <div class="field--full">
            <p class="form-note">The main button prepares your message and opens it in WhatsApp: you send it yourself. The email option opens your mail app. No data is sent to a server from this page, and nothing is stored here. The information is used only to answer your request. Photographs and plans are added in WhatsApp, or as attachments to the email.</p>
            <p class="form-note" id="devis-status" role="status" aria-live="polite" hidden></p>
          </div>
        </form>"""

FORMS["ar"] = """<form id="devis-form" class="form" data-mailto="sk.atelier.architecture@gmail.com" data-wa="21699578018" novalidate>
          <div class="field">
            <label for="nom">الاسم الكامل</label>
            <input id="nom" name="nom" type="text" placeholder="الاسم واللقب" autocomplete="name" required aria-describedby="err-nom">
            <p class="field-error" id="err-nom" hidden>اذكروا اسمكم ولقبكم.</p>
          </div>
          <div class="field">
            <label for="email">البريد الإلكتروني <span class="opt">(اختياري)</span></label>
            <input id="email" name="email" type="email" placeholder="you@example.com" autocomplete="email" dir="ltr" aria-describedby="err-email">
            <p class="field-error" id="err-email" hidden>تحققوا من هذا البريد الإلكتروني.</p>
          </div>
          <div class="field">
            <label for="tel">الهاتف</label>
            <input id="tel" name="tel" type="tel" placeholder="+216 …" autocomplete="tel" dir="ltr" required aria-describedby="err-tel">
            <p class="field-error" id="err-tel" hidden>اذكروا رقم هاتف يمكن الوصول إليه.</p>
          </div>
          <div class="field">
            <label for="pays">البلد</label>
            <select id="pays" name="pays"><option value="تونس">تونس</option><option value="مصر">مصر</option><option value="الإمارات العربية المتحدة">الإمارات العربية المتحدة</option><option value="بلد آخر">بلد آخر</option></select>
          </div>
          <div class="field">
            <label for="ville">المدينة</label>
            <input id="ville" name="ville" type="text" placeholder="نابل، تونس…" autocomplete="address-level2">
          </div>
          <div class="field">
            <label for="bien">نوع العقار</label>
            <select id="bien" name="bien"><option value="شقة">شقة</option><option value="فيلا">فيلا</option><option value="منزل">منزل</option><option value="محل تجاري">محل تجاري</option><option value="مطعم أو مقهى">مطعم أو مقهى</option><option value="مكتب">مكتب</option><option value="عيادة">عيادة</option><option value="آخر">آخر</option></select>
          </div>
          <div class="field">
            <label for="projet">نوع المشروع</label>
            <select id="projet" name="projet"><option value="تخطيط وديكور">تخطيط وديكور</option><option value="تجديد">تجديد</option><option value="بناء جديد">بناء جديد</option><option value="توسعة">توسعة</option><option value="دراسة ومخططات">دراسة ومخططات</option><option value="آخر">آخر</option></select>
          </div>
          <div class="field">
            <label for="surface">المساحة (م²)</label>
            <input id="surface" name="surface" type="text" inputmode="numeric" placeholder="120">
          </div>
          <div class="field">
            <label for="debut">موعد البدء المرغوب</label>
            <select id="debut" name="debut"><option value="في أقرب وقت">في أقرب وقت</option><option value="خلال 3 أشهر">خلال 3 أشهر</option><option value="خلال 6 أشهر">خلال 6 أشهر</option><option value="لم يُحدَّد بعد">لم يُحدَّد بعد</option></select>
          </div>
          <div class="field">
            <label for="budget">الميزانية التقديرية <span class="opt">(اختياري)</span></label>
            <input id="budget" name="budget" type="text" placeholder="اختياري">
          </div>
          <div class="field field--full">
            <label for="services-1">الخدمات المطلوبة</label>
            <div class="checks" id="services-1">
              <label class="check"><input type="checkbox" name="services" value="تصميم داخلي"> <span>تصميم داخلي</span></label>
              <label class="check"><input type="checkbox" name="services" value="تصميم تجاري"> <span>تصميم تجاري</span></label>
              <label class="check"><input type="checkbox" name="services" value="تصميم معماري وتصور ثلاثي الأبعاد"> <span>معماري وتصور ثلاثي الأبعاد</span></label>
              <label class="check"><input type="checkbox" name="services" value="تنفيذ وتشطيبات"> <span>تنفيذ وتشطيبات</span></label>
              <label class="check"><input type="checkbox" name="services" value="بناء وإدارة مشاريع"> <span>بناء وإدارة مشاريع</span></label>
            </div>
          </div>
          <div class="field field--full">
            <label for="message">رسالتكم</label>
            <textarea id="message" name="message" placeholder="المكان، الاستخدام، ما تودّون تغييره…" required aria-describedby="err-message"></textarea>
            <p class="field-error" id="err-message" hidden>قولوا لنا بكلمات قليلة ما يدور في ذهنكم.</p>
          </div>
          <div class="field--full">
            <div class="consent">
              <input id="consent" name="consent" type="checkbox" required aria-describedby="err-consent">
              <label for="consent" style="font-family:inherit;font-size:13px;letter-spacing:0;text-transform:none;color:#4c4b45">أوافق على استخدام هذه المعلومات للتواصل معي بشأن مشروعي.</label>
            </div>
            <p class="field-error" id="err-consent" hidden>يرجى تحديد هذا المربع: بدونه لا يمكننا الرد عليكم.</p>
          </div>
          <div class="field--full form-actions">
            <button class="btn btn--solid" type="submit">إرسال عبر واتساب <span class="arrow">→</span></button>
            <button class="btn" type="button" id="devis-mail">إرسال بالبريد الإلكتروني</button>
          </div>
          <div class="field--full">
            <p class="form-note">الزر الأساسي يجهّز رسالتكم ويفتحها في واتساب، وأنتم من يرسلها. وخيار البريد يفتح تطبيق البريد لديكم. لا تُرسل أي بيانات إلى خادم من هذه الصفحة، ولا يُحفظ فيها شيء. وتُستخدم المعلومات للرد على طلبكم فقط. أما الصور والمخططات فتُضاف في واتساب، أو كمرفقات مع البريد.</p>
            <p class="form-note" id="devis-status" role="status" aria-live="polite" hidden></p>
          </div>
        </form>"""

CSS = """
.field .checks{display:flex;flex-wrap:wrap;gap:12px 26px}
.field .check{
  display:inline-flex;align-items:center;gap:9px;cursor:pointer;
  font-family:var(--sans);font-size:14px;font-weight:400;letter-spacing:0;text-transform:none;color:#4c4b45;
}
.field .check input{width:15px;height:15px;margin:0;accent-color:var(--forest);flex:none}
"""

def patch():
    for lang, form in FORMS.items():
        path = os.path.join(ROOT, "devis.html" if lang == "fr" else lang + "/devis.html")
        src = io.open(path, encoding="utf-8").read()
        i = src.index('<form id="devis-form"')
        j = src.index("</form>", i) + len("</form>")
        new = src[:i] + form + src[j:]
        io.open(path, "w", encoding="utf-8", newline="\n").write(new)
        print("form patched:", path)
    p = os.path.join(ROOT, "assets/css/main.css")
    css = io.open(p, encoding="utf-8").read()
    if ".field .checks" not in css:
        io.open(p, "w", encoding="utf-8", newline="\n").write(css.rstrip() + "\n" + CSS)
        print("css patched")

if __name__ == "__main__":
    patch()
