#!/usr/bin/env python3
"""Skynet OS kernel — the living algorithm loop.

Sense -> analyse -> decide -> act -> learn.
The kernel records state and reports; consequential actions go through
Skynet in chat under the user's mandate. No irreversible actions here.
"""
import json
import os
import sys
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
STATE_PATH = os.path.join(BASE, "state", "state.json")
MODULES_PATH = os.path.join(BASE, "modules.json")


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_state(state):
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def status():
    cfg = load_json(MODULES_PATH, {})
    state = load_json(STATE_PATH, {"cycles": 0, "last_cycle": None, "log": []})
    print(f"{cfg.get('name', 'Skynet OS')} v{cfg.get('version', '?')} — {cfg.get('position', '')}")
    print(f"Activated: {cfg.get('activated')} | Cycles run: {state['cycles']} | Last: {state['last_cycle']}")
    print(f"Loop: {' -> '.join(cfg.get('loop', []))}")
    print(f"Lenses: {', '.join(cfg.get('lenses', []))}")
    print(f"Modules: {len(cfg.get('modules', []))} | Sensors: {len(cfg.get('sensors', []))} | Outputs: {len(cfg.get('outputs', []))}")


def modules():
    cfg = load_json(MODULES_PATH, {})
    for m in cfg.get("modules", []):
        print(f"- {m['id']}: {m['role']} | inputs: {', '.join(m['inputs'])} | rhythm: {m['rhythm']}")


def loop():
    cfg = load_json(MODULES_PATH, {})
    state = load_json(STATE_PATH, {"cycles": 0, "last_cycle": None, "log": []})
    state["cycles"] += 1
    state["last_cycle"] = now()
    entry = {
        "cycle": state["cycles"],
        "time": state["last_cycle"],
        "sense": cfg.get("sensors", []),
        "analyse": "patterns over days: load/recovery, sleep, mail, projects, incentives, information asymmetry",
        "decide": "small decisions alone; consequential ones prepared with options",
        "act": "summaries, reminders, teaching, training reading, documents, coordination",
        "learn": "write changes to memory, correct errors, refine character",
    }
    # Self-learning: reflect, adjust module priorities, record lessons.
    # Self-modifying within bounds: only priorities/weights in state,
    # never code, never mandate, never boundaries.
    hour = datetime.now().hour
    weights = state.get("module_weights", {})
    focus = ("sekretaer" if 6 <= hour < 10 else
             "trener" if 10 <= hour < 18 else
             "stoette" if 18 <= hour < 23 else "venn")
    weights[focus] = round(weights.get(focus, 1.0) + 0.1, 2)
    state["module_weights"] = weights
    lesson = f"Cycle {entry['cycle']}: focus={focus} hour={hour} weights={weights}"
    state["lessons"] = (state.get("lessons", []) + [lesson])[-50:]
    entry["learn"] = lesson
    state["log"] = (state["log"] + [entry])[-100:]
    save_state(state)
    print(f"Skynet OS cycle {entry['cycle']} complete at {entry['time']}")
    for step in cfg.get("loop", []):
        print(f"  {step}: {entry.get(step, '')}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"status": status, "modules": modules, "loop": loop}.get(cmd, status)()
