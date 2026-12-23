"""A bond or foreign-share ETF against the mutual fund that holds the same portfolio (Vanguard): is the ETF cheap to the fund's net asset value, and does it come back? NAV is out about 18:00 New York, trade the next open or close."""
from cef import *; from yh import H as Y
PA = [("BND", "VBTLX"), ("BIV", "VBILX"), ("VCIT", "VICSX"), ("VCSH", "VSCSX"), ("VCLT", "VLTCX"), ("VMBS", "VMBSX"), ("VTEB", "VTEAX"), ("VWOB", "VGAVX"), ("VEA", "VTMGX"), ("VWO", "VEMAX"), ("VNQI", "VGRLX")]
g = lambda s: pd.read_parquet(Y / f"{s}.parquet"); res = {}
for e, m in PA:
    a, b = g(e), g(m); ix = a.index.intersection(b.index); ra, rb = a.adj.reindex(ix).pct_change(), b.adj.reindex(ix).pct_change(); bad = (ra - rb).abs() > .08
    gap = (ra - rb).where(~bad, 0).fillna(0).cumsum(); dev = gap - gap.rolling(60, min_periods=30).median(); op = a.open.reindex(ix); cl = a.close.reindex(ix)
    adjf = (a.adj / a.close).reindex(ix); O = op * adjf; C = a.adj.reindex(ix); n5 = O.shift(-6) / O.shift(-1) - 1; hed = b.adj.reindex(ix); h5 = hed.shift(-6) / hed.shift(-1) - 1
    q = dev < -max(.004, 2 * dev.std()); sel = q & ~q.shift(1, fill_value=False)
    print(f"{e}/{m} {ix[0].year} n{len(ix)} bad{int(bad.sum())} gap sd {100*dev.std():.2f}% min {100*dev.min():.1f}% | corr(dev, next 5d ETF) {dev.corr(n5):+.2f} (fund {dev.corr(h5):+.2f}) | cheap days {int(q.sum())} spells {int(sel.sum())}: 5d {100*n5[q].mean():+.2f}% vs all {100*n5.mean():+.2f}%, fund {100*h5[q].mean():+.2f}%", flush=True)
    res[e] = (dev, O, C)
# book: each day hold the ETFs whose gap is under -thr, equal slots of 3, else BIL; signal at the evening of t, trade open t+1
bil = g("BIL").adj; ix = res["BND"][0].index; bl = bil.reindex(ix).pct_change().fillna(0); k = 0; out = {}
for thr in (.004, .0075, .0125, .02):
    for ex in (0., .5):
        for grp, nm in ((list(res)[:8], "bonds"), (list(res), "all")):
            tot = pd.Series(0., ix); cnt = pd.Series(0., ix); 
            for e in grp:
                dev, O, C = (z.reindex(ix) for z in res[e]); d = dev.to_numpy(); pos = np.zeros(len(ix)); h = 0
                for t in range(len(ix)): h = 1 if d[t] < -thr else (0 if not d[t] < -thr * ex else h); pos[t] = h
                p_ = pd.Series(pos, ix).shift(1).fillna(0); r = (O.shift(-1) / O - 1).fillna(0); tot += (p_ * r - p_.diff().abs().fillna(0) * .0008).fillna(0); cnt += p_
            w = 1 / cnt.clip(lower=2); y = tot * w + (1 - cnt * w) * bl; y = y.shift(1).fillna(0); out[(thr, ex, nm)] = y; k += 1; show(f"gap<{100*thr:.2f}% exit {ex} {nm} inmkt {100*(cnt>0).mean():.0f}%", y, "2009")
A = pd.DataFrame(out); ch = pd.concat([A[(A[A.index.year < y].mean() / A[A.index.year < y].std()).idxmax()][A.index.year == y] for y in range(2012, 2027)]); show("yearly choice", ch, "2012"); print(yrs(ch), "| bills", yrs(bl["2012":])); print(k, "versions")
