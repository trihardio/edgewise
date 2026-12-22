"""Flow Book overlays. overlay.py [design|sealed] [name ...]. Gross goes to g at the open of the second hour after nothing: event hour i closes, trade at the open of i+1."""
import sys
import numpy as np
import pandas as pd
import events as V
H = V.H
START = pd.Timestamp("2020-09-01", tz="UTC")
# name: (events, hours, gross kept). Chosen from out/map_flow_design.csv: book loses money after the event, both quarter halves below usual, luck <= 5%
VERS = {"DOM+ flat 24": (["DOM+"], 24, 0), "DOMv+ flat 24": (["DOMv+"], 24, 0), "VOL- flat 24": (["VOL-"], 24, 0), "MACRO flat 24": (["MACRO"], 24, 0),
        "MACRO flat 72": (["MACRO"], 72, 0), "CASC- flat 24": (["CASC-"], 24, 0), "SWEEP+ flat 72": (["SWEEP+"], 72, 0), "LIQ flat 168": (["LIQ"], 168, 0),
        "LIQ flat 72": (["LIQ"], 72, 0), "LIQ half 168": (["LIQ"], 168, .5), "DOMv+ half 24": (["DOMv+"], 24, .5), "any down shock flat 24": (["DOMv+", "CASC-", "VOL-", "LIQ"], 24, 0)}


def gate(n, ev, hrs, g, pre=0):
    a = np.ones(n)
    for i in ev: a[max(i + 1 - pre, 0): i + 1 + hrs] = g
    return a


def apply(h, a, k=1.0):
    """Hourly P&L of the book scaled by a; every change of a trades the book's gross at taker cost, slippage doubled on the way out."""
    da = np.diff(np.r_[1.0, a])
    side = h.side.to_numpy(); gr = h.gross.to_numpy()
    leave, back = np.clip(-da, 0, None), np.clip(da, 0, None)
    return h.pnl.to_numpy() * a - k * (leave * (2 * side - 5e-4 * gr) + back * side)


def stat(p, idx):
    s = pd.Series(p, idx)[START:]; d = s.groupby(s.index.floor("D")).sum()
    eq = (1 + d).cumprod()
    return d.mean() / d.std() * 365 ** .5, d.mean() * 36500, -(eq / eq.cummax() - 1).min() * 100, d


def luck(h, ev, hrs, g, rng, n=500, pre=0):
    lo = h.index.searchsorted(START); L = len(h) - lo; e = ev[ev >= lo] - lo; out = []
    for s in rng.integers(48, L - 48, n):
        sr, yr, dd, _ = stat(apply(h, gate(len(h), lo + (e + s) % L, hrs, g, pre)), h.index); out.append((sr, yr, dd))
    return np.array(out)


def show(nm, h, ev, hrs, g, rng, pre=0, n=500):
    a = gate(len(h), ev, hrs, g, pre); lo = h.index.searchsorted(START)
    sr, yr, dd, d = stat(apply(h, a), h.index); s2 = stat(apply(h, a, 2.0), h.index)
    free = stat(h.pnl.to_numpy() * a, h.index)
    R = luck(h, ev, hrs, g, rng, n, pre); q = d.index.quarter % 2 == 1
    f = lambda z: z.mean() / z.std() * 365 ** .5  # noqa: E731
    return dict(version=nm, events=int((ev >= lo).sum()), off_pct=(a[lo:] < 1).mean() * 100, sr=sr, yr=yr, dd=dd, sr_free_trading=free[0], sr_switch2x=s2[0],
                rand_sr_mean=R[:, 0].mean(), rand_sr_p95=np.percentile(R[:, 0], 95), sr_pct=(R[:, 0] <= sr).mean() * 100, rand_dd_p5=np.percentile(R[:, 2], 5), sr_odd=f(d[q]), sr_even=f(d[~q]))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "design"
    M = V.Mkt(mode); E = V.market(M); h = pd.read_parquet(H / f"cache/flow_{mode}.parquet"); rng = np.random.default_rng(5)
    sr, yr, dd, d = stat(h.pnl.to_numpy(), h.index); q = d.index.quarter % 2 == 1
    print(f"BASE sr {sr:.2f} yr {yr:.1f}% dd {dd:.1f}% odd {d[q].mean()/d[q].std()*365**.5:.2f} even {d[~q].mean()/d[~q].std()*365**.5:.2f}; one full exit and return costs {(3*h.side - 5e-4*h.gross)[START:].mean()*100:.3f}% of the account")
    rows = []
    for nm, (evs, hrs, g) in VERS.items():
        ev = np.unique(np.concatenate([E[e] for e in evs])); rows.append(show(nm, h, ev[ev < len(h)], hrs, g, rng))
    rows.append(show("MACRO flat 24, out 2h before", h, E["MACRO"], 24, 0, rng, pre=2))
    r = pd.DataFrame(rows); r.to_csv(H / f"out/overlay_flow_{mode}.csv", index=False)
    print(r.round(2).to_string(index=False))
