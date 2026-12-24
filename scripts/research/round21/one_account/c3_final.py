"""Crypto, the closing numbers: what each step saves with nothing chosen, resting orders under a harder fill rule and inside separate accounts, waiting by hour and by days, random hours, margin, Coin Rotation moved to perps."""
import engine as E
from engine import *
BK = PERP; PAT = [b for b in BK if b in TB]; RT = pd.DataFrame({b: ret(b) for b in BK}); live = RT.notna().astype(float); A = live.div(live.sum(axis=1), axis=0); Z = RT.fillna(0); YR = DAYS.year; LOG = []
base = (Z * A).sum(axis=1); U, P, sep = np.zeros((T, N), np.float32), np.zeros((T, N), np.float32), pd.Series(0., DAYS); srest = pd.Series(0., DAYS); NH = np.zeros((T, N), np.float32); G = np.zeros(T)
for b in BK:
    Q = trades(b)[0]; a = np.repeat(A[b].to_numpy(np.float32), 6)[:, None]; sep += pd.Series((np.abs(Q) @ SIDE).reshape(ND, 6).sum(1), DAYS) * A[b]; q = a * Q
    if b in PAT: P += q
    else: U += q
    c, s, _ = shared2(np.zeros_like(q) if b in PAT else q, q if b in PAT else np.zeros_like(q), how="rest"); srest += c + s; H = positions(Q) * a; G += np.abs(H).sum(1); NH += H; del H, Q, q
Yr = lambda s: s.mean() * 36500  # noqa: E731
def show(nm, cost, slip=0, keep=False):
    x = base + sep - cost - slip; g = x - base; st = stat(x); LOG.append(dict(name=f"final {nm}", **{k: round(v, 3) for k, v in st.items()}, years=yrs(x))); print(f"{nm:46} {st['cagr']:6.2f}%/yr sr {st['sr']:.2f} dd {st['dd']:.1f} | gain {Yr(g):+5.2f}%/yr t {g.mean() / g.std() * len(g) ** .5:4.1f} | {' '.join(f'{y % 100}:{100 * v:+.2f}' for y, v in g.groupby(YR).sum().items())}", flush=True); return x
print("mean gross", round(G.mean(), 2), "netted", round(np.abs(NH).sum(1).mean(), 2), "by year", {int(y): (round(float(G[np.repeat(YR == y, 6)].mean()), 2), round(float(np.abs(NH[np.repeat(YR == y, 6)]).sum(1).mean()), 2)) for y in range(2022, 2027)}, "| worst 1% of days, gross", round(float(np.quantile(G, .99)), 2), "netted", round(float(np.quantile(np.abs(NH).sum(1), .99)), 2))
line("separate, market orders (now)", base); show("separate accounts, daily books rest 4h", srest); O = np.zeros_like(U)
c, s, tu = shared2(U, P); xn = show("one account, market orders", c, s); c2 = c; c, s, _ = shared2(U, P, how="rest"); xr = show("one account, daily books rest 4h", c, s); cr = c
c, s, _ = shared(U + P, how="rest"); xa = show("one account, everything rests 4h, stops too", c, s)
if (D / "maker4_hard.npz").exists():
    q = np.load(D / "maker4_hard.npz"); E.M4 = {k: q[k] for k in q.files}; c, s, _ = shared2(U, P, how="rest"); show("  daily books rest, fill needs 4x deeper", c, s); E.M4 = None
for h in (1, 2, 3, 4, 5): c, s, _ = shared2(U, P, off=h); show(f"  daily books at {4 * h:02d}:00, market", c, s)
for d in (2, 3, 5, 7): c, s, _ = shared2(U, P, days=d); show(f"  daily books every {d} days, market", c, s)
for f in (.5, .25): c, s, _ = shared2(U, P, frac=f); show(f"  daily books, {f} of the rest a day", c, s)
rng = np.random.default_rng(0); g = []
for i in range(12):                                                              # each coin's daily trade moved to a random 4-hour step of the same day
    k = rng.integers(0, 6, (ND, N)); P2 = np.zeros_like(P); d, j = np.nonzero(P[0::6]); P2[d * 6 + k[d, j], j] = P[d * 6, j]; dl = np.zeros(N); lag = np.zeros(T)
    for t in range(T): dl = np.where(t % 6 == 0, P[t], dl * (1 + RET[t - 1])) if t else P[0].astype(float); done = k[t // 6] <= t % 6; dl = np.where(done, 0, dl); lag[t] = dl @ NET[t]
    c = (np.abs(U + P2) @ SIDE).reshape(ND, 6).sum(1); g.append(Yr(base + sep - c - lag.reshape(ND, 6).sum(1) - base))
print("random hour for each coin's daily trade: gain mean", round(np.mean(g), 2), "sd", round(np.std(g), 2), "best", round(max(g), 2))
print("costs doubled: separate", round(stat(base - sep)["cagr"], 2), "| one account market", round(stat(xn - c2)["cagr"], 2), "| one account, daily books rest", round(stat(base - sep + 2 * sep - 2 * cr)["cagr"], 2)); btc = pd.Series((1 + NET[:, J["BTCUSDT"]]).reshape(ND, 6).prod(1) - 1, DAYS); line("bitcoin perp at the same swings", btc * xr.std() / btc.std())
# Coin Rotation: spot in its own account, or perps inside the shared account
r = ret("rotation"); Q = trades("rotation")[0]; a = 1 / 12; c3, s3, _ = shared2(U * (1 - a) + a * Q, P * (1 - a)); alone = shared2(U * (1 - a), P * (1 - a))[0]; print("Coin Rotation as a 12th book, moved to perps: cost that cancels", round(Yr(alone - c3) + a * 100 * (np.abs(Q) @ SIDE).sum() / ND * 365, 3), "%/yr of the account")
pd.DataFrame(dict(separate=base, net=xn, net_rest=xr)).to_parquet(D / "final_series.parquet"); pd.DataFrame(LOG).to_csv(D / "trials_final.csv", index=False)
