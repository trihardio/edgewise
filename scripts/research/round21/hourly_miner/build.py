"""Hourly panel for the miner, one chunk a year (45 warm-up days before 1 January). build.py daily | build.py 2020 2021 ...
Row t = the hourly bar that opens at t; every fact is known when that bar closes. net[t] = open t to open t+1, less funding settled at t+1. Weights of row t trade at the open of t+1.
Members: the 100 coins with the highest 30-day median daily volume at the start of that day, dead coins included."""
import json, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np, pandas as pd  # noqa: E402
ME = Path(__file__).resolve().parent; RS = ME.parents[1]; ROOT = ME.parents[3]; D = ME / "data"; D.mkdir(exist_ok=True)
P2, DEC, CA = RS / "round16/p2_data", RS / "round19/ml_crypto/data", ROOT / "data/cache/binance_vision"
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}; H = pd.Timedelta(hours=1); END = pd.Timestamp("2026-12-22", tz="UTC")
U = pd.read_csv(P2 / "universe.csv", parse_dates=["first_traded_bar", "last_traded_bar"]); U = U[(U.exchange == "binance") & ~U.not_a_coin & U.last_traded_bar.notna()].drop_duplicates("symbol").set_index("symbol")
_dec = {}
def dec(k):
    if k not in _dec: _dec[k] = pd.read_parquet(DEC / f"dec_{k}.parquet")
    return _dec[k]
def bars(s, cols=("open", "high", "low", "close", "quote_volume", "taker"), a=None):
    r = U.loc[s]; x = pd.read_parquet(P2 / f"binance/1h/{s}.parquet", columns=list(cols)); x = x[(x.index >= r.first_traded_bar) & (x.index <= r.last_traded_bar)]
    if a is not None: x = x[x.index >= a]
    d = dec("h")
    if s in d.index.get_level_values(0) and r.last_traded_bar >= pd.Timestamp("2026-11-30 20:00", tz="UTC"):
        y = d.loc[s]; y = y.assign(quote_volume=y.qv, taker=y.tb / y.qv.where(y.qv > 0))[list(cols)]; x = pd.concat([x, y[y.index > x.index[-1]] if len(x) else y])
    return x


class Store:
    """Facts go straight to disk, one after the other, so a year never sits in memory whole."""
    def __init__(s, out, w0): s.f, s.w0, s.names, s.out = open(out / "X.raw", "wb"), w0, [], out
    def __setitem__(s, k, v): v = np.array(v[:, s.w0:], np.float32); v[~np.isfinite(v)] = np.nan; s.names.append(k); s.shape = v.shape; s.f.write(v.tobytes())
    def close(s):
        s.f.close()
        with open(s.out / "X.tmp", "wb") as g, open(s.out / "X.raw", "rb") as r: np.lib.format.write_array_header_1_0(g, dict(descr="<f4", fortran_order=False, shape=(len(s.names), *s.shape))); shutil.copyfileobj(r, g)
        (s.out / "X.tmp").rename(s.out / "X.npy"); (s.out / "X.raw").unlink()


def daily():
    q = {}
    for s in U.index:
        x = bars(s, ("quote_volume",)).quote_volume; q[s] = x.groupby(x.index.floor("D")).sum()
    q = pd.DataFrame(q).sort_index().astype(np.float32); q.to_parquet(D / "daily_qv.parquet"); print("daily", q.shape)


def ranks():
    q = pd.read_parquet(D / "daily_qv.parquet"); ix = pd.date_range(q.index[0], q.index[-1] + pd.Timedelta(days=1), freq="D"); q = q.reindex(ix)
    med = q.rolling(30, min_periods=20).median().shift(1); age = q.notna().cumsum().shift(1); ok = (age >= 30) & (med >= 2e6); rk = med.where(ok).rank(axis=1, ascending=False); return med, age, rk


def chunk(Y):
    med, age, rk = ranks(); a = max(pd.Timestamp(f"{Y}-01-01", tz="UTC") - pd.Timedelta(days=45), pd.Timestamp("2020-02-15", tz="UTC")); b = min(pd.Timestamp(f"{Y + 1}-01-01", tz="UTC"), END); a0 = a - pd.Timedelta(days=62)
    m = rk[a:b - H] <= 100; S = [s for s in rk.columns if m[s].any()]; ix = pd.date_range(a0, b - H, freq="h"); T, N = len(ix), len(S); w0 = int(ix.searchsorted(a)); print(Y, "coins", N, "hours", T - w0, flush=True)
    A = {k: np.full((N, T), np.nan, np.float32) for k in ("open", "high", "low", "close", "quote_volume", "taker", "pay", "fu", "pr", "sq", "ts")}
    miss = {"premium": 0, "spot": 0, "funding": 0}
    for i, s in enumerate(S):
        x = bars(s, a=a0).reindex(ix)
        for k in x.columns: A[k][i] = x[k].to_numpy(np.float32)
        f = P2 / f"binance/funding/{s}.parquet"; g = []
        if f.exists():
            z = pd.read_parquet(f); g.append(pd.Series(z[[c for c in z.columns if "rate" in c.lower()][0]].to_numpy(float), z.index if isinstance(z.index, pd.DatetimeIndex) else pd.to_datetime(z.iloc[:, 0], utc=True)))
        d = dec("f")
        if s in d.index.get_level_values(0): z = d.loc[s].f; g.append(z[z.index >= pd.Timestamp("2026-12-01", tz="UTC") - pd.Timedelta(minutes=5)])
        if g:
            z = pd.concat(g); z.index = z.index.round("h"); z = z[~z.index.duplicated(keep="last")].sort_index(); gap = pd.Series(z.index, z.index).diff().dt.total_seconds().div(3600).clip(1, 8).fillna(8)
            A["pay"][i] = z.reindex(ix + H).fillna(0).to_numpy(); A["fu"][i] = (z * 8 / gap).reindex(ix, method="ffill", limit=12).to_numpy()
        else: miss["funding"] += 1; A["pay"][i] = 0
        f = CA / f"premium_1h/{s}.parquet"; g = [pd.read_parquet(f, columns=["p_close"]).p_close] if f.exists() else []
        d = dec("p")
        if s in d.index.get_level_values(0): z = d.loc[s]; z = z[z.columns[-1]] if "p" not in z else z.p; g.append(z)
        if g: z = pd.concat(g); z = z[~z.index.duplicated(keep="first")]; A["pr"][i] = z.reindex(ix).to_numpy(np.float32)
        else: miss["premium"] += 1
        f = next((p for n in (s, s.replace("1000000", "", 1), s.replace("1000", "", 1)) if (p := CA / f"spot_1h/{n}.parquet").exists()), None)
        if f is not None:
            z = pd.read_parquet(f, columns=["quote_volume", "trades"]); z = z[~z.index.duplicated()].reindex(ix); q = z.quote_volume.where(z.quote_volume > 0).to_numpy(); A["sq"][i] = q; A["ts"][i] = np.log(q / z.trades.to_numpy())
        else: miss["spot"] += 1
    print("coins without", miss, flush=True)
    day = pd.DatetimeIndex(ix.floor("D")); g = lambda x: x.reindex(day)[S].to_numpy(np.float32).T  # noqa: E731
    md, ag, rank = g(med), g(age), g(rk); o, h, l, c, q, tk = (A[k] for k in ("open", "high", "low", "close", "quote_volume", "taker")); live = np.isfinite(c) & (q > 0); u = (rank <= 100) & live
    nx = np.full_like(o, np.nan); nx[:, :-1] = o[:, 1:]; nx = np.where(np.isfinite(nx), nx, c); ret = np.nan_to_num(nx / o - 1).astype(np.float32); net = (ret - np.where(np.isfinite(o), A["pay"], 0)).astype(np.float32)
    F = lambda x: pd.DataFrame(x.T)  # noqa: E731
    B = lambda x: x.to_numpy(np.float32).T  # noqa: E731
    rs = lambda x, n, mn=None: B(F(x).rolling(n, min_periods=mn or max(2, int(n * .6))).sum())  # noqa: E731
    lc = np.log(c); r = np.full_like(lc, np.nan); r[:, 1:] = np.diff(lc, axis=1); r = np.clip(r, -1, 1); mk = np.nanmean(np.where(u, r, np.nan), 0) if u.any(0).all() else pd.DataFrame(np.where(u, r, np.nan)).mean().to_numpy(); mk = np.nan_to_num(mk).astype(np.float32); ms = pd.Series(mk)
    n = 720; cov = rs(r * mk, n, 240) / n; be = np.clip(cov / (ms.rolling(n, min_periods=240).var().to_numpy(np.float32) + 1e-12), -1, 4); be = np.concatenate([np.full((N, 1), np.nan, np.float32), be[:, :-1]], 1)
    vo = B(F(r).rolling(n, min_periods=240).std()); rm, rb = r - mk, r - np.nan_to_num(be, nan=1.) * mk; tk = tk - .5; sf = 2 * tk * q; hour = ix.hour.to_numpy(); out = D / f"c{Y}"; out.mkdir(exist_ok=True); X = Store(out, w0)
    hrs = lambda k: np.isin(hour, k).astype(np.float32)  # noqa: E731
    X["r"], X["rm"], X["rb"], X["lc"], X["lh"], X["ll"] = r, rm, rb, lc, np.log(h), np.log(l); X["hl"] = np.log(h / l); X["clv"] = np.where(h > l, (2 * c - h - l) / np.where(h > l, h - l, 1), np.where(np.isfinite(c), 0, np.nan)); X["up"] = np.log(h / np.maximum(o, c)); X["dn"] = np.log(np.minimum(o, c) / l)
    X["lqv"] = np.log(np.where(q > 0, q, np.nan)); X["tk"] = tk; X["sf"] = np.clip(sf / (md / 24), -20, 20); X["fu"], X["pr"], X["ts"] = A["fu"], A["pr"], A["ts"]; X["sq"] = np.log(A["sq"] / np.where(q > 0, q, np.nan)); zr = np.clip(rb / vo, -20, 20); X["zr"] = zr
    # sessions, last 24 hours: taker share and return inside one part of the clock
    for k, hh in dict(us=range(13, 21), as_=range(0, 8), fn=(23, 0, 7, 8, 15, 16)).items(): w = hrs(list(hh)); X[f"tk{k}"] = rs(sf * w, 24) / rs(q * w, 24); X[f"r{k}"] = rs(rb * w, 24)
    for k, w in (("up", r > 0), ("dn", r < 0)): e = rs(q * w, 24); X[f"tk{k}"] = np.where(e > 0, rs(sf * w, 24) / np.where(e > 0, e, 1), np.nan)
    # the clock ahead: what this coin did in the NEXT 8 clock hours on earlier days (row t looks at the days before, hours t+1..t+8)
    def ahead(x, days):
        e = rs(x, 8); out = np.zeros_like(e); k = np.zeros_like(e)
        for d in range(1, days + 1): L = 24 * d - 8; v = np.full_like(e, np.nan); v[:, L:] = e[:, :T - L]; ok = np.isfinite(v); out += np.where(ok, v, 0); k += ok
        return np.where(k >= max(1, .6 * days), out / np.maximum(k, 1), np.nan).astype(np.float32)
    X["s1"], X["s7"], X["s20"], X["t7"] = ahead(rm, 1), ahead(rm, 7), ahead(rm, 20), ahead(tk, 7)
    # market jumps: an hour in which the average coin moves 3 of its own 30-day sigmas
    sd = ms.rolling(n, min_periods=240).std().shift(1).to_numpy(); J = np.nan_to_num(np.abs(mk) > 3 * sd) & np.isfinite(sd); sg = np.sign(mk); last = np.maximum.accumulate(np.where(J, np.arange(T), -1)); since = np.arange(T) - last; cum = np.cumsum(np.nan_to_num(rb), 1, dtype=np.float64); ok = (last > 0) & (since <= 72)
    X["jc"] = np.where(ok & np.isfinite(c), (cum - cum[:, np.maximum(last - 1, 0)]) * sg[np.maximum(last, 0)], np.nan); X["jh"] = np.where(ok & np.isfinite(c), np.nan_to_num(rb)[:, np.maximum(last, 0)] * sg[np.maximum(last, 0)], np.nan)
    aft = ((since >= 1) & (since <= 24) & (last > 0)).astype(np.float32) * sg[np.maximum(last, 0)]; X["jf"] = rs(rb * aft, 1440, 400); jm = np.where(J, mk, 0).astype(np.float32); X["jb"] = rs(r * jm, 1440, 400) / (pd.Series(jm * mk).rolling(1440, min_periods=400).sum().to_numpy(np.float32) + 1e-9) - be
    # the coin's own last jump: 4 sigmas against the market
    own = np.abs(np.nan_to_num(zr)) > 4; lo = np.maximum.accumulate(np.where(own, np.arange(T), -1), 1); so = np.arange(T) - lo; at = np.maximum(lo, 0); sgn = np.sign(np.take_along_axis(np.nan_to_num(rb), at, 1)); X["oc"] = np.where((lo > 0) & (so <= 168) & np.isfinite(c), (cum - np.take_along_axis(cum, at, 1)), np.nan); X["od"] = np.where((lo > 0) & np.isfinite(c), sgn * np.exp(-so / 24), np.nan)
    X["sz"], X["ag"], X["be"], X["vo"] = np.log(md), np.log(ag), be, vo
    X["Ktk"] = rs(sf, 168) / rs(q, 168); X["Kfu"] = B(F(A["fu"]).rolling(72, min_periods=40).mean()); X["Kpr"] = B(F(A["pr"]).rolling(168, min_periods=90).mean())
    names = X.names; X.close()
    # market states 1 / 0 / nan
    med30 = lambda x: pd.Series(x) > pd.Series(x).rolling(720, min_periods=240).median().shift(1)  # noqa: E731
    r24 = rs(r, 24); u_ = np.where(u, r24, np.nan); ib = S.index("BTCUSDT"); bt = pd.Series(lc[ib]); mf = pd.DataFrame(np.where(u, A["fu"], np.nan)).mean().to_numpy(); fut = ix + H
    St = dict(us=np.isin(fut.hour, range(13, 21)), asia=fut.hour < 8, prefund=np.isin(fut.hour % 8, (6, 7)), postfund=np.isin(fut.hour % 8, (0, 1)), weekend=fut.dayofweek >= 5, jup=(last > 0) & (since <= 24) & (sg[np.maximum(last, 0)] > 0), jdn=(last > 0) & (since <= 24) & (sg[np.maximum(last, 0)] < 0), quiet=since > 72,
              breadth=pd.DataFrame(u_ > 0).where(np.isfinite(u_)).mean() > .5, volhi=med30(ms.rolling(24).std().to_numpy()), disp=med30(pd.DataFrame(u_).std().to_numpy()), fundhi=med30(mf), btc7=bt > bt.shift(168), btc24=bt > bt.shift(24))
    np.save(out / "state.npy", np.stack([np.asarray(v, np.float32) for v in St.values()])[:, w0:])
    for k, v in (("net", net), ("ret", ret), ("uni", u.astype(np.uint8)), ("rank", rank)): np.save(out / f"{k}.npy", v[:, w0:])
    np.save(out / "side.npy", np.array([7e-4 if s in MAJ else 15e-4 for s in S], np.float32)); np.save(out / "mk.npy", mk[w0:]); np.save(out / "idx.npy", ix[w0:].tz_localize(None).to_numpy("datetime64[s]"))
    json.dump(dict(names=names, cols=S, states=list(St), year=Y), open(out / "meta.json", "w"))
    uu = u[:, w0:]; print("members/hour", uu.sum(0).mean().round(1), "jumps", int(J[w0:].sum()), "net extremes", net[:, w0:].min().round(3), net[:, w0:].max().round(3)); X = np.load(out / "X.npy", mmap_mode="r"); print("missing % among members:", " ".join(f"{k}:{np.isnan(X[j][uu]).mean() * 100:.0f}" for j, k in enumerate(names)), flush=True)


if __name__ == "__main__":
    for a in sys.argv[1:]: daily() if a == "daily" else chunk(int(a))
