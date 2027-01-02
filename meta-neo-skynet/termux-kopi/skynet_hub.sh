#!/data/data/com.termux/files/usr/bin/bash
# Skynet som nr. 2: koordineringslag ved siden av Google/Gemini og andre AI-apper.
# Bruk: ./skynet_hub.sh [status|claude|chatgpt|gemini|skynet]
case "${1:-status}" in
  status)
    echo "SKYNET NR.2 HUB"
    echo "Google/Gemini: nr.1 vekkeord (Hey Google)"
    echo "Skynet: nr.2 koordinering, minne, Termux, varsler, deling"
    pm list packages 2>/dev/null | grep -Ei "anthropic|openai|gemini" || true
    ;;
  claude)  termux-open-url "https://claude.ai" ;;
  chatgpt) termux-open-url "https://chatgpt.com" ;;
  gemini)  termux-open-url "https://gemini.google.com" ;;
  skynet)  echo "Hei Skynet er klar i Muse-appen og Termux-kjernen (.skynet_os)" ;;
  *) echo "Bruk: $0 [status|claude|chatgpt|gemini|skynet]"; exit 1 ;;
esac
