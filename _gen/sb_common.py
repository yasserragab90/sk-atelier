# -*- coding: utf-8 -*-
"""Accès à Supabase pour les scripts du dépôt (bibliothèque standard seulement).

Deux variables d'environnement, lues au moment de l'appel :

    SUPABASE_URL          https://<ref>.supabase.co
    SUPABASE_SERVICE_KEY  la clé service_role (jamais dans le dépôt, jamais dans
                          le navigateur : elle ne vit que dans les secrets GitHub)

Le panneau, lui, ne passe pas par ici : il parle à Supabase depuis le
navigateur avec la clé anon et la session de la personne connectée.
"""
import io
import json
import os
import urllib.error
import urllib.parse
import urllib.request


def env(name):
    v = os.environ.get(name, "").strip()
    if not v:
        raise SystemExit("variable %s absente" % name)
    return v.rstrip("/")


class Rest(object):
    """Le minimum de PostgREST dont ces scripts ont besoin."""

    def __init__(self, url=None, key=None):
        self.url = (url or env("SUPABASE_URL")).rstrip("/")
        self.key = key or env("SUPABASE_SERVICE_KEY")

    # ---------------------------------------------------------------- interne
    def _call(self, path, method="GET", body=None, prefer=None, raw=False, ctype=None):
        url = self.url + path
        data = None
        headers = {"apikey": self.key, "Authorization": "Bearer " + self.key}
        if raw:
            data = body
            headers["Content-Type"] = ctype or "application/octet-stream"
        elif body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if prefer:
            headers["Prefer"] = prefer
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                payload = r.read()
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:800]
            raise SystemExit("%s %s -> %s\n%s" % (method, path, e.code, detail))
        if not payload:
            return None
        if raw:
            return payload
        return json.loads(payload.decode("utf-8"))

    # ------------------------------------------------------------------- API
    def select(self, table, select="*", order=None, filters=None):
        q = {"select": select}
        if order:
            q["order"] = order
        if filters:
            q.update(filters)
        return self._call("/rest/v1/%s?%s" % (table, urllib.parse.urlencode(q)))

    def upsert(self, table, rows, on_conflict=None):
        if not rows:
            return []
        q = {"on_conflict": on_conflict} if on_conflict else {}
        path = "/rest/v1/%s" % table
        if q:
            path += "?" + urllib.parse.urlencode(q)
        return self._call(path, method="POST", body=rows,
                          prefer="resolution=merge-duplicates,return=representation")

    def insert(self, table, rows):
        if not rows:
            return []
        return self._call("/rest/v1/%s" % table, method="POST", body=rows,
                          prefer="return=representation")

    def patch(self, table, filters, body):
        path = "/rest/v1/%s?%s" % (table, urllib.parse.urlencode(filters))
        return self._call(path, method="PATCH", body=body,
                          prefer="return=representation")

    def delete(self, table, filters):
        path = "/rest/v1/%s?%s" % (table, urllib.parse.urlencode(filters))
        return self._call(path, method="DELETE", prefer="return=minimal")

    # ------------------------------------------------------------- stockage
    def upload(self, bucket, name, data, mime="application/octet-stream"):
        path = "/storage/v1/object/%s/%s" % (bucket, urllib.parse.quote(name))
        return self._call(path, method="POST", body=data, raw=True, ctype=mime,
                          prefer="x-upsert=true")

    def download(self, bucket, name):
        path = "/storage/v1/object/%s/%s" % (bucket, urllib.parse.quote(name))
        return self._call(path, raw=True)


# ------------------------------------------------------------------- fichiers
PROJECTS = "_data/projects.json"
SITE = "_data/site.json"


def read_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def projects_text(data):
    """Le format exact de _data/projects.json : indentation 1, saut final."""
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def site_text(data):
    """Le format exact de _data/site.json : indentation 2, pas de saut final."""
    return json.dumps(data, ensure_ascii=False, indent=2)


def write_text(path, text):
    """N'écrit que si le contenu change : pas de bruit dans git."""
    old = None
    if os.path.exists(path):
        with io.open(path, encoding="utf-8") as f:
            old = f.read()
    if old == text:
        return False
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return True
