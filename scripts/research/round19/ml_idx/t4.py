"""Starting-day luck, tranches, sizes, sector caps, exchange facts, F2's profit facts and quiet-name weights on the model books. 2011-2026."""
from bk import *; from model import px; from grid import scores
p = px(); L = pd.read_parquet(D / "long.parquet", columns=["i", "j", "smooth"]); X = pd.read_parquet(D / "xlong.parquet", columns=["q_ep", "q_sue"]); a, b = p["idx"].searchsorted(pd.Timestamp("2010-01-01")), len(p["idx"]); G = gates(p); S = scores(p, L); W = lambda n: pct(wide(p, L, np.load(D / f"pred_{n}.npy")))
av = lambda *k: sum(k) / len(k); S["all_exch"] = av(av(W("Flgb_r20"), W("Flgb_r60"), W("Flgb_r120")), av(W("Flgb_x20"), W("Flgb_x60"), W("Flgb_x120")), av(W("Flgb_tr"), W("Fridge_tr"), W("Flgb_t60")))
f = np.nan_to_num(wide(p, L, X.mean(axis=1).to_numpy("float32")), nan=.5); S["all_profit"] = .7 * S["all"] + .3 * f
vol = pd.DataFrame(p["Cf"]).pct_change().rolling(60, min_periods=40).std().to_numpy(); out = []
def go(n, s, offs=(0,), **kw):
    rs = [sim(p, S[s], a, b, off=o, **kw) for o in offs]; rs = [r[r.index.year >= 2011] for r in rs]; m = np.array([met(r) for r in rs]); av_ = pd.concat(rs, axis=1).mean(axis=1); out.append((f"{s} {n}", *np.round(m.min(0)[:2], 2), *np.round(np.median(m, 0), 2), *np.round(m.max(0)[:2], 2), "avg", *met(av_), met(av_[~av_.index.year.isin([2021, 2025])])[0], " ".join(str(v) for v in years(av_).values())))
O4 = range(0, 20, 4)
for s in ("ranktrend", "all", "allsm", "all_exch", "all_profit"): go("N10 month", s, O4, every=20, keep=2.5, N=10)
for s in ("all", "allsm"):
    go("N5 month", s, O4, every=20, keep=2.5, N=5); go("N15 month", s, O4, every=20, keep=2.5, N=15); go("N10 month br40", s, O4, every=20, keep=2.5, gate=G["br40"]); go("N10 month sec3", s, O4, every=20, keep=2.5, secmax=3)
    iv = 1 / np.clip(vol, .01, .08); go("N10 quiet weights", s, O4, every=20, keep=2.5, wgt=np.nan_to_num(iv / 10 * .03)); go("N10 week keep4", s, range(5), every=5, keep=4.); go("N10 week keep4 br40", s, range(5), every=5, keep=4., gate=G["br40"])
o = pd.DataFrame(out, columns="book minC minS medC medS medDD maxC maxS x aC aS aDD aEx years".split()); o.to_csv(ME / "out/t4.csv", index=False); print(o.drop(columns=["x", "years"]).to_string(index=False)); print(o[["book", "years"]].to_string(index=False))
