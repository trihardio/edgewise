"""What to expect: 4,000 lives of three years for each candidate account with the weights of January 2027, books earning only what round 21's luck cut leaves them, drawn in blocks of whole weeks."""
from acc import *
PLN = pd.read_csv(H / "data/plan.csv", index_col=0); PLN.loc[["carry", "carry3"], "plan"] -= CASH                  # their bills are taken off
ALLH, T = ("erc", "minvar", "half", "money"), (12, 24, 45); HP = [n for n in REAL if n in HEDGED]


def now(pools, hows, g, y=2027, tops=T):
    q = [weights(R2, y, *menu(R2, y, p, t)[:2], h, g).to_dict() for p in pools for t in tops for h in hows]; w = pd.DataFrame(q).fillna(0).mean(); return w[w * money(w.index, g) > .002]


def lives(w, g, case="plan", N=4000, weeks=156, seed=7, crash=.1, fail=.015):
    rng = np.random.default_rng(seed); b = list(w.index); D = R1.loc["2022-01-03":"2026-11-29", b]; m0 = D.mean(); D = np.array(D - m0); nw = len(D) // 7; D = D[:nw * 7].reshape(nw, 7, len(b))
    for j in range(len(b)):                                                       # a book without early years: its own later weeks stand in
        bad = np.isnan(D[:, :, j]).any(1); ok = np.flatnonzero(~bad); D[bad, :, j] = D[rng.choice(ok, bad.sum()), :, j]
    u = np.einsum("wdj,j->wd", D, w.to_numpy()); new = rng.random((N, weeks)) < 1 / 6; new[:, 0] = True; s = rng.integers(0, nw, (N, weeks)); at = np.maximum.accumulate(np.where(new, np.arange(weeks), 0), 1); i = (np.take_along_axis(s, at, 1) + np.arange(weeks) - at) % nw
    pl = PL[b].to_numpy(); t = PLN.loc[b]; mu = (t["plan"] if case != "tested" else m0 * 365).to_numpy().copy(); mu = np.where(mu > 0, mu * (.5 if case == "half" else 1), mu); vol = R1[b]["2022":].rolling(5).sum().std().to_numpy() * 73 ** .5
    C = np.where(pl[:, None] == pl, .8, .3); np.fill_diagonal(C, 1.); mm = mu + (0 if case == "tested" else 1) * (rng.standard_normal((N, len(b))) @ np.linalg.cholesky(C).T) * vol / np.sqrt(t.years.to_numpy() + 2)
    c = money(w.index, g).to_numpy(); us = pl == "us"; r = u[i].reshape(N, -1) + (mm @ w.to_numpy())[:, None] / 365 - .055 / 365 * ((w.to_numpy() * (1 - c))[us].sum())
    if case != "tested":
        hit = rng.random(r.shape) < crash / 365; r = np.where(hit, -sum(w[n] * CR[n] for n in b if PL[n] == "cr"), r); gone = rng.random(r.shape) < 2 * fail / 365; r = r - gone * .5 * (c * w.to_numpy())[pl == "cr"].sum()
    e = np.cumprod(1 + np.maximum(r, -.99), 1); wk = e[:, 6::7] / np.column_stack([np.ones(N), e[:, 6:-7:7]]) - 1; k = r.shape[1] // 30; ed = np.column_stack([np.ones(N), e[:, 29:30 * k:30]]); mo = ed[:, 1:] / ed[:, :-1] - 1; dd = 100 * (1 - e / np.maximum(np.maximum.accumulate(e, 1), 1)).max(1); yr = 100 * (e[:, -1] ** (365 / r.shape[1]) - 1)
    def run(z):
        c = np.zeros(N, int); best = c.copy()
        for q in range(z.shape[1]): c = np.where(z[:, q], c + 1, 0); best = np.maximum(best, c)
        return best
    q = lambda v, *p: "/".join(f"{x:.0f}" for x in np.percentile(v, p)); r1 = r[:, :365]
    return {"a year": q(yr, 50, 5, 95), "green days": f"{100*(r>0).mean():.1f}", "weeks": f"{100*(wk>0).mean():.0f} ({q(100*(wk>0).mean(1),5,95)})", "months": f"{100*(mo>0).mean():.0f} ({q(100*(mo>0).mean(1),5,95)})", "red days run": q(run(r < 0), 50, 95), "red weeks run": q(run(wk < 0), 50, 95), "red months run": q(run(mo < 0), 50, 95),
            "worst day": f"{np.percentile(100*r.min(1),50):.1f}/{np.percentile(100*r.min(1),5):.0f}", "worst fall": q(dd, 50, 95), "half": f"{100*(dd>=50).mean():.1f}", "down after 3y": f"{100*(yr<0).mean():.0f}"}


CAND = {"hedged, all ways 2": ((HP,), ALLH, 2.), "hedged, calm ways 2": ((HP,), ("erc", "minvar"), 2.), "all + hedged 2": ((HP, REAL), ALLH, 2.), "all + hedged 3": ((HP, REAL), ALLH, 3.), "all, calm ways 2": ((REAL,), ("erc", "minvar"), 2.), "hedged, dollars 3": ((HP,), ("half", "money"), 3.), "hedged, dollars 3+": ((HP,), ("half", "money"), (3., 1.5)),
        "all + hedged, dollars 3": ((HP, REAL), ("half", "money"), 3.), "all + hedged, dollars 3+": ((HP, REAL), ("half", "money"), (3., 1.5)), "all, dollars 3+": ((REAL,), ("half", "money"), (3., 1.5))}
if __name__ == "__main__":
    rows, Ws = {}, {}
    for nm, (p, h, g) in CAND.items():
        w = now(p, h, g); Ws[nm] = w.round(4).to_dict(); s = shape(w, g)
        for case in ("tested", "plan", "half") if "2" in nm or "3+" in nm else ("plan",): rows[f"{nm} | {case}"] = lives(w, g, case) | {"books": s["books"], "money cr/id/us": f"{s['cr']:.0f}/{s['id']:.0f}/{s['us']:.0f}", "crash": round(s["crash"])}
    json.dump(Ws, open(H / "data/weights_2027.json", "w"), indent=1); t = pd.DataFrame(rows).T; t.to_csv(H / "data/e10.csv"); print(t.to_string())
