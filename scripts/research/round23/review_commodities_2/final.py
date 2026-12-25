"""Corrected book: $40,000, band 0.6, nine goods whose small contract trades, two-tick spreads, front rolls. Saved, then beside the six books with round 22's portfolio simulator."""
import io, contextlib, my
from my import *
G9 = [c for c in N if c not in ("HEATOIL", "GASOILINE")]; Y = {}
for who in ("lab", "mine"):
    B, r = families(who); X = mix(B, r); S = size_const(r); W = scale(X[G9], r[G9]).reindex(columns=N).fillna(0); n = contracts(W, S, 40000.); y, h, g = dollars(n, S, r, 40000., start="1995"); y2 = dollars(n, S, r, 40000., 2., start="1995")[0]; Y[who] = y; a, a2 = y["2005":], y2["2005":]
    print(who, *st(a), "| 2x", st(a2)[0], "| since 1995", st(y)[0], "| 10on 18on 22on", [(round(sh(a[z:]), 2), st(a[z:])[0]["cagr"]) for z in ("2010", "2018", "2022")], "| t", round(sh(a) * (len(a) / 252) ** .5, 1)); gg = (100 * g["2005":].sum() / 22).round(2); print("   points", gg.to_dict(), "without best three before costs", round(sh(g["2005":].drop(columns=gg.nlargest(3).index).sum(axis=1)), 2))
Y["lab"]["2005":].round(8).rename("ret").rename_axis("date").to_csv(H / "returns_mix_small_contracts_corrected.csv")
b100 = pd.read_parquet(H.parent / "commodities_2/data/small_100k.parquet").ret; z = pd.read_csv(RS / "round22/picks_commodities/returns_west_mix_no_curve.csv", index_col=0, parse_dates=True).iloc[:, 0]
for nm, u in (("lab $100k book", b100), ("lab $40k book", pd.read_parquet(H.parent / "commodities_2/data/small_40k.parquet").ret), ("corrected", Y["lab"])):
    j = pd.concat([u, z], axis=1).dropna(); j = j[j.index >= "2005"]; w = (1 + j).resample("W").prod() - 1; print("same as round 22's mix:", nm, "day", round(j.corr().iloc[0, 1], 2), "week", round(w.corr().iloc[0, 1], 2))
src = (H.parent / "commodities_2/pair.py").read_text(); src = src[:src.index("\nfor fc in (1., 2.):")]; ns = {"__file__": str(H.parent / "commodities_2/pair.py"), "__name__": "x"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "pair", "exec"), ns)
M, R, R2, bill, add, plan, dense, day, gain, added, N6, TOPX = (ns[k] for k in "M R R2 bill add plan dense day gain added N6 TOPX".split()); T = ns["T"]
g = lambda s: day(pd.DataFrame(dict(d=s.index.astype(str), r=s.to_numpy())))
new = dict(claimed=g(pd.read_parquet(H.parent / "commodities_2/data/small_40k.parquet").ret), corrected=g(Y["lab"]["2005":]), other=g(Y["mine"]["2005":]))
for n_, s in new.items(): add(n_, s + bill / 365, .5, .010); add(n_ + "_top", s - .15 * .02 / 365, .5, .010)
T = plan(R, [n_ for n_ in T.index if not n_.endswith("_top")] + list(new))
for n_ in list(ns["B"]) + list(new): t = T.loc[n_].copy(); t["mean"] -= bill; t["plan"] -= bill; T.loc[n_ + "_top"] = t
D = dense(R, list(T.index))
for fc in (1., 2.):
    base = M.row(R, R2, D, T, "six", N6, fc=fc)
    for n_ in new:
        TOPX[n_ + "_top"] = .4
        for lab, menu in (("own money", N6 + [n_]), ("on top 0.4", N6 + [n_ + "_top"])): q = M.row(R, R2, D, T, lab, menu, fc=fc); a = gain(q["x"], base["x"]); print(f"crypto {fc:.0f}x {n_:10s} {lab:11s} added {added(q, base):+.1f} | tested gain {a['gain']:+.1f} ({a['glo']} to {a['ghi']}) t {a['t']}", flush=True)
