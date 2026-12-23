"""One-day jumps and drops with and without a reason: attention (Wikipedia views of day t against the 8 same weekdays before), a company filing on t-1..t, results day.
Decide after the close of t, trade at the open of t+1. Returns are against the equal-weight universe, before cost."""
from us_lib import *
r = oo(); u = universe(); u &= np.isfinite(np.load(O / "F_a7.npy")); R = np.array(ld("R")); lr = np.log1p(np.clip(R, -.95, None)); m = np.nanmean(np.where(u, lr, np.nan), 1)[:, None]; e = np.nan_to_num(lr - m)
s = np.sqrt(roll(e ** 2, 63) / 63); s = np.vstack([np.full((1, N), np.nan), s[:-1]]); z = e / s
mk = np.nanmean(np.where(u, r, np.nan), 1); x = np.nan_to_num(r) - np.nan_to_num(mk)[:, None]; cx = np.vstack([np.zeros((1, N)), np.cumsum(x, 0)]); a1, a7 = np.load(O / "F_a1.npy"), np.load(O / "F_a7.npy"); r21, r126 = roll(lr, 21), roll(lr, 126)


def filed(name):
    """session whose close is the first after the filing"""
    f = pd.read_parquet(ME / f"data/{name}.parquet"); t = pd.to_datetime(f.t); t = (t.dt.tz_localize("UTC") if t.dt.tz is None else t).dt.tz_convert("America/New_York").dt.tz_localize(None); d0 = t.dt.normalize()
    i = days.searchsorted(d0) + (((t.dt.hour * 60 + t.dt.minute) >= 960).values & np.isin(d0.values, days.values)); pos = cols.reset_index().groupby("cik")["index"].agg(list); k = f.cik.astype(int).map(pos); M = np.zeros((T, N), bool)
    for a, b in zip(i, k):
        if a < T and isinstance(b, list): M[a, b] = True
    return M


w2 = lambda M: M | np.vstack([np.zeros((1, N), bool), M[:-1]]); rnear, near = w2(filed("ek")), w2(filed("ekall"))
i, k = np.nonzero(u & (np.abs(z) > 2.5)); g = (i > days.searchsorted(pd.Timestamp("2016-07-01"))) & (i < T - 2); i, k = i[g], k[g]
E = pd.DataFrame(dict(i=i, k=k, z=z[i, k], ret=e[i, k], a1=a1[i, k], a7=a7[i, k], news=near[i, k], res=rnear[i, k], r21=r21[i, k], r126=r126[i, k], mc=np.array(ld("MC"))[i, k], dv=np.array(ld("DV20"))[i, k], yr=days.year[i]))
for H in (1, 3, 5, 10, 21): E[f"f{H}"] = cx[np.minimum(i + 1 + H, T), k] - cx[i + 1, k]
E.to_parquet(ME / "data/jumps.parquet"); E["side"] = np.where(E.z > 0, "up", "dn"); E["att"] = E.groupby(["side", "yr"]).a1.rank(pct=True).mul(3).astype(int).clip(upper=2)
for sd in ("up", "dn"):
    for nm, c in (("results", E.res), ("other filing", E.news & ~E.res), ("no filing", ~E.news)):
        for at in (0, 1, 2):
            q = E[(E.side == sd) & c & (E.att == at)]; dd = q.groupby("i")[["f1", "f3", "f5", "f10", "f21"]].mean()
            print(f"{sd} {nm:12} att{at} n{len(q):6} days{len(dd):5} " + " ".join(f"{h} {1e4 * dd[h].mean():+4.0f}({dd[h].mean() / dd[h].std() * len(dd) ** .5:+4.1f})" for h in dd) + f" f5+ {int((q.groupby('yr').f5.mean() > 0).sum())}/{q.yr.nunique()}", flush=True)
