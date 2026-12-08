#!/data/data/com.termux/files/usr/bin/bash
# One-command SKYNET HIVE setup: safely update code, install private server, import PDF archive.
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ -z "${PREFIX:-}" || "$PREFIX" != /data/data/com.termux/files/usr ]]; then
  echo "STOPP: Åpne Termux på Android og kjør denne filen der."
  exit 2
fi
if [[ ! -d .git || ! -f skynet_core/hive_server.py ]]; then
  echo "STOPP: SKYNET-repoet ble ikke funnet. Kjør fra SKYNET_MOBILE-mappen."
  exit 2
fi

# Never try to stash or update while Git is resolving another operation.
if git rev-parse --verify -q REBASE_HEAD >/dev/null 2>&1 ||
   git rev-parse --verify -q MERGE_HEAD >/dev/null 2>&1 ||
   git rev-parse --verify -q CHERRY_PICK_HEAD >/dev/null 2>&1; then
  echo "STOPP: En Git-rebase, merge eller cherry-pick pågår."
  echo "Fullfør eller løs den operasjonen før HIVE-oppsettet startes."
  echo "Ingen filer er tilbakestilt eller slettet."
  exit 3
fi

CURRENT_BRANCH="$(git branch --show-current)"
if [[ "$CURRENT_BRANCH" != "main" ]]; then
  echo "STOPP: Forventet branch 'main', fant '${CURRENT_BRANCH:-detached HEAD}'."
  echo "Bytt til main etter at eventuell Git-integrering er ferdig."
  exit 3
fi

# Preserve local work before updating. Never reset or clean the repository.
if [[ -n "$(git status --porcelain)" ]]; then
  echo "Lokale endringer funnet. Lagrer dem i Git-stash før oppdatering."
  git stash push --include-untracked -m "SKYNET pre-HIVE setup $(date +%Y%m%d-%H%M%S)"
fi

git fetch origin main
if git merge-base --is-ancestor HEAD origin/main; then
  git merge --ff-only origin/main
elif git merge-base --is-ancestor origin/main HEAD; then
  echo "Lokal main inneholder allerede origin/main; ingen oppdatering nødvendig."
else
  echo "STOPP: Lokal main og GitHub main har divergerende historikk."
  echo "Lokal sikkerhetskopi ligger i Git-stash hvis endringer ble lagret."
  echo "Synkroniser historikken kontrollert før HIVE-oppsettet startes."
  exit 3
fi

if [[ ! -d "$HOME/storage/downloads" ]]; then
  if command -v termux-setup-storage >/dev/null 2>&1; then
    termux-setup-storage
  fi
fi
if [[ ! -d "$HOME/storage/downloads" ]]; then
  echo "STOPP: Gi Termux tilgang til filer når Android spør, og kjør kommandoen på nytt."
  exit 2
fi

ZIP="$HOME/storage/downloads/SKYNET_PDF_LIBRARY_2026-12-08.zip"
if [[ ! -f "$ZIP" ]]; then
  echo "STOPP: Last først ned SKYNET_PDF_LIBRARY_2026-12-08.zip til Android-mappen Nedlastinger."
  exit 2
fi
if ! command -v unzip >/dev/null 2>&1; then
  pkg install -y unzip
fi
unzip -oq "$ZIP" -d "$HOME/storage/downloads"
PDF_DIR="$HOME/storage/downloads/SKYNET_PDF_LIBRARY"
if [[ ! -f "$PDF_DIR/manifest.json" ]]; then
  echo "STOPP: PDF-pakken kunne ikke verifiseres etter utpakking."
  exit 2
fi

bash tools/install_hive_termux.sh
bash tools/import_pdf_folder_termux.sh "$PDF_DIR"

TOKEN="$HOME/.skynet_private/hive_api.token"
if command -v termux-clipboard-set >/dev/null 2>&1 && cat "$TOKEN" | termux-clipboard-set >/dev/null 2>&1; then
  echo "Privat HIVE-token er kopiert til utklippstavlen."
else
  echo
  echo "Kopier denne private nøkkelen inn i HIVE BOT på SKYNET-nettsiden:"
  cat "$TOKEN"
  echo
  echo "Ikke del nøkkelen med andre og ikke lim den inn i GitHub."
fi

echo
echo "============================================"
echo "SKYNET HIVE ER KLAR PÅ DENNE TELEFONEN"
echo "PDF-mappe: $PDF_DIR"
echo "Server: http://127.0.0.1:8766 (kun lokalt)"
echo "Nettside: https://fevi12.github.io/Skynet.mobile/hive-bot.html"
echo "============================================"
