"""Discount Snapback, final numbers: yearly rolling choice over 60 cells, stress runs with the SAME yearly choices, luck checks, returns file, today's list."""
from cef_up import *
S = pd.read_pickle(yh.H / "cef_lgb.pkl"); S = {"lin5": PR["C5"], "lin10": PR["C10"], "lgb5": S["C5"], "lgb10": S["C10"]}; S["mix"] = sum(S.values()) / 4 * 1.2; B = pd.read_pickle(yh.H / "cef_up.pkl")
def choose(B): return {y: (lambda h: (h.mean() / h.std()).idxmax())(B[B.index.year < y]) for y in range(2006, 2027)}
def glue(run, ch):
    """run(cell) -> daily returns; use each year's chosen cell (changing cell costs one full turnover, 0.3%)."""
    R_ = {c: run(c) for c in set(ch.values())}; o = []
    for y, c in ch.items():
        z = R_[c][R_[c].index.year == y].copy()
        if y > 2006 and ch[y - 1] != c: z.iloc[0] -= .003
        o.append(z)
    return pd.concat(o)
def line(n, x): a = stat(x); b = x[x.index.year != x.groupby(x.index.year).sum().idxmax()]; print(f"{n:44} {a[1]:5.1f}% sr {a[0]:.2f} dd {a[2]:.0f} | 2016on {stat(x['2016':])[1]:.1f}% sr {stat(x['2016':])[0]:.2f} | no best year {stat(b)[1]:.1f}%")
if __name__ == "__main__":
    ch = choose(B); print({y: "/".join(map(str, c)) for y, c in ch.items()}); X_ = glue(lambda c: B[c], ch); line("CHAIN", X_); print(yrs(X_)); line("average fund", AVG["2006":]); print(yrs(AVG["2006":])); line("SPY", SPY["2006":]); print(yrs(SPY["2006":]))
    go = lambda **k: glue(lambda c: book2(k.get("S", S)[c[0]], c[1], c[2], k.get("kc", 1.), k.get("u", ok))[0], ch)
    line("2x costs", go(kc=2.)); line("3x costs", go(kc=3.)); line("one more day late", go(S={k: v.shift(1) for k, v in S.items()}))
    line("only funds above $2m a day", go(u=ok & (usd > 2e6))); half = pd.Series(np.arange(len(C.columns)) % 2 == 0, C.columns); line("half the funds (even)", go(u=ok & half)); line("half the funds (odd)", go(u=ok & ~half))
    dy = (X["D"] / C.shift(1)).fillna(0).clip(0, .1).to_numpy(); sides = {}
    def full(c):
        x, to, W = book2(S[c[0]], c[1], c[2], ids=True); w = np.zeros((len(idx), m)); [w.__setitem__(idx.get_loc(d_), v) for d_, v in W]; sides[c] = w; wl = np.vstack([w[:1] * 0, w[:-1]]); return x - .15 * pd.Series((wl * dy).sum(1), idx).reindex(x.index), to
    line("15% tax withheld on every distribution", glue(lambda c: full(c)[0], ch)); w = sum(sides[c] * (idx.year == y)[:, None] for y, c in ch.items()); gain = pd.Series((np.vstack([w[:1] * 0, w[:-1]]) * Rr).sum(0), C.columns).sort_values(ascending=False); print("profit from the best 10 of", int((gain != 0).sum()), "funds: %.0f%%" % (100 * gain[:10].sum() / gain.sum()), list(gain.index[:10]))
    line("best 10 funds removed (hindsight)", go(u=ok & ~pd.Series(C.columns.isin(gain.index[:10]), C.columns)))
    rng = np.random.default_rng(1); luck = []
    for i in range(60):
        s = pd.DataFrame(rng.normal(size=C.shape), idx, C.columns).ewm(halflife=10).mean(); K_.s0 = idx.searchsorted(pd.Timestamp("2005-12-30")); luck.append(stat(book2(s * .05, 10, 1.)[0]["2006":])[:2])
    K_.s0 = s0; luck = np.array(luck); print("random picks, 60 runs: median %.1f%%, best %.1f%%, best sr %.2f" % (np.median(luck[:, 1]), luck[:, 1].max(), luck[:, 0].max()))
    Z = pd.concat([H.rename(n) for n, H in (("SPY", SPY), ("avg", AVG), ("TLT", yh.get("TLT", "us").adj.reindex(idx).pct_change().fillna(0)), ("HYG", yh.get("HYG", "us").adj.reindex(idx).pct_change().fillna(0)))], axis=1).reindex(X_.index)
    for a, b in (("2006", "2026"), ("2016", "2026"), ("2023", "2026")): z = np.c_[np.ones(len(X_[a:b])), Z[a:b]]; v = X_[a:b].to_numpy(); q_ = np.linalg.lstsq(z, v, rcond=None)[0]; e = v - z @ q_; print(a, "alpha %.1f%% a year t %.1f" % (q_[0] * 25200, q_[0] / e.std() * len(v) ** .5))
    vs = SPY["2006":] * X_.std() / SPY["2006":].std(); line("SPY at the same volatility", vs); mm = (1 + X_).resample("ME").prod() - 1
    for L in (1., 1.5, 2.):
        l = X_ * L - (L - 1) * .06 / 252; bs = np.random.default_rng(0).integers(0, len(mm) - 6, (4000, 2)); pth = np.array([np.concatenate([l.to_numpy()[k * 21:k * 21 + 126] for k in np.random.default_rng(i).integers(0, len(l) // 21 - 6, 6)]) for i in range(2000)]); eq = np.cumprod(1 + pth, 1); print(f"leverage {L}: {stat(l)[1]:.1f}% a year, dd {stat(l)[2]:.0f}%, chance of being halved within 3 years {100*((eq/np.maximum.accumulate(eq,1)).min(1)<.5).mean():.0f}%")
    pd.DataFrame({"date": X_.index.date, "ret": X_.round(6).to_numpy()}).to_csv("returns_discount_snapback.csv", index=False)
    c = ch[2026]; t = -1; f = S[c[0]].where(ok).iloc[t]; hold_ = pd.Series(w[-1], C.columns); print("held at", idx[-1].date(), hold_[hold_ > 0].round(2).to_dict()); top = f.sort_values(ascending=False).index[:12]; print(pd.DataFrame(dict(forecast10d=100 * f[top], discount=100 * q.iloc[t][top], usual=100 * q.iloc[-250:].mean()[top], price=C.iloc[t][top])).round(2).to_string())
