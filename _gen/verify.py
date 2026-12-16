# -*- coding: utf-8 -*-
"""Verifie que le build reproduit exactement le site en ligne.

    python3 _gen/verify.py            # construit a cote et compare
    python3 _gen/verify.py --diff N   # affiche les N premieres differences brutes

Trois niveaux de comparaison, du plus strict au plus large :
  1. identique      : les octets sont les memes
  2. entites/espaces: apres avoir remis les entites HTML en clair et reduit les
                      suites d'espaces, le fichier est identique
  3. texte          : le texte visible de la page est le meme
Un fichier qui echoue aux trois niveaux est une vraie difference : le script
affiche alors le morceau de HTML concerne.
"""
import io, os, re, sys, html, tempfile, difflib, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build as B

def norm(s):
    """entites remises en clair, espaces reduits, et plus d'espace colle a un < ou un >"""
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*>", ">", s)
    s = re.sub(r"<\s*", "<", s)
    s = re.sub(r">\s+<", "><", s)
    return s.strip()

def text_only(s):
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return norm(s)

def main(argv):
    show = int(argv[argv.index("--diff") + 1]) if "--diff" in argv else 6
    tmp = tempfile.mkdtemp(prefix="sk-verify-")
    written = B.build(tmp)
    same, soft, hard = [], [], []
    for rel in written:
        a = io.open(os.path.join(tmp, rel), encoding="utf-8").read()
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            hard.append((rel, "absent du depot"))
            continue
        b = io.open(p, encoding="utf-8").read()
        if a == b:
            same.append(rel)
        elif norm(a) == norm(b):
            soft.append(rel)
        elif text_only(a) == text_only(b):
            hard.append((rel, "meme texte, HTML different"))
        else:
            hard.append((rel, "TEXTE DIFFERENT"))
    print("\n" + "=" * 70)
    print("identiques octet pour octet : %d / %d" % (len(same), len(written)))
    if soft:
        print("identiques apres entites et espaces : %d" % len(soft))
        for f in soft:
            print("   %s" % f)
    if hard:
        print("DIFFERENTS : %d" % len(hard))
        for f, why in hard:
            print("   %-40s %s" % (f, why))
    if show and (soft or hard):
        print("\n--- apercu des differences brutes ---")
        for rel in ([f for f in soft] + [f for f, _ in hard])[:show]:
            a = io.open(os.path.join(tmp, rel), encoding="utf-8").read().splitlines(1)
            b = io.open(os.path.join(ROOT, rel), encoding="utf-8").read().splitlines(1)
            d = list(difflib.unified_diff(b, a, "depot/" + rel, "build/" + rel, n=1))
            print("".join(d[:40]))
    return 0 if not hard else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
