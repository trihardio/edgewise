"""Crash Net on 1-21 December 2026, 15m bars: the versions picked for 2026 and 2027 by both chains. Ranks come from the full hourly file (d3_fetch.py), top 40 only."""
import json, numpy as np, pandas as pd
from pathlib import Path
OUT = Path(__file__).parent / "data"; P2 = Path(__file__).resolve().parents[2] / "round16/p2_data/binance"
MS = [5, 7, 10, 14, 20]; SETS = {"5/10": [5, 10], "5/7/10/14": [5, 7, 10, 14], "7/10/14/20": [7, 10, 14, 20], "5": [5]}
days = pd.date_range("2026-12-01", "2026-12-21", tz="UTC"); RK = pd.read_parquet(OUT / "dec_rank.parquet"); B = {}; row = []
X = pd.read_parquet(Path(__file__).resolve().parents[2] / "round19/ml_crypto/data/dec_h.parquet", columns=["close"]).close; FULL = {f.stem for f in (OUT / "dec15").glob("*.parquet")}
def windows(s):   # coins fetched only around the hours that could fill an order (d4_windows.py); no funding on these
    k = {x[0]: x for f in (OUT / "dec_win").glob(f"{s}-*.json") for x in json.loads(f.read_text())}; k = [k[t] for t in sorted(k)]
    d = pd.DataFrame([[x[0], *map(float, x[1:5])] for x in k], columns="t open high low close".split()); d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True); d["fund"] = 0.0; return d
for s in json.load(open(OUT / "dec_need.json")):
    a = pd.concat([pd.read_parquet(P2 / "1h" / f"{s}.parquet", columns=["close"]).loc["2026-10-25":].close, X.loc[s]]); a = a[~a.index.duplicated()]
    vd = np.log(a).diff().rolling(720, min_periods=700).std().groupby(a.index.floor("D")).last().shift(1)
    row += [(D, s, vd[D], RK.at[D, s]) for D in days if D in vd.index and vd[D] > 0 and RK.at[D, s] <= 40]
    B[s] = pd.read_parquet(OUT / "dec15" / f"{s}.parquet") if s in FULL else windows(s)
U = pd.DataFrame(row, columns="day s v rk".split())
def ev(D, top):
    return U[(U.day == D) & (U.rk <= top)]
def run(st, H, top, six, through=.001):
    pnl = pd.Series(0., pd.date_range("2026-12-01", "2026-12-24", tz="UTC")); tr = []; cand = []
    for D in days:
        u = ev(D, top)
        for q in u.itertuples():
            d = B[q.s]; x = d[d.index.floor("D") == D]
            for m in SETS[st]:
                L = x.open * (1 - m * q.v); hit = x.index[x.low <= L * (1 - through)]
                for t in hit: cand.append((t, q.s, m, L[t], x.open[t], 1 / (top * len(SETS[st]))))
    cand.sort(); busy = {}; i = 0
    while i < len(cand):
        j = i
        while j < len(cand) and cand[j][0] == cand[i][0]: j += 1
        new = [c for c in cand[i:j] if busy.get((c[1], c[2]), pd.Timestamp(0, tz="UTC")) <= c[0]]; few = six and len({c[1] for c in new}) < 6
        for t, s, m, L, o, w in new:
            d = B[s]; n = 1 if few else H * 4; p = d.loc[t + pd.Timedelta(minutes=15): t + pd.Timedelta(minutes=15 * n)]; T = L + .8 * (o - L)
            if p.empty: continue
            hi = p.iloc[:-1] if len(p) == n else p; k = hi.index[hi.high >= T * 1.001] if not few else []
            if len(k): te, X, c = k[0], T, .0002; free = te + pd.Timedelta(minutes=15)
            else: te = p.index[-1]; X = p.open.iloc[-1]; c = .0005 + (.0002 if s in ("BTCUSDT", "ETHUSDT") else .001); free = te
            r = X / L - 1 - .0002 - c * X / L - d.fund.loc[t + pd.Timedelta(minutes=1):te].sum(); busy[s, m] = free; tr.append((t, s, m, r, w, len(new))); pnl[te.floor("D")] += r * w
        i = j
    return pnl[:22], pd.DataFrame(tr, columns="t s m r w n".split())
if __name__ == "__main__":
    print("coins that could be hit:", len(B), "with all bars", len(FULL & set(B)), "| BTC 1-21 Dec", round(X.loc["BTCUSDT"].iloc[-1] / X.loc["BTCUSDT"].iloc[0] - 1, 3))
    for v in [("5/10", 12, 40, 1), ("5/10", 12, 40, 0), ("5/7/10/14", 1, 20, 0), ("5/7/10/14", 1, 20, 1), ("5/7/10/14", 12, 40, 0)]:
        p, t = run(*v); print(v, "ret", round(100 * p.sum(), 2), "% trades", len(t), "win", round((t.r > 0).mean(), 2), "mean", round(t.r.mean() * 1e4), "bp; days with 10+ coins", int((t.groupby(t.t.dt.floor("D")).s.nunique() >= 10).sum()), "worst day", round(100 * p.min(), 2))
        if v == ("5/10", 12, 40, 0): p.to_csv(OUT / "dec_lab2027.csv")
