"""Crypto: which books earn their place in the shared account, and the rolling proof. Uses the trade lists of engine.py. c2_books.py [perp|all]"""
from engine import *
import json
kind = sys.argv[1] if len(sys.argv) > 1 else "perp"; BK = PERP if kind == "perp" else ["flow_v2", "flow_machine", "ml_book", "picker", "miner"] + EB
RT = pd.DataFrame({b: ret(b) for b in BK}); live = RT.notna().astype(float); QB = {b: trades(b)[0] for b in BK}; SEP = pd.DataFrame({b: (np.abs(QB[b]) @ SIDE).reshape(ND, 6).sum(1) for b in BK}, DAYS); Z = RT.fillna(0); YR = DAYS.year
PAT = [b for b in BK if b in TB]          # daily rebalancers: their trades may wait
MENU = {"net": {}, "band .0002": dict(band=.0002), "band .0005": dict(band=.0005), "band .001": dict(band=.001), "band .0005 edge": dict(band=.0005, to="edge"), "half a day": dict(frac=.5), "every 3 days": dict(days=3), "every 7 days": dict(days=7), "at 12:00": dict(off=3)}
MENU |= {k + ", resting": v | dict(how="rest") for k, v in MENU.items()}
def account(A, pol):
    """A: share of each book by day (rows may add up to anything). Returns separate and shared daily returns."""
    m = lambda bs: sum((np.repeat(A[b].to_numpy(np.float32), 6)[:, None] * QB[b] for b in bs if b in A and (A[b] != 0).any()), np.zeros((T, N), np.float32)); c, s, tu = shared2(m([b for b in BK if b not in PAT]), m(PAT), **pol); sep = (SEP[A.columns] * A).sum(axis=1); base = (Z[A.columns] * A).sum(axis=1); return base, base + sep - c - s, c, s, tu
eq = lambda L: L.div(L.sum(axis=1).clip(lower=1e-9), axis=0)  # noqa: E731
def riskw():                                                    # each January: equal risk, from earlier days only (first year: equal money)
    W = eq(live).copy()
    for y in range(2023, 2027):
        p = RT[YR < y]; ok = p.notna().sum() > 120; w = (1 / p.std().replace(0, np.nan)).where(ok, 0).fillna(0); m = YR == y; W.loc[m] = eq(live.loc[m] * w).to_numpy()
    return W
SH = {"equal money": eq(live), "equal risk": riskw()}; sr = lambda x: x.mean() / x.std() * 365 ** .5; LOG = []; note = lambda n, x: LOG.append(dict(name=f"{kind} {n}", **{k: round(v, 3) for k, v in stat(x).items()}, years=yrs(x)))  # noqa: E731
RES = {}
for wn, A in SH.items():
    P = {k: account(A, v) for k, v in MENU.items()}; base = P["net"][0]; print(f"== {wn}: {len(BK)} books"); line("separate", base["2023":]); [note(f"{wn} {k}", v[1]) for k, v in P.items()]
    line("netted only", P["net"][1]["2023":]); pk = {y: max(P, key=lambda k: sr(P[k][1][YR < y])) for y in range(2023, 2027)}; ch = pd.concat([P[k][1][YR == y] for y, k in pk.items()]); print("January choice", pk); line("ROLLING: way of trading chosen on earlier years", ch); note(f"{wn} rolling", ch)
    d = ch - base["2023":]; print("  gain over separate accounts by year", {y: round(100 * v, 2) for y, v in d.groupby(d.index.year).sum().items()}, "a year", round(d.mean() * 36500, 2), "t", round(d.mean() / d.std() * len(d) ** .5, 1), "| share from netting alone", round((P['net'][1] - base)["2023":].mean() * 36500, 2))
    c2 = pd.concat([(P[k][1] - P[k][2] - (Z * 0).sum(axis=1) - ((SEP * A).sum(axis=1) * 0))[YR == y] for y, k in pk.items()]); line("  rolling, costs of the shared account doubled", c2); line("  separate, costs doubled", (base - (SEP * A).sum(axis=1))["2023":]); RES[wn] = (base, ch, pk, P["net"][1])
A = SH["equal money"]; pol = MENU["net"]; b0, x0, c0, s0, _ = account(A, pol); Yr = lambda s: s["2022":].mean() * 36500  # noqa: E731
print("== each book inside the shared account (plain netting, same money in the others): what it adds, % of the account a year; own cost alone; cost it adds; Sharpe with all books", round(sr(x0), 2)); rows = []
for b in BK:
    B = A.copy(); B[b] = 0.; _, x, c, s, _ = account(B, pol); a = x0 - x; own = Yr(SEP[b] * A[b]); add = Yr(c0 - c); m = live[b] > 0; e = eq(live.drop(columns=b)); _, xe, *_ = account(e, pol); a = a[m]
    rows.append(dict(book=b, adds=Yr(a), own_cost=own, added_cost=add, cost_saved_pct=100 * (1 - add / own), t=a.mean() / a.std() * len(a) ** .5, sharpe_without=sr(xe), sharpe_change=sr(x0) - sr(xe), own_sharpe=sr(RT[b].dropna()), corr_rest=a.corr(x[m]), years=" ".join(f"{y % 100}:{100 * v:+.2f}" for y, v in a.groupby(a.index.year).sum().items())))
    print({k: (round(v, 2) if not isinstance(v, str) else v) for k, v in rows[-1].items()}, flush=True)
pd.DataFrame(rows).to_csv(D / f"books_{kind}.csv", index=False)
print("== drop rule: each January leave out the books whose removal raised the Sharpe of all earlier days (one at a time, worst first)")
STAND = {}; rng = np.random.default_rng(0)
def dropset(y):
    keep = list(BK); X = Z[YR < y] ; L = live[YR < y]
    s = lambda k: sr((X[k] * eq(L[k])).sum(axis=1))  # noqa: E731
    while len(keep) > 3:
        now = s(keep); q = {b: s([k for k in keep if k != b]) for b in keep if L[b].sum() > 120}; w = max(q, key=q.get)
        if q[w] <= now + .02: break
        keep.remove(w)
    return keep
KS = {y: dropset(y) for y in range(2023, 2028)}; print({y: sorted(set(BK) - set(k)) for y, k in KS.items()})
def masked(K): L = live.copy(); [L.loc[YR == y, [b for b in BK if b not in K[y]]].__setitem__(slice(None), 0) for y in ()]; return L
L = live.copy()
for y in range(2023, 2027): L.loc[YR == y, [b for b in BK if b not in KS[y]]] = 0.
_, xd, *_ = account(eq(L), pol); line("all books", x0["2023":]); line("books dropped by the rule", xd["2023":]); note("drop rule", xd["2023":]); rr = []
for i in range(20):
    L = live.copy()
    for y in range(2023, 2027): L.loc[YR == y, list(rng.choice(BK, len(BK) - len(KS[y]), replace=False))] = 0.
    base_ = (Z * eq(L)).sum(axis=1); rr.append(sr(base_["2023":]))
print("random drops of the same number: Sharpe (separate accounts) mean", round(np.mean(rr), 2), "best", round(max(rr), 2), "| rule on separate accounts", round(sr((Z * eq(pd.DataFrame({b: live[b].where([b in KS.get(y, BK) for y in YR], 0) for b in BK}))).sum(axis=1)["2023":]), 2))
print("== same swings: every line scaled to the separate accounts' volatility, a year"); b, ch, pk, nt = RES["equal money"]
for lev in (1, 2, 3): line(f"  shared account at {lev}x", ch * lev)
pd.DataFrame({f"{w}|{n}": v for w, r in RES.items() for n, v in (("separate", r[0]), ("rolling", r[1]), ("net", r[3]))}).to_parquet(D / f"series_{kind}.parquet"); pd.DataFrame(LOG).to_csv(D / f"trials2_{kind}.csv", index=False)
