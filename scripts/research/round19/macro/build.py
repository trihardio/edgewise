"""Turn the curve files into one panel: same-contract daily returns, annualised carry, spread-leg returns, cost ratio."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).parent / "data"
DROP = set("""CORN_mini SOYBEAN_mini WHEAT_mini COTTON COPPER-mini GOLD_micro CRUDE_W_mini GAS_US_mini GAS-PEN NASDAQ_micro SP500_micro
KOSPI_mini VIX_mini JGB-SGX-mini JGB-mini US10U TWD-mini KRWUSD_mini CNH CNH-onshore ETHEREUM RUR BBCOMM GICS MUMMY R1000 DJSTX-SMALL
EUROSTX-LARGE EUROSTX-SMALL EURO600 EU-INSURE EU-DIV30 SMI-MID NIKKEI400 MSCIASIA GBPEUR IRS FTSECHINAH""".split())
cfg = pd.read_csv(D / "instrumentconfig.csv").set_index("Instrument")
sc = pd.read_csv(D / "spreadcosts.csv").set_index("Instrument").SpreadCost
fx = {f.stem[:3]: pd.read_csv(f, index_col=0).iloc[:, 0].dropna().iloc[-1] for f in D.glob("??????.csv") if f.stem.endswith("USD")}
fx["USD"] = 1.0

def months(c):                       # contract id yyyymmdd -> months since year 0
    c = pd.to_numeric(c, errors="coerce")
    return (c // 10000) * 12 + (c // 100) % 100

def one(i):
    g = pd.read_parquet(D / f"mult/{i}.pq")
    g = g[g.index.dayofweek < 5]
    P, C, F = (g[k].astype(float) for k in ("PRICE", "CARRY", "FORWARD"))
    pc, cc, fc = (pd.to_numeric(g[k + "_CONTRACT"], errors="coerce") for k in ("PRICE", "CARRY", "FORWARD"))
    p, f, a, q, qf = P.to_numpy(), F.to_numpy(), C.to_numpy(), pc.to_numpy(), fc.to_numpy()
    qc = cc.to_numpy()
    n = len(g); ch = np.full(n, np.nan); rolls = miss = 0
    for t in range(1, n):
        if q[t] == q[t-1]: ch[t] = p[t] - p[t-1]
        else:
            rolls += 1
            for s in range(t-1, max(t-6, -1), -1):      # last day the new contract was quoted while the old one was held
                o = f[s] if qf[s] == q[t] else a[s] if qc[s] == q[t] else np.nan
                if o == o:
                    ch[t] = p[t] - o + (p[t-1] - p[s] if s < t-1 and q[s] == q[t-1] else 0); break
            else: miss += 1
    chg = pd.Series(ch, g.index)
    # spread: long priced contract, short the forward one, same contracts both days
    same = (pc == pc.shift()) & (fc == fc.shift())
    spr = (P.diff() - F.diff()).where(same)
    gap = months(cc) - months(pc)                        # >0: carry contract is later
    k = (P - C).where(gap > 0, C - P) / gap.abs() * 12   # price units a year; positive = backwardation = long earns
    k = k.where(gap.abs() > 0)
    return dict(px=P, chg=chg, carry=k, spr=spr, fwdgap=(months(fc) - months(pc)).astype(float)), rolls, miss

if __name__ == "__main__":
    out = {k: {} for k in ("px", "chg", "carry", "spr", "fwdgap")}; meta = []
    for f in sorted((D / "mult").glob("*.pq")):
        i = f.stem
        if i in DROP or i not in cfg.index or cfg.AssetClass[i] in ("Sector", "Housing", "Other"): continue
        d, rolls, miss = one(i)
        for k in out: out[k][i] = d[k]
        c = cfg.loc[i]; last = d["chg"].iloc[-756:]
        half = max(float(c.Slippage), float(sc.get(i, 0)))
        ps = c.Pointsize; px = abs(d["px"].iloc[-1])
        ccy = fx.get(c.Currency)
        comm = c.PerBlock / ps + c.Percentage / 100 * px     # PerBlock in contract currency
        meta.append(dict(i=i, cls=c.AssetClass, start=d["px"].index[0].date(), rolls=rolls, miss=miss, ryr=rolls / max((d["px"].index[-1] - d["px"].index[0]).days / 365, 1),
             costvol=(half + comm) / last.std(), costbp=1e4 * (half + comm) / px, notional=px * ps * (ccy or np.nan), ccy=c.Currency))
    m = pd.DataFrame(meta).set_index("i"); m.to_csv(D / "meta.csv")
    for k, v in out.items(): pd.DataFrame(v).sort_index().astype("float32" if k != "px" else float).to_parquet(D / f"p_{k}.parquet")
    pd.set_option("display.width", 200); print(len(m), "roll gaps missing", m.miss.sum(), "of", m.rolls.sum()); print(m[m.miss > 3][["rolls", "miss"]].T.to_string())
    print((m.sort_values("costvol")[["costvol"]].round(4).T).to_string()[:3000])
