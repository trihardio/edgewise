"""US: how many people read about a company's products, brands and shows (Wikidata links, 25 most read) against a year ago."""
from us_lib import *
f = O / "V_prod.npy"; cal = pd.date_range("2015-05-02", days[-1] + pd.Timedelta(days=1)); pr = pd.read_csv(ME / "data/prod_rank.csv"); pr = pr[pr.rk <= 25]
if not f.exists():
    pos = {int(j): k for k, j in enumerate(cols.j)}; ow = pr.groupby("path").j.agg(list).to_dict(); V, A, B = (np.zeros((len(cal), N), "f4") for _ in range(3))   # V all; A, B: this year and last year for products read a year ago already
    for p in (ME / "data/wiki_prod").glob("*.parquet"):
        a = pd.read_parquet(p); a["d"] = pd.to_datetime(a.d)
        for i, g in a.groupby("id"):
            z = np.zeros(len(cal), "f4"); z[(g.d - cal[0]).dt.days.values] = g.h.values
            old = np.zeros_like(z); old[364:] = z[:-364]; live = pd.Series(old > 0).rolling(56).mean().to_numpy() > .8
            for j in ow.get(i, []): k = pos[j]; V[:, k] += z; A[:, k] += np.where(live, z, 0); B[:, k] += np.where(live, old, 0)
    np.save(f, V); np.save(O / "V_prodA.npy", A); np.save(O / "V_prodB.npy", B)
V, A, B = (np.load(O / f"V_prod{k}.npy") for k in ("", "A", "B")); ci = np.searchsorted(cal, days); ok = days >= cal[0]; F = {}
for n in (28, 91): F[f"p_yoy{n}"] = np.where(roll(B, n) > 50 * n, np.log((roll(A, n) + 1) / (roll(B, n) + 1)), np.nan)
lag = lambda x, n: np.vstack([np.full((n, x.shape[1]), np.nan, "f4"), x[:-n]]); F["p_acc"] = F["p_yoy28"] - lag(F["p_yoy28"], 91); s28 = roll(V, 28); F["p_a28"] = np.where(s28 > 1400, np.log((s28 + 1) / (lag(roll(V, 84), 28) / 3 + 1)), np.nan)
r = oo(); u0 = universe(); R = np.array(ld("R")); lr = np.log1p(np.clip(R, -.95, None)); r21, r126, r252 = (roll(lr, n) for n in (21, 126, 252)); mc = np.log(np.where(np.array(ld("MC")) > 0, np.array(ld("MC")), np.nan))
for k, x in F.items():
    y = np.full((T, N), np.nan, "f4"); y[ok] = x[ci[ok]]; np.save(O / f"F_{k}.npy", y); u = u0 & np.isfinite(y); u &= u.sum(1, keepdims=True) > 60; print(k, "names", {t: int(u[days.year == t].sum(1).mean()) for t in range(2016, 2027, 2)})
    evaluate("us_products", k, y, u, r); evaluate("us_products", k + "_res", resid(y, u, [r21, r126, r252, mc], 60), u, r)
