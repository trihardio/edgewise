"""Live feed: company facts of data.sec.gov -> rows of the same shape as the statement source (one row per filing x period), for filings since SINCE.
usage: live_facts.py <min $m> <max $m>  -> data/live/<cik>.parquet, then data/wide/live.parquet is built by live_join.py"""
from lib import *
import ast, gzip, json, time; sys.path.insert(0, str(ME.parent)); from net import get
SINCE = "2026-07-01"; OUT = D / "live"; OUT.mkdir(exist_ok=True)
def concept_map():
    """name -> tags in priority order; the downloaded recipe is parsed, never run"""
    o = {}
    for n in ast.walk(ast.parse((D / "recipe/recipe__concepts.py.txt").read_text())):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "Concept": a = n.args; o[a[0].value] = [x.value for x in a[4].elts]
    return o
CM = concept_map(); T2C = {}
for c_, ts in CM.items():
    for r_, t_ in enumerate(ts): T2C.setdefault(t_, []).append((c_, r_))
def rows(d, since=SINCE):
    best = {}
    for ns in ("us-gaap", "dei"):
        for tag, v in d.get("facts", {}).get(ns, {}).items():
            for c_, r_ in T2C.get(tag, ()):
                for u, xs in v["units"].items():
                    if u not in ("USD", "shares", "USD/shares"): continue
                    for x in xs:
                        if x["filed"] < since or not str(x.get("form", "")).startswith(("10-K", "10-Q")): continue
                        e_ = np.datetime64(x["end"]); pe = ((e_ + 15).astype("datetime64[M]")).astype("datetime64[D]") - 1          # nearest month end, as in the SEC data sets
                        q = int(round((e_ - np.datetime64(x["start"])).astype(int) / 91.3)) if "start" in x else 0; k = (x["accn"], str(pe), q, c_)
                        if q <= 4 and (k not in best or r_ < best[k][0]): best[k] = (r_, float(x["val"]), x["form"], x["filed"])
    o = {}
    for (ac, pe, q, c_), (r_, v, fo, fi) in best.items(): o.setdefault((ac, pe, q), dict(accession_number=ac, period_end=pe, quarters=q, form=fo, filed_date=fi))[c_] = v
    return list(o.values())
if __name__ == "__main__":
    lo, hi = float(sys.argv[1]) * 1e6, float(sys.argv[2]) * 1e6; m = np.array(arr("MC")[int(np.searchsorted(days, np.datetime64("2026-09-28"))):]); js = np.flatnonzero(((m >= lo) & (m < hi)).any(0));          # in the band on any day of the season, dead or alive now
    t0 = time.time(); by = 0; bad = 0
    for n, j in enumerate(js):
        f = OUT / f"{ciks[j]}.parquet"
        if f.exists(): continue
        try: raw = get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{ciks[j]}.json", headers={"Accept-Encoding": "gzip"}, tries=3)
        except Exception as e_:
            if "404" in repr(e_): pd.DataFrame({"cik": []}).to_parquet(f); continue
            bad += 1; print("bad", ciks[j], repr(e_)[:80], flush=True)
            if bad > 30: break
            continue
        by += len(raw); r = rows(json.loads(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)); x = pd.DataFrame(r); x["cik"] = str(ciks[j]); x.to_parquet(f.with_suffix(".tmp")); f.with_suffix(".tmp").rename(f); time.sleep(.12)
        if n % 50 == 0: print(n, len(js), f"{by / 1e6:.0f} MB", round(time.time() - t0), "s", flush=True)
    print("done", len(js), f"{by / 1e6:.0f} MB")
