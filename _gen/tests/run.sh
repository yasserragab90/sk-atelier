#!/bin/sh
# Éprouve le panneau contre le faux serveur, scénario par scénario.
#   sh _gen/tests/run.sh
set -e
cd "$(dirname "$0")/../.."
PORT=${PORT:-8766}
python3 _gen/tests/fake_server.py --port "$PORT" --seed >/tmp/fake.log 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
sleep 1.2
for step in gh-publish sb-publish sb-edit sb-undo sb-contacts; do
  echo "== $step"
  google-chrome --headless=new --no-sandbox --disable-gpu \
    --virtual-time-budget=25000 --window-size=390,900 \
    --dump-dom "http://127.0.0.1:$PORT/admin/index.html?test=1#$step" 2>/dev/null \
    | grep -o 'RESULT[^<]*' | head -1 | sed 's/ | /\n   /g'
done
