#!/bin/sh
# La chaîne complète : panneau -> base -> synchronisation -> fichiers -> pages.
#   sh _gen/tests/test_sync.sh
set -e
cd "$(dirname "$0")/../.."
ROOT=$(pwd)
PORT=${PORT:-8769}
WORK=/tmp/synctest
rm -rf "$WORK"; mkdir -p "$WORK"
python3 _gen/tests/fake_server.py --port "$PORT" --seed >/tmp/fake-sync.log 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
sleep 1.2

echo "== 1. base intacte -> la synchronisation doit rendre les fichiers tels quels"
rsync -a --exclude .git ./ "$WORK"/
cd "$WORK"
SUPABASE_URL="http://127.0.0.1:$PORT/sb" SUPABASE_SERVICE_KEY=service \
  python3 _gen/sb_sync.py --dry-run --no-build
cd "$ROOT"

echo "== 2. le panneau publie un projet dans la base"
google-chrome --headless=new --no-sandbox --disable-gpu --virtual-time-budget=60000 \
  --window-size=390,900 --dump-dom "http://127.0.0.1:$PORT/admin/index.html?test=1#sb-publish" 2>/dev/null \
  | grep -o 'RESULT[^<]*' | head -1 | sed 's/ | /\n   /g'

echo "== 3. synchronisation : les fichiers doivent gagner le projet"
rm -rf "$WORK"; mkdir -p "$WORK"
rsync -a --exclude .git ./ "$WORK"/
cd "$WORK"
SUPABASE_URL="http://127.0.0.1:$PORT/sb" SUPABASE_SERVICE_KEY=service \
  python3 _gen/sb_sync.py --no-build
python3 - <<'PY'
import json, io
old = json.load(io.open('/workspace/sk-atelier/_data/projects.json', encoding='utf-8'))
new = json.load(io.open('_data/projects.json', encoding='utf-8'))
print("   projets : %d -> %d" % (len(old['projects']), len(new['projects'])))
added = [p['slug'] for p in new['projects'] if p['slug'] not in {q['slug'] for q in old['projects']}]
print("   ajouté(s) :", added)
same = [p['slug'] for p in old['projects'] if p in new['projects']]
print("   projets inchangés :", len(same), "sur", len(old['projects']))
PY
echo "   photos arrivées dans le dépôt :"
ls assets/img | grep -c 'projet-test-sb' || true

echo "== 4. le build : les 86 pages existantes ne bougent pas, la nouvelle arrive"
python3 _gen/build.py --check 2>&1 | tail -4 || true
python3 _gen/build.py >/dev/null 2>&1
ls projet-test-sb.html 2>/dev/null && echo "   page du nouveau projet : écrite"
python3 _gen/build.py --check 2>&1 | tail -2
