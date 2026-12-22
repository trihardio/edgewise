"""IDX rescue book, the claimed chain. Pool = signals of the weak IDX rules (Calm v3-v5, Elliott v10-v11, Harmonic v2, Turtle Sweep v1-v2, Squeeze Release, Prior-Day High Break, Gap-Down Reversal).
Each January: 144 versions (exit x slots x ranking x index gate x size) are scored by Sharpe on all earlier years from 2003; the 5 best trade the next year, a fifth of the money each (Rp 20m accounts, whole lots).
IDX_SRC=_off runs the same picks on the exchange's own files. Writes data/fin_<pool>_<k>.parquet, returns_idx_rescue_book.csv."""
import json, sys
from idx_book import *
B = Book(); F, f, Z, q = B.q["F"], B.fam, B.Z, B.q; g = lambda *n: np.any([F[f.index(x)] for x in n], 0); ev = B.ev
c = pd.DataFrame(Z["Cf"]); m50, m200 = c.rolling(50).mean().to_numpy(), c.rolling(200).mean().to_numpy(); trend = ((Z["Cf"] > m50) & (m50 > m200) & (Z["Cf"] / c.shift(252).to_numpy() > 1.25))[ev[:, 0], ev[:, 1]]
def z(x): return pd.Series(np.where(np.isfinite(x), x, np.nan)).groupby(ev[:, 0]).rank(pct=True).to_numpy()   # rank among the same day's candidates only
q["R_reslow"] = z(q["R_resmom"]) + z(q["R_lowvol"])
pools = {"weak": g(*[x for x in f if x not in ("52w", "rl")]), "all": g(*f), "v10": g("52w"), "random": q["rnd"], "random_trend": q["rnd"] & trend}
GRID = list(itertools.product(("t60tr3", "t126ma100", "t250ma200", "t250ma100"), (7, 10, 15), ("resmom", "reslow", "lowvol"), ("none", "bull"), (0., .03)))
name = lambda a: "|".join(map(str, a))
def grid(p, k=1.0, cap=2e7, cols=None, start="2003-01-01"): return pd.DataFrame({name(a): B.run(pools[p], a[0], a[1], a[2], a[3], k=k, cap=cap, tv=a[4], start=start) for a in GRID if cols is None or name(a) in cols})
def chain(R, y0=2008, K=5, picks=None, T=None):
    T = R if T is None else T; Y = R.index.year; out, P = [], {}
    for y in range(y0, 2027):
        if picks is None: h = R[Y < y]; top = list((h.mean() / h.std()).nlargest(K).index)
        else: top = picks[y]
        P[y] = top; sub = T[Y == y][top]; w = (1 + sub).cumprod().mean(axis=1); out.append(w / w.shift(1, fill_value=1.0) - 1)   # five accounts, rebalanced each January
    return pd.concat(out), P
fmt = lambda r: "{cagr:.1f}% sh {sh:.2f} dd {dd:.0f}".format(**st(r))
if __name__ == "__main__" and not OFF:
    res = {}
    for p in pools:
        R = grid(p); r, P = chain(R); res[p] = r; print(f"{p:13s} {fmt(r)} | {yr(r)}", flush=True)
        if p == "weak": R0, P0 = R, P
        if p in ("weak", "all"): R2 = grid(p, 2.0); print(f"{'  costs x2':13s} {fmt(chain(R, picks=P, T=R2)[0])}")
    r = res["weak"]; json.dump({str(k): v for k, v in P0.items()}, open(HERE / "data/fin_picks.json", "w")); pd.DataFrame(res).to_parquet(HERE / "data/fin.parquet"); r.rename("ret").rename_axis("date").to_csv(HERE / "returns_idx_rescue_book.csv")
    bys = (1 + r).groupby(r.index.year).prod(); print("without best year", f"{100 * ((bys.drop(bys.idxmax()).prod()) ** (1 / (len(bys) - 1)) - 1):.1f}%", bys.idxmax(), "| 2008-17", fmt(r[:"2017"]), "| 2018-26", fmt(r["2018":])); print({y: p[0] for y, p in P0.items()})
    x = B.ihsg.pct_change()[r.index]; ew = pd.Series(np.nanmean(np.where(Z["base"], Z["Cf"] / np.vstack([Z["Cf"][:1], Z["Cf"][:-1]]) - 1, np.nan), 1), B.day)[r.index]
    for n, b in (("IHSG", x), ("equal-weight stocks, no costs", ew)): print(n, fmt(b), "at the book's volatility", fmt(b * r.std() / b.std()), "corr", round(r.corr(b), 2))
    rr = np.array([st(chain(R0, picks={y: list(np.random.default_rng(s * 100 + y).choice(R0.columns, 5, False)) for y in range(2008, 2027)})[0])["cagr"] for s in range(200)]); print("random version picks (weak pool): 5/50/95%", np.percentile(rr, [5, 50, 95]).round(1))
elif __name__ == "__main__":
    P = {int(k): v for k, v in json.load(open(HERE / "data/fin_picks.json")).items()}
    for p in ("weak", "random", "random_trend"):
        R = grid(p, start="2022-12-01"); Y = R.index.year; out = pd.concat([R[Y == y][P[y]].mean(axis=1) for y in (2023, 2024, 2025, 2026)]); print("exchange files", p, fmt(out), yr(out), "| since 12 Dec 2026", f"{100 * ((1 + out['2026-12-12':]).prod() - 1):.2f}%")
