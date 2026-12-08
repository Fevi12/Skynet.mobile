#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [[ -z "\${PREFIX:-}" || "$PREFIX" != /data/data/com.termux/files/usr ]]; then echo "STOPP: Kjør i Termux."; exit 2; fi
if [[ ! -f skynet_core/hive_server.py || ! -f skynet_core/hive.py ]]; then echo "STOPP: Kjør fra SKYNET.mobile-repoet."; exit 2; fi
PYTHON="\${PREFIX}/bin/python"
if [[ ! -x "$PYTHON" ]]; then echo "STOPP: Python mangler i Termux."; exit 2; fi
PRIVATE="$HOME/.skynet_private"
DB="$PRIVATE/hive_knowledge.db"
TOKEN="$PRIVATE/hive_api.token"
LOG="$PRIVATE/hive-server.log"
PID="$PRIVATE/hive-server.pid"
mkdir -p "$PRIVATE"
chmod 700 "$PRIVATE"
if [[ -f "$DB" ]]; then
  BACKUP="$PRIVATE/hive_knowledge.pre-server.$(date +%Y%m%d-%H%M%S).db"
  "$PYTHON" - "$DB" "$BACKUP" <<'PY'
import sqlite3, sys
src=sqlite3.connect(sys.argv[1]); dst=sqlite3.connect(sys.argv[2])
try:
 src.backup(dst)
 if dst.execute("PRAGMA quick_check").fetchone()[0] != "ok": raise SystemExit("Backup verification failed")
finally:
 dst.close(); src.close()
PY
  chmod 600 "$BACKUP"
  echo "Sikkerhetskopi verifisert: $BACKUP"
fi
"$PYTHON" -m pip install --disable-pip-version-check pypdf
if [[ ! -f "$TOKEN" ]]; then "$PYTHON" -m skynet_core.hive_server --token-file "$TOKEN" --init-token; fi
chmod 600 "$TOKEN"
if [[ -f "$PID" ]] && kill -0 "$(cat "$PID")" 2>/dev/null; then
 echo "SKYNET HIVE kjører allerede (PID $(cat "$PID"))."
else
 rm -f "$PID"
 nohup "$PYTHON" -m skynet_core.hive_server --db "$DB" --token-file "$TOKEN" --host 127.0.0.1 --port 8766 --allow-origin https://fevi12.github.io >>"$LOG" 2>&1 </dev/null &
 echo $! > "$PID"; chmod 600 "$PID" "$LOG" 2>/dev/null || true
fi
sleep 2
if "$PYTHON" - <<'PY'
import urllib.request
try:
    with urllib.request.urlopen("http://127.0.0.1:8766/health", timeout=3) as response:
        raise SystemExit(0 if response.status == 200 else 1)
except Exception:
    raise SystemExit(1)
PY
then
 echo "SKYNET HIVE: OK"
else
 echo "HIVE startet ikke. Logg: $LOG"; tail -40 "$LOG" 2>/dev/null || true; exit 1
fi
echo "Privat database: $DB"
echo "Tokenfil (IKKE del): $TOKEN"
echo "Lytter kun lokalt på 127.0.0.1:8766. Ikke eksponert på Wi-Fi."
echo "LAN-synkronisering krever separat, sikker HTTPS-paring."
