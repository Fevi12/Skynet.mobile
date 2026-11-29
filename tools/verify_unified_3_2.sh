#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "Not inside a Git repository"; exit 1; }
cd "$ROOT"
echo "=== SKYNET 3.2 FILE CHECK ==="
for f in docs/SKYNET_UNIFIED_3_2.md docs/GOOGLE_ASSISTANT_INTEGRATION.md docs/DEVICE_NEXUS_SECURITY.md skynet_core/module_registry.json skynet_core/module_registry.py app/src/main/java/no/skynet/mobile/GoogleAssistantBridge.java; do
  test -s "$f" || { echo "MISSING: $f"; exit 1; }
  echo "OK: $f"
done
python - <<'PY'
from skynet_core.module_registry import load_registry
data = load_registry()
print("Registry OK:", len(data["modules"]), "modules")
PY
python -m py_compile skynet_core/module_registry.py
grep -q 'GoogleAssistantBridge.openSystemAssistant(this)' app/src/main/java/no/skynet/mobile/MainActivity.java
echo "OK: Synlig Google Assistant-knapp i MainActivity"
echo "=== CHECK COMPLETE ==="
