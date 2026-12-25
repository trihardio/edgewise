"""Final figures: the survivor's file from 2005 on, and round 19's bond returns against real bond funds."""
from base import *
from lead import data, score, book
d = pd.read_parquet(H / "data/small_40k.parquet").ret["2005":]; d.rename("ret").rename_axis("date").round(8).to_csv(H / "returns_mix_small_contracts.csv")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import robust as B
y2 = B.whole2(40000, k=2.)[0]["2005":]; f = lambda x: {a: float(b) for a, b in stat(x).items()}; print("40k:", f(d), "2x", f(y2), "| 2010 on", f(d["2010":]), "| 2018 on", f(d["2018":]), "| 2022 on", f(d["2022":])); print("days", len(d), "to", d.index[-1].date(), "t", round(sr(d) * (len(d) / 252) ** .5, 1), "fall from", (1 + d).cumprod().idxmax().date()); print("worst day", d.idxmin().date(), round(100 * d.min(), 1)); e = (1 + d).cumprod(); u = 1 - e / e.cummax(); print("deepest", u.idxmax().date())
e = pd.read_parquet(RS / "round19/macro/data/etf.parquet"); p = {k: pd.read_parquet(RS / f"round19/macro/data/e_{k}.parquet") for k in ("px", "chg")}; rr = (p["chg"] / p["px"].shift().abs()); fnd = funds()[0]; bil = pd.read_parquet(PC / "data/funds.parquet")["BIL|Close"].dropna().pct_change()
for i, t in (("US10", "IEF"), ("US20", "TLT"), ("SP500", "SPY"), ("NASDAQ", "QQQ"), ("RUSSELL", "IWM")):
    x = e[f"Adj Close|{t}"].dropna().pct_change(fill_method=None).sub(bil, fill_value=0); q = pd.concat([rr[i], x], axis=1)["2024-04":].dropna(); w = (1 + q).resample("W").prod() - 1; print(i, t, "weekly correlation", round(w.corr().iloc[0, 1], 2), "a year: round 19", round(100 * q.iloc[:, 0].mean() * 252, 1), "fund", round(100 * q.iloc[:, 1].mean() * 252, 1), "swing ratio", round(q.iloc[:, 0].std() / q.iloc[:, 1].std(), 2))
ch, r_, cost, fx, w_ = data(); o = list(OLD11.values()); _, y, _ = book(score(ch[o], r_, fx=fx), r_, cost); y = live(y); print("China leads, yuan off, by year:", yearly(y), f(y))
