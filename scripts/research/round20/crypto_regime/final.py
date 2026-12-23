"""As-One Seller, final numbers. Menu: 4 structure sets x 4 thresholds x (Friday only / every weekday, a seventh each). Each January the best Sharpe on all days since July 2019 is traded."""
from wd1 import *
from sl1 import SETS
MENU = {(s, k, w): None for s in SETS for k in KEY for w in ("fri", "all")}
def curve(v, cm=1., how="both"): s, k, w = v; ds = [4] if w == "fri" else range(7); return sum(bk1(d, x, k, how, cm) for d in ds for x in SETS[s]) / (len(SETS[s]) * len(ds))
def chain(Vs, pick, scale=1.): return pd.concat([Vs(pick[y])[str(y)] for y in range(2021, 2027)]) * scale
if __name__ == "__main__":
    V = {v: curve(v) for v in MENU}; [log("seller_final", " ".join(v), V[v], True) for v in V]; q = pd.Series({v: stat(V[v])["sr"] for v in V}); print("32 versions, Sharpe since July 2019: min %.2f median %.2f max %.2f; losing years over all versions %d of %d" % (q.min(), q.median(), q.max(), sum((V[v].groupby(V[v].index.year).sum() < 0).sum() for v in V), 32 * 8))
    pk = {}
    for y in range(2021, 2028): z = {v: stat(V[v][:f"{y - 1}-12-29"])["sr"] for v in V}; pk[y] = max(z, key=z.get)
    print(pk); r = chain(lambda v: V[v], pk); log("seller_final", "ROLLING CHAIN 1x", r); r2 = chain(lambda v: curve(v, 2.), pk); log("seller_final", "rolling, 2x costs", r2); log("seller_final", "rolling picks, DVOL key only", chain(lambda v: curve(v, how="dvol"), pk)); log("seller_final", "rolling picks, always on", chain(lambda v: curve(v, how="always"), pk))
    a = sum(V.values()) / 32; log("seller_final", "average of all 32, no choice", a); log("seller_final", "  the same 2021 on", a["2021":]); by = r.groupby(r.index.year).sum(); b = by.idxmax(); x = r[r.index.year != b]; print("without best year", b, {k: round(float(v), 2) for k, v in stat(x).items()}, "| 2x costs without it", round(stat(r2[r2.index.year != b])["yr"], 1))
    for k in (2, 3, 4): s = stat(r * k); print(f"size {k}x: {s['yr']:.1f}% a year, worst fall {s['dd']:.1f}%, worst day {100 * k * r.min():.1f}%, worst 7 days {100 * k * r.rolling(7).sum().min():.1f}%")
    rng = np.random.default_rng(9); v = r.to_numpy(); n = len(v); L = 30
    for k in (1, 3):
        o, h = [], []
        for _ in range(3000): i = (rng.integers(0, n, n // L + 1)[:, None] + np.arange(L)).ravel()[:n] % n; e = np.cumprod(1 + k * v[i]); o.append(100 * (e[-1] ** (365 / n) - 1)); h.append((e / np.maximum.accumulate(np.r_[1, e])[1:]).min() < .5)
        print(f"resampled {k}x: yearly 5% to 95% {np.quantile(o, .05):.1f} to {np.quantile(o, .95):.1f}, chance of a loss over six years {np.mean(np.array(o) < 0):.3f}, chance of falling by half {np.mean(h):.4f}")
    print("days with an open position %.0f%%, December 1-21 %.2f%%, worst days" % (100 * (r != 0).mean(), 100 * r["2026-12"].sum()), (100 * r.nsmallest(4)).round(2).to_dict()); idx = r.ne(0).astype(int); print("episodes", int((idx.diff() == 1).sum()))
    m = pd.read_csv(DD / "mix_base.csv", index_col=0, parse_dates=True).ret; J = pd.concat([m, r], axis=1).dropna()["2023":]; A, B = J.iloc[:, 0], J.iloc[:, 1]; print("with the nine-book mix 2023 on: corr %.2f, Sharpe" % A.corr(B), {w: round(stat((1 - w) * A / A.std() + w * B / B.std())["sr"], 2) for w in (0, .1, .2, .3)})
    r.rename("ret").rename_axis("date").round(8).to_csv(cl.ME / "returns_as_one_seller.csv")
    p = ST; dvb = U["BTC"]; dve = U["ETH"]; print("keys now: state %.2f, DVOL BTC %.2f, ETH %.2f" % (p.dropna().iloc[-1], dvb[1][-1], dve[1][-1]))
