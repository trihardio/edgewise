"""Forced daily trade in commodity, volatility and chip funds: does a big move that the funds had to chase reverse after the close? Position taken at the close (move known minutes before), 5 bp a side."""
from roll import *
C = pd.read_parquet(D / "real_close.parquet").reindex(IX); Oa = pd.read_parquet(D / "real_open.parquet").reindex(IX)
for u in ("GAS", "OIL", "SLV", "GLD", "VIX", "SEM", "NDX", "FIN", "T20"):
    r = C[u].pct_change(fill_method=None); need = (P["reb"][u] * r).abs(); q = need.rolling(250, min_periods=100).rank(pct=True); big = r.abs().rolling(250, min_periods=100).rank(pct=True); lev = (P["reb"][u] / P["reb"][u].rolling(1000, min_periods=250).median()); g = -np.sign(r)
    for nm, f in (("close>open", Oa[u].shift(-1) / C[u] - 1), ("open>close", C[u].shift(-1) / Oa[u].shift(-1) - 1), ("close>close5", C[u].shift(-5) / C[u] - 1)):
        out = []
        for a, m in (("need top 10%", q > .9), ("big move, funds large", (big > .9) & (lev > 1.2)), ("big move, funds small", (big > .9) & (lev < .8))):
            x = (g * f)[m]["2009":].dropna(); h = [x[:"2016"], x["2017":]]; out.append(f"{a}: {x.mean()*1e4:.0f}bp t{x.mean()/x.std()*len(x)**.5:.1f} ({h[0].mean()*1e4:.0f}/{h[1].mean()*1e4:.0f}) n{len(x)}")
        print(u, nm, " | ".join(out))
