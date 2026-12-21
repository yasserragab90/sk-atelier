'use strict';
/* Pilote le panneau contre le faux serveur et écrit le résultat dans #probe.
   Scénarios : #gh-publish  #sb-publish  #sb-edit  #sb-undo  #sb-contacts
   Ce fichier n'est jamais chargé par la page réelle : il n'est là que pour
   les tests (_gen/tests/run.sh). */

(function () {
  const step = (location.hash || '#none').slice(1);
  const out = [];
  const log = (k, v) => out.push(k + '=' + (typeof v === 'object' ? JSON.stringify(v) : v));

  function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

  async function photo(name) {
    const r = await fetch('../assets/img/' + name);
    const b = await r.blob();
    return new File([b], name, { type: 'image/jpeg' });
  }

  async function state() {
    const r = await fetch('/__state');
    return r.json();
  }

  function fillForm(suffix) {
    S.form.name.ar = 'مشروع اختبار ' + suffix;
    S.form.name.fr = 'Projet test ' + suffix;
    S.form.place.ar = 'نابل';
    S.form.place.fr = 'Nabeul';
    S.form.desc.ar = 'وصف قصير للمشروع الاختباري.';
    S.form.desc.fr = 'Description courte du projet de test.';
    S.form.type = 'interieur';
    S.form.status = 'concept';
  }

  async function waitBoot() {
    for (let i = 0; i < 60 && S.view === 'boot'; i++) await sleep(50);
  }

  window.addEventListener('load', async function () {
    try {
      CFG.api = '/gh';
      window.SB_CONFIG = { url: '/sb', anon: 'anon-test' };
      await waitBoot();

      if (step === 'gh-publish') {
        localStorage.removeItem('skat.admin.sb');
        S.token = 'gh-token';
        await loadHome();
        log('view_after_load', S.view);
        log('error_after_load', S.error);
        log('home', (S.data.projects || []).length);
        document.querySelector('[data-action="new"]').click();
        fillForm('gh');
        await addPhotos([await photo('proj-loft-maamoura-1.jpg')]);
        await publish();
        log('view', S.view);
        log('error', S.error);
        log('slug', S.result && S.result.slug);
        const st = await state();
        log('gh_commits', st.gh_commits.slice(-1));
        log('projects_after', (S.data.projects || []).length);
        const fresh = (S.data.projects || [])[0];
        log('fresh_card_img', fresh && fresh.card && fresh.card.img);
        log('fresh_pages', fresh && Object.keys(fresh.pages || {}));
        log('sb_rows', st.projects);
      }

      if (step === 'sb-publish' || step === 'sb-edit' || step === 'sb-undo' || step === 'sb-contacts') {
        localStorage.setItem('skat.admin.sb', JSON.stringify({ url: '/sb', anon: 'anon-test' }));
        const before = await state();
        log('rows_before', before.projects);
        log('gh_commits_before', before.gh_commits.length);
        await DB.signIn('siwar@example.test', 'motdepasse');
        log('mode', DB.mode());
        await loadHome();
        log('home', (S.data.projects || []).length);

        if (step === 'sb-publish') {
          document.querySelector('[data-action="new"]').click();
          fillForm('sb');
          await addPhotos([await photo('proj-villa-maamoura-1.jpg'), await photo('proj-villa-tunis-1.jpg')]);
          await publish();
          log('view', S.view);
          log('error', S.error);
          log('slug', S.result && S.result.slug);
          const st = await state();
          log('rows_after', st.projects);
          log('objects', st.objects);
          log('revisions', st.revisions.length);
          log('last_message', st.revisions.length && st.revisions[st.revisions.length - 1].message.split('\n')[0]);
          log('gh_commits_after', st.gh_commits.length);
          const fresh = (S.data.projects || [])[0];
          log('fresh_card_img', fresh && fresh.card && fresh.card.img);
          log('fresh_pages', fresh && Object.keys(fresh.pages || {}));
          log('fresh_h1_fr', fresh && fresh.pages.fr && fresh.pages.fr.h1);
        }

        if (step === 'sb-edit') {
          const slug = (S.data.projects || [])[0].slug;
          S.current = slug;
          startEdit();
          S.edit.name.fr = 'Nom changé depuis la base';
          await saveEdit();
          await sleep(300);
          const st = await state();
          log('view', S.view);
          log('error', S.error);
          log('name_after', ((S.data.projects || [])[0].card || {}).title);
          log('revisions', st.revisions.length);
          log('last_action', st.revisions.length && st.revisions[st.revisions.length - 1].action);
        }

        if (step === 'sb-undo') {
          const slug = (S.data.projects || [])[0].slug;
          S.current = slug;
          startEdit();
          S.edit.name.fr = 'Nom à annuler';
          await saveEdit();
          await sleep(200);
          const mid = (S.data.projects || [])[0].card.title.fr;
          await loadLog();
          const top = (S.log || [])[0];
          log('log_top', top && top.message.split('\n')[0]);
          S.undo = { id: top.id, message: top.message, slug: slug };
          await doUndo();
          await sleep(300);
          log('view', S.view);
          log('error', S.error);
          log('name_mid', mid);
          log('name_after_undo', ((S.data.projects || [])[0].card || {}).title);
        }

        if (step === 'sb-contacts') {
          document.querySelector('[data-action="open-contacts"]').click();
          await sleep(600);
          log('site_email', S.site && S.site.email);
          S.site.email = 'atelier@example.test';
          S.site.contacts.tunisie.display = '+216 12 345 678';
          await saveContacts();
          await sleep(300);
          const st = await state();
          log('view', S.view);
          log('error', S.error);
          log('site_after', st.site && { email: st.site.email, tunisie: st.site.contacts.tunisie });
          log('revisions', st.revisions.length);
        }

        const after = await state();
        log('gh_commits_end', after.gh_commits.length);
      }
    } catch (e) {
      out.push('EXCEPTION=' + (e && (e.stack || e.message || e)));
    }
    const probe = document.createElement('div');
    probe.id = 'probe';
    probe.textContent = 'RESULT ' + out.join(' | ');
    document.body.appendChild(probe);
  });
})();
