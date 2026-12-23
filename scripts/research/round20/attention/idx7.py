"""IDX: does attention add to the filters a chart already gives? Same 36-version family (18 books x 2 cut-offs), one score each: momentum, volume jump, attention and their averages.
Second part: stocks without an article take part too (attention = middle)."""
from idx6 import *
rk = lambda x, m=un: pd.DataFrame(np.where(m, x, np.nan)).rank(axis=1, pct=True).to_numpy(); mh = un & has; vj = np.log((pd.DataFrame(val).rolling(3).mean() + 1) / (pd.DataFrame(val).rolling(60).mean() + 1)).to_numpy()
FAM2 = [(ev, ex, H, rg, "s", th) for ev in ("new250", "new50", "bigup") for ex, H in (("ma20", 0), ("ma50", 0), ("time", 21)) for rg in (0, 1) for th in (.7, .85)]


def table(m, tag):
    mo, vo, at = rk(r126, m), rk(vj, m), np.where(m, np.nan_to_num((A["a3"] + np.where(np.isnan(A["yoy28"]), .5, A["yoy28"])) / 2, nan=.5), np.nan); at = rk(at, m); out = {}
    for n, x in (("momentum", mo), ("volume jump", vo), ("attention", at), ("mom+vol", mo + vo), ("mom+att", mo + at), ("vol+att", vo + at), ("mom+vol+att", mo + vo + at)):
        q = rk(x, m); M = family({"s": q}, FAM2); [log("idx_break_combo", f"{tag} {n} {k}", M[k], 245) for k in M]; s = score(M); x = pd.concat([M.loc[M.index.year == y, ser(M[M.index.year < y]).sort_values(ascending=False).index[:3]].mean(axis=1) for y in range(2019, 2027)]); out[n] = x
        print(f"{tag} {n:12} mean of 36: sr{s['mean_sr']:5.2f} cagr{s['mean_cagr']:5.1f} | rolling 3: sr{s['roll_sr']:5.2f} cagr{s['roll_cagr']:5.1f} dd{st(x, 245)['dd']:3.0f} | {yrs(x)}", flush=True)
    return out


if __name__ == "__main__":
    a = table(mh, "with article"); b = table(un, "all stocks   "); pd.DataFrame({**{"A " + k: v for k, v in a.items()}, **{"B " + k: v for k, v in b.items()}}).to_parquet(ME / "out/idx7.parquet")
