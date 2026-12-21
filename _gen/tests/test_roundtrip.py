# -*- coding: utf-8 -*-
"""Le test qui compte : la base ne doit rien perdre.

    python3 _gen/tests/test_roundtrip.py

Il prend les deux fichiers du dépôt, les passe par la migration (fichier ->
lignes) puis par la synchronisation (lignes -> fichier), et exige que le
résultat soit identique OCTET POUR OCTET. Si ce test passe, déplacer la donnée
dans la base ne peut pas changer une seule page du site.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.dirname(HERE)
ROOT = os.path.dirname(GEN)
sys.path.insert(0, GEN)

import sb_common as sb
import sb_migrate
import sb_sync


def main():
    projects_raw = io.open(os.path.join(ROOT, sb.PROJECTS), encoding="utf-8").read()
    site_raw = io.open(os.path.join(ROOT, sb.SITE), encoding="utf-8").read()

    projects_json = sb.read_json(os.path.join(ROOT, sb.PROJECTS))
    site_json = sb.read_json(os.path.join(ROOT, sb.SITE))

    rows = sb_migrate.data_to_rows(projects_json, site_json)

    # la base attribue un uuid ; ici on prend le slug, ce que fait aussi le
    # script de migration quand PostgREST ne renvoie pas l'id
    projects = []
    for p in rows["projects"]:
        q = dict(p)
        q["id"] = p["slug"]
        projects.append(q)
    texts = []
    for t in rows["texts"]:
        q = dict(t)
        q["project_id"] = q.pop("slug")
        texts.append(q)

    out_projects, out_site = sb_sync.rows_to_data(projects, texts, rows["site"])

    failures = 0
    got_p = sb.projects_text(out_projects)
    if got_p != projects_raw:
        failures += 1
        print("ÉCHEC _data/projects.json : %d octets au lieu de %d" % (len(got_p), len(projects_raw)))
        a, b = projects_raw.splitlines(), got_p.splitlines()
        shown = 0
        for i in range(max(len(a), len(b))):
            x = a[i] if i < len(a) else "<absent>"
            y = b[i] if i < len(b) else "<absent>"
            if x != y:
                print("  ligne %d\n    dépôt : %r\n    base  : %r" % (i + 1, x[:160], y[:160]))
                shown += 1
                if shown >= 6:
                    break
    else:
        print("ok  _data/projects.json identique (%d octets)" % len(projects_raw))

    got_s = sb.site_text(out_site)
    if got_s != site_raw:
        failures += 1
        print("ÉCHEC _data/site.json")
        print("  dépôt : %r" % site_raw[:400])
        print("  base  : %r" % got_s[:400])
    else:
        print("ok  _data/site.json identique (%d octets)" % len(site_raw))

    if failures:
        raise SystemExit(1)
    print("\naller-retour complet : rien perdu.")


if __name__ == "__main__":
    main()
