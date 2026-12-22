"""Daily total returns of the underlyings spliced back before the ETFs, plus financing rate. All decimal, index = NYSE days."""
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data"
Y = pd.read_parquet(D / "yahoo.parquet")
F = pd.read_parquet(D / "fred.parquet")

def french(name, col):
    raw = (D / f"{name}.csv").read_text(errors="replace").splitlines()
    h = next(i for i, l in enumerate(raw) if l.startswith(",")); cols = [c.strip() for c in raw[h].split(",")]
    j = cols.index(col); o = {}
    for l in raw[h + 1:]:
        p = l.split(",")
        if len(p) < 2 or not p[0].strip().isdigit(): break
        v = float(p[j]); o[p[0].strip()] = np.nan if v <= -99 else v / 100
    s = pd.Series(o); s.index = pd.to_datetime(s.index); return s

def bond(y, n):
    """Total return of an n-year par bond from its constant-maturity yield (FRED), repriced daily."""
    y = y.ffill() / 100; c = y.shift(1); m = 2 * n; p = (1 + y / 2) ** -m
    return c / y * (1 - p) + p - 1 + c / 252

def splice(*s):
    """First argument wins where it exists; the later ones only fill the time before it starts."""
    out = s[0].dropna()
    for x in s[1:]:
        x = x.dropna(); out = pd.concat([x[x.index < out.index[0]], out])
    return out

def build():
    a = Y["Adj Close"]; days = a["^GSPC"].dropna().index; days = days[days >= "1927-12-31"]
    r = lambda t: a[t].dropna().pct_change().iloc[1:]
    ru = lambda t: a[t].reindex(days).dropna().pct_change().iloc[1:]  # US calendar only (futures print on holidays)
    rf = french("F-F_Research_Data_Factors_daily", "RF"); mkt = french("F-F_Research_Data_Factors_daily", "Mkt-RF") + rf
    tb = (F["DTB3"].ffill() / 100 / 252)
    cash = pd.concat([rf[rf.index < "1954-02-01"], tb[tb.index >= "1954-02-01"]]).reindex(days).ffill()
    nas = F["NASDAQCOM"].dropna().pct_change().iloc[1:]
    P = pd.DataFrame(index=days)
    P["SPX"] = splice(ru("SPY"), r("^SP500TR"), r("VFINX"), mkt)
    P["NDX"] = splice(ru("QQQ"), r("^NDX"), nas)
    P["SOX"] = splice(ru("SMH"), r("^SOX"), french("49_Industry_Portfolios_daily", "Chips"))
    P["LTB"] = splice(ru("TLT"), r("VUSTX"), bond(F["DGS20"], 20))
    P["ITB"] = splice(ru("IEF"), r("VFITX"), bond(F["DGS10"], 10))
    P["GLD"] = splice(ru("GLD"), ru("GC=F"))
    P["cash"] = cash
    P["VIX"] = Y["Close"]["^VIX"].reindex(days); P["VIX3M"] = Y["Close"]["^VIX3M"].reindex(days)
    P = P[P.index <= "2026-12-21"]
    P.to_parquet(D / "panel.parquet"); return P

if __name__ == "__main__":
    P = build(); print(P.notna().sum().to_dict(), P.index[-1])
    for c in ["SPX", "NDX", "SOX", "LTB", "ITB", "GLD"]:
        s = P[c].dropna(); print(c, s.index[0].date(), "cagr%", round(((1 + s).prod() ** (252 / len(s)) - 1) * 100, 1), "vol%", round(s.std() * 1587, 1), "nan inside", int(P[c][s.index[0]:].isna().sum()))
    a = Y["Adj Close"]
    print("calibration: drag per year beyond L*r-(L-1)*tbill")
    for e, u, L in [("TQQQ","NDX",3),("QLD","NDX",2),("UPRO","SPX",3),("SPXL","SPX",3),("SSO","SPX",2),("SOXL","SOX",3),("USD","SOX",2),("TMF","LTB",3),("UBT","LTB",2),("TYD","ITB",3),("UGL","GLD",2)]:
        x = a[e].dropna().pct_change().dropna(); z = L * P[u] - (L - 1) * P["cash"]; d = pd.concat([x, z], axis=1).dropna(); g = d.iloc[:, 0] - d.iloc[:, 1]
        late = g[g.index >= "2022"]
        print(e, d.index[0].date(), "corr", round(d.corr().iloc[0, 1], 4), "drag%/yr all", round(-g.mean() * 25200, 2), "2022+", round(-late.mean() * 25200, 2), "log-cagr act/model", (np.log1p(d).mean() * 25200).round(1).tolist())
