"""The one read of 2020-01-01 to 2026-12-11 for rules A and B. Refuses unless FREEZE.md holds this code's hash. `dry` = same code on design data."""
from rule import *
from book import groups
import hashlib, json
IDX = HIT.parent / "idx"
CODE = hashlib.sha256(b"".join(p.read_bytes() for p in (IDX / "lib.py", IDX / "book.py", IDX / "v10.py", HIT / "sim.py", HIT / "sig.py", HIT / "part.py", HIT / "rule.py", HIT / "sealed.py"))).hexdigest()


def tstats(d, yrs):
    if len(d) < 5: return dict(n=len(d))
    p = d.pct; return {k: round(float(v), 2) for k, v in dict(n=len(d), yr=len(d) / yrs, win=100 * (p > 0).mean(), be=be(p), net=p.mean(), med=p.median(), avg_win=p[p > 0].mean(), avg_loss=p[p <= 0].mean(), worst=p.min(), p5_day=boot(d), p5_month=boot(d, "m"), days=d.days.mean()).items()}


def report(m, a, b, nr=20, full=True):
    f = feats_done(m); P = prep_done(m); S = signals(m, f, P); G = groups(m); pr = f["smooth"].to_numpy(float); S["A or B"] = S["A"] | S["B"]; out = {}; keep = {}
    i0, i1 = P["idx"].searchsorted(pd.Timestamp(a)), P["idx"].searchsorted(pd.Timestamp(b)); yrs = (i1 - i0) / 243
    for n in S:
        F = fills_open(P, S[n], a, b); d = run(P, F, **EXIT); keep[n] = d.assign(sym=m["C"].columns[d.j]); q = tstats(d, yrs)
        q["net2x"] = round(run(P, F, k=2., **EXIT).pct.mean(), 2); q["win2x"] = round(100 * (run(P, F, k=2., **EXIT).pct > 0).mean(), 1); q["closed_only"] = tstats(d[d.why != "end"], yrs); r = d.sort_values("pct"); top = d.groupby("day").pct.sum().nlargest(10).index
        q["net_without_best_10_days"] = round(d[~d.day.isin(top)].pct.mean(), 2); q["years"] = {int(y): [len(x), round(100 * (x.pct > 0).mean()), round(be(x.pct), 0), round(x.pct.mean(), 2)] for y, x in d.groupby(d.day.dt.year)}; q["exits"] = d.groupby("why").pct.agg(["count", "mean"]).round(1).T.to_dict(); out[n] = q
        for tag, kw in (("account", dict(group=G)), ("account 2x", dict(group=G, k=2.)), ("account, 5% open risk", dict(group=G, openrisk=.05))):
            e, T = account(P, S[n], a, b, pr, **kw); q[tag] = {k: round(float(v), 2) for k, v in astats(e, T).items()} | ({"years": years(e)} if tag == "account" else {})
    if not full: return out, keep
    rng = np.random.default_rng(3); on = m["bull"].to_numpy() & np.asarray(P["idx"] >= a); u = m["liq"] | m["mid"]; C = m["C"]
    ev = lambda R: (lambda d: (len(d), 100 * (d.pct > 0).mean(), d.pct.mean()))(run(P, fills_open(P, R, a, b), **EXIT))
    pool = ((f["ma200"] > 0) & u).to_numpy() & ~S["A"]; z = []
    for _ in range(nr):
        R = np.zeros_like(S["A"])
        for t in np.where(S["A"].any(1) & on)[0]: c = np.where(pool[t])[0]; R[t, rng.choice(c, min(S["A"][t].sum(), len(c)), replace=False)] = True
        z.append(ev(R))
    out["control A: random stock, same day"] = dict(median=np.median(z, 0).round(2).tolist(), best_net=round(max(x[2] for x in z), 2), best_win=round(max(x[1] for x in z), 1))
    pc = pd.DataFrame(P["a14"], C.index, C.columns).rolling(250, min_periods=200).rank(pct=True); L = ((rk(f["smooth"], u) > .8) & (pc < .67)).to_numpy() & (2 * P["a14"] > .004 + 2 * P["tick"])
    days = np.where(S["B"].any(1) & on)[0]; cand = np.where(on & L.any(1))[0]; z = []
    for _ in range(nr * 10): R = np.zeros_like(L); q = rng.choice(cand, len(days), replace=False); R[q] = L[q]; z.append(ev(R))
    z = np.array(z); out["control B: same leaders, random days"] = dict(event_days=len(days), median=np.median(z, 0).round(2).tolist(), share_net_at_least_B=round(float((z[:, 2] >= out["B"]["net"]).mean()), 3))
    return out, keep


feats_done = feats


def prep_done(m):
    P = prep(m); hh, l, pc = P["H"], P["L"], np.vstack([np.full(P["C"].shape[1], np.nan), P["Cf"][:-1]])
    P["a14"] = pd.DataFrame(np.fmax(hh - l, np.fmax(abs(hh - pc), abs(l - pc)))).ewm(alpha=1 / 14, min_periods=14, ignore_na=True).mean().to_numpy(float) / P["Cf"]; P["copy"] = P["O"] == P["C"]; return P


def official(yahoo_only, X):
    """Copied from idx/sealed.py: the exchange's own daily summaries (2021-11-23 on), delisted stocks included, no dividends."""
    sys.path.insert(0, str(ROOT / "src"))
    from edgewise.brief.data import official_panel
    w = official_panel(); c = w["close"]; c.columns = [f"IDX:{x}" for x in c.columns]; live = pd.read_parquet(W1 / "cache/panel.parquet", columns=["sym"]).sym.unique()
    tr = (w["raw_volume"].to_numpy() > 0); keep = np.array([(not yahoo_only) or (s in set(live)) for s in c.columns]); m = {}
    for k, n in dict(C="close", O="open", H="high", L="low", V="raw_volume", R="raw_close").items(): m[k] = pd.DataFrame(np.where(tr, w[n].to_numpy(float), np.nan)[:, keep], c.index, c.columns[keep]).astype("float32")
    m["D"] = m["C"] * 0; m["X"] = X.reindex(c.index, method="ffill"); return m


if __name__ == "__main__":
    if sys.argv[1] == "hash": print(CODE); sys.exit()
    if sys.argv[1] == "dry": out, keep = report(load(), START, END, 2); name = "dry"
    else:
        assert CODE in (HIT / "FREEZE.md").read_text(), "code changed after the freeze"; assert not (HIT / "out/sealed.json").exists(), "window already read"
        name = "sealed"; m = load(sealed=True); out, keep = report(m, "2020-01-01", "2026-12-12")
        (HIT / "out/sealed.json").write_text(json.dumps(out, indent=1)); X = m["X"]; del m
        for n, y in (("exchange data 2022-12 on, all stocks", False), ("exchange data 2022-12 on, today's list", True)): out[n] = {k: {a: v[a] for a in ("n", "yr", "win", "be", "net", "p5_day", "net2x", "years")} for k, v in report(official(y, X), "2022-12-01", "2026-12-12", full=False)[0].items()}
        d = {k: v[v.day >= "2022-12-01"] for k, v in keep.items()}; out["Yahoo, same dates"] = {k: tstats(v, 4) for k, v in d.items()}
    for k, v in keep.items(): v.to_parquet(HIT / f"out/{name}_{k.replace(' ', '_')}.parquet")
    (HIT / f"out/{name}.json").write_text(json.dumps(out, indent=1))
