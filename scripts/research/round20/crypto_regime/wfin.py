"""Weights, last word: equal risk against tilts with a reason written first, with paired resampling; the seller as tenth book; fewer books; 2x costs."""
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import w1
from w1 import *
rng = np.random.default_rng(11); base = run(daily(BASE), R.reindex(DAYS))[T0:]; eq250 = norm(1 / (Rl.rolling(250, min_periods=30).std().loc[WK] * 365 ** .5).fillna(.15).clip(lower=.05)); e2 = run(daily(eq250), R.reindex(DAYS))[T0:]
def gain(a, b, L=30, n=3000):
    A, B = a.to_numpy(), b.reindex(a.index).to_numpy(); N = len(A); o = []
    for _ in range(n): i = (rng.integers(0, N, N // L + 1)[:, None] + np.arange(L)).ravel()[:N] % N; x, y = A[i], B[i]; o.append((y.mean() / y.std() - x.mean() / x.std()) * 365 ** .5)
    return f"Sharpe gain over base {np.mean(o):+.2f} (5% to 95% {np.quantile(o, .05):+.2f} to {np.quantile(o, .95):+.2f})"
P = Fl.rolling(730, min_periods=180).rank(pct=True).loc[WK].fillna(.5); print("reasons first: listings feed list and venue; as-one feeds cascade; breadth feeds rotation; dispersion feeds flow, ml, pick; low funding hurts bounce")
WHY = dict(list="newlist", venue="newlist", casc="corr90", rot="breadth30", flow="disp30", ml="disp30", pick="disp30", bounce="fund30"); w = BASE.copy()
for b, f in WHY.items(): w[b] = w[b] * (.5 + P[f])
x = ev(norm(w), "tilt by written reasons", "wfin"); print("  ", gain(base, run(daily(norm(w)), R.reindex(DAYS))[T0:])); w2 = BASE.copy()
for b, f in WHY.items(): w2[b] = w2[b] * (1.5 - P[f])
ev(norm(w2), "the opposite tilt", "wfin"); log("wfin", "equal risk, January sizes", base); log("wfin", "equal risk, last 250 days", e2); print("  ", gain(base, e2)); hi = 1.25 - .5 * P["corr90"]; ev(BASE.mul(hi, axis=0), "smaller when coins move as one", "wfin")
S = pd.read_csv(ME / "returns_as_one_seller.csv", index_col=0, parse_dates=True).ret; R10 = R.assign(seller=S.reindex(R.index)); GROSS["seller"] = 0.; q = {}
for y in range(2023, 2027): z = R10[:f"{y - 1}-12-30"]; n = z.notna().sum(); q[y] = np.sqrt((z.pow(2).sum() * 365 + 182 * .15 ** 2) / (n + 182))
v = pd.DataFrame({d: q[d.year] for d in WK if d.year > 2022}).T; w10 = norm(1 / v); t = run(w10.reindex(DAYS).ffill().fillna(0), R10.reindex(DAYS))[T0:]; log("wfin", "ten books with the seller", t); print("  ", gain(base, t), "seller share of money", w10.seller.groupby(w10.index.year).mean().round(2).to_dict())
for ks in (["flow", "list"], ["flow", "list", "opt", "pick"]): b = 1 / V[ks]; log("wfin", "only " + "+".join(ks), run(daily(norm(b)), R.reindex(DAYS)[ks])[T0:])
R2 = books(2)[:"2026-11-30"]; log("wfin", "nine books, 2x costs", run(daily(BASE), R2.reindex(DAYS), 2)[T0:]); sh = {b: round(stat(run(daily(norm(BASE.drop(columns=[b]))), R.reindex(DAYS).drop(columns=[b]))[T0:])["sr"], 2) for b in NM}; print("Sharpe without each book", sh)
yq = base.resample("QE").apply(lambda s: (1 + s).prod() - 1); print("quarters below zero", int((yq < 0).sum()), "of", len(yq), "worst quarter %.1f%%" % (100 * yq.min())); print("January weights 2026", BASE.iloc[-1].round(3).to_dict()); print("last-250-day weights now", eq250.iloc[-1].round(3).to_dict())
