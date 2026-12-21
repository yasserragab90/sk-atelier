# -*- coding: utf-8 -*-
"""Synchronisation : base Supabase  ->  _data/*.json  ->  pages du site.

    python3 _gen/sb_sync.py              # écrit les fichiers et reconstruit
    python3 _gen/sb_sync.py --dry-run    # montre ce qui changerait
    python3 _gen/sb_sync.py --no-build   # écrit les fichiers seulement

Tourne dans GitHub Actions (secrets SUPABASE_URL et SUPABASE_SERVICE_KEY) :
la base est la source, les fichiers du dépôt n'en sont que la projection que
le build sait lire. Rien dans le build ne change : il lit toujours
_data/projects.json et _data/site.json.
"""
import argparse
import io
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sb_common as sb

LANGS = ("fr", "en", "ar")


def rows_to_data(projects, texts, site_row):
    """Rend (projects.json, site.json) tels que le build les attend.

    Fonction pure : les tests lui donnent les lignes et comparent le résultat
    au contenu du dépôt, octet pour octet.
    """
    by_project = {}
    for t in texts:
        by_project.setdefault(t["project_id"], {})[t["lang"]] = t

    ordered = sorted(projects, key=lambda r: (r.get("position", 0), r.get("slug", "")))
    out_projects = []
    for p in ordered:
        langs = by_project.get(p["id"], {})
        item = {"slug": p["slug"]}

        if p.get("has_card", True):
            card = {
                "img": p.get("card_img"),
                "w": p.get("card_w"),
                "h": p.get("card_h"),
                "cats": list(p.get("card_cats") or []),
            }
            for field in ("label", "title", "text", "alt"):
                block = {}
                for lang in LANGS:
                    t = langs.get(lang)
                    if t and t.get(field) is not None:
                        block[lang] = t[field]
                card[field] = block
            item["card"] = card

        pages = {}
        for lang in LANGS:
            t = langs.get(lang)
            if t and t.get("page"):
                pages[lang] = t["page"]
        item["pages"] = pages

        if p.get("hidden"):
            item["hidden"] = True

        out_projects.append(item)

    projects_json = {
        "site": site_row.get("build") or {},
        "portfolio": site_row.get("portfolio") or {},
        "projects": out_projects,
    }

    site_json = {
        "email": site_row.get("email", ""),
        "instagram": site_row.get("instagram", ""),
        "primary": site_row.get("primary_contact", "tunisie"),
        "contacts": site_row.get("contacts") or {},
        "markets": site_row.get("markets") or {},
        "address": site_row.get("address") or {},
        "tagline": site_row.get("tagline") or {},
    }

    return projects_json, site_json


def fetch(api):
    site_row = (api.select("site", select="*", filters={"id": "eq.sk"}) or [None])[0]
    if not site_row:
        raise SystemExit("la ligne site ('sk') est absente de la base : migration non faite ?")
    projects = api.select("projects", select="*", order="position.asc,slug.asc")
    texts = api.select("project_texts", select="*")
    return site_row, projects, texts


IMG_RE = re.compile(r"assets/img/[A-Za-z0-9._@-]+")


def image_paths(data):
    """Toutes les images que les pages désignent, avec le slug qui les porte."""
    out = []
    for p in data.get("projects", []):
        found = set()
        card = p.get("card") or {}
        if card.get("img"):
            found.add(card["img"])
        for page in (p.get("pages") or {}).values():
            hero = (page or {}).get("hero") or {}
            if hero.get("img"):
                found.add(hero["img"])
            gallery = (page or {}).get("gallery") or {}
            for fig in gallery.get("figures") or []:
                if fig.get("img"):
                    found.add(fig["img"])
        for path in sorted(found):
            out.append((p["slug"], path))
    return out


def mirror_photos(api, data, root, dry_run=False):
    """Recopie depuis le bucket les photos qu'une page désigne et que le dépôt
    n'a pas encore : c'est le dépôt que le site sert, pas la base."""
    done, kept, missing = 0, 0, 0
    for slug, repo_path in image_paths(data):
        dest = os.path.join(root, repo_path)
        if os.path.exists(dest):
            kept += 1
            continue
        name = repo_path.split("assets/img/", 1)[1]
        key = slug + "/" + name
        if dry_run:
            print("  photo à copier : %s  <- photos/%s" % (repo_path, key))
            continue
        try:
            payload = api.download("photos", key)
        except SystemExit:
            missing += 1
            print("  photo absente du bucket : photos/%s" % key)
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with io.open(dest, "wb") as f:
            f.write(payload)
        done += 1
    return done, kept, missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-build", action="store_true")
    args = ap.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    api = sb.Rest()
    site_row, projects, texts = fetch(api)
    print("lu : 1 site, %d projets, %d textes" % (len(projects), len(texts)))

    # garde-fou : une base vide ne doit jamais effacer le site. Tant que la
    # migration n'a pas tourné, le job s'arrête au lieu d'écrire des fichiers
    # sans projets (ce qui supprimerait toutes les pages).
    if not projects:
        here = os.path.join(root, sb.PROJECTS)
        if os.path.exists(here):
            have = len(sb.read_json(here).get("projects") or [])
            if have:
                raise SystemExit(
                    "la base est vide alors que le dépôt a %d projets : "
                    "synchronisation refusée (migration non faite ?)" % have)
        raise SystemExit("la base est vide : rien à synchroniser")

    projects_json, site_json = rows_to_data(projects, texts, site_row)

    p_path = os.path.join(root, sb.PROJECTS)
    s_path = os.path.join(root, sb.SITE)
    p_text = sb.projects_text(projects_json)
    s_text = sb.site_text(site_json)

    if args.dry_run:
        for path, text in ((p_path, p_text), (s_path, s_text)):
            old = io.open(path, encoding="utf-8").read() if os.path.exists(path) else ""
            print("%s : %s" % (path, "identique" if old == text else "DIFFÉRENT"))
        mirror_photos(api, projects_json, root, dry_run=True)
        return

    changed = []
    if sb.write_text(p_path, p_text):
        changed.append(sb.PROJECTS)
    if sb.write_text(s_path, s_text):
        changed.append(sb.SITE)
    copied, kept, missing = mirror_photos(api, projects_json, root)
    if missing:
        print("  %d photo(s) désignée(s) par une page manquent dans le bucket" % missing)
    if copied:
        changed.append("%d photo(s)" % copied)
    print("modifié : %s" % (", ".join(changed) if changed else "rien"))

    if args.no_build:
        return
    print("== build ==")
    subprocess.check_call([sys.executable, os.path.join(root, "_gen", "build.py")])


if __name__ == "__main__":
    main()
