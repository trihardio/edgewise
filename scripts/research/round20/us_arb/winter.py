"""Winter Shield: the Snapback Shield with more money in it over the turn of the year, when tax sellers of closed-end funds are gone. Borrowed part pays bills + 1.5%, going in and out costs 0.25% a side of the added part. Window and size chosen each year on earlier years."""
from cef import *; import itertools
import warnings; warnings.filterwarnings("ignore")
ch = pd.read_csv(H / "returns_snapback_shield.csv", parse_dates=["date"]).set_index("date").ret; p = np.load(D / "cef_panel.npz"); ix = pd.DatetimeIndex(p["days"])
fam = pd.read_pickle(D / "famq_c1_d1.pkl"); pre = fam[[c for c in fam if c[4] == "0" and c[5] > 0]].mean(axis=1).astype("f8")["2003":"2005"]      # years before the chain starts: average version
x = pd.concat([pre, ch]); BIL = pd.read_parquet(D / "yh/BIL.parquet").adj.pct_change().reindex(x.index).fillna(0); d = x.index; md = d.month * 100 + d.day
def lev(s, e, L, z=x, c=.0025, shift=0):
    on = pd.Series((md >= s) | (md <= e), d); on = on.shift(shift, fill_value=False) if shift else on; k = (L - 1) * on.astype(float); return z + k * (z - BIL - .015 / 252) - k.diff().abs().fillna(0) * c
if __name__ == "__main__":
    S, E_, LV = (1205, 1210, 1215, 1220), (110, 120, 131, 215), (1.5, 2., 3.); A = pd.DataFrame({(s, e, L): lev(s, e, L) for s, e, L in itertools.product(S, E_, LV)}); A[(0, 0, 1.)] = x; print(A.shape[1], "versions"); show("Shield", x); show("average of all", A.mean(axis=1))
    for L in (2., 3.):
        for s, e in itertools.product((1210, 1220), (120, 131)): show(f"from {s} to {e} at {L}x", A[(s, e, L)])
    def chain(B, f):
        o = [B[f(B[B.index.year < y]).idxmax()][B.index.year == y] for y in range(2006, 2027)]; return pd.concat(o)
    sr = lambda a: a.mean() / a.std(); gr = lambda a: np.log1p(a).mean()
    for n, f, mx in (("chosen by past Sharpe", sr, 3), ("chosen by past growth", gr, 3), ("chosen by past growth, up to 2x", gr, 2)): B = A.loc[:, A.columns.get_level_values(2) <= mx]; c = chain(B, f); show(n, c); print("  ", yrs(c)); print("   picks", {y: f(B[B.index.year < y]).idxmax() for y in (2006, 2010, 2016, 2022, 2027)}) if False else None
    c = chain(A.loc[:, A.columns.get_level_values(2) <= 2], gr); c.rename("ret").rename_axis("date").to_csv(H / "returns_winter_shield.csv"); w = ((md >= 1215) | (md <= 131)); q = x[w]; g = (1 + q).groupby(q.index.year + (q.index.month == 12)).prod() - 1; print("Shield 15 Dec to 31 Jan by winter", " ".join(f"{str(k)[2:]}:{100*v:+.1f}" for k, v in g.items()), "mean %.1f%% t %.1f, losing winters %d of %d" % (100 * g.mean(), g.mean() / g.std() * len(g) ** .5, (g < 0).sum(), len(g)))
    print("same extra money at other times of the year (2x for 47 days, start moved):"); out = []
    for m in range(1, 12):
        a = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305][m - 1] + 14; dy = d.dayofyear; on = pd.Series((dy >= a) & (dy < a + 47), d).astype(float); z = x + on * (x - BIL - .015 / 252) - on.diff().abs().fillna(0) * .0025; out.append((m, st(z["2006":])["cagr"], st(z["2006":])["sr"], st(z["2006":])["dd"]))
    print(" ".join(f"m{a}:{b}/{c}/{e}" for a, b, c, e in out))
