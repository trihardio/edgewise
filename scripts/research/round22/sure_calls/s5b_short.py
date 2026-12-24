"""The US 'do not hold' call sold short for real: surest 5% of small companies, borrow fee as calibrated on IBKR's list, IWM against it (lab nasdaq_small's simulator, positions never resized)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "nasdaq_small"))
import short22 as SH
from short22 import *

sys.path.insert(0, str(HERE))
import curves as C2


def st(r):
    r = r[D0:]
    d = pd.DatetimeIndex(days)[D0:]
    s = pd.Series(np.asarray(r)[: len(d)], d)["2015":]
    c = (1 + s).cumprod()
    y = (1 + s).groupby(s.index.year).prod() - 1
    return f"{100 * (c.iloc[-1] ** (252 / len(s)) - 1):5.1f}% Sh {s.mean() / s.std() * 252 ** .5:5.2f} fall {100 * (c / c.cummax() - 1).min():6.1f} | " + " ".join(f"{k % 100}:{100 * v:.0f}" for k, v in y.items()), s


if __name__ == "__main__":
    for hz in (63, 126):
        d = pd.read_parquet(HERE / f"data/s5_worse_than_IWM_{hz}.parquet", columns=["t", "end", "p", "hit", "j", "mc"])
        for lo in (1.5e7, 3e8):
            x = C2.surest(d[d.mc >= np.log10(lo)], 2015, .05)
            k = np.searchsorted(days, x.t.to_numpy().astype("datetime64[D]")) + 1
            m = k < T - 2
            e = pd.DataFrame(dict(j=x.j.to_numpy()[m], ent=k[m], io=False, sc=-x.p.to_numpy()[m]))
            e["hs"] = spread(e.j.values, e.ent.values, 10 ** x.mc.to_numpy()[m])
            fee = np.array([FE[a - 1, b] for a, b in zip(e.ent, e.j)])
            for cap_ in (9., .10, .03):
                q = e[np.nan_to_num(fee, nan=.5) <= cap_]
                for n in (40, 100):
                    r = SH.short(q, H=hz, n=n)
                    r0 = r[0] if isinstance(r, tuple) else r
                    print(f"hold {hz} size over ${lo / 1e6:.0f}m fee under {cap_:.0%} slots {n}: calls {len(q)} median fee {100 * np.nanmedian(fee):.1f}%", st(r0)[0], flush=True)
