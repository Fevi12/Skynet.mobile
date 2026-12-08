#!/data/data/com.termux/files/usr/bin/bash
# Import every PDF in one selected folder into the private HIVE database.
set -Eeuo pipefail
ROOT="$(cd "$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [[ -z "\${PREFIX:-}" || "$PREFIX" != /data/data/com.termux/files/usr ]]; then
  echo "STOPP: Kjør i Termux."; exit 2
fi
if [[ $# -ne 1 || ! -d "$1" ]]; then
  echo "Bruk: bash tools/import_pdf_folder_termux.sh /sti/til/PDF-mappe"; exit 2
fi
PYTHON="$PREFIX/bin/python"
DB="$HOME/.skynet_private/hive_knowledge.db"
mkdir -p "$HOME/.skynet_private"
chmod 700 "$HOME/.skynet_private"
if [[ -f "$DB" ]]; then
  BACKUP="$HOME/.skynet_private/hive_knowledge.before-pdf-import.$(date +%Y%m%d-%H%M%S).db"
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
  echo "Backup verifisert før import."
fi
"$PYTHON" -m skynet_core.pdf_import "$1" --db "$DB"
"$PYTHON" -m skynet_core.hive_cli --db "$DB" verify
echo "PDF-import og databasekontroll fullført."
