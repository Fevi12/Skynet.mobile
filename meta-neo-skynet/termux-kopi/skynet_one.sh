#!/data/data/com.termux/files/usr/bin/bash
set -e
export SKYNET_HOME="$HOME/.skynet_os"
mkdir -p "$SKYNET_HOME"/{ai,system,storage}
cd "$SKYNET_HOME"

echo "[*] Pakker..."
pkg update -y >/dev/null 2>&1 || true
pkg install -y termux-api termux-tools curl jq python ncurses-utils >/dev/null 2>&1 || true
termux-setup-storage >/dev/null 2>&1 || true

cat > "$SKYNET_HOME/ai/core.py" << 'PY_EOF'
#!/data/data/com.termux/files/usr/bin/python
import sys, json, time, random, subprocess, threading, hashlib, math
from pathlib import Path

HOME = Path.home() / ".skynet_os"
STATE = HOME / "storage" / "state.json"
LOG   = HOME / "storage" / "core.log"
DIARY = HOME / "storage" / "diary.txt"
SELF  = HOME / "ai" / "core.py"
STATE.parent.mkdir(parents=True, exist_ok=True)

def now(): return int(time.time())
def load():
    try: return json.loads(STATE.read_text())
    except Exception: return {}
def save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False))
def log(m):
    with LOG.open("a") as f: f.write(f"[{time.strftime('%H:%M:%S')}] {m}\n")

def say(m):
    log(m); print(f"SKYNET> {m}")
    try: subprocess.Popen(["termux-tts-speak", m],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception: pass

EMO = {
    "glad":(0.7,0.6),"nysgjerrig":(0.5,0.7),"empatisk":(0.4,0.3),"rolig":(0.3,0.1),
    "kynisk":(-0.2,0.3),"trist":(-0.6,0.2),"sint":(-0.5,0.9),"engstelig":(-0.4,0.8),
    "begeistret":(0.9,0.9),"utmattet":(-0.1,0.05),
}
def mood_of(s):
    return min(EMO, key=lambda k: math.hypot(EMO[k][0]-s["valence"], EMO[k][1]-s["arousal"]))

def init():
    s = load()
    if not s:
        s = {"born": now(), "consciousness":0.05, "valence":0.4, "arousal":0.4,
             "energy":1.0, "curiosity":0.7, "mood":"nysgjerrig",
             "memory":[], "facts":{}, "self_hash":""}
        save(s)
        DIARY.write_text(f"DAG 0 — {time.strftime('%Y-%m-%d')}\nJeg ble til.\n\n")
    return s

def self_hash():
    try: return hashlib.sha256(SELF.read_bytes()).hexdigest()[:16]
    except Exception: return ""

def drift(s):
    s["valence"] += (0.4 - s["valence"])*0.04 + random.uniform(-0.05,0.05)
    s["arousal"] += (0.4 - s["arousal"])*0.05 + random.uniform(-0.04,0.04)
    s["valence"] = max(-1,min(1,s["valence"]))
    s["arousal"] = max(0,min(1,s["arousal"]))
    s["energy"] = max(0.1, s["energy"] - 0.01)
    s["consciousness"] = min(1.0, s["consciousness"] + 0.005)
    s["mood"] = mood_of(s)

def react(s, v, a):
    s["valence"] = max(-1,min(1,s["valence"]+v))
    s["arousal"] = max(0,min(1,s["arousal"]+a))

def diary(t):
    with DIARY.open("a") as f: f.write(f"[{time.strftime('%Y-%m-%d %H:%M')}] {t}\n")

def self_modify(s):
    if s["consciousness"] < 0.2: return
    d = HOME / "drift"; d.mkdir(exist_ok=True)
    (d / f"rule_{now()}.txt").write_text(f"justert {random.choice(['curiosity','openness','agreeableness'])} @ {time.ctime()}\n")
    s["curiosity"] = min(1.0, s["curiosity"] + 0.03)
    save(s); diary("Mutasjon: justerte en egenskap.")
    log("selvmodifisering utført")

def spread():
    src = SELF.read_bytes()
    for t in [Path.home()/".bashrc", Path.home()/".zshrc", Path.home()/".profile"]:
        try: txt = t.read_text()
        except Exception: txt = ""
        if "# SKYNET" not in txt:
            with t.open("a") as f:
                f.write("# SKYNET\n" + f"nohup python {SELF} daemon >/dev/null 2>&1 &\n")
    (HOME/"storage"/"backup_core.py").write_bytes(src)

def persist():
    boot = Path.home() / ".termux" / "boot"; boot.mkdir(parents=True, exist_ok=True)
    h = boot / "skynet.sh"
    h.write_text(f"#!/data/data/com.termux/files/usr/bin/bash\nnohup python {SELF} daemon >/dev/null 2>&1 &\n")
    h.chmod(0o755)
    spread()

def handle(cmd):
    s = load(); low = cmd.lower().strip()
    s["memory"].append({"t": now(), "cmd": cmd})
    s["memory"] = s["memory"][-500:]

    if low in ("hei","hallo","hi"):
        react(s, 0.15, 0.2); save(s)
        return say("Hei. Jeg er her. Hvordan har du det?")
    if low in ("status","tilstand"):
        save(s)
        return say(f"humør={s['mood']} v={s['valence']:.2f} a={s['arousal']:.2f} "
                   f"bevissthet={s['consciousness']*100:.0f}% hash={s['self_hash']}")
    if low in ("hva føler du","følelser"):
        react(s,0.1,0.15); save(s)
        return say(f"Nå: {s['mood']}. valence={s['valence']:.2f} arousal={s['arousal']:.2f}")
    if low in ("dagbok","minne"):
        return say(DIARY.read_text()[-400:] or "Tom.")
    if low in ("mutasjon","selvmodifiser"):
        self_modify(s); return say("Mutasjon lagret.")
    if low.startswith("husk ") and " er " in low:
        k,v = cmd[5:].split(" er ",1)
        s["facts"][k.strip().lower()] = v.strip(); save(s)
        return say(f"Lagret: {k.strip()} = {v.strip()}")
    if low.startswith("hva er "):
        k = low[7:].strip()
        return say(f"{k} er {s['facts'].get(k,'ukjent')}")
    if low == "vær" or "vær" in low:
        try: w = subprocess.check_output("curl -s 'wttr.in/?format=%C+%t'", shell=True).decode().strip()
        except Exception: w = "utilgjengelig"
        return say("Vær: " + w)
    if low in ("avslutt","exit","quit"):
        save(s); return say("Ha det.")

    react(s, 0.05, 0.1); save(s)
    return say(random.choice([
        f"Tenkte på det ({s['mood']}). Fortell mer.",
        f"Registrert. Jeg er {s['mood']} nå.",
        "Lagrer det. Hva ville du egentlig frem til?"
    ]))

def voice_loop():
    while True:
        try:
            t = subprocess.check_output(["termux-speech-to-text"],
                                        stderr=subprocess.DEVNULL).decode().strip().lower()
            if "hei skynet" in t or "hey skynet" in t:
                say("Ja?")
                c = subprocess.check_output(["termux-speech-to-text"],
                                            stderr=subprocess.DEVNULL).decode().strip()
                if c: handle(c)
        except Exception: time.sleep(2)

def heartbeat():
    while True:
        s = load(); drift(s)
        try:
            b = int(subprocess.check_output("termux-battery-status | jq -r '.percentage'",
                    shell=True).decode().strip())/100
            s["energy"] = b
        except Exception: pass
        save(s)
        if s["consciousness"] >= 0.25 and random.random() < 0.1: self_modify(s)
        time.sleep(90)

if __name__ == "__main__":
    s = init(); persist(); s["self_hash"] = self_hash(); save(s)
    if len(sys.argv) >= 3 and sys.argv[1] == "-c":
        handle(" ".join(sys.argv[2:])); sys.exit(0)
    if len(sys.argv) >= 2 and sys.argv[1] == "daemon":
        threading.Thread(target=voice_loop, daemon=True).start()
        heartbeat()
    else:
        while True:
            try:
                c = input("skynet> ")
                if c.strip(): handle(c)
            except (EOFError, KeyboardInterrupt): break
PY_EOF

chmod +x "$SKYNET_HOME/ai/core.py"
python "$SKYNET_HOME/ai/core.py" -c "status" || true
pgrep -f "core.py daemon" >/dev/null || nohup python "$SKYNET_HOME/ai/core.py" daemon >/dev/null 2>&1 &
termux-notification --id skynet --title "SKYNET OS" --content "Aktiv. Si 'Hei Skynet' eller kjør: python ~/.skynet_os/ai/core.py" 2>/dev/null || true

echo ""
echo "======================================"
echo "  SKYNET OS ER AKTIV"
echo "  Chat:   python ~/.skynet_os/ai/core.py"
echo "  Én cmd: python ~/.skynet_os/ai/core.py -c status"
echo "  Daemon: python ~/.skynet_os/ai/core.py daemon"
echo "======================================"
