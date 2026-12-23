"""The as-one seller on the round 19 REVIEWER's independent trade table (real listed strikes, his spreads, and a version filled at real prints: sells at the hour's low).
7-day structures only. Each January the version (structure x threshold) with the best Sharpe on every earlier week since July 2019 is traded."""
import warnings; warnings.filterwarnings("ignore")
import io, contextlib, pickle, sys
from lib import *
import lib as cl
def state_all():
    """State percentile known at the close of the day before: spot pairs to Aug 2020, perps after."""
    f = D / "state_all.parquet"
    if not f.exists():
        with contextlib.redirect_stdout(io.StringIO()): import fr1
        r, u = fr1.r, fr1.u80; x = r.where(u); m = x.mean(axis=1); z2 = ((r / r.rolling(30, min_periods=20).std()).where(u)).mean(axis=1) ** 2
        Fs = pd.DataFrame({"corr30": m.rolling(30).var() / x.rolling(30, min_periods=20).var().mean(axis=1), "corrz": z2.rolling(20).mean(), "corr90": z2.rolling(90, min_periods=60).mean()}); g = lambda F: sum(F[k].rolling(730, min_periods=180).rank(pct=True).shift(1) for k in Fs) / 3
        a, b = g(Fs), g(pd.read_parquet(D / "facts_one.parquet")); pd.concat([a[:"2020-08-30"], b["2020-08-31":]]).ffill(limit=5).rename("p").to_frame().to_parquet(f)
    return pd.read_parquet(f).p
def trades():
    sys.path.insert(0, str(R19 / "review_options")); O, SIG = pickle.load(open(R19 / "review_options/data/mine.pkl", "rb")); st = state_all(); o = []
    for c in O:
        for r in O[c][(O[c]["T"] == 7) & O[c].k.isin(["IB", "IC", "PS"])].itertuples():
            L = r.legs; gross = sum(a[2] * (a[8] - a[4]) for a in L); cost = sum(a[5] + a[6] + a[7] for a in L); d = pd.Timestamp(r.fri).tz_localize(None).normalize(); wing = max(abs(a[1] - b[1]) for a in L for b in L if a[0] == b[0]) / r.S0
            o.append(dict(c=c, d=d, k=r.k, gross=gross, cost=cost, prt=r.print_pnl, wing=wing, credit=-sum(a[2] * a[4] for a in L), st=st.get(d, np.nan)))
    T = pd.DataFrame(o); dv = {}
    for c in SIG:
        s = SIG[c][0]; s = s[s.index.notna()]; s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize(); s = s[~s.index.duplicated()].asfreq("D").ffill(limit=4); dv[c] = (s.rolling(365, min_periods=90).rank(pct=True) + s.rolling(180, min_periods=90).rank(pct=True)) / 2
    T["dv"] = [dv[a].get(b, np.nan) for a, b in zip(T.c, T.d)]; return T.dropna(subset=["gross", "st", "dv"])
KEY = {".25-.75": lambda p: np.clip(2 * (p - .25), 0, 1), ".4-.9": lambda p: np.clip(2 * (p - .4), 0, 1), ">.5": lambda p: (p >= .5) * 1., ">.6": lambda p: (p >= .6) * 1.}
WKS = pd.date_range("2019-07-05", "2026-12-18", freq="7D")
def week(T, ks, key, how="both", pnl="net", cm=1.):
    x = T[T.k.isin(ks)]; kf = KEY[key]; w = dict(both=np.minimum(kf(x.dv), kf(x.st)), dvol=kf(x.dv), state=kf(x.st), always=0 * x.dv + 1, wrong=np.minimum(kf(x.dv), kf(1 - x.st)))[how]
    v = (x.gross - cm * x.cost) if pnl == "net" else x.prt.fillna(x.gross - 2 * x.cost); return (w * v).groupby(x.d).sum().div(2 * len(ks)).reindex(WKS).fillna(0)     # half the account's notional per coin
def ws(x): e = (1 + x).cumprod(); return dict(yr=100 * (e.iloc[-1] ** (52.18 / len(x)) - 1), vol=100 * x.std() * 52.18 ** .5, sr=x.mean() / x.std() * 52.18 ** .5, dd=100 * (1 - e / e.cummax().clip(lower=1)).max())
def wlog(nm, x, kind="seller_weekly"):
    s = ws(x); y = " ".join(f"{k % 100}:{100 * ((1 + g).prod() - 1):+.0f}" for k, g in x.groupby(x.index.year)); print(f"{nm:44} yr{s['yr']:6.1f} vol{s['vol']:5.1f} sr{s['sr']:5.2f} dd{s['dd']:5.1f} worst wk {100 * x.min():5.1f} n{int((x != 0).sum()):4d} | {y}")
    with open(ME / "trials.csv", "a", newline="") as f: csv.writer(f).writerow([kind, nm, x.index[0].date(), x.index[-1].date(), *(round(s[k], 3) for k in ("yr", "vol", "sr", "dd")), y])
    return s
SETS = {"IB": ["IB"], "IC": ["IC"], "PS": ["PS"], "all3": ["IB", "IC", "PS"]}
def roll(T, y0=2021, **kw):
    V = {(s, k): week(T, SETS[s], k) for s in SETS for k in KEY}; P = {v: week(T, SETS[v[0]], v[1], **kw) for v in V} if kw else V; o = []; pk = {}
    for y in range(y0, 2027): z = {v: ws(V[v][:f"{y - 1}-12-20"])["sr"] for v in V}; pk[y] = max(z, key=z.get); o.append(P[pk[y]][str(y)])
    z = {v: ws(V[v])["sr"] for v in V}; pk[2027] = max(z, key=z.get); return pd.concat(o), pk, V
if __name__ == "__main__":
    T = trades(); T.to_parquet(D / "sl_trades.parquet"); print(len(T), "trades", T.d.min().date(), T.d.max().date(), "median cost %.2f%% credit %.2f%% wing %.1f%% of notional" % (100 * T.cost.median(), 100 * T.credit.median(), 100 * T.wing.median()))
    for h in ("both", "dvol", "state", "always", "wrong"): wlog(f"all3 .25-.75 {h}", week(T, SETS["all3"], ".25-.75", h))
    for s in SETS:
        for k in KEY: wlog(f"both {s} {k}", week(T, SETS[s], k))
    r, pk, V = roll(T); print(pk); wlog("ROLLING 2021 on", r); wlog("  same picks, 2x costs", roll(T, cm=2.)[0]); wlog("  same picks, real prints at the hour's low", roll(T, pnl="prt")[0]); wlog("  same picks, DVOL key only", roll(T, how="dvol")[0]); wlog("  same picks, always on", roll(T, how="always")[0]); wlog("  same picks, state low", roll(T, how="wrong")[0])
