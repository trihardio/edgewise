"""Fading the all-accounts ratio of each exchange, alone and added up, 2022 to 2026. Bybit ends 31 October 2026."""
from crowd import *
f = lambda *k: sum(rk(sm(-V[q], 3)) for q in k)
def any_(*k): z = [rk(sm(-V[q], 3)) for q in k]; n = sum(np.isfinite(x) for x in z); return np.where(n >= 2, np.nansum(z, 0) / np.maximum(n, 1), np.nan)
S = {"Binance": (f("B_ls"), "2022"), "Bybit": (f("Y_ls"), "2022"), "Binance+Bybit": (f("B_ls", "Y_ls"), "2022"), "Gate": (f("G_ls"), "2023-11"), "OKX": (f("O_ls"), "2024-04"), "Binance+Gate": (f("B_ls", "G_ls"), "2023-11"), "Binance+Bybit+Gate": (f("B_ls", "Y_ls", "G_ls"), "2023-11"), "any two of four": (any_("B_ls", "Y_ls", "G_ls", "O_ls"), "2022"),
     "Binance tta": (f("B_tta"), "2022-12"), "tta+ls Binance": (f("B_ls", "B_tta"), "2022-12")}
R = {}
for nm, (s, st_) in S.items():
    for tag, kw in (("", {}), (" 2x", dict(k=2.))): x, tn = go(bk(s, 3, .2, .1), st_, **kw); R[nm + tag] = x; line(nm + tag, x, None, tn)
pd.DataFrame(R).to_parquet(ME / "data/c1.parquet")
