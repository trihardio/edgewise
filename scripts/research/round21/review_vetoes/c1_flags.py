"""Reviewer's own coin flags from raw files: OKX loan rates and DefiLlama schedules. Written before the lab's code was opened. One row a UTC day D, known at 24:00 of D."""
import glob, json, re
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RS = H.parents[1]; ROOT = RS.parents[1]
Z = np.load(RS / "round20/review_insider_crypto/data/panel.npz", allow_pickle=True)
C = [str(c) for c in Z["coins"]]; days = pd.date_range("2022-10-01", "2026-12-23")
bare = lambda s: re.sub(r"^(1000000|100000|10000|1000|1M)(?=[A-Z])", "", s.removesuffix("USDT"))
by = {}
for c in C: by.setdefault(bare(c), []).append(c)
# --- borrow
B = {}
for p in glob.glob(str(RS / "round20/carry/data/borrow/*.parquet")):
    s = pd.read_parquet(p).lend; s.index = s.index.tz_localize(None)
    m = s.groupby(s.index.floor("D")).mean()
    for c in by.get(Path(p).stem, []): B[c] = m
B = pd.DataFrame(B).reindex(index=days, columns=C)
# --- unlocks
G = {x["id"]: x["symbol"].upper() for x in json.load(open(RS / "round19/review_shorts/data/gecko_list.json"))}
nz = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())
ad = {}
for l in open(RS / "round19/shorts/data/adapters.csv"):
    t, p = l.strip().split(",", 1); n = nz(Path(p).stem); ad[n] = min(int(t), ad.get(n, 1 << 60))
S, pub, miss = {}, {}, 0
for p in sorted(glob.glob(str(ROOT / "data/cache/defillama_emissions/*.json"))):
    e = json.load(open(p)); e = e[0] if isinstance(e, list) and e else e
    if not isinstance(e, dict): continue
    ks = by.get(G.get(e.get("gecko_id")) or "", [])
    ser = [pd.Series({int(r["timestamp"]) // 86400: float(r["unlocked"]) for r in q["data"]}) for q in (e.get("documentedData") or {}).get("data", []) if q["data"]]
    if not ks or not ser or ks[0] in S: continue
    t = min([ad[k] for k in (nz(Path(p).stem), nz(e.get("name")), nz(e.get("gecko_id"))) if k in ad] or [0])
    if not t: miss += 1; continue
    s = pd.concat(ser, axis=1).sort_index(); s = s.reindex(range(int(s.index[0]), int(s.index[-1]) + 1)).ffill().fillna(0).sum(axis=1)
    s.index = pd.to_datetime(s.index.to_numpy() * 86400, unit="s")
    for k in ks: S[k] = s; pub[k] = pd.Timestamp(t, unit="s").floor("D") + pd.Timedelta(days=1)
def ahead(h):
    o = {}
    for k, s in S.items():
        a = s.reindex(days); b = s.reindex(days + pd.Timedelta(days=h)).ffill().to_numpy()
        o[k] = pd.Series(np.where(a > 0, b / a.where(a > 0) - 1, np.nan), days)
    return pd.DataFrame(o).reindex(columns=C)
known = pd.DataFrame({k: days >= pub[k] for k in S}, index=days).reindex(columns=C).fillna(False).astype(bool)
pd.to_pickle(dict(B=B, A30=ahead(30), A60=ahead(60), known=known), H / "data/flags.pkl")
print("borrow coins", int(B.notna().any().sum()), "coin-days", int(B.notna().sum().sum()), "over 100%", int((B > 1).sum().sum()), "by year", (B > 1).sum(axis=1).groupby(days.year).sum().to_dict())
u = (ahead(30) > .05) & known
print("unlock coins", len(S), "no adapter date", miss, "flag days by year", u.sum(axis=1).groupby(days.year).sum().to_dict(), "coins flagged", int(u.any().sum()))
