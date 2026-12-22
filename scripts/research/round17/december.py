"""December 2026 so far, on bars no backtest in this repo has read. Full funding history for every tranche of the month.
Checks itself: November must match the research panel's November."""
import sys
import time
from pathlib import Path

import pandas as pd

from edgewise.forwardtest import flow_book as fb

HERE = Path(__file__).resolve().parent
today = pd.Timestamp(time.time(), unit="s", tz="UTC").floor("D")
raw = fb._many(fb._klines, fb.coins())
col = lambda k: pd.DataFrame({s: pd.Series([float(r[k]) for r in rows], pd.to_datetime([r[0] for r in rows], unit="ms", utc=True))  # noqa: E731
                              for s, rows in raw.items()}).sort_index()[lambda x: x.index < today]
o, c, q, t = col(1), col(4), col(7), col(10)
t = t / q.where(q > 0)
rk = q.rolling(30, min_periods=15).median().rank(axis=1, ascending=False)["2026-10-10":]
need = list(rk.columns[(rk <= 80).any()])
got = fb._many(lambda s: fb._funding(s, int(pd.Timestamp("2026-10-12", tz="UTC").timestamp() * 1000)), need)
late = [s for s, r in got.items() if len(r) == 1000]
for s in late:                                                   # hourly payers run past one page
    got[s] += fb._funding(s, got[s][-1]["fundingTime"] + 1)
ser = {s: pd.Series([float(x["fundingRate"]) for x in r], pd.to_datetime([x["fundingTime"] for x in r], unit="ms", utc=True).round("min")) for s, r in got.items()}
day = lambda lag: pd.DataFrame({s: f.groupby((f.index - pd.Timedelta(minutes=lag)).floor("D")).sum() for s, f in ser.items()}).reindex(index=c.index, columns=c.columns)  # noqa: E731
W = fb.weights(c, q, t, day(0)).shift(1).fillna(0)
ret = (o.shift(-1) / o - 1).fillna(c / o - 1).fillna(0)
cost = W.diff().abs() * pd.Series({s: fb.side_cost(s) for s in W})
parts = pd.DataFrame({"price": (W * ret).sum(axis=1), "fund": -(W * day(1).fillna(0)).sum(axis=1), "cost": -cost.sum(axis=1)}) * 100
parts["net"] = parts.sum(axis=1)
parts.to_csv(HERE / "out/december.csv")
for a, b in (("2026-11-01", "2026-11-30"), ("2026-12-01", "2026-12-31")):
    x = parts[a:b]
    print(a[:7], len(x), "days |", " ".join(f"{k} {v:+.2f}%" for k, v in x.sum().items()), f"| days up {(x.net > 0).sum()} | gross {W[a:b].abs().sum(axis=1).mean():.2f} | "
          f"BTC {ret['BTCUSDT'][a:b].sum()*100:+.1f}% avg coin {ret[a:b].mean(axis=1).sum()*100:+.1f}% | long {(W.clip(lower=0)*ret)[a:b].sum().sum()*100:+.1f}% short {(W.clip(upper=0)*ret)[a:b].sum().sum()*100:+.1f}%")
sys.path[:0] = [str(HERE)]
import audit_book  # noqa: E402
import book  # noqa: E402

B = book.Book(seal=None)
R = audit_book.ens(B)
n = (B.pnl(R)["2026-11-01":"2026-11-29"] * 100)
print(f"research panel, November 1-29: {n.sum():+.2f}% vs live bars {parts.net['2026-11-01':'2026-11-29'].sum():+.2f}%, daily corr {n.corr(parts.net):.3f}")
