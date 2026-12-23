"""Kick-off short, honest version: spread from the tick size, borrow fee, only tokens that could be shorted, entries chosen from past years; then names never used before."""
from fan_lib import *
o, v = bars(); m = matches(); XS = ["ALPINE", "CHZ"]; TOK = CL + XS
def tick(s):   # smallest price step seen in the last 30 days, known before the day starts
    def f(a): u = np.unique(a[np.isfinite(a)]); return np.diff(u).min() if len(u) > 2 else np.nan
    d = s.groupby(s.index.floor("D")).apply(lambda x: x.values); out = {}
    ks = list(d.index)
    for i in range(0, len(ks)): 
        if i % 7 == 0 or i == 0: last = f(np.concatenate(d.values[max(0, i - 30):i])) if i > 3 else np.nan
        out[ks[i]] = last
    return pd.Series(out)
side = {}
for s in TOK:
    t = tick(o[s]).reindex(o.index.floor("D")).values; side[s] = .0010 + np.maximum(.75 * t / o[s].values, .0005) + .0005
side = pd.DataFrame(side, index=o.index).ffill()
print("cost a side %, yearly median", (100 * side[CL].median(axis=1).resample("YE").median()).round(2).tolist(), "2026", (100 * side[CL][side.index >= "2026"].median()).round(2).to_dict())
A, B = (1, 2, 3, 6, 12, 24, 48), (-1, 0, 1)
def study(px, vol, ev, hedge):
    """ev: tok, h0, kind. Return from hour a to hour b less BTC."""
    lo = np.log(px); pos = {t: i for i, t in enumerate(px.index)}; H = np.log(hedge.reindex(px.index)).values; r = []
    for e in ev.itertuples():
        i = pos.get(e.h0)
        if i is None or i < 800 or i + 49 >= len(px): continue
        x = lo[e.tok].values
        if not np.isfinite(x[i - 760]) or not np.isfinite(x[i]): continue
        vv = vol[e.tok].values; d = dict(e._asdict()); d["i"] = i; d["ru24"] = x[i - 1] - x[i - 25] - (H[i - 1] - H[i - 25]); d["ru72"] = x[i - 1] - x[i - 73] - (H[i - 1] - H[i - 73])
        d["vr"] = np.log((vv[i - 25:i - 1].sum() + 1) / (vv[i - 745:i - 25].sum() / 30 + 1)); d["dv"] = np.log10(vv[i - 745:i - 1].sum() / 31 + 1)
        for b in A: d[f"r{b}"] = x[i + b] - x[i] - (H[i + b] - H[i]); d[f"u{b}"] = np.exp(x[i + b] - x[i]) - 1
        d["pre"] = x[i] - x[i - 6] - (H[i] - H[i - 6]); r.append(d)
    return pd.DataFrame(r)
def kind(s, lg, ko):
    s = str(s)
    if "Friendl" in s: return "friendly"
    if "Champions League" in s or "Libertadores" in s: return "ucl_ko" if (ko.month in (2, 3, 4, 5, 6, 8) and "Champions" in s) or ("Libert" in s and ko.month > 6) else "ucl"
    if "Europa" in s or "Conference" in s or "Sudamericana" in s: return "uel"
    if "World Cup" in s or "Super Cup" in s or "Euro " in s or "Copa Am" in s or "UEFA Euro" in s: return "big"
    if any(k in s for k in ("Cup", "Coppa", "Copa", "Coupe", "Taça", "Taca", "Shield", "Trophy", "Nations", "Qualif")): return "cup"
    return "league"
m["kind"] = [kind(a, b, c) for a, b, c in zip(m.season, m.lg, m.ko)]; m["tok"] = m.club
E = study(o, v, m[["tok", "h0", "kind", "ha", "res"]], o["BTC"]); E["y"] = E.h0.dt.year; E["c"] = [side[t].values[i] + side[t].values[i + 24] for t, i in zip(E.tok, E.i)]
E.to_parquet(D / "fan_E.parquet")
def line(x, tag):
    g = x.groupby(x.h0.dt.floor("D"))[[f"r{b}" for b in A] + ["pre", "ru72"]].mean(); print(f"{tag:22s} n {len(x):4d} days {len(g):4d} " + " ".join(f"{k} {100*g[k].mean():+.2f}({g[k].mean()/g[k].std()*len(g)**.5:+.1f})" for k in ("pre", "r1", "r3", "r6", "r24", "r48")))
for k, g in E.groupby("kind"): line(g, k)
for y, g in E[E.kind.str.startswith("ucl")].groupby("y"): line(g, f"ucl {y}")
u = E[E.kind.str.startswith("ucl")]; line(u[u.ru72 > .03], "ucl run-up > 3%"); line(u[u.ru72 <= .03], "ucl no run-up"); line(E[(E.kind == "league") & (E.ru72 > .05)], "league run-up > 5%")
# --- fresh names (Gate), never looked at before ---
gp, gv = {}, {}; gm = []
for f in sorted((D / "gate").glob("*.csv")):
    d = pd.read_csv(f, header=None, names=["t", "vol", "c", "h", "l", "o"]).drop_duplicates("t"); d.index = pd.to_datetime(d.t, unit="s", utc=True); d = d.sort_index(); gp[f.stem] = d.o; gv[f.stem] = d.vol * d.c
    for q in sorted((D / "espn2").glob(f"{f.stem}_*.tsv")):
        if q.stat().st_size: z = pd.read_csv(q, sep="\t", header=None, names=["id", "ko", "season", "lg", "ha", "gf", "ga", "opp", "st"], quoting=3); z["tok"] = f.stem; gm.append(z)
if gp:
    gp = pd.DataFrame(gp); ix = pd.date_range(gp.index[0], gp.index[-1], freq="h"); gp = gp.reindex(ix).ffill(limit=24); gv = pd.DataFrame(gv).reindex(ix).fillna(0)
    gm = pd.concat(gm).drop_duplicates(["tok", "id"]); gm = gm[gm.st.isin(["STATUS_FULL_TIME", "STATUS_FINAL_AET", "STATUS_FINAL_PEN"])]; gm["ko"] = pd.to_datetime(gm.ko, utc=True, format="mixed"); gm["h0"] = gm.ko.dt.floor("h"); gm["kind"] = [kind(a, b, c) for a, b, c in zip(gm.season, gm.lg, gm.ko)]
    G = study(gp, gv, gm[["tok", "h0", "kind", "ha"]], o["BTC"]); G.to_parquet(D / "fan_G.parquet"); print("FRESH NAMES on Gate, $ a day", (gv.tail(24 * 60).sum() / 60).round(0).to_dict()); line(G[G.kind != "friendly"], "fresh official")
    for k, g in G.groupby("kind"): line(g, "fresh " + k)
    for t, g in G[G.kind != "friendly"].groupby("tok"): line(g, "fresh " + t)
f1 = pd.concat([pd.read_csv(f, sep="\t", header=None) for f in sorted((D / "f1").glob("*.tsv"))]); h = pd.DataFrame(dict(tok="ALPINE", h0=pd.to_datetime(f1[0] + " " + f1[1], utc=True).dt.floor("h"), kind="f1")); h = h[h.h0 < o.index[-60]]
F = study(o, v, h, o["BTC"]); line(F, "ALPINE at F1 start"); [line(g, f"ALPINE {y}") for y, g in F.groupby(F.h0.dt.year)]
al = pd.concat([m[m.kind.str.startswith("ucl")][["h0", "tok"]], gm[gm.kind.str.startswith("ucl")][["h0", "tok"]] if len(gp) else None]); n = al.groupby("h0").tok.nunique(); 
for a, b in ((1, 2), (3, 9)): z = n[(n >= a) & (n <= b)].index; line(study(o, v, pd.DataFrame(dict(tok="CHZ", h0=z, kind="x")), o["BTC"]), f"CHZ, {a}-{b} clubs in UCL")
