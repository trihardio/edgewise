from acct import *
import json, sys
R, R2 = load(), load(2); out = {}; pd.options.display.width = 220
print("== chains by leverage, crypto place levered")
rows = []
for mn, menu, cap in (("CORE", CORE, CAP), ("HOT", HOT, CAP), ("FULL", FULL, CAP), ("CORE35", CORE, ACC["steady"][2])):
    for f in ((1, 1.5, 2, 2.5, 3, 4, 5) if mn != "CORE35" else (1,)):
        x, W = chain2(R, menu, f, cap=cap); s = summ(x); w, m = weights(R, 2027, menu, f, cap=cap)
        r = dict(menu=mn, f=f, L=round(w.sum(), 2), gross=round(gross(w, m), 1), **s, x2=round(stat(chain2(R2, menu, f, cap=cap)[0])["yr"], 1))
        for c in ("tested", "plan", "half"):
            b = boot(R, w, m, c); r |= {c: "/".join(map(str, b["yr"])), c + "_dd": "/".join(map(str, b["dd"])), c + "_wm": "/".join(map(str, b["worst_month"])), c + "_halfpk": b["half_peak"], c + "_halfst": b["half_start"], c + "_lose3y": b["lose3y"]}
        rows.append(r)
T = pd.DataFrame(rows); T.to_csv(H / "leverage.csv", index=False)
print(T[["menu", "f", "L", "gross", "yr", "vol", "sr", "dd", "wm", "exbest", "x2", "years"]].to_string(index=False)); print(T[["menu", "f", "L", "tested", "plan", "plan_dd", "plan_wm", "plan_halfpk", "plan_halfst", "plan_lose3y"]].to_string(index=False)); print(T[["menu", "f", "half", "half_dd", "half_wm", "half_halfpk", "half_halfst", "half_lose3y", "tested_dd", "tested_halfpk"]].to_string(index=False))
print("== accounts for 2027"); u = fx()
for a, (menu, f, cap) in ACC.items():
    w, m = weights(R, 2027, menu, f, cap=cap); x, W = chain2(R, menu, f, cap=cap); x.rename("ret").rename_axis("date").to_csv(H / f"returns_{a}.csv", float_format="%.8f")
    print(a, "money", m.round(3).to_dict(), "| units", w.round(3).to_dict())
    y = (1 + x) * (1 + (1 / u).pct_change().reindex(x.index).fillna(0)) - 1; print("  in rupiah", summ(y))
    for vt in (1., 1.5): print("  volatility target, scale up to", vt, summ(chain2(R, menu, f, vt=vt, cap=cap)[0]))
    print("  no exchange failure:", {c: boot(R, w, m, c, fail=False)["half_peak"] for c in ("plan", "half")})
    d = R.loc["2026-12-01":"2026-12-21", w.index].fillna(0); k = (1 + d).prod() - 1; k["flow2"], k["listing2"] = -.0184, -.049; w6 = weights(R, 2026, menu, f, cap=cap)[0]; print("  December 1-21:", round(100 * float((w6 * k[w6.index]).sum()), 1), (100 * k).round(1).to_dict())
    P = pd.DataFrame(pots(R[:END], w, m), R[:END].index); q = P["2022":]; print("  worst 21 days of each place", [round(100 * v, 1) for v in ((1 + q).rolling(21).apply(np.prod, raw=True) - 1).min()], "all at once:", round(100 * float((((1 + q).rolling(21).apply(np.prod, raw=True) - 1).min() * m.to_numpy()).sum()), 1))
    z = P["2011":END].iloc[:, 1:] @ m.to_numpy()[1:]; print("  IDX and US part only, 2011-26, share of account:", {k: round(float(v), 1) for k, v in stat(z / m.iloc[1:].sum()).items()})
    lo = {n: summ(chain2(R, [q for q in menu if q != n], f, cap=cap)[0]) for n in menu}; print("  leave one out yr/sr/dd:", {n: (v["yr"], v["sr"], v["dd"]) for n, v in lo.items()})
x = chain2(R, ["flow1", "listing1", "v10", "altv4"], 1, "Q")[0]; print("today's paper books, equal parts:", summ(x))
