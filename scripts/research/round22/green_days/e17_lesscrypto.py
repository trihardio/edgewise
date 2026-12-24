"""Less money on crypto exchanges, because the crash of 10 October 2025 at its worst prices would have cost the accounts 23 to 25% for some minutes: rolling result, crash and what to expect. No carry, monthly decisions, 2x costs."""
from accounts import *
A = ("erc", "minvar", "half", "money"); rows = {}
for cr, us, g in ((.5, .5, (2., 1.)), (.35, .5, (2., 1.)), (.25, .6, (2., 1.)), (.15, .6, (2., 1.)), (.25, .6, (2., 1.5)), (.15, .6, (2., 1.5))):
    cap = dict(cr=cr, id=.4, us=us); p = H / f"data/monthly_cr{int(100*cr)}_u{int(10*g[1])}_nc.pkl"
    if cr == .5: o = raw("calm")
    elif p.exists(): o = pickle.load(open(p, "rb"))
    else: o = {d: one(R2, d, g, cap, bad=CARRY) for d in pd.date_range("2021-01-01", "2027-01-01", freq="MS")}; pickle.dump(o, open(p, "wb"))
    for hn, hows in (("calm ways", ("erc", "minvar")), ("all ways", A)):
        S = units(None, ("hedged", "all"), hows, raw=o); x = run(R2, S, g); s = green(x, True); w = S.loc["2027-01-01"]; w = w[w * money(w.index, g) > .002]; a = shape(w, g); l = lives(w, g, "plan", N=2000)
        rows[f"crypto {100*cr:.0f}%, US {100*us:.0f}% x{g[1]}, {hn}"] = {k: s[k] for k in ("yr", "sr", "dd", "day", "week", "month", "wd", "wm", "rm", "years")} | {"cr/id/us": f"{a['cr']:.0f}/{a['id']:.0f}/{a['us']:.0f}", "crash": float(a["crash"]), "plan": l["a year"], "plan fall": l["worst fall"], "pw": l["weeks"], "pm": l["months"], "dec": 100 * float((R1.loc["2026-12-01":"2026-12-20", S.columns].fillna(0) @ S.loc["2026-12-01"]).sum())}
t = pd.DataFrame(rows).T; t.to_csv(H / "data/e17.csv"); print(t.map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string())
