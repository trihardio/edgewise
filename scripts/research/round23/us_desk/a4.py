"""The account by the broker's rules. Money asked per dollar: small companies 100%, 3x funds 90%, IWM short 30%, Report Day names 50% (day only, no loan at night). Which mix of sleeves? 2x costs beside each. -> data/a4.npz"""
import acct, time; from rdlib import *
e5 = np.load(H / "data/eng5.npz"); acct.EW = e5["Wm"].astype("f8"); E = cand(); d0 = E.e0.values; ok = (E.ok & (E.yr >= 2014)).values & (d0 >= 0) & np.isfinite(E.r1.values); d = np.maximum(d0, 0); S = {k: np.nan_to_num(E[k].values) for k in "zsg"}; w = weights(d, ok, S); m = yr >= 2016
RD = {c: rdarr(E, w, opening(E, c)) for c in (1., 2.)}; RD2 = {c: (a[0], a[1] * 2, a[2], a[3]) for c, a in RD.items()}; ALL = list(range(54)); Yh = {Y: (0., 0) if Y < 2016 else (1., 2) if Y < 2020 else (1., 0) if Y == 2026 else (1., 3) for Y in range(2014, 2027)}; MG = dict(small=1., eng=.9, rd=.5, short=.3); out = {}
OA = {}
for x in (1.,): r, u = run([0], 3, hedge=(0, 0), fdscale=1e-9, orx=1.); show("Overlooked Results alone as lots (own hedge on)", r); print("   invested", u["inv"][m].mean().round(2))
def go(n, key, **k):
    t0 = time.time(); r, u = run(ALL, 3, hedge=Yh, marg=MG, **{a: (b[1.] if a == "rd" else b) for a, b in k.items()}); r2, _ = run(ALL, 3, hedge=Yh, marg=MG, cost=2., **{a: (b[2.] if a == "rd" else b) for a, b in k.items()}); s = show(n, r); s2 = stats(r2)
    need = u["inv"] + .9 * u["eng"] + .3 * u["hedge"] + .5 * u["rd"]; print(f"      2x costs {s2['cagr']:.1f}% Sh {s2['sharpe']:.2f} DD {s2['dd']:.0f} | small companies {u['inv'][m].mean():.2f}, Engine A {u['eng'][m].mean():.2f}, Report Day {u['rd'][u['rd'] > 0].mean():.2f} on its days, wanted {np.mean(k['rd'][1.][1].sum() / max((u['rd'] > 0).sum(), 1)) if 'rd' in k else 0:.2f}; margin over equity on {(need[m] > 1.02).sum()} days, most {need[m].max():.2f} ({time.time() - t0:.0f}s)", flush=True); out[key] = r; out[key + "_2x"] = r2; return r
b = go("Filing Drift, all versions, hedged", "fd"); a = go("+ Report Day", "fd_rd", rd=RD); diff(a, b); c = go("+ Report Day twice the size", "fd_rd2", rd=RD2); diff(c, b)
for q in (.5, 1.): x = go(f"+ Report Day + Overlooked Results {q}", f"fd_rd_or{q}", rd=RD, orx=q); diff(x, a)
for g in (.1, .2, .3): x = go(f"+ Report Day + Engine A up to {g}", f"fd_rd_e{g}", rd=RD, eng=1., engcap=g); diff(x, a)
for q, g in ((.5, .1), (.5, .2), (1., .1), (1., .2)): x = go(f"+ Report Day + OR {q} + Engine A up to {g}", f"all_{q}_{g}", rd=RD, orx=q, eng=1., engcap=g); diff(x, a)
np.savez(H / "data/a4.npz", **out)
