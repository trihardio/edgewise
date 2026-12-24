"""Take the has-a-file trap out. Round 11 downloaded open interest and long/short files for the 100 coins that traded most in the month before (known), plus the month before a coin joined
(not known then). A fact from those files counts here only on days the coin was already a member.
Writes data/facts_clean.npz and data/scores_clean.npz (flow, floww), and prints Flow Book v2 itself with and without the trap."""
import itertools
import json
import os
import sys

os.environ["DEC"] = "1"
sys.dont_write_bytecode = True
from rank import *

ROOT = RS.parents[1]
mem = json.loads((ROOT / "data/cache/binance_vision/perp_members_100.json").read_text(encoding="utf-8"))
names = [k.split(":")[1] for k in keys]
MM = np.zeros((len(days), len(keys)), bool)
ym = days.strftime("%Y-%m").to_numpy()
for m in np.unique(ym):
    s = set(mem[m]) if m in mem else None
    MM[ym == m] = (np.array([n in s for n in names]) & isbin)[None, :] if s else TOP[100][ym == m]
print("months in the member list", min(mem), max(mem), "| members a day", {y: int(MM[days.year == y].sum(1).mean()) for y in range(2021, 2027)}, "| same as the lab's own top 100:", round(float((MM & TOP[100])[days >= "2022"].sum() / TOP[100][days >= "2022"].sum()), 3))
Z = np.load(H / "data/facts.npz")
FILE = ["buy_oi7", "buy_oi28", "oi_chg7", "oi_chg30", "oi_size", "crowd7", "crowd_chg", "top7"]
had = np.isfinite(Z["oi_size"]) & TOP[200]
print("coin-days with a file in the top 200:", int(had.sum()), "of them not yet members:", round(100 * float((had & ~MM).sum() / had.sum()), 1), "%")
np.savez(H / "data/facts_clean.npz", **{k: np.where(MM, Z[k], np.nan) if k in FILE else Z[k] for k in Z.files})

sys.path.insert(0, str(RS / "round19/review_flowbook"))
import rv

col = [keys.index("binance:" + c) for c in rv.cols]
mask = pd.DataFrame(MM[:, col], index=rv.idx, columns=rv.cols)
trend = pd.read_parquet(RS / "round21/vetoes/data/flow_w.parquet") - pd.read_parquet(RS / "round21/vetoes/data/flow_only_w.parquet")
trend = trend.reindex(index=rv.idx, columns=rv.cols).fillna(0)
wt = {40: .5 / 3 + 1 / 9, 80: 1 / 6 + 1 / 9 + 1 / 3, 150: 1 / 9}
OUT = {}
for tag in ("as tested", "clean"):
    if tag == "clean":
        for g in ("flowOI", "crowd"):
            rv.G[g] = [x.where(mask) for x in rv.G[g]]
    tp = {t: rv.groups(rv.uni(t)) for t in (40, 80, 150)}
    num, den, tot, k = 0, 0, 0, 0
    for st_ in rv.SETS:
        sc = {t: sum(g[a].fillna(0) for a in st_).where(g[st_[0]].notna()) for t, g in tp.items()}
        for t, w in wt.items():
            num = num + (sc[t].rank(axis=1, pct=True) - .5).where(rv.uni(t)).fillna(0) * w / len(rv.SETS)
            den = den + rv.uni(t) * w / len(rv.SETS)
        for q in rv.QS:
            d = {t: rv.day(sc[t], q).astype("float32") for t in sc}
            for u in rv.UN.values():
                w = sum(d[t] for t in u) / len(u)
                for hs in rv.HS.values():
                    tot, k = tot + sum(w.rolling(n, min_periods=1).mean() for n in hs) / len(hs), k + 1
    tot = tot / k
    W = tot + trend
    for nm, x in (("Flow Book v2, fixed average", W), ("  with its 15% volatility target", rv.voltarget(W)[0]), ("  flow part alone", tot)):
        print(f"{tag:10s} {nm:36s}", rv.stats(rv.simulate(x).ret["2022":]), flush=True)
    if tag == "clean":
        a = num / den.where(den > 0)
        b = (tot * rv.vol.clip(lower=.01)).where(rv.uni(150))
        for n, x in (("flow", a), ("floww", b)):
            z = np.full((len(days), len(keys)), np.nan, "float32")
            z[:, col] = x.to_numpy("float32")
            OUT[n] = z
        rv.simulate(rv.voltarget(W)[0]).ret["2022":].tz_localize(None).rename("ret").rename_axis("date").to_csv(H / "data/flow_v2_clean.csv")
np.savez(H / "data/scores_clean.npz", **OUT)
