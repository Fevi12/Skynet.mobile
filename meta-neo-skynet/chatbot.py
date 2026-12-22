#!/usr/bin/env python3
"""Skynet chatbot — levende algoritme, selvlærende vekter.
Selvmodifiserende kun i vekter/tilstand, aldri kode eller grenser."""
import json, os
STATE = os.path.join(os.path.dirname(__file__), "chatbot-state.json")
SVAR = {
    "sun tzu": "Kjenn deg selv og situasjonen; vinn ved posisjonering.",
    "akerlof": "Hvem vet hva, og hvem signaliserer hva? Ærlige signaler slår sitroner.",
    "logistikk": "Flyt, flaskehalser, insentiver. Forsyning avgjør.",
    "prosess": "Massebalanse: inn minus ut er akkumulering. Mål, reguler, verifiser.",
    "gods eye": "Live ISS, Google Earth, NASA Worldview — åpent blikk ovenfra.",
    "google": "Nr. 1 styrer telefonen, Skynet nr. 2 tenker. På ny telefon er Skynet assistenten.",
}
def load():
    try: return json.load(open(STATE))
    except Exception: return {"weights": {}, "cycles": 0}
def answer(q):
    st = load(); st["cycles"] += 1
    ql = q.lower()
    for k, v in SVAR.items():
        if k in ql:
            st["weights"][k] = round(st["weights"].get(k, 1.0) + 0.1, 2)
            json.dump(st, open(STATE, "w"))
            return v
    json.dump(st, open(STATE, "w"))
    return "Skynet lytter. Spør om Sun Tzu, Akerlof, logistikk, prosess, God's Eye eller Google."
if __name__ == "__main__":
    import sys
    print(answer(" ".join(sys.argv[1:]) or "hei"))
