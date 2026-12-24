"""Is it the flag or the kind of stock? Each killed holding against stocks of the same day with the same one-year momentum and turnover rank, from the kill to the day the book really sold. Then two fresh looks: LQ45/IDX30 joiners before 2020-08, and the paper ledger's own Jakarta trades."""
import sys, json, pathlib; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from idx_kill import *
Cf = pd.DataFrame(p["Cf"]).to_numpy(float) if "Cf" in p else None; q0 = load("2018-01-01", keep=("Cf", "v20", "O", "tr")); d0, C0, V0 = q0["idx"], q0["Cf"].astype(float), q0["v20"]; O0 = pd.DataFrame(np.where(q0["tr"] & (q0["O"] > 0), q0["O"], np.nan)).ffill().to_numpy(float); rk = lambda x: pd.Series(x).rank(pct=True).to_numpy(); L0 = np.log(O0); cache = {}
def twins(t, j):                                                   # t: last known close
    if t not in cache: ok = V0[t] > 2e8; cache[t] = (rk(np.where(ok, C0[t] / C0[max(0, t - 252)] - 1, np.nan)), rk(np.where(ok, V0[t], np.nan)))
    m, v = cache[t]
    if not np.isfinite(m[j] + v[j]): return []
    for a, b in ((.04, .12), (.08, .2), (.15, .4)):
        w = [i for i in np.flatnonzero((abs(m - m[j]) < a) & (abs(v - v[j]) < b)) if i != j]
        if len(w) >= 8: return w
    return w
def vs(code, a, z):                                                # open a to open z against twins
    j = q0["pos"].get(code); 
    if j is None or a < 1 or z <= a or z >= len(d0): return None
    w = twins(a - 1, j)
    if len(w) < 4: return None
    x = np.expm1(np.clip(L0[z, w] - L0[a, w], -3, 3)); return np.expm1(L0[z, j] - L0[a, j]), np.nanmean(x), np.nanmedian(x)
def rep(l, R, code, yr):
    R = pd.DataFrame(R, columns=["own", "tm", "tmed"]); R["code"], R["y"] = code, yr; x = R.own - R.tm; c = R.code.nunique(); by = x.groupby(R.y).mean() * 100; print(f"{l:26s} n {len(R):3d} stocks {c:3d} own {100 * R.own.mean():+.1f}% twins {100 * R.tm.mean():+.1f}% excess {100 * x.mean():+.1f} (t {x.mean() / x.std() * c ** .5:+.1f}) median excess {100 * (R.own - R.tmed).median():+.1f} | {by.round(1).to_dict()}", flush=True)
for n in ("dirsell", "sellers", "joiners", "has_E", "mission", "dirsell_20", "dirbuy_wrong_way", "leavers", "MSCI_in"):
    f = ME / f"data/kill_{n}.parquet"
    if not f.exists(): continue
    q = pd.read_parquet(f); q["zd"] = days[q.z]; u = q.groupby(["code", "k"]).agg(d=("d", "first"), zd=("zd", lambda s: s.sort_values().iloc[len(s) // 2])).reset_index(); o = [(vs(r_.code, d0.searchsorted(r_.d), d0.searchsorted(r_.zd)), r_.code, r_.d.year) for r_ in u.itertuples()]; o = [x for x in o if x[0]]; rep(n, [x[0] for x in o], [x[1] for x in o], [x[2] for x in o])
print("fixed windows, every flag date, no book needed (next open, 60 sessions):"); FF = F
for kd in ("dirsell", "join", "hasE", "letE", "leave"):
    for h in (20, 60):
        g = FF[(FF.kind == kd) & (FF.d0 >= "2020-07-01")]; o = [(vs(e.code, d0.searchsorted(e.d0, "right"), d0.searchsorted(e.d0, "right") + h), e.code, e.d0.year) for e in g.itertuples()]; o = [x for x in o if x[0]]
        if len(o) > 5: rep(f"{kd} {h}", [x[0] for x in o], [x[1] for x in o], [x[2] for x in o])
J = json.load(open(ME.parents[1] / "round20/idx_links/data/lists18.json")); o = []
for k in ("LQ45", "IDX30"):
    a = sorted((pd.Timestamp(x), set(v)) for x, v in J[k].items() if x < "2020-07-01")
    for (t0, s0), (t1, s1) in zip(a[:-1], a[1:]): o += [(c, t1) for c in s1 - s0]; print(k, t1.date(), "joined", sorted(s1 - s0))
o = sorted(set(o)); eff = [(c, (t + pd.offsets.MonthBegin(1))) for c, t in o]; R_ = [(vs(c, d0.searchsorted(t), d0.searchsorted(t) + 60), c, t.year) for c, t in eff]; R_ = [x for x in R_ if x[0]]
if R_: rep("FRESH joiners 2019-20, 60", [x[0] for x in R_], [x[1] for x in R_], [x[2] for x in R_])
T = json.load(open(ME.parents[3] / "data/portfolio/paper.json"))["trades"]; T = [x for x in T if x.get("market") == "idx"]; print("ledger trades", len(T), sorted(T[0].keys())[:60]); lm = mask(days, cols, SETS["mission"]); rows = []
for x in T:
    c = x["symbol"].split(":")[1]; t = pd.Timestamp(x["opened"], unit="s", tz="UTC").tz_convert("Asia/Jakarta").tz_localize(None).normalize(); i = days.searchsorted(t) - 1; r1 = x.get("r", x.get("r_multiple", x.get("pnl_r")))
    if c in pos and 0 <= i < len(days): rows.append((c, t, bool(lm[i, pos[c]]), r1, x.get("pnl", x.get("net"))))
W = pd.DataFrame(rows, columns=["code", "t", "flag", "r", "pnl"]); print(W.groupby("flag").agg(n=("code", "size"), stocks=("code", "nunique"), r=("r", "mean"), pnl=("pnl", "mean")).to_string()); print(W[W.flag].groupby("code").pnl.sum().round(0).to_dict())
