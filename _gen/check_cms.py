# -*- coding: utf-8 -*-
"""Verifie que admin/config.yml decrit exactement la donnee des projets.

    python3 _gen/check_cms.py

Sveltia signale a l'ouverture tout element de la donnee qui n'a pas de champ
correspondant dans la configuration, et peut l'effacer a l'enregistrement : une
faute de schema se paierait en contenu perdu. Ce controle fait le meme travail
hors navigateur, sans rien ecrire : chaque cle de chaque fichier de
_data/projects/ doit exister dans le schema, avec le bon genre de valeur, et
chaque bloc de prose ou de colonne doit porter un `type` connu.
"""
import glob, io, json, os, sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML manque : pip install pyyaml")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CONFIG = os.path.join(ROOT, "admin", "config.yml")

SCALAR = {"string", "text", "number", "boolean", "image", "file", "select",
          "date", "datetime"}
errors = []


def check(value, spec, path):
    widget = spec.get("widget", "string")
    if widget in SCALAR:
        if isinstance(value, (dict, list)):
            errors.append("%s : valeur complexe la ou le schema attend %s" % (path, widget))
        return

    if widget == "list":
        if not isinstance(value, list):
            errors.append("%s : liste attendue" % path)
            return
        types, fields = spec.get("types"), spec.get("fields")
        for i, item in enumerate(value):
            p = "%s[%d]" % (path, i)
            if types:
                if not isinstance(item, dict):
                    errors.append("%s : objet attendu" % p)
                    continue
                tkey = spec.get("typeKey", "type")
                names = {t["name"]: t for t in types}
                t = item.get(tkey)
                if t not in names:
                    errors.append("%s : type %r absent de la configuration" % (p, t))
                    continue
                body = {k: v for k, v in item.items() if k != tkey}
                check(body, {"widget": "object", "fields": names[t].get("fields", [])}, p)
            elif fields:
                if not isinstance(item, dict):
                    errors.append("%s : objet attendu" % p)
                    continue
                check(item, {"widget": "object", "fields": fields}, p)
            elif isinstance(item, (dict, list)):
                errors.append("%s : valeur simple attendue" % p)
        return

    if widget == "object":
        if value is None:
            return
        if not isinstance(value, dict):
            errors.append("%s : objet attendu" % path)
            return
        fields = {f["name"]: f for f in spec.get("fields", [])}
        for k, v in value.items():
            if k not in fields:
                errors.append("%s : cle %r absente du schema" % (path, k))
            else:
                check(v, fields[k], "%s.%s" % (path, k))
        for name, f in fields.items():
            if f.get("required") and name not in value:
                errors.append("%s : champ obligatoire %r absent" % (path, name))
        return

    errors.append("%s : widget inconnu %r" % (path, widget))


def main():
    with io.open(CONFIG, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    col = cfg["collections"][0]
    schema = {"widget": "object", "fields": col["fields"]}
    files = sorted(glob.glob(os.path.join(ROOT, col["folder"], "*.json")))
    for path in files:
        with io.open(path, encoding="utf-8") as f:
            check(json.load(f), schema, os.path.relpath(path, ROOT))
    print("fichiers controles : %d" % len(files))
    if errors:
        print("ECARTS ENTRE LE SCHEMA ET LA DONNEE : %d" % len(errors))
        for e in errors[:60]:
            print("   %s" % e)
        return 1
    print("aucun ecart entre le schema et la donnee")
    return 0


if __name__ == "__main__":
    sys.exit(main())
