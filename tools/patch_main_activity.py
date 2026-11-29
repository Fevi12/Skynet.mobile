#!/usr/bin/env python3
"""Idempotently add a visible system-assistant launch button to MainActivity."""
from pathlib import Path
import shutil
import time

target = Path("app/src/main/java/no/skynet/mobile/MainActivity.java")
if not target.is_file():
    raise SystemExit(f"STOPP: Mangler {target}")
text = target.read_text(encoding="utf-8")
button = '    root.addView(btn("🗣  Åpne systemassistent (Hey Google)",()->{boolean ok=GoogleAssistantBridge.openSystemAssistant(this);audit("assistant_launch:"+ok);if(!ok)reply("Fant ingen tilgjengelig systemassistent.");}));\n'
if "GoogleAssistantBridge.openSystemAssistant(this)" in text:
    print("Assistant-knappen finnes allerede.")
elif 'root.addView(btn("🎙  Stemmesøk",this::listen));' in text:
    backup = target.with_name(target.name + ".before-skynet-3.2-" + time.strftime("%Y%m%d-%H%M%S"))
    shutil.copy2(target, backup)
    anchor = '    root.addView(btn("🎙  Stemmesøk",this::listen));\n'
    target.write_text(text.replace(anchor, anchor + button, 1), encoding="utf-8")
    print(f"Assistant-knapp lagt til. Backup: {backup}")
else:
    raise SystemExit("STOPP: Fant ikke forventet stemmesøk-knapp. MainActivity ble ikke endret.")
