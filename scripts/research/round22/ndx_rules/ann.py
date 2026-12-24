"""December change by the published rule. Rank every eligible company by value at the end of October (rule to 2025) or November (2026): outsiders in the first 75 join; places left by members ranked under 125, or 101-125 for the second year, go to the largest outsiders. Night of the notice for those forecast, those named, those missed; the same for the members forecast to go."""
from wts import *
from wl import cand
from picks import legsof, OUTX
on, idr = [np.nan_to_num(x) for x in etf_oc("QQQ")]
ev = events(); an = ev[(ev.kind == "annual") & (ev.a > 25)]; out = []; prev = set(); dump = []
for y in range(2011, 2027):
    s0 = ix(f"{y}-{'10-31' if y < 2026 else '11-30'}", "right") - 1; g = an[an.eff.str[:4] == str(y)]
    if g.empty: continue
    a = int(g.a.max() if y != 2023 else g.a.min()); s = a - 1; v = mval(s0) / 1e9; lin = [x for x in cand(s0, 60) if x[0] not in OUTX - {"Z"} and x[2] not in mem or (x[2] in mem and not M[s, mem[x[2]]])]
    memn = [(nm[n], v[n], n) for n in np.flatnonzero(M[s0] & M[s]) if np.isfinite(v[n])]; miss = int((M[s0] & ~np.isfinite(v)).sum()); al = sorted([(x, t, "m", n) for t, x, n in memn] + [(x, t, "o", j) for t, x, j in lin], key=lambda r: -r[0]); rk = {(r[1], r[2]): i + 1 + miss for i, r in enumerate(al)}      # members without a value are large on average: counted as ranked above
    mr = {t: rk[(t, "m")] for t, x, n in memn}; go = [t for t, r in mr.items() if r > 125 or (r > 100 and t in prev)]; prev = {t for t, r in mr.items() if r > 100}
    o = [(t, rk[(t, "o")], j) for t, x, j in lin]; top = [q for q in o if q[1] <= 75]; n = max(len(top), len(go)); F = o[:n]; adds = set(g[g.side == "add"].t); rem = set(g[g.side == "rem"].t)
    nt = []
    for t, r, j in F:
        l = legsof(t, j, a, min(a + 6, T)); nt.append(l[0][0] - on[a] if l else np.nan); dump.append((y, s, t, r, l[0][0] if l else np.nan, on[a], int(t in adds)))
    gn = [ON[a, i] - on[a] for i in g[(g.side == "add") & (g.n >= 0)].n]; gt = {t: n_ for t, x, n_ in memn}; ln = [ON[a, gt[t]] - on[a] for t in go if t in gt]; nl = [ON[a, i] - on[a] for i in g[(g.side == "rem") & (g.n >= 0)].n]
    pick = [t for t, _, _ in F]; out.append((y, len(F), len(set(pick) & adds), np.nanmean(nt) if nt else 0, np.nanmean(gn), len(go), len(set(go) & rem), np.nanmean(ln) if ln else 0, np.nanmean(nl)))
    print(y, "notice", days[s], "forecast", " ".join(f"{t}{'*' if t in adds else ''}{100*x:+.1f}" for t, x in zip(pick, nt)), "| named, missed:", ",".join(f"{t}#{rk.get((t,'o'),0)}" for t in adds - set(pick)), "| to go", ",".join(t + ("*" if t in rem else "") for t in go), "| went, missed:", ",".join(f"{t}#{mr.get(t,0)}" for t in rem - set(go)))
o = pd.DataFrame(out, columns="y n hit night_forecast night_named n_go hit_go night_go night_went".split()); o.to_parquet(D / "ann.parquet"); pd.DataFrame(dump, columns="y s t rank raw qqq hit".split()).to_parquet(D / "ann_names.parquet"); print((o.set_index("y") * [1, 1, 100, 100, 1, 1, 100, 100]).round(2).to_string())
for c_ in ("night_forecast", "night_named", "night_go", "night_went"): x = o[c_][o[c_] != 0]; print(c_, f"{100*x.mean():+.2f}% t{x.mean()/x.std()*len(x)**.5:.1f} up{100*(x>0).mean():.0f}% n{len(x)}")
