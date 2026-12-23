"""IDX watched breakouts, final numbers: the whole rolling procedure (480 versions, each January the five with the best Sharpe so far, a fifth of the money each) at normal and double cost, with
attention one day older, and with idle money in the deposit rate. Also the luck check of that whole procedure on another stock's attention (luck SEED N)."""
from idx3 import *
bull = br > .5; ser = lambda p: p.mean() / p.std(); EX = (("time", 5), ("time", 10), ("time", 21), ("ma20", 0), ("ma50", 0))


def grid(Q, k=1.0): return pd.DataFrame({f"{ev} {ex}{H or ''} reg{rg} S{S} {at}>{th}": sim(M & (Q[at] > th), Q[at], H, S, ex, k=k, reg=bull if rg else None) for ev, M in EV.items() for ex, H in EX for rg in (0, 1) for at in ("a3", "a28", "yoy28", "mix") for th in (.6, .8) for S in (5, 10)})
def chain(M, n=5): return pd.concat([M.loc[M.index.year == y, ser(M[M.index.year < y]).sort_values(ascending=False).index[:n]].mean(axis=1) for y in range(2019, 2027)])
def pct(raw):
    Q = {k: pd.DataFrame(np.where(un & ok[:, None], x, np.nan)).rank(axis=1, pct=True).to_numpy() for k, x in raw.items()}; Q["mix"] = (Q["a3"] + Q["a28"] + np.where(np.isnan(Q["yoy28"]), .5, Q["yoy28"])) / 3; return Q


if __name__ == "__main__":
    K = ("a3", "a28", "yoy28"); pp = np.maximum(pos, 0)
    if sys.argv[1] == "final":
        D = pd.read_parquet(ME / "out/idx3.parquet"); x = chain(D); show("rolling 5, 1x cost", x, 245); x.rename("ret").rename_axis("date").to_csv(ME / "returns_idx_watched_breakouts.csv")
        bi = pd.read_csv(RES / "round19/idx52w/data/IRSTCI01IDM156N.csv"); bi = pd.Series(pd.to_numeric(bi.iloc[:, 1], errors="coerce").to_numpy(), pd.to_datetime(bi.iloc[:, 0])).dropna().reindex(idx, method="ffill") / 100 / 245; show("deposit rate alone", bi[x.index] * .8, 245)
        for n in (1, 3, 10, 40): show(f"rolling {n}", chain(D, n), 245)
        b = x[x.index.year != 2025]; show("without 2025", b, 245); m = (1 + x).resample("ME").prod() - 1; print("months up", round((m > 0).mean(), 2), "worst month", round(m.min(), 3))
        D2 = grid(A, 2.0); D2.to_parquet(ME / "out/idx8_2x.parquet"); show("rolling 5, 2x cost", chain(D2), 245, "idx_break_final"); show("same picks as 1x, 2x cost", pd.concat([D2.loc[D2.index.year == y, ser(D[D.index.year < y]).sort_values(ascending=False).index[:5]].mean(axis=1) for y in range(2019, 2027)]), 245)
        old = pct({k: np.vstack([np.full((1, N), np.nan), F[k].where(live).to_numpy()[pp][:-1]]) for k in K}); D3 = grid(old); show("rolling 5, attention a session older", chain(D3), 245, "idx_break_final"); show("  all 480 averaged", D3.mean(axis=1)["2019":], 245)
    else:
        rng = np.random.default_rng(int(sys.argv[2])); raw = {k: F[k].where(live).to_numpy()[pp] for k in K}; art = np.flatnonzero(np.isfinite(raw["a3"]).any(0)); rows = []
        for i in range(int(sys.argv[3])):
            p = np.arange(N); p[art] = rng.permutation(art); D = grid(pct({k: x[:, p] for k, x in raw.items()})); a, b = st(chain(D), 245), st(D.mean(axis=1)["2019":], 245); rows.append(dict(roll_sr=a["sr"], roll_cagr=a["cagr"], mean_sr=b["sr"], mean_cagr=b["cagr"])); pd.DataFrame(rows).to_csv(ME / f"out/idx8_luck_{sys.argv[2]}.csv", index=False)
