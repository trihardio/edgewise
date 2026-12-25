"""The day half's own rule on funds, on half-hour bars: noise band (four widths, checks at 10:00, 10:30 ... 15:30, out at the VWAP, flat at the close), half size after a fall of 1 to 1.5 noises, none after a bigger one;
then the fade of the band when the fund also opens lower. A check at the close of a bar fills at the next bar's open, the last exit at Yahoo's official close (half days: the last bar).
Writes data/grid30.npz (half-hour grids) and data/fund_*.parquet (positions and prices a half hour). Fresh data: nothing of IWM, TLT, USO, XLF, XLE, EEM, SLV, HYG, FXI was read by any earlier lab at this grain."""
import sys; from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"; NQ = H.parent / "nq_shares/data"
NEW = "IWM TLT USO XLF XLE EEM SLV HYG FXI".split(); SEEN = "SMH GLD QQQ SPY".split()
HALFSPR = dict(GLD=.01, SMH=.02, QQQ=.01, SPY=.01)            # dollars a side beyond the fee; one-cent-wide funds 0.005
WID = (.5, .75, 1., 1.25)

def grid(s):
    fs = sorted((D / "lse").glob(f"{s}_30m_*.parquet")) if s in NEW else sorted([*NQ.glob(f"{s}_5m_*.parquet"), *NQ.glob(f"{s}_1m_*.parquet")]); have = {f.stem[-4:] for f in fs if "_1m_" in f.name}; A = []
    for f in fs:
        if "_5m_" in f.name and f.stem[-4:] in have: continue
        x = pd.read_parquet(f, columns=["time", "open", "high", "low", "close", "volume"]); t = pd.DatetimeIndex(x.time).tz_convert("America/New_York").tz_localize(None); m = t.hour * 60 + t.minute; k = (m >= 570) & (m < 960)
        x, t, m = x[k], t[k], m[k]; x = x.assign(day=t.normalize(), k=(m - 570) // 30, pv=(x.high + x.low + x.close) / 3 * x.volume); A.append(x.groupby(["day", "k"]).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"), pv=("pv", "sum")).reset_index())
    a = pd.concat(A).drop_duplicates(["day", "k"], keep="last"); days = pd.DatetimeIndex(sorted(a.day.unique())); g = {}
    for c in ("o", "h", "l", "c", "v", "pv"): z = np.full((len(days), 13), np.nan); z[days.get_indexer(a.day), a.k.to_numpy(int)] = a[c]; g[c] = z
    y = pd.read_parquet(D / f"yh_{s}.parquet"); n = (~np.isnan(g["c"])).sum(1); ok = (n >= 6) & days.isin(y.index); g = {k: v[ok] for k, v in g.items()}; days = days[ok]; n = n[ok]; g["days"], g["n"] = days, n
    y = y.reindex(days); last = pd.DataFrame(g["c"]).ffill(axis=1).to_numpy()[:, -1]; r = last / y.Close.to_numpy(); g["scale"] = pd.Series(r).rolling(21, center=True, min_periods=1).median().to_numpy(); g["off"] = y.Close.to_numpy() * g["scale"]; g["div"] = y.Dividends.fillna(0).to_numpy() * g["scale"]
    g["bad"] = np.abs(g["off"] / last - 1); g["off"] = np.where(g["bad"] < .01, g["off"], last); g["half"] = np.isnan(g["c"][:, 8:]).all(1); return g

def rule(g, first=0):
    """wanted position during each half hour (13 columns), band and fade apart"""
    c = pd.DataFrame(g["c"]).ffill(axis=1).to_numpy(); op = g["o"][:, 0]; op = np.where(np.isnan(op), c[:, 0], op); full = np.flatnonzero(~g["half"]); n = len(c); vw = np.nancumsum(g["pv"], 1) / np.maximum(np.nancumsum(g["v"], 1), 1e-9); ab = np.abs(c / op[:, None] - 1); band, fade = np.zeros((n, 13)), np.zeros((n, 13)); z_ = np.full(n, np.nan)
    for i, t in enumerate(full):
        if i < 15: continue
        no = ab[full[i - 14:i]].mean(0); p, q = full[i - 1], full[i - 2]; dv = lambda a, b: g["div"][a + 1:b + 1].sum(); f = lambda a: g["scale"][t] / g["scale"][a] if False else 1.
        pc = g["off"][p] - dv(p, t); z = (g["off"][p] / (g["off"][q] - dv(q, p)) - 1) / no[12]; z_[t] = z; hi, lo = max(op[t], pc), min(op[t], pc); pos = np.zeros(13)
        for w in WID:
            h = 0
            for j in range(first, 12):
                x = c[t, j]
                if (h > 0 and x < vw[t, j]) or (h < 0 and x > vw[t, j]): h = 0
                if h == 0: h = 1 if x > hi * (1 + w * no[j]) else -1 if x < lo * (1 - w * no[j]) else 0
                pos[j + 1] += h / 4
        band[t] = pos * (1 if z > -1 else .5 if z > -1.5 else 0); fade[t] = -pos * float(z < -1.5 and op[t] < pc)
    return band, fade, z_

def price(g): o = pd.DataFrame(np.c_[g["o"], g["off"]]).bfill(axis=1).to_numpy().copy(); o[:, 13] = g["off"]; return o
def cost_ps(s, g, yr=None):
    """dollars a share a side: IBKR tiered commission and venue fee, sale fees spread over both sides, half the spread"""
    return .0067 + HALFSPR.get(s, .005) + g["o"][:, 0] * 10e-6
def pnl(s, g, pos, mult=1.):
    p = price(g); d = np.diff(p, axis=1); op = p[:, 0]; tr = np.abs(np.diff(np.c_[np.zeros(len(pos)), pos, np.zeros(len(pos))], axis=1)).sum(1); return pd.Series((np.nansum(pos * d, 1) - tr * cost_ps(s, g) * mult) / op, g["days"]).fillna(0), pd.Series(tr, g["days"])
def st(r, a="2020", b="2026"): r = r[a:b]; e = (1 + r).cumprod(); return f"{100 * (e.iloc[-1] ** (252 / len(r)) - 1):5.1f}% SR {r.mean() / r.std() * 252 ** .5:5.2f} dd {100 * (e / e.cummax() - 1).min():5.1f}"
def yrs(r): return " ".join(f"{100 * ((1 + x).prod() - 1):+.0f}" for _, x in r.groupby(r.index.year))
if __name__ == "__main__":
    P1, P2, Z = {}, {}, {}
    for s in SEEN + NEW:
        g = grid(s); b, f, z = rule(g); pos = b + f; r, tr = pnl(s, g, pos); r2, _ = pnl(s, g, pos, 2.); r0, _ = pnl(s, g, pos, 0.); P1[s], P2[s] = r, r2; Z |= {f"{s}_{k}": np.asarray(v if k != "days" else v.values.astype("datetime64[D]")) for k, v in g.items()} | {f"{s}_pos": pos}
        flat = np.nanmean((g["h"] == g["l"])); print(f"{s:4s} days {len(r)} {r.index[0].date()}..{r.index[-1].date()} missing bars {np.isnan(g['c'][~g['half']]).mean():.3f} flat {flat:.3f} close off>1% {int((g['bad'] >= .01).sum())} cost bp/side {1e4 * np.nanmedian(cost_ps(s, g) / g['o'][:, 0]):.2f} turn {tr.mean():.2f}\n     net {st(r)} | gross {st(r0)} | 2x {st(r2)} | 23-26 {st(r, '2023')} | {yrs(r['2020':])}", flush=True)
    pd.DataFrame(P1).to_parquet(D / "funds_1.parquet"); pd.DataFrame(P2).to_parquet(D / "funds_2.parquet"); np.savez_compressed(D / "grid30.npz", **Z)
