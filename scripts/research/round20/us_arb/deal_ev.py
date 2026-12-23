"""Deal events, causal: a jump of 8%+ with a merger-type filing within three days, then a pinned price (5 sessions). -> data/deal_ev.parquet"""
from deals import *
f = pd.read_parquet(D / "forms.parquet"); it = pd.read_parquet(D / "items.parquet")
good = f[f.form.isin(["DEFM14A", "PREM14A", "SC 14D9", "SC TO-T", "DEFM14C", "DEFA14A", "425", "SC TO-C", "SC 13E3"])][["j", "i", "form"]]
k101 = it[it["items"].str.contains("1.01")][["j", "i"]].assign(form="8K101"); ev = pd.concat([good, k101])
Rm = np.asarray(R); rows = []
hard = set(map(tuple, f[f.form.isin(["DEFM14A", "PREM14A", "SC 14D9", "SC TO-T", "DEFM14C"])][["j"]].drop_duplicates().values))
for j, x in ev.groupby("j"):
    r = Rm[:, j]; p = np.asarray(P[:, j]); fi = np.sort(x.i.values); L = LAST[j]; jm = np.flatnonzero(r > .08); prev = -999
    for i in jm:
        if i < 60 or i - prev < 30: continue
        near = x[(x.i >= i - 1) & (x.i <= i + 3)]
        if not len(near): continue
        frm = set(near.form); know = max(i, int(near.i.min())) ; a = max(i, know); t0 = a + 5
        if t0 + 1 >= min(L, T - 2): continue
        pin = r[a + 1:t0 + 1]; prints = np.isfinite(p[a:t0 + 1]).sum(); prior = r[max(0, i - 120):i - 1]
        if prints < 4: continue
        prev = i; e = t0 + 1; pe = p[e] if np.isfinite(p[e]) else np.nan
        if not np.isfinite(pe): 
            q = np.flatnonzero(np.isfinite(p[e:e + 3])); 
            if not len(q): continue
            e = e + q[0]; pe = p[e]
        rows.append(dict(j=j, i=i, know=know, e=e, pe=pe, jump=r[i], pin=np.std(pin), pinabs=np.abs(pin).max(), pvol=np.std(prior), forms=",".join(sorted(frm)), last=L, end=END[j], src=SRC[j], dv=np.nanmedian(np.asarray(DV[max(0, i - 60):i, j])) if SRC[j] else np.nan))
E = pd.DataFrame(rows)
Rt = Rm.copy(); q = np.flatnonzero((END == 2) & (LAST < T - 1)); Rt[LAST[q] + 1, q] = -.5
def path(j, e, n): return Rt[e + 1:min(e + 1 + n, T), j]
for n in (20, 60, 120, 250): E[f"r{n}"] = [np.prod(1 + path(j, e, n)) - 1 for j, e in zip(E.j, E.e)]
E["life"] = np.minimum(E["last"], T - 1) - E.e; E["gone250"] = (E.life <= 250) & (E["last"] < T - 5); E["y"] = days[E.i].astype("datetime64[Y]").astype(int) + 1970
E["mn"] = [np.minimum.accumulate(np.cumprod(1 + path(j, e, 250)))[-1] - 1 if e + 1 < T else np.nan for j, e in zip(E.j, E.e)]
E.to_parquet(D / "deal_ev.parquet"); print(len(E), E.y.value_counts().sort_index().to_dict())
for a, b in ((0, .002), (.002, .004), (.004, .007), (.007, .012), (.012, .02), (.02, 1)):
    for nm, m in (("hard/tender", E.forms.str.contains("14D9|TO-T|TO-C|DEFM|PREM")), ("DEFA/425/13E3", E.forms.str.contains("DEFA|425|13E3") & ~E.forms.str.contains("14D9|TO-T|TO-C|DEFM|PREM")), ("8K only", E.forms == "8K101")):
        g = E[m & (E.pin >= a) & (E.pin < b) & (E.pe > 2)]
        if len(g) > 10: print(f"pin {a}-{b} {nm:14} n {len(g):4} gone {g.gone250.mean():.2f} life {g.life.clip(upper=250).median():4.0f} r60 {100*g.r60.mean():5.2f} r120 {100*g.r120.mean():5.2f} med {100*g.r120.median():5.2f} worst5% {100*g.r120.quantile(.05):6.1f} jump {g.jump.median():.2f}")
