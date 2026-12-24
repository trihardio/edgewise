"""One request at a time: CFTC trader report for the equity indexes, npm download counts, FINRA short volume of every Wednesday."""
import json, time, urllib.parse, urllib.request, urllib.error, pandas as pd, sys
from pathlib import Path
from pk import PK
D = Path(__file__).parent / "data"
def g(u, n=6):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return None
            time.sleep(10 * 2 ** i)
        except OSError: time.sleep(5 * 2 ** i)
def cftc():
    f = D / "tff.parquet"
    if f.exists(): return
    r = []
    for off in range(0, 200000, 5000):
        q = urllib.parse.urlencode({"$limit": 5000, "$offset": off, "$order": "id", "$where": "commodity_subgroup_name='STOCK INDICES'"})
        x = json.loads(g("https://publicreporting.cftc.gov/resource/gpe5-46if.json?" + q)); r += x; time.sleep(1.2)
        if len(x) < 5000: break
    pd.DataFrame(r).to_parquet(f); print("tff", len(r), flush=True)
def npm():
    (D / "npm").mkdir(exist_ok=True); w = [(f"{y}-01-01", f"{y+1}-06-30") if k == 0 else (f"{y+1}-07-01", f"{y+2}-12-31") for y in range(2015, 2027, 3) for k in (0, 1)]
    for t, s in PK.items():
        for p in s.split():
            f = D / "npm" / (p.replace("/", "~") + ".json")
            if f.exists(): continue
            r = {}
            for a, b in w:
                if a > "2026-12-20": continue
                x = g(f"https://api.npmjs.org/downloads/range/{a}:{min(b, '2026-12-22')}/{p}"); time.sleep(1)
                if x: r.update({i["day"]: i["downloads"] for i in json.loads(x).get("downloads", [])})
            f.write_text(json.dumps({"t": t, "p": p, "d": r})); print(p, len(r), sum(v > 0 for v in r.values()), flush=True)
def si():
    """short interest of every listed share, twice a month; the file is named by its settlement day (15th or month end, or a business day before)"""
    (D / "si").mkdir(exist_ok=True)
    for m in pd.date_range("2017-06-01", "2026-12-01", freq="MS")[::-1]:
        for last in (m + pd.offsets.MonthEnd(0), m + pd.Timedelta(days=14)):
            if last > pd.Timestamp("2026-12-01"): continue
            for back in range(5):
                d = last - pd.Timedelta(days=back)
                if d.weekday() > 4: continue
                f = D / "si" / f"{d:%Y%m%d}.csv"
                if f.exists(): break
                x = g(f"https://cdn.finra.org/equity/otcmarket/biweekly/shrt{d:%Y%m%d}.csv", 4); time.sleep(.5)
                if x: f.write_bytes(x); break
    print("si", len(list((D / "si").glob("*.csv"))), flush=True)
def finra(days):
    (D / "sv").mkdir(exist_ok=True)
    for d in days:
        f = D / "sv" / f"{d:%Y%m%d}.txt"
        if f.exists(): continue
        x = g(f"https://cdn.finra.org/equity/regsho/daily/FNSQshvol{d:%Y%m%d}.txt", 4); time.sleep(.3)
        f.write_bytes(x or b"")
if __name__ == "__main__":
    cftc(); si(); npm(); w = pd.date_range("2009-09-02", "2026-12-22", freq="W-WED" if len(sys.argv) < 2 else "B"); finra(w[::-1]); print("finra done", len(list((D / "sv").glob("*.txt"))), flush=True)
