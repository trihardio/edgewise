"""Failed-bounce short, hedged: the D-graded bear rally fade without its BTC gate, stop and target.
Short a liquid coin in a 4h downtrend when RSI(14) falls back through a level, hold for days, BTC long of the same size."""
import itertools, pickle
from common import *
from edgewise.ta import indicators as ind
import trades_book as T
rank = rank_daily(); idx = T.idx; N = T.N


def bars():
    p = DATA / "rally_bars.pkl"
    if p.exists():
        return pickle.load(open(p, "rb"))
    out = {}
    for k in T.KEYS:
        d = resample(hourly(k), "4h"); c = d["close"]
        e = ((d.index - idx[0]).total_seconds() // 3600).astype(int).to_numpy() + 4
        rk = rank[k].reindex(idx[np.minimum(e, N - 1)].floor("D") - pd.Timedelta(days=1)).to_numpy(np.float32)
        out[k] = dict(e=e, rk=rk, rsi=ind.rsi(c, 14).to_numpy(np.float32), dist={n: (c / ind.ema(c, n) - 1).to_numpy(np.float32) for n in (100, 200, 300)})
    pickle.dump(out, open(p, "wb")); return out


BARS = bars()


def signals(level, ema, top, side="S", lo=1, trig=True):
    """side S: downtrend and RSI falls back under level. side L: uptrend and RSI climbs back over 100-level."""
    rows = []
    for k, b in BARS.items():
        r, ds = b["rsi"], b["dist"][ema]; p = np.concatenate([[np.nan], r[:-1]])
        s = (ds < 0) if side == "S" else (ds > 0)
        if trig:
            s = s & ((r < level) & (p >= level) if side == "S" else (r > 100 - level) & (p <= 100 - level))
        s = s & (b["rk"] >= lo) & (b["rk"] <= top) & (np.arange(len(r)) >= ema)
        i = np.flatnonzero(s); j = T.KI[k]; e = b["e"][i]; i, e = i[(e < N - 1) & (e <= T.end[j])], e[(e < N - 1) & (e <= T.end[j])]
        if len(i):
            rows.append(pd.DataFrame({"e": e, "k": j, "rank": b["rk"][i]}))
    x = pd.concat(rows); x = x[np.isfinite(T.px[x.k.to_numpy(), x.e.to_numpy()])]
    return x.sort_values(["e", "rank"])


def hold(x, h):
    x = x.copy(); x["w"] = np.minimum(np.minimum(x.e + h, N - 1), T.end[x.k] + 1); x = x[x.w > x.e]
    x["ret"] = T.px[x.k.to_numpy(), np.minimum(x.w, N - 1)].astype(float) / T.px[x.k.to_numpy(), x.e.to_numpy()] - 1
    return x


def book(x, h, sl=20, sd=-1, hedge=1, cost=1.0, **k):
    return T.account(T.slots(hold(x, h), sl), sl, sd, hedge, cost, **k)


if __name__ == "__main__":
    pd.set_option("display.width", 220); R, rows = {}, []
    for lv, em, top in itertools.product((55, 60, 65), (100, 200, 300), (30, 40, 60, 100)):
        x = signals(lv, em, top)
        for h in (168, 336, 504):
            r = book(x, h); R[lv, em, top, h] = r; rows.append(dict(lv=lv, ema=em, top=top, h=h, n=len(x), **T.stat(r, "2020-07"), sr2=T.stat(book(x, h, cost=2), "2020-07")["sr"]))
    t = pd.DataFrame(rows); t.to_csv(HERE / "rally_grid.csv", index=False); pd.to_pickle(R, DATA / "rally_R.pkl")
    print("versions", len(t), "median SR", round(t.sr.median(), 2), "share above 0:", (t.sr > 0).mean(), "median 2x", round(t.sr2.median(), 2))
    for c in ("lv", "ema", "top", "h"):
        print(c, t.groupby(c).sr.median().round(2).to_dict())
    print(t.sort_values("sr", ascending=False).head(5).round(2).to_string(index=False)); print(t[(t.lv == 60) & (t.ema == 200)].round(2).to_string(index=False))
    M = pd.DataFrame(R)
    ch = []
    for y in range(2021, 2027):
        past = M[M.index.year < y]["2020-07":]; b = (past.mean() / past.std()).idxmax(); ch.append(M[b][M.index.year == y]); print(y, b, end=" | ")
    print("\nROLLING", {k: v if isinstance(v, str) else round(v, 2) for k, v in T.stat(pd.concat(ch)).items()})
