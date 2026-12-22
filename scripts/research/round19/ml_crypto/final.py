"""The claim. Each 1 January pick the best cells of the menu on their own past net returns, trade them the next year. No cell is picked by hand."""
from sdf import *
from menu import HS, LAM, LIN, SL
KEYS = [f"{lo}_{hi}_{H}_{k}" for lo, hi in SL for H in HS for k in LIN + [f"rff{l:.0f}" for l in LAM]]


def cells(P):
    f = ME / "data/cells.parquet"
    if not f.exists():
        pd.DataFrame({k: pnl(P, load(P, k)) for k in KEYS}).to_parquet(f)
    return pd.read_parquet(f)


def load(P, k):
    return pd.DataFrame(np.load(ME / f"data/T/{k}.npz")["T"], P.idx, P.cols)


def chooser(P, C, n, last=None):
    """n best by past Sharpe (since July 2021, or the last `last` days); equal shares. The switch happens on 1 January."""
    T, picks = pd.DataFrame(0., P.idx, P.cols), {}
    for y in range(2022, 2027):
        past = C["2021-07-15":f"{y - 1}-12-30"]
        past = past.iloc[-last:] if last else past
        s = (past.mean() / past.std()).sort_values(ascending=False)
        picks[y] = list(s.index[:n])
        a, b = P.idx.searchsorted(pd.Timestamp(f"{y}-01-01", tz="UTC")) - 1, P.idx.searchsorted(pd.Timestamp(f"{y + 1}-01-01", tz="UTC")) - 1
        T.iloc[a:b if y < 2026 else None] = (sum(load(P, k) for k in picks[y]) / n).iloc[a:b if y < 2026 else None].to_numpy()
    return T, picks


if __name__ == "__main__":
    P = Panel(); C = cells(P); s = C["2022":].apply(lambda x: stat(x)["sr"])
    print("cells", len(s), "min/median/max", s.min().round(2), s.median().round(2), s.max().round(2), "share>0", (s > 0).mean().round(2))
    k = pd.Series([x.split("_")[3] for x in s.index], s.index); print(s.groupby(k).median().round(2).to_dict())
    A = sum(load(P, k) for k in KEYS) / len(KEYS); log("final", "average of all 192 cells", pnl(P, A)); A.astype(np.float32).to_parquet(ME / "data/T_all.parquet")
    for n in (1, 5, 10, 20, 40):
        for last in (None, 365):
            T, pk = chooser(P, C, n, last); log("final", f"chooser best {n} by {'all past' if last is None else 'last year'}", pnl(P, T))
            if n == 20 and last is None:
                T.astype(np.float32).to_parquet(ME / "data/T_choose.parquet"); print({y: pd.Series(["_".join(x.split("_")[:2]) for x in v]).value_counts().head(4).to_dict() for y, v in pk.items()})
