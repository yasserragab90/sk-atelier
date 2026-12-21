# -*- coding: utf-8 -*-
"""Migration : _data/projects.json + _data/site.json  ->  base Supabase.

    python3 _gen/sb_migrate.py --dry-run     # montre ce qui serait écrit
    python3 _gen/sb_migrate.py               # écrit (idempotent)

Lit SUPABASE_URL et SUPABASE_SERVICE_KEY dans l'environnement.

Ce que fait le script : il ne devine rien. Tout ce qui est dans les deux
fichiers se retrouve dans la base, y compris la prose et les galeries des
projets écrites à la main, qui sont recopiées telles quelles dans
project_texts.page. Une deuxième exécution met à jour au lieu de dupliquer
(upsert sur le slug), et ne touche pas aux lignes que le panneau aurait
modifiées entre-temps : c'est une migration, pas une synchronisation.
"""
import argparse
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sb_common as sb

LANGS = ("fr", "en", "ar")

# même logique que le panneau (admin.js, inferType / inferStatus)
TYPE_ORDER = ("concept3d", "execution", "commercial", "architecture", "interieur")


def infer_type(cats):
    cats = cats or []
    if "concept" in cats:
        return "concept3d"
    if "execution" in cats:
        return "execution"
    if "commercial" in cats:
        return "commercial"
    if "architecture" in cats:
        return "architecture"
    return "interieur"


def infer_status(cats):
    return "realise" if "realise" in (cats or []) else "concept"


def data_to_rows(projects_json, site_json):
    """Rend les lignes à écrire. Fonction pure : c'est elle que les tests visent."""
    site_row = {
        "id": "sk",
        "email": site_json.get("email", ""),
        "instagram": site_json.get("instagram", ""),
        "primary_contact": site_json.get("primary", "tunisie"),
        "contacts": site_json.get("contacts", {}),
        "markets": site_json.get("markets", {}),
        "address": site_json.get("address", {}),
        "tagline": site_json.get("tagline", {}),
        "portfolio": projects_json.get("portfolio", {}),
        "build": projects_json.get("site", {}),
    }

    projects, texts = [], []
    for position, p in enumerate(projects_json.get("projects", [])):
        card = p.get("card") or {}
        cats = card.get("cats") or []
        projects.append({
            "slug": p["slug"],
            "position": position,
            "hidden": bool(p.get("hidden", False)),
            "has_card": "card" in p,
            "type": infer_type(cats),
            "status": infer_status(cats),
            "card_img": card.get("img"),
            "card_w": card.get("w"),
            "card_h": card.get("h"),
            "card_cats": cats,
        })
        for lang in LANGS:
            page = (p.get("pages") or {}).get(lang)
            if page is None:
                continue
            texts.append({
                "slug": p["slug"],          # remplacé par project_id à l'écriture
                "lang": lang,
                "label": (card.get("label") or {}).get(lang),
                "title": (card.get("title") or {}).get(lang),
                "text": (card.get("text") or {}).get(lang),
                "alt": (card.get("alt") or {}).get(lang),
                "page": page,
            })

    return {"site": site_row, "projects": projects, "texts": texts}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    projects_json = sb.read_json(os.path.join(root, sb.PROJECTS))
    site_json = sb.read_json(os.path.join(root, sb.SITE))
    rows = data_to_rows(projects_json, site_json)

    print("site           : 1 ligne")
    print("projets        : %d" % len(rows["projects"]))
    print("textes         : %d" % len(rows["texts"]))
    if args.dry_run:
        for p in rows["projects"][:5]:
            print("  %-32s %-12s %s" % (p["slug"], p["type"], p["status"]))
        print("  … (%d au total)" % len(rows["projects"]))
        return

    api = sb.Rest()
    api.upsert("site", [rows["site"]], on_conflict="id")

    saved = api.upsert("projects", rows["projects"], on_conflict="slug")
    ids = {r["slug"]: r["id"] for r in saved}
    print("projets écrits : %d" % len(ids))

    texts = []
    for t in rows["texts"]:
        t = dict(t)
        t["project_id"] = ids[t.pop("slug")]
        texts.append(t)
    api.upsert("project_texts", texts, on_conflict="project_id,lang")
    print("textes écrits  : %d" % len(texts))
    print("migration terminée.")


if __name__ == "__main__":
    main()
