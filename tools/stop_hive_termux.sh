#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
PRIVATE="$HOME/.skynet_private"
PID="$PRIVATE/hive-server.pid"
if [[ -f "$PID" ]]; then
 p="$(cat "$PID")"
 if kill -0 "$p" 2>/dev/null; then kill "$p"; echo "SKYNET HIVE stoppet."; else echo "SKYNET HIVE kjører ikke."; fi
 rm -f "$PID"
else
 echo "Ingen HIVE PID-fil."
fi
