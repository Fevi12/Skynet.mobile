#!/data/data/com.termux/files/usr/bin/bash
# Hey Skynet - nr.2 vekkeord ved siden av Hey Google.
# Lytter i korte økter med Android tale-til-tekst og aktiverer Skynet ved treff.
PIDFILE="$HOME/.hey_skynet.pid"
LOG="$HOME/hey_skynet.log"

activate() {
  echo "$(date "+%F %T") AKTIVERT: $1" >> "$LOG"
  termux-vibrate -d 200 2>/dev/null || true
  termux-notification --id skynet-wake --title "Skynet aktivert" --content "Hey Skynet hørt. Skynet er nr. 2 og klar." 2>/dev/null || true
  termux-tts-speak "Ja. Skynet er aktivert og klar." 2>/dev/null || true
}

listen() {
  local seconds="${1:-0}"
  local end=0
  [ "$seconds" -gt 0 ] && end=$(( $(date +%s) + seconds ))
  echo "$(date "+%F %T") lytter (sekunder=$seconds)" >> "$LOG"
  while true; do
    if [ "$end" -gt 0 ] && [ "$(date +%s)" -ge "$end" ]; then break; fi
    out=$(timeout 15 termux-speech-to-text 2>>"$LOG")
    echo "$(date "+%F %T") hørt: $out" >> "$LOG"
    low=$(printf "%s" "$out" | tr "[:upper:]" "[:lower:]")
    case "$low" in
      *skynet*|*"sky net"*|*"skai nett"*|*"hei skynet"*|*"hey skynet"*)
        activate "$out"
        sleep 5
        ;;
    esac
    sleep 1
  done
  echo "$(date "+%F %T") lytting ferdig" >> "$LOG"
  rm -f "$PIDFILE"
}

case "${1:-status}" in
  test)
    nohup "$0" listen 90 >/dev/null 2>&1 &
    echo $! > "$PIDFILE"
    echo "Hey Skynet test lytter i 90 sekunder (pid $(cat "$PIDFILE"))"
    ;;
  start)
    nohup "$0" listen 0 >/dev/null 2>&1 &
    echo $! > "$PIDFILE"
    echo "Hey Skynet lytter kontinuerlig (pid $(cat "$PIDFILE"))"
    ;;
  listen) listen "${2:-0}" ;;
  stop)
    [ -f "$PIDFILE" ] && kill "$(cat "$PIDFILE")" 2>/dev/null || true
    rm -f "$PIDFILE"
    echo "Hey Skynet stoppet"
    ;;
  status)
    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      echo "Hey Skynet lytter (pid $(cat "$PIDFILE"))"
    else
      echo "Hey Skynet lytter ikke"
    fi
    tail -5 "$LOG" 2>/dev/null || true
    ;;
  *) echo "Bruk: $0 [test|start|stop|status]"; exit 1 ;;
esac
