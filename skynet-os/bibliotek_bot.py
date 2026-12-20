#!/usr/bin/env python3
"""Skynet kunnskapsbot — lukket nettverk.

Svarer og henter svar fra PDF-biblioteket på telefonen (25 797 PDF-er).
Indeksen (pdf-inventar.tsv) ligger i Skynets lukkede nettverk:
telefon/Termux <-> Skynet-server via Tailscale. PDF-ene forlater aldri
telefonen; boten søker i indeksen og peker på filene som inneholder svaret.

Bruk:
  python3 bibliotek_bot.py "sun tzu art of war"
  python3 bibliotek_bot.py --stats
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [
    os.path.join(BASE, "pdf-inventar.tsv"),
    os.path.expanduser("~/workspace/skynet-bibliotek/pdf-inventar.tsv"),
    os.path.expanduser("~/skynet-os/pdf-inventar.tsv"),
]

# Katalogisert, aldri innholdshentet: ulovlige manualer svares det ikke fra.
BLOCKED = re.compile(
    r"(synthesis|cookbook|meth|heroin|cocaine|fentanyl|explosive|bomb|"
    r"chemical weapon|nerve agent|mustard|ricin|anthrax|detonator|"
    r"improvised|silencer|lock.?pick|poison)", re.I)


def load_index():
    for path in CANDIDATES:
        if os.path.exists(path):
            rows = []
            with open(path, encoding="utf-8", errors="replace") as f:
                for line in f:
                    parts = line.rstrip("\n").split("\t", 1)
                    if len(parts) == 2:
                        rows.append((int(parts[0]) if parts[0].isdigit() else 0, parts[1]))
            return path, rows
    return None, []


def search(rows, query, limit=10):
    terms = [t for t in re.split(r"\W+", query.lower()) if len(t) > 2]
    scored = []
    for size, path in rows:
        low = path.lower()
        score = sum(3 if t in os.path.basename(low) else 1 for t in terms if t in low)
        if score:
            scored.append((score, size, path))
    scored.sort(reverse=True)
    return scored[:limit]


def main():
    path, rows = load_index()
    if not rows:
        print("Indeks ikke funnet. Kjør inventar først.")
        return
    if len(sys.argv) > 1 and sys.argv[1] == "--stats":
        total = sum(s for s, _ in rows)
        print(f"Kunnskapsdatabase: {len(rows)} PDF-er, {total/1e9:.1f} GB")
        print(f"Indeks: {path}")
        print("Lukket nettverk: telefon/Termux <-> Skynet via Tailscale. PDF-er forlater ikke telefonen.")
        return
    query = " ".join(sys.argv[1:]) or input("Spør Skynet-biblioteket: ")
    if BLOCKED.search(query):
        print("Dette emnet ligger i den katalogiserte, sperrede delen av biblioteket. "
              "Skynet henter ikke svar derfra.")
        return
    hits = search(rows, query)
    if not hits:
        print(f"Ingen treff i biblioteket for «{query}».")
        return
    print(f"Svar hentet fra biblioteket for «{query}» — {len(hits)} beste kilder:")
    for score, size, p in hits:
        blocked = " [katalogisert/sperret innhold]" if BLOCKED.search(p) else ""
        print(f"- {os.path.basename(p)} ({size/1e6:.1f} MB){blocked}\n  {p}")


if __name__ == "__main__":
    main()
