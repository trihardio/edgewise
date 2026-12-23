"""Winter Shield, hard checks: full 1x in the window without borrowing, blind choice of the time of year, 2x costs, a day late, average fund, market share of the winter gain, borrowed 2x with and without Sydney's July."""
from winter import *
rg = np.random.default_rng(4); keep = lambda F: F[[c for c in F if c[4] == "0" and c[5] > 0]].astype("f8"); FUN = lambda B, f, y0=2006: pd.concat([B[f(B[B.index.year < y]).idxmax()][B.index.year == y] for y in range(y0, 2027)]); sr = lambda a: a.mean() / a.std(); gr = lambda a: np.log1p(a).mean()
def picks(F):
    F = keep(F); return {y: (lambda a: (a.mean() / a.std()).idxmax())(F[F.index.year < y]["2003":]) for y in range(2006, 2028)}
def full(F, s, e, c=.0025):
    """same yearly picks, but no volatility cut inside the window (100% invested, never borrowed)"""
    pk = picks(F); o = []
    for y in range(2006, 2027): o.append(pd.DataFrame(dict(a=F[pk[y]], b=F[pk[y][:5] + (0,)]))[lambda q: q.index.year == y].astype("f8"))
    q = pd.concat(o)[:"2026-12-22"]; m_ = q.index.month * 100 + q.index.day; on = pd.Series((m_ >= s) | (m_ <= e), q.index); return q.a.where(~on, q.b) - on.astype(int).diff().abs().fillna(0) * c * .3      # average gap in size about 0.3
F1, F2, F3 = (pd.read_pickle(D / f"famq_{k}.pkl") for k in ("c1_d1", "c2_d1", "c1_d2")); sh = keep(F1)[[c for c in keep(F1)]].pipe(lambda A: pd.concat([A[k][A.index.year == y] for y, k in picks(F1).items()]))[:"2026-12-22"]
print("borrowing none:"); show("Shield 1x", sh); 
for s, e in ((1210, 131), (1215, 131), (1220, 131)): show(f"fully in {s} to {e}", full(F1, s, e))
bil = BIL; w0 = (1215, 131)
def fam_w(z, c=.0025, shift=0, Ls=(1.5, 2.)):
    A = pd.DataFrame({(s, e, L): lev(s, e, L, z, c, shift) for s, e, L in itertools.product((1205, 1210, 1215, 1220), (110, 120, 131, 215), Ls)}); A[(0, 0, 1.)] = z; return A
base = FUN(fam_w(x), gr); show("WINTER, chosen yearly, up to 2x", base); g = (1 + base).groupby(base.index.year).prod() - 1; b = g.idxmax(); show(f"  without {b}", base[base.index.year != b])
for n, F, c, sf in (("  2x costs", F2, .005, 0), ("  one day late", F3, .0025, 1)):
    A = keep(F); z = pd.concat([A.mean(axis=1)["2003":"2005"], pd.concat([A[k][A.index.year == y] for y, k in picks(F).items()])])[:"2026-12-22"]; show(n + ", Shield", z); show(n + ", Winter", FUN(fam_w(z, c, sf), gr))
# blind: which 46-day stretch of the year to double, 24 starting points, no hint about January
dy = x.index.dayofyear.to_numpy(); L = {}
for k in range(24):
    a = 1 + int(k * 365 / 24); on = pd.Series(((dy - a) % 365) < 46, x.index).astype(float); L[k] = x + on * (x - bil - .015 / 252) - on.diff().abs().fillna(0) * .0025
B = pd.DataFrame(L); B[99] = x; pr = {y: gr(B[B.index.year < y]).idxmax() for y in range(2006, 2028)}; bl = FUN(B, gr); show("BLIND stretch, 2x", bl); print("   starting day chosen", {y: ("none" if k == 99 else str(pd.Timestamp(2025, 1, 1) + pd.Timedelta(days=int(k * 365 / 24)))[5:10]) for y, k in pr.items()})
# blind with longer memory: the average fund since 1999 decides
R, el = p["R"], p["elig"]; avg = pd.Series(np.nan_to_num(np.nanmean(np.where(np.roll(el, 2, 0), R, np.nan), 1)), ix)["1999-11":]; dz = avg.index.dayofyear.to_numpy(); S = {k: pd.Series(((dz - (1 + int(k * 365 / 24))) % 365) < 46, avg.index) for k in range(24)}
pk = {y: max(S, key=lambda k: avg[S[k] & (avg.index.year < y)].mean()) for y in range(2006, 2028)}; bl2 = pd.concat([B[pk[y]][B.index.year == y] for y in range(2006, 2027)]); show("BLIND, decided by average fund", bl2); print("   starting day chosen", {y: str(pd.Timestamp(2025, 1, 1) + pd.Timedelta(days=int(k * 365 / 24)))[5:10] for y, k in pk.items()})
# how much of the winter gain is the market
E = pd.DataFrame({k: pd.read_parquet(D / f"yh/{k}.parquet").adj.pct_change() for k in ("SPY", "TLT", "HYG")}).reindex(sh.index).fillna(0); m_ = sh.index.month * 100 + sh.index.day; on = ((m_ >= 1215) | (m_ <= 131)); Z = np.column_stack([np.ones(len(E)), on, E, E.shift(1).fillna(0)]); bt, *_ = np.linalg.lstsq(Z, sh, rcond=None); re = sh - Z @ bt; cv = np.linalg.inv(Z.T @ Z) * re.var(); print("return over SPY, TLT, HYG: rest of the year %.2f%% a month (t %.1f), extra in the window %.2f%% a month (t %.1f)" % (2100 * bt[0], bt[0] / cv[0, 0] ** .5, 2100 * bt[1], bt[1] / cv[1, 1] ** .5))
a10 = pd.read_pickle(D / "rot_au.pkl").astype("f8")
def au_choice(A, tr):
    """each year the version with the best past t-stat, only if it made money before"""
    o = pd.Series(0., A.index); pks = {}
    for y in range(2012, 2027):
        q = tr[tr.y < y].groupby(["sel", "K", "so", "hd"]).ret.agg(["mean", "std", "size"]); tt = q["mean"] / q["std"] * q["size"] ** .5; k = tt.idxmax(); pks[y] = k
        if tt[k] > 1: o[A.index.year == y] = A[k][A.index.year == y]
    return o, pks
au, ap = au_choice(a10, pd.read_pickle(D / "rot_au_tr.pkl")); aw = (1 + au).groupby(au.index.year).prod() - 1; print("Sydney July, yearly choice:", " ".join(f"{str(k)[2:]}:{100*v:+.1f}" for k, v in aw["2012":].items()) if False else {k: round(100 * v, 1) for k, v in aw.items() if k >= 2012}, "last pick", ap[2026])
a2 = au.reindex(base.index).fillna(0); inn = (a2 != 0).astype(float); both = base + a2 - inn * .05 / 252; show("WINTER + SYDNEY JULY (borrowed at 5%)", both["2006":]); show("  from 2012", both["2012":], "2012"); show("  Winter alone from 2012", base["2012":], "2012"); both.rename("ret").rename_axis("date").to_csv(D / "winter_sydney.csv"); base.rename("ret").rename_axis("date").to_csv(H / "returns_winter_shield.csv")
def half(v, yrs_=5, n=3000):
    v = v.to_numpy(); L_ = 12 * yrs_; bad = 0
    for _ in range(n): s = rg.integers(0, len(v) - 21, L_); e = np.cumsum(np.log1p(v[(s[:, None] + np.arange(21)).ravel()])); bad += (np.exp(e - np.maximum.accumulate(np.maximum(e, 0))) < .5).any()
    return 100 * bad / n
print("chance of a 50%% fall in five years: Winter %.1f%%" % half(base))
