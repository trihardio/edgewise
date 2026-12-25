"""Lead 3: Bybit's all-accounts ratio in place of Binance's in the lean (large accounts of Binance against small accounts of Bybit). Reviewer's engine and prices of round 22, memecoins 1% a side."""
from c import *
sys.path.insert(0, str(RS / "round22/review_coin_books_2")); import lib as V
new = pd.read_parquet(D / "bybit_new.parquet"); new.index = pd.DatetimeIndex(new.index) - pd.Timedelta(days=1); y = pd.DataFrame(V.Z["Y_ls"].astype(float), V.days, V.C); n = new.reindex(index=V.days, columns=V.C); ov = y.notna() & n.notna(); print("panel", V.days[0].date(), V.days[-1].date(), "overlap cells", int(ov.sum().sum()), "median gap", float((y / n - 1).abs().where(ov).stack().median())); y = y.combine_first(n.where(n > 0))
mem = pd.DataFrame(V.M, V.days, V.C); cov = (y.notna() & mem).sum(axis=1) / mem.sum(axis=1).clip(lower=1); print("share of members with a Bybit value by half year", cov.groupby([cov.index.year, (cov.index.month > 6) + 1]).mean().round(2).to_dict())
ex = {"B": tuple(V.Z[f"B_{q}"].astype(float) for q in ("ttp", "tta", "ls")), "G": tuple(V.Z[f"G_{q}"].astype(float) for q in ("ttp", "tta", "ls"))}; Y = y.to_numpy()
def facts(top, crowds, late=0):
    lg = lambda v: np.log(pd.DataFrame(np.where(v > 0, v, np.nan))).shift(1 + late); m = V.M & V.CAN; out = {}
    a, b = lg(ex[top][0]), lg(ex[top][1])
    for w in (1, 3, 7):
        r = lambda x: V.rk(np.where(m, x.rolling(w, min_periods=1).mean(), np.nan)); l = V.rk(sum(r(a - lg(c)) for c in crowds)) if len(crowds) > 1 else r(a - lg(crowds[0])); s = r(a - b); out |= {("lean", w): l, ("size", w): s, ("both", w): V.rk(l + s)}
    return out
def fade(vs):
    m = V.M & V.CAN; out = {}
    for w in (1, 3, 7): out["fade", w] = V.rk(sum(V.rk(np.where(m, -np.log(pd.DataFrame(np.where(v > 0, v, np.nan))).shift(1).rolling(w, min_periods=1).mean(), np.nan)) for v in vs))
    return out
def b81(sig): return sum(V.book(sig[f], c, b, h, 0) for f in sig for c in (.1, .2, .3) for b in (0, .1, .2) for h in (1, 3, 7)) / len(sig) / 27
bad = np.load(V.H / "data/w.npz")["bad"]; Bl, Gl = ex["B"][2], ex["G"][2]; f = {}; gx = np.load(V.H / "data/w.npz")["Gx"].astype(float); s = lambda a, b: {q: V.rk(a[q] + b[q]) for q in a}
if __name__ == "__main__":
    W = {}
    f = {"B": facts("B", [Bl]), "BY": facts("B", [Y]), "BBY": facts("B", [Bl, Y]), "G": facts("G", [Gl])}; W |= {"lean Binance": b81(f["B"]), "lean Binance tops, Bybit crowd": b81(f["BY"]), "lean Binance tops, both crowds": b81(f["BBY"]), "lean Gate": b81(f["G"])}
    W |= {"fade Binance crowd": b81(fade([Bl])), "fade Bybit crowd": b81(fade([Y])), "fade both": b81(fade([Bl, Y])), "fade three": b81(fade([Bl, Y, Gl]))}
    W["live: B+G and G on OKX"] = (b81(s(f["B"], f["G"])) + gx) / 2; W["same, Bybit crowd for B"] = (b81(s(f["BY"], f["G"])) + gx) / 2; W["same, both crowds for B"] = (b81(s(f["BBY"], f["G"])) + gx) / 2; W["same, plus fade both at a third"] = W["live: B+G and G on OKX"] * 2 / 3 + W["fade both"] / 3
    np.savez_compressed(D / "y1.npz", **{k: v.astype(np.float32) for k, v in W.items()}); rows, X = [], {}
    for k, w in W.items():
        x, x2 = V.account(V.ban(w, bad), .001), V.account(V.ban(w, bad), .001, 2.); a = np.flatnonzero(np.abs(w).sum(1))[0]; X[k] = x; X[k + "|2x"] = x2; h = x.groupby([x.index.year, (x.index.month > 6) + 1]).apply(sh); q = st(x["2024-07":]); q2 = st(x2["2024-07":])
        print(f"{k:34s} from {V.days[a].date()} | July 24 on {q['cagr']:5.1f}% {q['sh']:.2f} dd {q['dd']:.0f} 2x {q2['cagr']:.0f}/{q2['sh']:.2f} | half years 22-26: " + " ".join(f"{v:.1f}" for (y_, z), v in h.items() if y_ >= 2022), flush=True); rows.append(["bybit ratio", k, round(q["cagr"], 1), round(q["sh"], 2), round(q["dd"], 1), ""])
    X = pd.DataFrame(X); X.to_parquet(D / "y1.parquet"); b = X["live: B+G and G on OKX"]["2024-07":]
    for k in ("same, Bybit crowd for B", "same, both crowds for B", "same, plus fade both at a third"): v = X[k]["2024-07":]; e = v * b.std() / v.std() - b; print(k, "gain at equal swings", round(e.mean() * 36500, 1), "t", round(tst(e), 1))
    log(rows)
