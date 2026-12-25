"""Small Coin Carry: the pick of each January among 72 versions (live) against many versions in one account.
Same rules as round20/review_carry/cc.py run(feas=True, dead="prev"). Every version sizes its pairs from 1/V of the whole account; the shared margin
of an exchange is tested on all pairs together; a pair one version sells and another buys the same day is one position that is not traded."""
import sys, time, os
from common import *
os.chdir(ROOT); sys.path.insert(0, "scripts/research/round20/review_carry")
import cc
IDX, S, P, TB, maj, C = cc.IDX, cc.S, cc.P, cc.TB, cc.maj, cc.C
MG = 1 / 3; CAP = 1 + MG; PRE = {}


def prep(N, mult):
    if (N, mult) not in PRE:
        sig, ok, cst = cc.prep(N, mult); keys = list(ok)
        cand = {}
        PRE[N, mult] = (sig, ok, cst, keys, {})
    return PRE[N, mult]


def edge(N, mult, hold, d):
    """best pair of every coin that pays its costs and the bill rate on day d: (coin, pair index, value), best first"""
    sig, ok, cst, keys, memo = prep(N, mult)
    if (hold, d) not in memo:
        E = np.stack([np.where(ok[s, p][d], sig[p][d] * hold - 2 * cst[s, p] - TB[d] * CAP * hold, np.nan) for s, p in keys])
        E = np.where(np.isnan(E), -9, E); k = E.argmax(0); b = E.max(0); o = np.argsort(-b, kind="stable")
        memo[hold, d] = [(int(c), int(k[c])) for c in o if b[c] > 0]
    return memo[hold, d]


def run(choice, mult=1.0, t0="2020-01-01", t1="2026-12-21", net=True, stat=None):
    """choice(year) -> list of (N, slots, hold, leave, swap); a version dropped in January closes its pairs that day"""
    i0, i1 = IDX.get_loc(pd.Timestamp(t0, tz="UTC")), IDX.get_loc(pd.Timestamp(t1, tz="UTC"))
    eq, B, out, orders = 1.0, {}, [], 0
    for d in range(i0, i1 + 1):
        vs = choice(IDX[d].year); fee_tot = 0.; tr = {}
        x_cost = prep(vs[0][0], mult)[2]
        if d > i0:
            allH = [h for H in B.values() for h in H]
            pnl = max(eq - sum(h["q"] * (h["S"] + h["P"] * MG) for h in allH), 0) * TB[d - 1]; wl, wm = {}, {}
            for h in allH:
                hi = P[h["p"]]["h"][d - 1, h["c"]]; hi = h["P"] if not hi > 0 else max(hi, h["P"])
                h["hl"] = h["q"] * (hi - h["P"]); wl[h["p"]] = wl.get(h["p"], 0) + h["hl"]; wm[h["p"]] = wm.get(h["p"], 0) + h["q"] * h["P"] * MG
            forced = set()
            for p in wl:
                L, M = wl[p], wm[p]
                for h in sorted((h for h in allH if h["p"] == p), key=lambda h: -h["hl"]):
                    if L <= .9 * M: break
                    forced.add(id(h)); L -= h["hl"]; M -= h["q"] * h["P"] * MG
            for v, H in B.items():
                keep = []
                for h in H:
                    s, p, c = h["s"], h["p"], h["c"]; So, Po = S[s]["o"][d, c], P[p]["o"][d, c]; dead = not (So > 0 and Po > 0)
                    if dead: So, Po = h["S"], h["P"]
                    f = P[p]["f"][d - 1, c]; f = 0. if np.isnan(f) or dead else f
                    g = h["q"] * ((So - h["S"]) - (Po - h["P"]) + f * h["P"])
                    if id(h) in forced: g = min(g, 0) - .04 * h["q"] * h["P"]
                    h["S"], h["P"] = So, Po; pnl += g
                    if dead or id(h) in forced: pnl -= x_cost[s, p][c] * h["q"] * So
                    else: keep.append(h)
                B[v] = keep
            out.append(pnl / eq); eq += pnl
        def move(h, dq):                      # signed change of a pair, netted over the versions at the end of the day
            k = (h["s"], h["p"], h["c"]); a = tr.setdefault(k, [0., 0., h["S"]]); a[0] += dq; a[1] += abs(dq)
        for v in [v for v in B if v not in vs]:
            for h in B.pop(v): move(h, -h["q"])
        for v in vs:
            N, slots, hold, leave, swap = v; sig, ok, cst, keys, _ = prep(N, mult); H = B.setdefault(v, []); q0 = eq / len(vs); fee = 0.
            for h in list(H):
                if sig[h["p"]][d, h["c"]] < leave * TB[d] * CAP: fee += cst[h["s"], h["p"]][h["c"]] * h["q"] * h["S"]; move(h, -h["q"]); H.remove(h)
            slot = q0 / slots
            for h in H:
                u = h["q"] * (h["S"] + h["P"] * MG)
                if u > 1.35 * h["u0"] and u > slot:
                    q = h["q"] * max(slot, h["u0"]) / u; fee += cst[h["s"], h["p"]][h["c"]] * (h["q"] - q) * h["S"]; move(h, q - h["q"]); h["q"] = q; h["u0"] = max(slot, h["u0"])
            used = sum(h["q"] * (h["S"] + h["P"] * MG) for h in H)
            if used > q0 - fee:
                k = (q0 - fee) / used
                for h in H: fee += cst[h["s"], h["p"]][h["c"]] * h["q"] * (1 - k) * h["S"]; move(h, h["q"] * (k - 1)); h["q"] *= k; h["u0"] = min(h["u0"], h["q"] * (h["S"] + h["P"] * MG))
                used *= k
            def buy(c, k, size):
                nonlocal fee
                s, p = keys[k]; So, Po = S[s]["o"][d, c], P[p]["o"][d, c]; q = size / (So + Po * MG); fee += cst[s, p][c] * q * So
                h = dict(c=c, s=s, p=p, q=q, S=So, P=Po, u0=size); H.append(h); move(h, q)
            cnt = {}
            for h in H: cnt[h["c"]] = cnt.get(h["c"], 0) + 1
            L = []
            for c, k in edge(N, mult, hold, d): L += [(c, k)] * ((3 if maj[c] else 1) - cnt.get(c, 0))
            for c, k in L:
                if q0 - fee - used < .5 * slot: break
                sz = min(slot, q0 - fee - used); buy(c, k, sz); used += sz; cnt[c] = cnt.get(c, 0) + 1
            if swap and used > .85 * q0:
                z_ = lambda h: np.nan_to_num(sig[h["p"]][d, h["c"]])
                for c, k in L:
                    if cnt.get(c, 0) >= (3 if maj[c] else 1) or not H: continue
                    w = min(H, key=z_)
                    if (sig[keys[k][1]][d, c] - z_(w)) * hold - 2 * cst[keys[k]][c] < .02: break
                    sz = w["q"] * (w["S"] + w["P"] * MG); fee += cst[w["s"], w["p"]][w["c"]] * w["q"] * w["S"]; move(w, -w["q"]); H.remove(w); cnt[w["c"]] -= 1; buy(c, k, min(sz, slot)); cnt[c] = cnt.get(c, 0) + 1
        for (s, p, c), (n, g, So) in tr.items():
            x = abs(n) if net else g; fee_tot += x_cost[s, p][c] * x * So; orders += x * So > 1e-6 * eq
        if out: out[-1] = (1 + out[-1]) * (1 - fee_tot / eq) - 1
        eq -= fee_tot
        if stat is not None: stat.append((len({(h["s"], h["p"], h["c"]) for H in B.values() for h in H}), sum(h["q"] * (h["S"] + h["P"] * MG) for H in B.values() for h in H) / eq, max([0] + [h["q"] * h["S"] / eq for H in B.values() for h in H])))
    if stat is not None: stat.append(orders / (i1 - i0))
    return pd.Series(out, IDX[i0:i1])


if __name__ == "__main__":
    t = time.time(); G = pd.read_pickle(cc.D.replace("carry/data", "review_carry/data") + "grid_feas.pkl"); ALL = [(int(a), int(b), int(c), float(e), bool(f)) for a, b, c, e, f in G.columns]; tb = pd.Series(TB, IDX).reindex(G.index)
    print("versions", len(ALL), G.index[0].date(), G.index[-1].date())
    v = ALL[5]; r = run(lambda y: [v]); print("check, one version against cc.py: largest gap a day", float((r - G[G.columns[5]]).abs().max()), round(time.time() - t), "s", flush=True)
    def pick(k): return {y: [ALL[i] for i in np.argsort(-G[G.index.year < max(y, 2021)].sub(tb[G.index.year < max(y, 2021)], axis=0).mean().to_numpy(), kind="stable")[:k]] for y in range(2020, 2027)}
    out = {}; Y = lambda r: r["2021":]
    def do(nm, ch, k):
        s = []; a = Y(run(ch, stat=s)); od = s.pop(); b = Y(run(ch, mult=2.0)); s = np.array(s)[366:]; out[nm] = a
        x = (a - tb.reindex(a.index)); go("small_coin_carry", nm + f" [{od:.0f} pairs traded a day, {s[:, 0].mean():.0f} held]", k, a, b); print(f"      excess sharpe {x.mean() / x.std() * 365 ** .5:.2f}  at work {s[:, 1].mean():.2f}  largest pair {s[:, 2].max():.2f}  {time.time() - t:.0f} s", flush=True); return a
    P1 = pick(1); live = do("best 1 each January (live)", lambda y: P1[y], 1); print({y: p[0] for y, p in P1.items()})
    for nm, g in {"4: 10/20 slots, hold 10/40, 7 days": [(7, a, b, 0., True) for a in (10, 20) for b in (10, 40)], "6: 7/14/30 days x 10/20 slots, hold 20": [(n, a, 20, 0., True) for n in (7, 14, 30) for a in (10, 20)],
                  "12: days x slots x leave, hold 20": [(n, a, 20, l, True) for n in (7, 14, 30) for a in (10, 20) for l in (0., .5)], "36: all that swap": [v for v in ALL if v[4]], "all 72": ALL}.items():
        r = do(nm, lambda y: g, len(g)); print("      minus live, t:", *map(float, diff_t(r, live)), flush=True)
    P10 = pick(10); r = do("best 10 each January", lambda y: P10[y], 10); print("      minus live, t:", *map(float, diff_t(r, live)))
    pd.DataFrame(out).to_parquet(H / "data/carry.parquet")
