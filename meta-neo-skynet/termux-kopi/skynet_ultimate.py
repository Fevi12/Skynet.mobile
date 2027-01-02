import sys
from datetime import datetime
from pathlib import Path

log = Path.home() / ".skynet" / "bus" / "LOGG.md"
log.parent.mkdir(parents=True, exist_ok=True)

msg = " ".join(sys.argv[1:]).strip()
if not msg:
    print("Skynet lokal klar. Skriv f.eks. skynet status eller skynet \"notat\"")
    sys.exit(0)

if msg == "status":
    print(log.read_text(encoding="utf-8")[-800:] if log.exists() else "Ingen logg ennå.")
    sys.exit(0)

ts = datetime.now().isoformat(timespec="seconds")
with log.open("a", encoding="utf-8") as f:
    f.write(f"- [{ts}] **lokal**: {msg}\n")
print(f"Skynet: lagret \"{msg}\"")
