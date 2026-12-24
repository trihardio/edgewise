"""Venue Fade rebuild, step 1: hourly opens of every Binance coin perp, funding and per-event paths. Own code, raw files only."""
import re, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent; R = H.parents[1]; P = R / "round16/p2_data"; D = H / "data"
T = pd.date_range("2020-01-01", "2026-11-30 23:00", freq="h", tz="UTC")
base = lambda s: re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", s[:-4])
# coins Upbit delisted later, from its public notices (round 19 review): notice date
GONE = {'IP':'2025-08-08','OMNI':'2025-07-29','RVN':'2025-06-05','SOPH':'2025-05-28','OM':'2025-05-21','BONK':'2024-11-20','DRIFT':'2024-11-08','UXLINK':'2024-09-03','GAL':'2024-07-11','STG':'2024-05-30','BLUR':'2023-06-27'}
if __name__ == "__main__":
    S = sorted(f.stem for f in (P / "binance/1h").glob("*USDT.parquet"))
    v = pd.read_csv(R / "round19/events/data/venue_first.csv", parse_dates=["first"])
    v["entry"] = v["first"].dt.normalize() + pd.to_timedelta(np.where(v.venue == "bithumb", 2, 1), unit="D")
    g = pd.DataFrame([("upbit", c, pd.NaT, pd.Timestamp(d) + pd.Timedelta(days=2)) for c, d in GONE.items()], columns=v.columns)
    print("already in list:", sorted(set(g.coin) & set(v[v.venue == "upbit"].coin)))
    v["src"] = "list"; g["src"] = "notice"
    v = pd.concat([v, g[~g.coin.isin(v[v.venue == "upbit"].coin)]], ignore_index=True)
    B = {}
    for s in S: B.setdefault(base(s), []).append(s)
    OP = np.lib.format.open_memmap(D / "open.npy", "w+", np.float32, (len(T), len(S))); E = []; paths = {}
    for j, s in enumerate(S):
        d = pd.read_parquet(P / f"binance/1h/{s}.parquet", columns=["open", "high", "close", "quote_volume"])
        tr = d.index[d.quote_volume > 0]; d = d.loc[tr[0]:tr[-1]]
        OP[:, j] = d.open.reindex(T).to_numpy(np.float32)
        ev = v[v.coin == base(s)]
        if ev.empty: continue
        f = P / f"binance/funding/{s}.parquet"
        fu = pd.read_parquet(f).rate if f.exists() else pd.Series(dtype=float, index=pd.DatetimeIndex([], tz="UTC"))
        fu.index = fu.index.round("s").floor("h"); fu = fu.groupby(level=0).sum()
        for r in ev.itertuples():
            t = r.entry.tz_localize("UTC")
            if t < T[0] or t not in d.index: continue
            w = d.loc[t - pd.Timedelta(hours=72): t - pd.Timedelta(hours=1)]
            age = (t - d.index[0]).days
            q = w.quote_volume.sum()
            if age < 21 or q < 3e6: continue
            x = d.loc[t: t + pd.Timedelta(days=30)]
            x = x.reindex(pd.date_range(t, periods=721, freq="h"))
            k = len(E); paths[k] = np.vstack([x.open, x.high, x.close, fu.reindex(x.index).fillna(0)]).astype(float)
            E.append((r.venue[0].upper(), r.coin, s, t, float(w.close.iloc[-1] / w.open.iloc[0] - 1), q, age, r.src, f.exists()))
    e = pd.DataFrame(E, columns="ven coin sym t jump qv age src fund".split())
    e.to_parquet(D / "vf_events.parquet"); np.savez_compressed(D / "vf_paths.npz", **{str(k): p for k, p in paths.items()})
    pd.Series(S).to_csv(D / "syms.csv", index=False, header=["s"])
    print(len(S), "perps;", len(e), "events", e.ven.value_counts().to_dict()); print(e.groupby([e.t.dt.year, "ven"]).size().unstack().to_string())
    print("no funding:", (~e.fund).sum(), "from notices:", e[e.src == "notice"].coin.tolist())
