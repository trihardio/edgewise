"""On-chain signals for one coin, as numbers where > 0 is one state and <= 0 the other. Only past data; NOT yet lagged (the caller shifts by LAG)."""
import json, glob, os, numpy as np, pandas as pd
from lib import D
L = np.log


def pct(x, n): return x.rolling(n, min_periods=n // 2).rank(pct=True) - .5
def gr(x, n): return L(x.rolling(7).mean()).diff(n)
def xma(x, a, b): return L(x.rolling(a).mean() / x.rolling(b, min_periods=b * 3 // 4).mean())


def load(a):
    f = pd.read_parquet(D / f"cm/{a}.parquet").set_index("day").sort_index().drop(columns="asset").astype(float)
    return f[f.PriceUSD.notna() | f.AdrActCnt.notna()]


def stable():
    s = pd.read_parquet(D / "ll_stable_total.parquet"); return s[s.index >= "2018-01-01"]


def signals(b, extra=True):
    p = b.PriceUSD; S = {}; real = b.CapMrktCurUSD / b.CapMVRVCur
    for n in (365, 1460): S[f"mvrv_pct{n}"] = pct(b.CapMVRVCur, n)
    for v in (1., 1.5, 2., 3.): S[f"mvrv_gt{v}"] = b.CapMVRVCur - v
    for n in (30, 90, 200): S[f"mvrv_x{n}"] = xma(b.CapMVRVCur, 1, n)
    for n in (7, 30, 90): S[f"real_g{n}"] = L(real).diff(n)
    S["real_acc30"] = L(real).diff(30) - L(real).diff(120) / 4; S["real_z"] = pct(L(real).diff(30), 365)
    for k, c in (("adr", b.AdrActCnt), ("tx", b.TxCnt), ("tfr", b.get("TxTfrCnt")), ("fee", b.FeeTotNtv), ("feeusd", b.FeeTotNtv * p), ("hr", b.get("HashRate")), ("iss", b.IssTotUSD), ("vol", b.get("volume_reported_spot_usd_1d"))):
        if c is None or c.notna().sum() < 500: continue
        c = c.where(c > 0)
        for x, y in ((7, 30), (7, 90), (30, 90), (30, 365)): S[f"{k}_x{x}_{y}"] = xma(c, x, y)
    S["nbal_g30"] = gr(b.AdrBalCnt, 30); S["nbal_acc"] = pct(gr(b.AdrBalCnt, 30), 365); S["nbal_acc90"] = pct(gr(b.AdrBalCnt, 90), 365)
    met = L(b.CapMrktCurUSD) - 2 * L(b.AdrActCnt.rolling(30).mean())
    for n in (365, 1460): S[f"metcalfe_pct{n}"] = pct(met, n)
    S["metcalfe_x90"] = met - met.rolling(90).mean(); nvt = L(b.CapMrktCurUSD) - L(b.get("TxTfrCnt", b.TxCnt).rolling(30).mean()); S["nvt_pct365"] = pct(nvt, 365)
    S["feeshare_pct365"] = pct((b.FeeTotNtv / (b.FeeTotNtv + b.IssTotNtv)).rolling(7).mean(), 365)
    S["div30"] = xma(b.AdrActCnt, 7, 60) - xma(p, 7, 60)                                                   # activity up more than price
    if "FlowInExNtv" in b and b.FlowInExNtv.notna().sum() > 500:
        nf = (b.FlowInExNtv - b.FlowOutExNtv) / b.SplyCur; gi = b.FlowInExNtv / b.SplyCur
        for n in (1, 7, 30, 90): S[f"netflow_{n}"] = nf.rolling(n).sum(); S[f"netflow_z{n}"] = pct(nf.rolling(n).sum(), 365)
        for n in (1, 7): S[f"inflow_z{n}"] = pct(gi.rolling(n).mean(), 180)
        S["inflow_x7_90"] = xma(gi, 7, 90)
    if extra:
        s = stable().reindex(b.index); t = s["all"].where(s["all"] > 0)
        for n in (7, 30, 90): S[f"st_g{n}"] = L(t).diff(n); S[f"st_z{n}"] = pct(L(t).diff(n), 365); S[f"usdt_g{n}"] = L(s.USDT).diff(n)
        S["usdc_g30"] = L(s.USDC).diff(30); ssr = L(b.CapMrktCurUSD / t); S["ssr_pct365"] = pct(ssr, 365); S["ssr_x90"] = ssr - ssr.rolling(90).mean(); S["usdt_dom30"] = (s.USDT / t).diff(30)
    return pd.DataFrame(S)
