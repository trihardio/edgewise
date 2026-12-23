"""IDX watched-breakout book: rolling proof over all 480 versions, the same without attention, cost x2, and a luck check that hands each stock another stock's attention history."""
from idx3 import *
D, B = pd.read_parquet(ME / "out/idx3.parquet"), pd.read_parquet(ME / "out/idx3_base.parquet"); ser = lambda p: p.mean() / p.std(); cg = lambda p: np.log1p(p).mean(); Y = range(2019, 2027)


def picks(M, crit, n): return {y: list(crit(M[M.index.year < y]).sort_values(ascending=False).index[:n]) for y in Y}
def chain(M, pk): return pd.concat([M.loc[M.index.year == y, c].mean(axis=1) for y, c in pk.items()])
def part(n):
    """version name -> arguments of sim"""
    ev, ex, rg, S, *at = n.split(); H = int(ex[4:]) if ex.startswith("time") else 0; return ev, ("time" if H else ex), H, rg == "reg1", int(S[1:]), (at[0].split(">")[0], float(at[0].split(">")[1])) if at else None


if __name__ == "__main__":
    jk = pd.read_csv(RES / "round19/idx52w/data/jkse.csv"); jk = pd.Series(jk.iloc[:, 1].to_numpy(float), pd.to_datetime(jk.iloc[:, 0])).reindex(idx).ffill().pct_change().fillna(0); show("IHSG", jk["2019":], 245)
    ev_ = pd.Series(np.nan_to_num(np.nanmean(np.where(np.vstack([un[:1], un[:-1]]), np.nan_to_num(np.exp(lrn) - 1), np.nan), 1)), idx); show("all tradable stocks, equal weight, no cost", ev_["2019":], 245)
    for cn, cr in (("Sharpe", ser), ("return", cg)):
        for n in (1, 5, 20):
            pk = picks(D, cr, n); x = chain(D, pk); show(f"rolling, best {n} by {cn}", x, 245, "idx_break_roll"); show("   same rule, no attention", chain(B, picks(B, cr, min(n, 10))), 245)
            if n < 6: print("   ", {y: c[0] for y, c in pk.items()})
    show("all 480 averaged", D.mean(axis=1)["2019":], 245, "idx_break_roll"); show("all without attention", B.mean(axis=1)["2019":], 245)
    for g in ("new250", "new50", "bigup"): show(f"  {g} averaged", D[[c for c in D if c.startswith(g + " ")]].mean(axis=1)["2019":], 245); show(f"  {g} no attention", B[[c for c in B if c.startswith(g + " ")]].mean(axis=1)["2019":], 245)
    x = chain(D, picks(D, ser, 5)); x.rename("ret").rename_axis("date").to_csv(ME / "out/idx_roll5.csv")
