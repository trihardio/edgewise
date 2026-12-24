"""The books price memecoins differently: Listing Short 2 and Unlock Jump Short pay 1% slippage a side (the round 21 rule), the daily books 0.10%. What if every book pays 1% there?"""
from engine import *
sys.path[:0] = [str(R / "round16/p2_crypto"), str(R / "round16/p2_data")]; import lib
S2 = np.array([1.05e-2 if lib.coin_class(s) == "meme" else c for s, c in zip(SY, SIDE)]); print("memecoins", int((S2 > .01).sum()), "of", N); RT = pd.DataFrame({b: ret(b) for b in PERP}); A = RT.notna().astype(float); A = A.div(A.sum(axis=1), axis=0); Q0 = np.zeros((T, N)); ex = pd.Series(0., DAYS); Yr = lambda s: s.mean() * 36500  # noqa: E731
for b in PERP:
    q = trades(b)[0]; m = RT[b].notna(); a, c = (pd.Series((np.abs(q) @ s).reshape(ND, 6).sum(1), DAYS) for s in (SIDE, S2)); x = RT[b] - (0 if b in ("listing", "unlock") else 1) * (c - a); Q0 += np.repeat(A[b].to_numpy(), 6)[:, None] * q
    if b not in ("listing", "unlock"): ex += A[b] * (c - a)
    print(f"{b:13} cost {Yr(a[m]):5.2f} -> {Yr(c[m]):5.2f}%/yr | {stat(RT[b])['cagr']:5.1f}% sr {stat(RT[b])['sr']:.2f} -> {stat(x)['cagr']:5.1f}% sr {stat(x)['sr']:.2f} | {yrs(x)}", flush=True)
base = (RT.fillna(0) * A).sum(axis=1) - ex; sep = sum(A[b] * pd.Series((np.abs(trades(b)[0]) @ S2).reshape(ND, 6).sum(1), DAYS) for b in PERP); net = pd.Series((np.abs(Q0) @ S2).reshape(ND, 6).sum(1), DAYS); line("separate, memecoins at 1%", base); line("one account, memecoins at 1%", base + sep - net); g = sep - net; print("netting then saves", round(Yr(g), 2), "%/yr", g.groupby(DAYS.year).sum().mul(100).round(2).to_dict())
x = base + g; line("  one account, all costs doubled", x - net); line("  separate, all costs doubled", base - sep); y = x[x.index.year != 2025]; line("  one account without 2025", y); btc = pd.Series((1 + NET[:, J["BTCUSDT"]]).reshape(ND, 6).prod(1) - 1, DAYS); line("  bitcoin at the same swings", btc * x.std() / btc.std())
rng = np.random.default_rng(0); z = []
for i in range(300): z.append(stat(pd.Series(np.where(np.repeat(rng.random(ND // 5 + 1) < .5, 5)[:ND], 1, -1) * (x + net), DAYS) - net)["sr"])
print("random direction every 5 days, same trading: Sharpe mean", round(np.mean(z), 2), "best of 300", round(max(z), 2))
for nm, v in (("shared_coin_account", x), ("eleven_separate_accounts", base)): v.rename("ret").rename_axis("date").to_csv(ME / f"returns_{nm}.csv", float_format="%.8f")
for L in (2, 3): line(f"  one account at {L}x", x * L)
pd.DataFrame([dict(name=n, **{k: round(w, 3) for k, w in stat(v).items()}, years=yrs(v)) for n, v in (("perp separate, memecoins 1%", base), ("perp one account, memecoins 1%", x), ("same, 2x costs", x - net))]).to_csv(D / "trials_meme.csv", index=False)
v = x.to_numpy(); rng = np.random.default_rng(1)
for L in (1, 2, 3): i = (rng.integers(0, ND - 20, (4000, 55))[:, :, None] + np.arange(20)).reshape(4000, -1)[:, :1095]; e = np.cumprod(1 + L * (v[i] - v.mean() * .5), 1); print(f"{L}x, half the edge gone, 3 years: chance of losing half {(e.min(1) < .5).mean():.4f}, middle result {100 * (np.median(e[:, -1]) ** (1 / 3) - 1):.1f}%/yr")
print("trials", len(pd.concat([pd.read_csv(p).assign(file=p.stem) for p in sorted(D.glob("trials*.csv"))]).to_csv(ME / "trials.csv", index=False) or pd.read_csv(ME / "trials.csv")))
