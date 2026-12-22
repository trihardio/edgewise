"""The frozen book. python book.py -> prints history and the fresh window, saves positions and pnl."""
import numpy as np, pandas as pd, lib as L, rules, roll, warnings; warnings.filterwarnings("ignore")

def forecasts(b):
    R = rules.build(b); R.pop("trend_lowvol")
    return {n: (b.norm(f) if n != "long" else f).astype("float32") for n, f in R.items()}

def main_book(b, F, how="mv", k=1.0):
    """k: cost multiple used when learning the weights."""
    Y = pd.DataFrame({n: b.run(f, k=k) for n, f in F.items()})
    f, h = roll.combine(b, F, Y, how); f2 = f * np.nan
    for c in b.cls.unique():
        i = b.cls.index[b.cls == c]
        Yc = pd.DataFrame({n: b.run(x.where(x.columns.isin(i))) if False else b.run(x[i].reindex(columns=x.columns)) for n, x in F.items()}).replace(0, np.nan)
        f2[i] = roll.combine(b, F, Yc, how)[0][i]
    fb = ((f.fillna(0) + f2.fillna(0)) / 2).where(f.notna())
    return Y, f, fb, h

if __name__ == "__main__":
    m, p = L.load(ext=True); b = L.Book(m, p); F = forecasts(b)
    Y, f, fb, h = main_book(b, F); w = b.weights(f.notna())
    main = roll.decorrelate(b, fb * w).ewm(span=5).mean(); plain = (f * w).ewm(span=5).mean()
    main.to_parquet(L.D / "pos_main.parquet"); Y.to_parquet(L.D / "Y_ext.parquet")
    S = {"MAIN": roll.runpos(b, main), "MAIN gross": b.run(main, gross=True, w=main * 0 + 1), "MAIN 2x": roll.runpos(b, main, k=2), "plain mv": roll.runpos(b, plain), **{n: Y[n] for n in ("tsm252", "ewmac32", "carry60", "long")}}
    pd.DataFrame(S).to_parquet(L.D / "S_main.parquet")
    for n, y in S.items():
        y = y["1990":]; z = (y * L.lever(y)).dropna()
        print(f"{n:11s} {L.row(y[:'2024-03-28'])} | fresh {L.sr(y['2024-04':]):5.2f} | 10% vol 2000-26 {L.stat(z['2000':])} fresh {L.stat(z['2024-04':])}")
    y = S["MAIN"]; z = y * L.lever(y); print((100 * ((1 + z["2000":]).groupby(z["2000":].index.year).prod() - 1)).round(1).to_dict())
    print({k: round(float(v), 2) for k, v in h[2026].sort_values(ascending=False).head(12).items()})
    L.log([L.trial("frozen", n, y) for n, y in S.items()])
