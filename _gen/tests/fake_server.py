# -*- coding: utf-8 -*-
"""Un faux serveur pour éprouver le panneau sans rien toucher de réel.

Il sert trois choses sur une seule origine (donc pas de CORS) :

    /admin/...   les fichiers du panneau, tels quels
    /gh/...      une imitation de l'API GitHub utilisée par le dos « github »
    /sb/...      une imitation de Supabase : auth, PostgREST, storage

Il ne remplace ni Postgres ni Supabase : il vérifie que le panneau parle le
bon protocole, que les écritures arrivent au bon endroit et que la
synchronisation reconstruit exactement les fichiers du dépôt.

    python3 _gen/tests/fake_server.py --port 8766 --seed
"""
import argparse
import base64
import io
import json
import os
import re
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.dirname(HERE)
ROOT = os.path.dirname(GEN)
sys.path.insert(0, GEN)

import sb_common as sb
import sb_migrate

STATE = {
    "gh_files": {},      # path -> bytes
    "gh_commits": [],    # [{sha, message, date, parents, files}]
    "tables": {"site": [], "projects": [], "project_texts": [], "revisions": [], "editors": []},
    "objects": {},       # storage key -> bytes
    "blobs": {},         # sha -> bytes (dos github)
    "trees": {},         # sha -> [entrées]
    "pending": None,     # commit en attente d'être posé sur la branche
    "users": {"siwar@example.test": "motdepasse"},
    "tokens": {},        # access token -> email
    "seq": 0,
}

TYPES = {
    "projects": {"id": "text", "position": "int", "hidden": "bool", "has_card": "bool",
                 "card_w": "int", "card_h": "int", "card_cats": "list"},
    "project_texts": {},
    "site": {},
    "revisions": {"id": "int"},
}


def nid(prefix):
    STATE["seq"] += 1
    return "%s%06d" % (prefix, STATE["seq"])


# ------------------------------------------------------------------ seed
def seed():
    projects = sb.read_json(os.path.join(ROOT, sb.PROJECTS))
    site = sb.read_json(os.path.join(ROOT, sb.SITE))
    rows = sb_migrate.data_to_rows(projects, site)

    for p in rows["projects"]:
        p = dict(p)
        p["id"] = nid("p")
        STATE["tables"]["projects"].append(p)
    by_slug = {p["slug"]: p["id"] for p in STATE["tables"]["projects"]}
    for t in rows["texts"]:
        t = dict(t)
        t["project_id"] = by_slug[t["slug"]]
        del t["slug"]
        STATE["tables"]["project_texts"].append(t)
    STATE["tables"]["site"].append(rows["site"])
    STATE["tables"]["editors"].append(
        {"user_id": "u-siwar", "email": "siwar@example.test", "role": "editor"})

    for name in ("index.html", "portfolio.html", "_data/projects.json", "_data/site.json"):
        path = os.path.join(ROOT, name)
        if os.path.exists(path):
            STATE["gh_files"][name] = io.open(path, "rb").read()
    STATE["gh_commits"].append({
        "sha": "seed000", "message": "état initial", "date": "2026-12-21T20:00:00Z",
        "parents": [], "files": []
    })


# ------------------------------------------------------------- PostgREST
def row_matches(row, key, expr):
    if "." in key:
        head, _, tail = key.partition(".")
        return row_matches(row.get(head) or {}, tail, expr)
    val = row.get(key)
    if expr.startswith("eq."):
        want = expr[3:]
        if isinstance(val, bool):
            return str(val).lower() == want.lower()
        return str(val) == want
    return True


def parse_query(qs):
    params = urllib.parse.parse_qs(qs, keep_blank_values=True)
    select = params.get("select", ["*"])[0]
    order = params.get("order", [None])[0]
    on_conflict = params.get("on_conflict", [None])[0]
    filters = {k: v[0] for k, v in params.items()
               if k not in ("select", "order", "on_conflict", "limit")}
    limit = int(params["limit"][0]) if "limit" in params else None
    return select, order, on_conflict, filters, limit


def apply_select(row, select):
    if select in ("*", ""):
        return row
    cols = [c.strip() for c in select.split(",")]
    return {c: row.get(c) for c in cols if c in row}


def sorted_rows(rows, order):
    if not order:
        return rows
    out = list(rows)
    for part in reversed(order.split(",")):
        field, _, direction = part.partition(".")
        out.sort(key=lambda r: (r.get(field) is None, r.get(field)),
                 reverse=(direction == "desc"))
    return out


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    # ------------------------------------------------------------ outils
    def send(self, code, payload=None, ctype="application/json", headers=None):
        body = b"" if payload is None else (
            payload if isinstance(payload, bytes) else json.dumps(payload).encode("utf-8"))
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if body:
            self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def json_body(self):
        raw = self.body()
        return json.loads(raw.decode("utf-8")) if raw else None

    def authed(self):
        h = self.headers.get("Authorization") or ""
        tok = h.replace("Bearer ", "")
        return STATE["tokens"].get(tok)

    # -------------------------------------------------------------- GET
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        path, qs = u.path, u.query
        if path.startswith("/admin/") or path == "/admin":
            return self.static(path, qs)
        if path.startswith("/assets/") or path.startswith("/_data/"):
            return self.static(path)
        if path.startswith("/gh/"):
            return self.gh_get(path[3:], qs)
        if path.startswith("/sb/rest/v1/"):
            return self.rest_get(path[len("/sb/rest/v1/"):], qs)
        if path.startswith("/sb/storage/v1/object/"):
            key = urllib.parse.unquote(path[len("/sb/storage/v1/object/"):])
            data = STATE["objects"].get(key)
            return self.send(200, data, "application/octet-stream") if data else self.send(404, {"error": "no object"})
        if path == "/__state":
            return self.send(200, {
                "projects": len(STATE["tables"]["projects"]),
                "texts": len(STATE["tables"]["project_texts"]),
                "revisions": STATE["tables"]["revisions"],
                "gh_commits": [c["message"] for c in STATE["gh_commits"]],
                "objects": sorted(STATE["objects"]),
                "site": STATE["tables"]["site"][0] if STATE["tables"]["site"] else None
            })
        return self.send(404, {"error": "not found", "path": path})

    def static(self, path, qs=""):
        if path.startswith("/assets/") or path.startswith("/_data/"):
            full = os.path.join(ROOT, path.lstrip("/"))
            if not os.path.exists(full):
                return self.send(404, {"error": "no file", "path": path})
            with io.open(full, "rb") as f:
                data = f.read()
            ctype = "image/jpeg" if full.endswith(".jpg") else "image/png" if full.endswith(".png") else "application/json"
            return self.send(200, data, ctype)
        rel = path[len("/admin"):].lstrip("/") or "index.html"
        if rel == "":
            rel = "index.html"
        if rel == "harness.js":
            full = os.path.join(HERE, "harness.js")
            with io.open(full, "rb") as f:
                return self.send(200, f.read(), "application/javascript")
        full = os.path.join(ROOT, "admin", rel)
        if not os.path.exists(full):
            full = os.path.join(ROOT, rel)
        if not os.path.exists(full):
            return self.send(404, {"error": "no file", "path": rel})
        ctype = "text/html"
        if full.endswith(".js"):
            ctype = "application/javascript"
        elif full.endswith(".css"):
            ctype = "text/css"
        elif full.endswith(".json"):
            ctype = "application/json"
        elif full.endswith(".png"):
            ctype = "image/png"
        elif full.endswith(".jpg"):
            ctype = "image/jpeg"
        with io.open(full, "rb") as f:
            data = f.read()
        if rel == "index.html" and "test=1" in qs:
            data = data.replace(b"</body>", b'<script src="harness.js"></script>\n</body>')
        return self.send(200, data, ctype)

    # -------------------------------------------------------- GitHub GET
    def gh_get(self, rest, qs):
        rest = rest.split("?")[0].lstrip("/")
        m = re.match(r"repos/([^/]+)/([^/]+)/contents/(.+)$", rest)
        if m:
            path = urllib.parse.unquote(m.group(3))
            data = STATE["gh_files"].get(path)
            if data is None:
                return self.send(404, {"message": "Not Found"})
            return self.send(200, {
                "content": base64.b64encode(data).decode("ascii").replace("\n", ""),
                "sha": "blob-" + path.replace("/", "_"),
                "encoding": "base64"
            })
        if re.match(r"repos/[^/]+/[^/]+$", rest):
            return self.send(200, {"full_name": "yasserragab90/sk-atelier"})
        m = re.match(r"repos/[^/]+/[^/]+/git/ref/heads/(.+)$", rest)
        if m:
            head = STATE["gh_commits"][-1]["sha"]
            return self.send(200, {"object": {"sha": head}})
        m = re.match(r"repos/[^/]+/[^/]+/git/commits/(.+)$", rest)
        if m:
            return self.send(200, {"sha": m.group(1), "tree": {"sha": "tree-" + m.group(1)}})
        m = re.match(r"repos/[^/]+/[^/]+/commits$", rest)
        if m:
            return self.send(200, [{
                "sha": c["sha"],
                "commit": {"message": c["message"], "author": {"date": c["date"]}}
            } for c in reversed(STATE["gh_commits"])])
        m = re.match(r"repos/[^/]+/[^/]+/commits/(.+)$", rest)
        if m:
            for c in STATE["gh_commits"]:
                if c["sha"] == m.group(1):
                    return self.send(200, {
                        "sha": c["sha"],
                        "parents": [{"sha": s} for s in c["parents"]]
                    })
            return self.send(404, {"message": "no commit"})
        return self.send(404, {"message": "gh route", "path": rest})

    # -------------------------------------------------------- Supabase GET
    def rest_get(self, table, qs):
        table = table.split("?")[0]
        rows = STATE["tables"].get(table)
        if rows is None:
            return self.send(404, {"message": "no table " + table})
        select, order, _, filters, limit = parse_query(qs)
        out = [r for r in rows if all(row_matches(r, k, v) for k, v in filters.items())]
        out = sorted_rows(out, order)
        if limit:
            out = out[:limit]
        return self.send(200, [apply_select(r, select) for r in out])

    # ------------------------------------------------------------- POST
    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        path, qs = u.path, u.query
        if path == "/sb/auth/v1/token":
            return self.auth_token(qs)
        if path == "/sb/auth/v1/logout":
            return self.send(204)
        if path.startswith("/gh/"):
            return self.gh_post(path[3:])
        if path.startswith("/sb/rest/v1/"):
            return self.rest_write(path[len("/sb/rest/v1/"):], qs, "POST")
        if path.startswith("/sb/storage/v1/object/"):
            key = urllib.parse.unquote(path[len("/sb/storage/v1/object/"):])
            STATE["objects"][key] = self.body()
            return self.send(200, {"Key": key})
        return self.send(404, {"message": "post route", "path": path})

    def gh_post(self, rest):
        rest = rest.split("?")[0].lstrip("/")
        if rest.endswith("/git/blobs"):
            body = self.json_body() or {}
            data = base64.b64decode(body.get("content") or "")
            sha = "blob%d" % (len(STATE["blobs"]) + 1)
            STATE["blobs"][sha] = data
            return self.send(201, {"sha": sha})
        if rest.endswith("/git/trees"):
            body = self.json_body() or {}
            sha = "tree%d" % (len(STATE["trees"]) + 1)
            STATE["trees"][sha] = body.get("tree") or []
            return self.send(201, {"sha": sha})
        if rest.endswith("/git/commits"):
            body = self.json_body() or {}
            sha = nid("c")
            STATE["pending"] = {
                "sha": sha, "message": body.get("message") or "",
                "date": "2026-12-22T00:30:00Z",
                "parents": body.get("parents") or [],
                "tree": body.get("tree")
            }
            return self.send(201, {"sha": sha, "tree": {"sha": body.get("tree")}})
        return self.send(404, {"message": "gh post", "path": rest})

    def auth_token(self, qs):
        grant = urllib.parse.parse_qs(qs).get("grant_type", [""])[0]
        body = self.json_body() or {}
        if grant == "password":
            email = body.get("email")
            if STATE["users"].get(email) != body.get("password"):
                return self.send(400, {"error_description": "Invalid login credentials"})
            tok = nid("tok")
            STATE["tokens"][tok] = email
            return self.send(200, {
                "access_token": tok, "refresh_token": "ref-" + tok,
                "user": {"id": "u-siwar", "email": email}
            })
        if grant == "refresh_token":
            tok = nid("tok")
            STATE["tokens"][tok] = "siwar@example.test"
            return self.send(200, {
                "access_token": tok, "refresh_token": "ref-" + tok,
                "user": {"id": "u-siwar", "email": "siwar@example.test"}
            })
        return self.send(400, {"error_description": "grant"})

    def rest_write(self, table, qs, method):
        table = table.split("?")[0]
        rows = STATE["tables"].get(table)
        if rows is None:
            return self.send(404, {"message": "no table " + table})
        _, _, on_conflict, filters, _ = parse_query(qs)
        payload = self.json_body()
        if isinstance(payload, dict):
            payload = [payload]
        prefer = (self.headers.get("Prefer") or "")
        out = []
        for item in payload or []:
            if method == "PATCH":
                target = [r for r in rows if all(row_matches(r, k, v) for k, v in filters.items())]
                for r in target:
                    r.update(item)
                out.extend(target)
                continue
            keys = [k.strip() for k in (on_conflict or "").split(",") if k.strip()]
            existing = None
            if keys:
                for r in rows:
                    if all(str(r.get(k)) == str(item.get(k)) for k in keys):
                        existing = r
                        break
            if existing is not None and "merge-duplicates" in prefer:
                existing.update(item)
                out.append(existing)
            else:
                row = dict(item)
                if table in ("projects", "project_texts") and not row.get("id"):
                    row["id"] = nid("p")
                if table == "revisions":
                    row["id"] = STATE["seq"] + 1
                    row.setdefault("at", "2026-12-22T00:00:00Z")
                if table == "site":
                    row.setdefault("id", "sk")
                rows.append(row)
                out.append(row)
                if table == "revisions":
                    STATE["seq"] += 1
        if "return=minimal" in prefer:
            return self.send(201)
        return self.send(201, out)

    # ------------------------------------------------------ PATCH/DELETE
    def do_PATCH(self):
        u = urllib.parse.urlparse(self.path)
        path, qs = u.path, u.query
        if path.startswith("/sb/rest/v1/"):
            return self.rest_write(path[len("/sb/rest/v1/"):], qs, "PATCH")
        if path.startswith("/gh/repos/"):
            # PATCH git/refs/heads/main : on pose le commit en attente
            body = self.json_body() or {}
            pending = STATE["pending"]
            if pending:
                for entry in STATE["trees"].get(pending["tree"], []):
                    data = STATE["blobs"].get(entry.get("sha"))
                    if data is not None:
                        STATE["gh_files"][entry["path"]] = data
                pending["files"] = [e["path"] for e in STATE["trees"].get(pending["tree"], [])]
                STATE["gh_commits"].append(pending)
                STATE["pending"] = None
            self.send(200, {"object": {"sha": body.get("sha")}})
            return
        return self.send(404, {"message": "patch route", "path": path})

    def do_DELETE(self):
        u = urllib.parse.urlparse(self.path)
        path, qs = u.path, u.query
        if path.startswith("/sb/rest/v1/"):
            table = path[len("/sb/rest/v1/"):].split("?")[0]
            rows = STATE["tables"].get(table, [])
            _, _, _, filters, _ = parse_query(qs)
            keep = [r for r in rows if not all(row_matches(r, k, v) for k, v in filters.items())]
            STATE["tables"][table] = keep
            return self.send(204)
        return self.send(404, {"message": "delete route"})

    # ------------------------------------------------------ écritures git
    def do_PUT(self):
        return self.send(404, {"message": "put"})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--seed", action="store_true")
    args = ap.parse_args()
    if args.seed:
        seed()
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print("faux serveur sur http://127.0.0.1:%d/admin/index.html" % args.port)
    srv.serve_forever()


if __name__ == "__main__":
    main()
