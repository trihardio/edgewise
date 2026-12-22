"""Rolling choice over the second grid (six blends x 72 shapes). Same neighbourhood marks as roll2. Two marks: Sharpe and growth. One account a year, 1.5% at each switch."""
from roll2 import *
R = {t[1:]: pd.read_parquet(D / f"grid_{t}.parquet").astype(float) for t in ("nbase", "nx2", "nlate")}; y = R["base"].index.year; ld = pd.read_csv(ME.parent / "idx52w/returns_leaders_rolling.csv", index_col=0, parse_dates=True).ret
def ch(T, how, sub=None, y0=2011, switch=.015):
    c0 = [c for c in R["base"] if sub is None or sub(c)]; out, pk, old = [], {}, None
    for Y in range(y0, 2027):
        c = pick(R["base"][c0], y, Y, how).index[-1]; r = T.loc[y == Y, c].copy(); r.iloc[0] -= switch * (old is not None and c != old); old = c; pk[Y] = c; out.append(r)
    return pd.concat(out), pk
if __name__ == "__main__":
    subs = {"everything": None, "nets only": lambda c: c.startswith("net"), "neta only": lambda c: c.startswith("neta"), "mega only": lambda c: c.startswith("mega"), "8 names or more": lambda c: int(c.split("|")[1]) >= 8, "10 names or more": lambda c: int(c.split("|")[1]) >= 10}
    for n, sub in subs.items():
        for how in ("sharpe", "growth"):
            r, pk = ch(R["base"], how, sub); u = ld.reindex(r.index).fillna(0); best = max(years(r), key=years(r).get); print(f"{n} / {how}:", *met(r), "no21/25", met(r[~r.index.year.isin([2021, 2025])])[0], "| 2x", *met(ch(R["x2"], how, sub)[0]), "| late", *met(ch(R["late"], how, sub)[0]), "| corr leaders", round(r.corr(u), 2), "half", *met((r + u) / 2)); print("    ", " ".join(f"{k}:{v}" for k, v in years(r).items()))
            if n in ("everything", "10 names or more"): print("    ", " ".join(f"{str(k)[2:]}={v}" for k, v in pk.items()))
    for t in R: g = R[t][y >= 2011]; c = 100 * ((1 + g).prod() ** (243 / len(g)) - 1); print(t, "average of all", *met(g.mean(axis=1)), "cells 5/50/95%", c.quantile([.05, .5, .95]).round(1).tolist())
