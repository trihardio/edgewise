"""Asian shares are shut every weekday night while their perps trade on. Does the night move snap back at their next open? And metals, oil, gas at the weekend, hour by hour."""
from t01b_weekend import *
import warnings; warnings.filterwarnings("ignore"); H = pd.Timedelta(hours=1)
def test(O, v, a0, s, e, x, days_, lo, thr, n0=4, med=True):
    r, k_ = [], 0
    for f in O.index[(O.index.hour == a0) & (O.index.dayofweek.isin(days_))]:
        if f + x * H > O.index[-1]: continue
        m = O.loc[f + s * H] / O.loc[f] - 1; g = O.loc[f + x * H] / O.loc[f + e * H] - 1; k = (v.loc[f] > lo) & m.notna() & g.notna(); m, g = m[k], g[k]
        if len(m) < n0: continue
        d = m - m.median() if med else m; q = d.abs() > thr
        if q.sum(): r.append(-(np.sign(d) * (g - (g.median() if med else 0)))[q].mean()); k_ += int(q.sum())
    r = pd.Series(r, dtype=float); return f"{r.mean()*1e4:+.0f}(t {t(r):.1f}, n{len(r)}/{k_})" if len(r) > 5 else f"n{len(r)}"
if __name__ == "__main__":
    for kinds, a0, s, e, xs in ((("KR_EQUITY",), 12, 9, 10, (11, 12, 13, 14, 16, 19)), (("HK_EQUITY", "CN_EQUITY", "TW_EQUITY"), 9, 14, 15, (16, 17, 18, 20, 22)), (("KR_EQUITY", "HK_EQUITY", "CN_EQUITY", "TW_EQUITY"), 12, 9, 10, (12, 13, 14, 15, 17))):
        O, V, F = load(kinds); O, V = O.asfreq("h"), V.asfreq("h"); v = V.fillna(0).rolling(336, min_periods=72).mean() * 24; print("\n", kinds, O.shape[1], "names from", O.index[0].date(), "volume $m a day", (v.iloc[-1] / 1e6).round(1).sort_values(ascending=False).head(6).to_dict())
        for thr in (.005, .01, .02):
            for med in (True, False): print(f"  weekday nights from {a0}:00, fill {(a0+e)%24}:00, move>{thr:.1%} {'v median' if med else 'raw'}: " + " ".join(f"out {(a0+x)%24:02d}h {test(O, v, a0, s, e, x, (0, 1, 2, 3), 5e5, thr, 3, med)}" for x in xs), flush=True)
        print("  weekends: " + " ".join(f"Mon {x-51:02d}h {test(O, v, 21, 46, 47, x, (4,), 5e5, .01, 3)}" for x in (51, 52, 53, 54, 55, 57, 60)))
    O, V, F = load(("COMMODITY", "INDEX", "FX")); O, V = O.asfreq("h"), V.asfreq("h"); v = V.fillna(0).rolling(336, min_periods=72).mean() * 24; print("\ncommodities", O.columns.tolist())
    for thr in (.003, .005, .01): print(f"  raw move>{thr:.1%}: " + " ".join(f"+{x}h {test(O, v, 21, 46, 47, x, (4,), 1e6, thr, 1, False)}" for x in (49, 50, 51, 52, 54, 58, 66)))
