# -*- coding: utf-8 -*-
"""Éprouve le modèle d'accès sur un vrai PostgreSQL, pas sur une imitation.

    python3 _gen/tests/test_rls.py

Il démarre un PostgreSQL local (paquet `pgserver`), fabrique le minimum que
Supabase fournit d'habitude (le schéma `auth` avec `auth.uid()`, les rôles
`anon` et `authenticated`, le schéma `storage`), applique `db/schema.sql`
tel quel — deux fois, pour l'idempotence — puis essaie chaque geste avec
chaque identité.

Ce que le test doit montrer :
  - un appelant non connecté ne lit et n'écrit rien ;
  - un compte connecté qui n'est pas dans la table des éditeurs ne lit et
    n'écrit rien non plus ;
  - les éditeurs approuvés lisent et écrivent ;
  - un éditeur ordinaire ne peut pas se donner, ni donner à quelqu'un
    d'autre, le droit d'entrer : seul un propriétaire le peut.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.dirname(HERE)
ROOT = os.path.dirname(GEN)
SCHEMA = os.path.join(ROOT, "db", "schema.sql")

OWNER = "11111111-1111-1111-1111-111111111111"
EDITOR = "22222222-2222-2222-2222-222222222222"
EDITOR2 = "33333333-3333-3333-3333-333333333333"
STRANGER = "44444444-4444-4444-4444-444444444444"

BOOTSTRAP = """
create role anon nologin;
create role authenticated nologin;

create schema if not exists auth;
create table if not exists auth.users (id uuid primary key, email text);

create or replace function auth.uid() returns uuid
language sql stable as $$
  select nullif(coalesce(
    current_setting('request.jwt.claim.sub', true),
    (nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'sub')
  ), '')::uuid
$$;

create schema if not exists storage;
create table if not exists storage.buckets (
  id text primary key, name text, public boolean not null default false
);
create table if not exists storage.objects (
  id uuid primary key default gen_random_uuid(),
  bucket_id text, name text
);
alter table storage.objects enable row level security;
grant usage on schema storage to anon, authenticated;
grant select, insert, update, delete on storage.objects to anon, authenticated;
"""

RESULTS = []


class Db(object):
    def __init__(self, uri):
        import psycopg2
        self.conn = psycopg2.connect(uri)
        self.conn.autocommit = True

    def sql(self, query, uid=None):
        """Exécute en tant que `authenticated` (avec l'identité uid) ou `anon`.

        Rend (lignes, nombre de lignes touchées). Une politique RLS qui filtre
        une UPDATE ou une DELETE ne lève pas d'erreur : elle touche zéro ligne.
        """
        cur = self.conn.cursor()
        try:
            cur.execute("set role %s" % ("authenticated" if uid else "anon"))
            if uid:
                cur.execute("select set_config('request.jwt.claims', %s, false)",
                            ('{"sub":"%s"}' % uid,))
            cur.execute(query)
            touched = cur.rowcount
            try:
                return cur.fetchall(), touched
            except Exception:  # noqa: BLE001 — une écriture ne rend pas de lignes
                return None, touched
        finally:
            try:
                cur.execute("reset role")
            except Exception:  # noqa: BLE001
                pass
            cur.close()

    def root(self, query):
        cur = self.conn.cursor()
        cur.execute(query)
        try:
            return cur.fetchall()
        except Exception:  # noqa: BLE001
            return None


def read(db, name, uid, table, expected):
    query = "select case when count(*) = 0 then 'VIDE' else 'N=' || count(*) end from %s" % table
    try:
        rows, _ = db.sql(query, uid)
        got = rows[0][0] if rows else "?"
    except Exception as e:  # noqa: BLE001
        got = "refusé"
        detail = str(e).splitlines()[0][:60]
    else:
        detail = ""
    passed = got == expected
    RESULTS.append((name, expected, got, passed, detail))
    return passed


def write(db, name, uid, query, expect):
    """expect : 'ok' (le geste passe), 'error' (la base le refuse) ou
    'noeffect' (la politique filtre : zéro ligne touchée, sans erreur)."""
    try:
        _, n = db.sql(query, uid)
        if expect == "ok":
            got, passed = "accepté", True
        elif expect == "noeffect":
            got, passed = ("aucun effet" if n == 0 else "%d ligne(s) touchée(s)" % n), n == 0
        else:
            got, passed = ("accepté (%d ligne(s))" % n), False
        detail = ""
    except Exception as e:  # noqa: BLE001
        got, passed = "refusé", expect == "error"
        detail = str(e).splitlines()[0][:70]
    RESULTS.append((name, {"ok": "accepté", "error": "refusé", "noeffect": "aucun effet"}[expect],
                    got, passed, detail))
    return passed


def main():
    import pgserver
    data = tempfile.mkdtemp(prefix="pg-rls-")
    server = pgserver.get_server(data, cleanup_mode=None)
    db = Db(server.get_uri())
    print("PostgreSQL local :", db.root("select version()")[0][0].split(" on ")[0])

    db.root(BOOTSTRAP)
    print("schéma auth + storage + rôles : posés")

    with open(SCHEMA, encoding="utf-8") as f:
        sql = f.read()
    db.root(sql)
    db.root(sql)
    print("db/schema.sql : appliqué deux fois de suite (idempotence)\n")

    db.root("""
      insert into auth.users (id, email) values
        ('{owner}', 'owner@studio.test'),
        ('{editor}', 'siwar@studio.test'),
        ('{editor2}', 'deux@studio.test'),
        ('{stranger}', 'inconnu@studio.test');
      insert into public.editors (user_id, email, role) values
        ('{owner}', 'owner@studio.test', 'owner'),
        ('{editor}', 'siwar@studio.test', 'editor');
      insert into public.projects (slug, position) values ('projet-temoin', 1);
    """.format(owner=OWNER, editor=EDITOR, editor2=EDITOR2, stranger=STRANGER))
    print("comptes : 1 propriétaire, 1 éditeur approuvé, 1 éditeur non approuvé, 1 inconnu\n")

    # ------------------------------------------------- non connecté (anon)
    read(db, "anon lit projects", None, "public.projects", "refusé")
    write(db, "anon écrit un projet", None,
          "insert into public.projects (slug) values ('par-anon')", "error")
    read(db, "anon lit la table des éditeurs", None, "public.editors", "refusé")
    read(db, "anon lit les photos", None, "storage.objects", "VIDE")
    write(db, "anon dépose une photo", None,
          "insert into storage.objects (bucket_id, name) values ('photos','anon.jpg')", "error")

    # ---------------------------------------- connecté mais pas approuvé
    read(db, "inconnu lit projects", STRANGER, "public.projects", "VIDE")
    write(db, "inconnu écrit un projet", STRANGER,
          "insert into public.projects (slug) values ('par-inconnu')", "error")
    read(db, "inconnu lit les éditeurs", STRANGER, "public.editors", "VIDE")
    write(db, "inconnu s'ajoute comme propriétaire", STRANGER,
          "insert into public.editors (user_id, role) values ('%s','owner')" % STRANGER, "error")
    write(db, "inconnu dépose une photo", STRANGER,
          "insert into storage.objects (bucket_id, name) values ('photos','b.jpg')", "error")

    # ------------------------------------------------------- éditeur admis
    read(db, "éditeur lit projects", EDITOR, "public.projects", "N=1")
    write(db, "éditeur écrit un projet", EDITOR,
          "insert into public.projects (slug) values ('par-editeur')", "ok")
    write(db, "éditeur modifie un projet", EDITOR,
          "update public.projects set position = 9 where slug = 'par-editeur'", "ok")
    read(db, "éditeur lit les éditeurs", EDITOR, "public.editors", "N=2")
    read(db, "éditeur lit site", EDITOR, "public.site", "N=1")
    write(db, "éditeur écrit une révision", EDITOR,
          "insert into public.revisions (action, message, snapshot) values ('edit','test','{}')", "ok")
    write(db, "éditeur dépose une photo", EDITOR,
          "insert into storage.objects (bucket_id, name) values ('photos','a.jpg')", "ok")
    read(db, "éditeur lit les photos", EDITOR, "storage.objects", "N=1")

    # ------------------------------- l'éditeur ne peut pas s'élever tout seul
    write(db, "éditeur se donne le rôle propriétaire", EDITOR,
          "update public.editors set role = 'owner' where user_id = '%s'" % EDITOR, "noeffect")
    write(db, "éditeur ajoute quelqu'un", EDITOR,
          "insert into public.editors (user_id, role) values ('%s','editor')" % EDITOR2, "error")
    write(db, "éditeur supprime un éditeur", EDITOR,
          "delete from public.editors where user_id = '%s'" % OWNER, "noeffect")
    read(db, "après ses tentatives, l'éditeur est toujours simple éditeur", EDITOR,
         "(select 1 where (select role from public.editors where user_id = '%s') = 'editor') x" % EDITOR, "N=1")
    read(db, "le propriétaire est toujours là", EDITOR, "public.editors", "N=2")

    # ------------------------------------------------------- propriétaire
    write(db, "propriétaire ajoute un éditeur", OWNER,
          "insert into public.editors (user_id, role) values ('%s','editor')" % EDITOR2, "ok")
    write(db, "propriétaire change un rôle", OWNER,
          "update public.editors set role = 'editor' where user_id = '%s'" % EDITOR, "ok")
    write(db, "propriétaire retire un éditeur", OWNER,
          "delete from public.editors where user_id = '%s'" % EDITOR2, "ok")

    # ---------------------------------------------- rien n'a fui en douce
    n = db.root("select count(*) from public.editors")[0][0]
    RESULTS.append(("état final de la table des éditeurs", "2", str(n), n == 2, ""))
    n = db.root("select count(*) from public.projects")[0][0]
    RESULTS.append(("état final de la table des projets", "2", str(n), n == 2, ""))
    n = db.root("select count(*) from storage.objects")[0][0]
    RESULTS.append(("état final du bucket photos", "1", str(n), n == 1, ""))

    print("%-52s %-9s %-9s %s" % ("geste", "attendu", "obtenu", "résultat"))
    print("-" * 88)
    failed = 0
    for name, expect, got, passed, detail in RESULTS:
        print("%-52s %-9s %-9s %s" % (name, expect, got, "PASS" if passed else "FAIL"))
        if not passed:
            failed += 1
            if detail:
                print("      " + detail)
    print("-" * 88)
    print("%d gestes, %d échec(s)" % (len(RESULTS), failed))
    try:
        server.cleanup()
    except Exception:  # noqa: BLE001
        pass
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
