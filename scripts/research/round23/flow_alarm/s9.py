"""The fall rule with bills, attacked. Settings around it; a placebo (the same stops, taken from other paths); half deaths, slow fades over a year, coin books dying together, edges that come back; swings known in advance (planned), not measured on the path."""
from s7 import *
def fallp(wd, ks, back):
    r = wd[0]; on = np.ones(r.shape, bool)
    for j in range(6): e = np.cumsum(r[:, :, j], 1); e = np.pad(e, ((0, 0), (1, 0)))[:, :-1]; d = (np.maximum.accumulate(np.maximum(e, 0), 1) - e) / (VOL[j] * 365 ** .5); on[:, :, j] = Q.latch(d > ks[j], d < back * ks[j])
    return on
def scen(nm, rate, sd):
    wd = world(rate, sd, revive=.5 if nm == "comes back (50% a year)" else 0., together=1. if nm == "coin books die together" else 0.); r, al, *_ , die = wd; lift = (PLAN + FEE) / 365
    if nm == "half deaths": r += (~al * lift / 2).astype(np.float32)
    if nm == "slow fade, a year": d = np.arange(DAYS)[None, :, None] - die[:, None]; r += (~al * lift * np.clip(1 - d / 365, 0, 1)).astype(np.float32)
    return wd
if __name__ == "__main__":
    A = lambda k: [k] * 6; SETS = {f"fall {k}, back {b}": (A(k), b) for k, b in ((.5, .5), (.75, .5), (1., .5), (1.25, .5), (1.5, .5), (2., .5), (1., .25), (1., .75), (1., .9), (1.25, .75))} | {"coins 1.0, others 1.25": ([1., 1., 1.25, 1.25, 1.25, 1.25], .5), "coins 1.0, others 1.5": ([1., 1., 1.5, 1.5, 1.5, 1.5], .5)}; rows = []
    PL_ = [("base", r) for r in (0., .1, .2, .3)] + [(s, .2) for s in ("half deaths", "slow fade, a year", "coin books die together", "comes back (50% a year)")]
    for sc, rate in PL_:
        for sd in (17, 18, 19):
            wd = scen(sc, rate, sd); one = np.ones(wd[0].shape, bool); g = np.random.default_rng(sd); perm = [g.permutation(NP) for _ in range(6)]; W2 = {fc: mixw(WS[fc], fc, "bills") for fc in (1., 2.)}; base = {fc: acc(one, wd, WS[fc], fc, False) for fc in (1., 2.)}
            todo = SETS if sc == "base" else {k: v for k, v in SETS.items() if k in ("fall 0.75, back 0.5", "fall 1.0, back 0.5", "fall 1.25, back 0.5", "fall 1.5, back 0.5")}
            for nm, (k, b) in todo.items():
                on = fallp(wd, k, b)
                for tag, o in (("", on),) + ((("placebo ", np.stack([on[perm[j], :, j] for j in range(6)], 2)),) if nm in ("fall 1.0, back 0.5", "fall 1.25, back 0.5") else ()):
                    for fc in (1., 2.): a = acc(o, wd, W2[fc], fc, True); rows.append([sc, rate, tag + nm, fc, sd, *a, add(a, base[fc])])
            print(sc, rate, sd, flush=True); del wd
    d = pd.DataFrame(rows, columns=["case", "rate", "rule", "fc", "seed", "plan", "bad", "living_out", "dead_held", "added"]); d.to_csv(D / "s9.csv", index=False); d["w"] = d.case.str[:14] + " " + (100 * d.rate).astype(int).astype(str)
    for fc in (1., 2.): print("coins", fc); print(d[d.fc == fc].pivot_table(index="rule", columns="w", values="added", sort=False).round(1).to_string())
    log([["s9 attack", f"{i}", round(v, 2), "points added"] for i, v in d.groupby(["fc", "w", "rule"]).added.mean().items()])
