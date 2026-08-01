"""
zz_diag_shakemap_vintage.py
---------------------------
Is a ShakeMap MMI from 1992 the same measurement as one from 2023?

The pipeline is about to consume ShakeMaps back to 1990 in order to fix
first-exposure cohort assignment. Before trusting them, establish whether the
product is comparable across eras. Three things decide that:

  1. WHEN it was generated. If a 1992 event's ShakeMap was processed in 2010,
     it is a retroactive reconstruction (the ShakeMap Atlas), not a contemporary
     instrumental product. Retroactive is not automatically worse — a uniform
     modern method applied to all old events is arguably MORE comparable than a
     series of contemporaneous versions — but it must be known, not assumed.
  2. WHICH code version produced it. ShakeMap v3 and v4 differ in the ground
     motion models they use.
  3. HOW MUCH observed data constrains it. A map built from many seismic
     stations is an interpolation of measurements; one with none is a pure
     prediction from magnitude, location and an attenuation model, which is
     close to the IPE this project already validated and rejected as treatment.

Queries the public ComCat API read-only for a sample spread across eras.
"""
import json
import time
import urllib.request
from collections import defaultdict

BBOX = ("&minlatitude=-15&maxlatitude=10&minlongitude=90&maxlongitude=145")
ERAS = [(1990, 1995), (1995, 2000), (2000, 2005), (2005, 2010),
        (2010, 2015), (2015, 2020), (2020, 2025)]
PER_ERA = 4
RATE = 0.5


def get(url):
    for _ in range(4):
        try:
            return json.load(urllib.request.urlopen(url, timeout=40))
        except Exception:
            time.sleep(2.0)
    return None


print(f"{'era':11s} {'event':14s} {'M':>4s}  {'processed':12s} {'lag_yr':>6s} "
      f"{'ver':>4s} {'stn':>5s} {'dyfi':>5s}  src")
print("-" * 88)
summary = defaultdict(lambda: {"n": 0, "retro": 0, "stn0": 0, "lags": []})

for a, b in ERAS:
    q = ("https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson"
         f"&starttime={a}-01-01&endtime={b}-01-01{BBOX}"
         "&minmagnitude=6.5&producttype=shakemap&orderby=magnitude&limit=40")
    d = get(q)
    if not d:
        print(f"{a}-{b}: query failed")
        continue
    feats = d.get("features", [])[:PER_ERA]
    for f in feats:
        eid = f["id"]
        det = get(f"https://earthquake.usgs.gov/fdsnws/event/1/query?"
                  f"eventid={eid}&format=geojson")
        time.sleep(RATE)
        if not det:
            continue
        pr = det["properties"]
        sms = pr["products"].get("shakemap", [])
        if not sms:
            continue
        sm = max(sms, key=lambda p: len(p.get("contents", {})))
        p = sm.get("properties", {})
        ts = sm.get("updateTime")
        ev_ms = pr.get("time")
        proc = "?"
        lag = float("nan")
        if ts:
            proc = time.strftime("%Y-%m-%d", time.gmtime(ts / 1000))
            if ev_ms:
                lag = (ts - ev_ms) / (1000 * 86400 * 365.25)
        ver = p.get("version", p.get("map-version", "?"))
        stn = p.get("seismic-stations", p.get("num-stations", "?"))
        dyfi = p.get("dyfi-stations", p.get("num-responses", "?"))
        src = sm.get("source", "?")
        mag = pr.get("mag")
        print(f"{a}-{b:<6d} {eid:14s} {mag:4.1f}  {proc:12s} {lag:6.1f} "
              f"{str(ver):>4s} {str(stn):>5s} {str(dyfi):>5s}  {src}")
        k = f"{a}-{b}"
        summary[k]["n"] += 1
        if lag == lag and lag > 1.0:
            summary[k]["retro"] += 1
        if str(stn) in ("0", "?", "None"):
            summary[k]["stn0"] += 1
        if lag == lag:
            summary[k]["lags"].append(lag)

print("\n" + "=" * 88)
print("SUMMARY  (retro = ShakeMap generated >1 year after the event)")
print(f"{'era':12s} {'n':>3s} {'retro':>6s} {'no stations':>12s} {'median lag yr':>14s}")
for k, v in summary.items():
    med = sorted(v["lags"])[len(v["lags"]) // 2] if v["lags"] else float("nan")
    print(f"{k:12s} {v['n']:3d} {v['retro']:6d} {v['stn0']:12d} {med:14.1f}")
print("\nREADING: a high 'retro' count in the early eras means those maps are")
print("Atlas-style reconstructions. Uniform reconstruction is defensible for")
print("deciding WHETHER a village was ever strongly shaken; it is weaker for")
print("comparing intensity levels across eras.")
