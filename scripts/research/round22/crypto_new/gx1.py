"""Fresh proof: the Gate Crowd Book's rule, unchanged, on Gate perps that are not on Binance (never seen before, dead ones in). `gx1.py crypto|stocks`"""
from base import *
import re
NM = pd.read_parquet(D / "gate_names.parquet"); STK = set(NM[NM.contract_type.isin(["stocks", "indices", "metals", "forex", "commodities"])].coin)
class GP:
    """Same shape as base.Pan, from Gate's own daily statistics: the mark price at the end of day t-1 is the price at which row t trades (Gate drops the candles of dead perps, not their statistics)."""
    def __init__(s, kind, start="2023-09-01", side=.0035, per_day=3):
        fs = sorted((D / f"gx_{kind}").glob("*.parquet")); bad = lambda c: kind == "crypto" and (c in STK or (c[-1] == "X" and c[:-1] in STK) or (c[:1] == "A" and c[1:] in STK and len(c) > 4))
        X = {f.stem: x for f in fs if not bad(f.stem) and "mark_price" in (x := pd.read_parquet(f))}; s.idx = pd.date_range(start, "2026-12-23"); s.cols = s.coin = list(X)
        g = lambda c: pd.DataFrame({k: x[c] if c in x else np.nan for k, x in X.items()}).reindex(s.idx).astype(float); s.raw = {c: g(c) for c in ("mark_price", "o", "sum", "long_liq_usd", "short_liq_usd", "open_interest_usd", "open_interest", "long_users", "short_users", "long_taker_size", "short_taker_size", "last_funding_rate", "funding", "lsr_account")}; R = s.raw
        mk = R["mark_price"].where(R["mark_price"] > 0); mult = (R["open_interest_usd"] / (R["open_interest"] * mk)).replace([np.inf, 0], np.nan); s.mult = mult.expanding().median().ffill(); v = ((R["long_taker_size"] + R["short_taker_size"]) * s.mult * mk).fillna(0); s.vol = v
        first = mk.apply(lambda c: c.first_valid_index()); s.last = mk.where(v > 0).apply(lambda c: c.last_valid_index()); al = pd.DataFrame({c: (s.idx > first[c]) & (s.idx <= s.last[c]) if first[c] is not None and s.last[c] is not None else False for c in s.cols}, s.idx)
        px = mk.shift(1); s.o = px.where(al).to_numpy(); s.ret = (mk / px - 1).where(al).to_numpy(); s.fp = np.nan_to_num(np.clip(np.where(R["funding"].notna(), R["funding"], R["last_funding_rate"] * per_day), -.06, .06)); s.net = np.nan_to_num(s.ret) - np.where(np.isnan(s.ret), 0, s.fp)
        s.med1 = v.rolling(30, min_periods=20).median().shift(1).to_numpy(); s.age1 = np.column_stack([np.asarray((s.idx - first[c]).days, float) if first[c] is not None else np.full(len(s.idx), -1.) for c in s.cols]); s.vyest = v.shift(1).to_numpy(); s.side = np.full(len(s.cols), side)
    def uni(s, top=100, min_qv=1e5, age=60, lo=0):
        m = np.where((s.med1 >= min_qv) & (s.age1 >= age) & ~np.isnan(s.o) & (s.vyest > 0), s.med1, np.nan); r = pd.DataFrame(m).rank(axis=1, ascending=False).to_numpy(); return (r <= top) & (r > lo)
    def fact(s, df): return df.shift(1).to_numpy(float)
def z(F, U): X = pd.DataFrame(np.where(U, F, np.nan)); r = X.rank(axis=1); return ((r.sub(r.mean(axis=1), axis=0)).div(r.std(axis=1), axis=0)).to_numpy()
def facts(P, U):
    R = P.raw; L, S, O, LU, SU = (R[k] for k in ("long_liq_usd", "short_liq_usd", "open_interest_usd", "long_users", "short_users")); T = (LU + SU).where(lambda v: v > 20); OI = O.where(O > 1e4); lv = np.log(np.where(P.med1 > 0, P.med1, np.nan)); n0 = np.nan_to_num
    def sig(n): return -P.fact((L.rolling(n, min_periods=n // 2).sum() - S.rolling(n, min_periods=n // 2).sum()) / O.rolling(n, min_periods=1).mean().where(lambda v: v > 1e4))
    X = {"forced": sum(n0(z(sig(n), U)) for n in (7, 14, 30)) / 3, "per_head": n0(z(P.fact(np.log(OI / T).rolling(5, min_periods=1).mean()), U)), "oi_vol": n0(z(P.fact(np.log(OI).rolling(5, min_periods=1).mean()) - lv, U)), "fade_crowd": -n0(z(P.fact(np.log((LU / SU).where((LU > 10) & (SU > 10))).rolling(5, min_periods=1).mean()), U))}
    return X, ~np.isnan(sig(14))
if __name__ == "__main__":
    kind = sys.argv[1]; P = GP(kind); a = "2023-11-01" if kind == "crypto" else "2025-10-01"; print(kind, len(P.cols), "perps;", P.idx[0].date(), P.idx[-1].date(), "| ended", int((P.last < P.idx[-5]).sum()))
    jump = np.abs(np.nan_to_num(P.ret)); print("days moved over 100%, by year", {int(y): int((jump[P.idx.year == y] > 1).sum()) for y in sorted(set(P.idx.year))}); rows = []
    US = {"100k+": P.uni(300), "300k+": P.uni(300, 3e5), "1m+": P.uni(300, 1e6), "top50": P.uni(50)}
    for un, u in US.items():
        X, ok = facts(P, u); has = u & ok; print(un, "coins a day by year", {int(y): round(float(has[P.idx.year == y].sum(1).mean())) for y in sorted(set(P.idx.year))})
        for ks in (["forced"], ["per_head"], ["oi_vol"], ["fade_crowd"], list(X)):
            F = np.where(has, sum(X[k] for k in ks), np.nan); nm = "ALL FOUR" if len(ks) == 4 else ks[0]
            for k_, tag in ((1.0, ""),): y = line(P, sleeves(F, has, 14), f"{un} {nm}{tag}", a, k_); s = st(y); rows.append([f"gate_only_{kind}", f"{nm}|{un}|14", round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), "", ""])
    log(rows)
