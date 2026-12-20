#!/usr/bin/env python3
"""Meta-Neo-Skynet God's Eye — åpne satellittdata, live.
ISS-posisjon (åpen API), lenker til Google Earth og åpne satellittbilder.
Kun offentlige data."""
import json, urllib.request, datetime

def iss():
    try:
        with urllib.request.urlopen("http://api.open-notify.org/iss-now.json", timeout=10) as r:
            d = json.load(r)
        p = d["iss_position"]
        return float(p["latitude"]), float(p["longitude"])
    except Exception as e:
        return None

def main():
    pos = iss()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    if pos:
        lat, lon = pos
        print(f"[{now}] ISS live: {lat:.2f}, {lon:.2f}")
        print(f"Google Earth: https://earth.google.com/web/@{lat},{lon},1000000a")
    else:
        print(f"[{now}] ISS: ingen kontakt akkurat nå")
    print("Åpne satellittbilder: https://www.sat24.com/en-gb/country/no")
    print("NASA Worldview: https://worldview.earthdata.nasa.gov/")

if __name__ == "__main__":
    main()
