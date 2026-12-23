"""Everything the paper book Filing Drift takes from the research (src/lemma/forwardtest/filing_drift.py). From the project root:

    .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore scripts/research/round20/wire_filing_drift.py <step> [folder]

config   the SEC tag list, the lab's models of 2026 and 2027 without pickle, and the scored filings of the last 262 sessions -> config/round20/filing_drift*
check    the live module against the lab's facts and scores, on filings the lab scored; SEC and Yahoo answers are kept in [folder]
book     the live account on the reviewer's repaired trades (needs nothing from the net)
fixture  tests/fixtures/round20/filing_drift.npz, from the answers `check` kept in [folder]

The 2027 models are the lab's own (models.py 2027): its January procedure on filings to 30 September 2026, where its data source stops, and prices to
21 December 2026. The filings of October to December 2026 are not in the fit.
"""
import ast, gzip, json, os, pathlib, pickle, sys, time
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; CFG = ROOT / "config/round20"; LAB = HERE / "us_fundamentals"
STEP = sys.argv[1]; OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None; sys.argv = ["x"]; sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "src"), str(LAB)]
USED = """net_income operating_cash_flow revenue cost_of_revenue gross_profit operating_income eps_diluted selling_general_administrative research_and_development
depreciation_amortization share_based_compensation income_tax_expense pretax_income interest_expense capital_expenditure dividends_paid share_repurchase stock_issued
debt_issued debt_repaid total_assets cash_and_equivalents short_term_investments accounts_receivable inventory accounts_payable current_assets current_liabilities ppe_net
goodwill long_term_debt short_term_debt total_equity common_equity total_liabilities retained_earnings""".split()


def lab(folder="data_live"):
    """the lab's events (evt2.npz), with the autumn of 2026 read live"""
    os.environ["USF_D"] = str(LAB / folder); import models
    return models


def ranks(m, raw, a, keep=None):
    """the lab's rel() on every column, on events with session a"""
    out = np.full(raw.shape, np.nan, "f4"); s = np.argsort(a, kind="stable"); A, Q = a[s], raw[s]
    for x in np.unique(A):
        i, h, z = np.searchsorted(A, x - 250), np.searchsorted(A, x), np.searchsorted(A, x, side="right"); w = Q[i:h]; w = w[np.isfinite(w).all(1)] if w.ndim > 1 else w[np.isfinite(w)]
        if len(w) > 800:
            w = np.sort(w, 0); out[s[h:z]] = np.stack([np.searchsorted(w[:, k], Q[h:z, k]) for k in range(w.shape[1])], 1) / len(w) if w.ndim > 1 else np.searchsorted(w, Q[h:z]) / len(w)
    return out


def scored(m, year=2026, back=560):
    """the lab's live_score.py: 12 answers, their sum of ranks and the score, for the events of the last sessions"""
    o = pickle.load(open(LAB / f"data/model_{year}.pkl", "rb")); w = np.flatnonzero(m.a >= m.T - back); p = m.apply(o, m.X[w], m.nm); raw = np.stack([np.asarray(v, "f4") for v in p.values()], 1)
    tot = ranks(m, raw, m.a[w]).sum(1); return w, raw, tot, ranks(m, tot, m.a[w])


def config():
    m = lab(); tags = {}
    for n in ast.walk(ast.parse((LAB / "data/recipe/recipe__concepts.py.txt").read_text())):   # read as data, never run
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "Concept" and n.args[0].value in USED: tags[n.args[0].value] = [x.value for x in n.args[4].elts]
    assert set(tags) == set(USED)
    import sim
    k = int(np.flatnonzero(m.days[sim.tt] <= np.datetime64("2026-11-30"))[-1]); g = np.clip(np.nan_to_num((np.log10(np.where(sim.MC[k] > 0, sim.MC[k], np.nan)) - 7.5) * 2, nan=0), 0, 7).astype(int); hs = sim.HS[k]
    med = [round(float(np.nanmedian(hs[g == q])), 6) for q in range(8)]; print("half-spread by size, 30 November 2026", med)
    (CFG / "filing_drift.json").write_text(json.dumps({"source": "tags: ZipLime/company-fundamentals, recipe/concepts.py (Apache licence); written by scripts/research/round20/wire_filing_drift.py",
                                                       "no_high_low": med, "tags": tags}, indent=1), encoding="utf-8")
    for y in (2026, 2027):
        o = pickle.load(open(LAB / f"data/model_{y}.pkl", "rb")); names = o[10, "all"]["cols"]; acct = np.array([names.index(c) for c in o[10, "acct"]["cols"]], "i2"); z = {"names": np.array(names), "acct": acct}; E = np.full((3, len(names), 30), np.inf)
        for h, H in enumerate((10, 21, 42)):
            for q, e in enumerate(o[H, "all"]["edges"]): E[h, q, :len(e)] = e
            assert all(np.array_equal(o[H, "acct"]["edges"][i], o[H, "all"]["edges"][q]) for i, q in enumerate(acct))
        z["edges"] = E
        for fs in ("all", "acct"):
            z[f"ridge_{fs}"] = np.stack([o[H, fs]["ridge"] for H in (10, 21, 42)]); t = lambda i, d, w: np.stack([np.stack([x[i].reshape(d, w) for x in o[H, fs]["trees"]], 1) for H in (10, 21, 42)])
            z[f"feat_{fs}"], z[f"cut_{fs}"], z[f"leaf_{fs}"] = t(2, 150, 15).astype("i1"), t(3, 150, 15).astype("i1"), t(4, 150, 16)
        np.savez_compressed(CFG / f"filing_drift_{y}.npz", **z); print(y, os.path.getsize(CFG / f"filing_drift_{y}.npz"))
    w, raw, tot, g = scored(m); s = m.a[w] >= m.T - 262; u = np.isfinite(tot); k = np.flatnonzero(s & u); ds, di = np.unique(m.days[m.a[w[k]]], return_inverse=True); e = m.e; grp = np.clip(((np.log10(m.mc) - 7.5) * 4).astype(int), 0, 14); sp = np.full((15, 400), np.nan, "f4"); o = np.argsort(m.a, kind="stable")
    for q in range(15): v = m.hs[o[grp[o] == q]][-400:]; sp[q, :len(v)] = v
    np.savez_compressed(CFG / "filing_drift_seed.npz", answers=raw[k], total=tot[k], day=di.astype("i2"), days=ds.astype(str), cik=m.ciks[e["j"][w[k]]].astype("i8"), spreads=sp, through=str(m.days[m.a.max()]))
    print("seed", len(k), ds[0], ds[-1], os.path.getsize(CFG / "filing_drift_seed.npz"), "gap to live_grand", np.nanmax(np.abs(g - np.load(LAB / "data_live/live_grand.npy")[w])))


def kept(name, make):
    """an outside answer, asked once"""
    f = OUT / name; f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists(): f.write_bytes(make())
    return f.read_bytes()


def sample(m, n=40):
    """events to check: every pick of the last 250 sessions over 0.98 in the band, and others of the band, half of them from the autumn"""
    w, raw, tot, g = scored(m); e = m.e; b = (m.mc[w] >= 5e7) & (m.mc[w] < 3e8) & (e["hsc"][w] < .015) & (m.px[w] >= 2) & (m.a[w] >= m.T - 250) & (m.YS[e["j"][w]] != "") & np.isfinite(g); p = np.flatnonzero(b & (g > .98)); r = np.random.default_rng(7); rest = np.flatnonzero(b & (g <= .98)); new = m.a[w[rest]] >= np.searchsorted(m.days, np.datetime64("2026-10-01"))
    k = np.r_[p, r.choice(rest[new], n // 2, replace=False), r.choice(rest[~new], n - n // 2, replace=False)]; return w, raw, tot, g, k, len(p)


def check():
    from lemma.forwardtest import filing_drift as fd, us_filings as uf, insider_score as ins, stock_book as sb
    m = lab(); w, raw, tot, g, k, np_ = sample(m); e = m.e; S = uf.sessions(); print("events", len(k), "of them picks", np_, flush=True)
    ys = [m.YS[e["j"][w[i]]] for i in k]; f = OUT / "bars.pkl"
    if not f.exists(): OUT.mkdir(parents=True, exist_ok=True); pd.to_pickle(sb.yahoo([*ys, "IWM"], pd.Timestamp("2024-06-01")), f)
    bars = pd.read_pickle(f); print("bars", len(bars), "of", len(set(ys)) + 1, flush=True); rows = []; past = pd.DataFrame(raw, columns=fd.ANSWERS).assign(total=tot, cik=m.ciks[e["j"][w]], day=m.days[m.a[w]].astype(str)); past = past[np.isfinite(past.total)]; buys = pd.read_parquet(m.O19 / "buys.parquet", columns=["cik", "kd", "val", "ten", "ins"], filters=[("kd", ">=", pd.Timestamp("2025-06-01", tz="UTC"))])
    ix = {str(n): q for q, n in enumerate(m.nm)}; X = m.X
    for n, i in enumerate(k):
        q = w[i]; j = e["j"][q]; cik = str(m.ciks[j]).zfill(10); day = m.days[m.a[q]]; a = fd._at(day); assert str(S[a].date()) == str(day)
        if ys[n] not in bars: print("no bars", ys[n]); continue
        fa = gzip.decompress(kept(f"facts/{cik}.gz", lambda: gzip.compress(uf._get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json")))); su = gzip.decompress(kept(f"sub/{cik}.gz", lambda: gzip.compress(uf._get(f"https://data.sec.gov/submissions/CIK{cik}.json"))))
        R = json.loads(su)["filings"]["recent"]; rep = [x for x, fo, d in zip(R["accessionNumber"], R["form"], R["filingDate"]) if fo in fd.FORMS and d == str(day)]
        if not rep: print("no report that day", ys[n], day); continue
        d = json.loads(fa); f_ = next((x for x in (fd.accounts(d, z_, str(day)) for z_ in rep) if x), None)
        if f_ is None: print("no event", ys[n], day, rep); continue
        mk = fd.market(bars[ys[n]], bars["IWM"], a); cov = {}
        for x in d["facts"]["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"]:
            if x["val"] > 1e5 and (pd.Timestamp(x["filed"]) - pd.Timestamp(x["end"])).days < 200: cov[x["filed"]] = max(cov.get(x["filed"], 0.), x["val"])
        mc = uf.shares(sorted(cov.items()), S[a]) * mk["held"]
        if not mc > 0: print("no size", ys[n], day, "price", mk["px"], "covers", sorted(cov.items())[-2:]); continue
        nt = fd.notices([(t, it) for t, it, fo in zip(R["acceptanceDateTime"], R["items"], R["form"]) if fo == "8-K"], mk["over"], a); b_ = buys[buys.cik == m.ciks[j]]; bo = fd.insiders([dict(kd=r.kd.isoformat(), val=r.val, ten=r.ten, ins=r.ins) for r in b_.itertuples()], mc, a)
        x = fd.inputs(f_, mk, mc, nt, bo); v = np.array([x[str(c)] for c in m.nm], "f4"); an = fd.answers(x, 2026); t_, sc = fd.rank(an, fd.window(past, a)); own = fd.half(mk["half"], mc, {})[0]
        exact = np.array(fd.answers({str(c): z_ for c, z_ in zip(m.nm, X[q])}, 2026)); same = np.isclose(v, X[q], rtol=1e-3, atol=1e-6) | (np.isnan(v) & np.isnan(X[q]))
        rows.append(dict(sym=ys[n], day=str(day), pick=n < np_, lab=float(g[i]), live=sc, mc=mc / m.mc[q] - 1, own=own - m.hs[q], model=np.abs(exact - raw[i]).max(), rank=abs(fd.rank(raw[i], fd.window(past, a))[1] - g[i]), wrong=",".join(np.array(list(ix))[~same]), acct=float(np.mean([s for s, c in zip(same, ix) if c[:2] in ("f_", "v_")])))); print(n, {a_: (round(b_, 4) if isinstance(b_, float) else b_) for a_, b_ in rows[-1].items()}, flush=True)
    r = pd.DataFrame(rows); r.to_csv(OUT / "check.csv", index=False); print("events", len(r), "score corr", r.lab.corr(r.live).round(4), "median gap", (r.lab - r.live).abs().median().round(4), "picks", int(r.pick.sum()), "live > .98", int((r.pick & (r.live > .98)).sum()), "others over .98", int((~r.pick & (r.live > .98)).sum()), "model gap", r.model.max(), "rank gap", r["rank"].max())


def book():
    """decide, play and drop of the live module, day by day from 2014 on the lab's scores and the survivor-free prices, against the reviewer's repaired simple form"""
    from lemma.forwardtest import filing_drift as fd, us_filings as uf
    m = lab("data"); g = np.load(LAB / "data/scores.npz")["grand"]; e, T, days = m.e, m.T, m.days; at = pd.DatetimeIndex(days); u = np.flatnonzero((g > .98) & (m.mc >= 5e7) & (m.mc < 3e8) & (e["hsc"] < .015) & (m.px >= 2) & (m.a + 1 < T)); J = np.unique(e["j"][u]); pos = {j: q for q, j in enumerate(J)}
    R = np.nan_to_num(np.array(m.arr("R")[:, J], "f8")); P = np.isfinite(np.array(m.arr("P")[:, J])); C = 100 * np.cumprod(1 + R, 0); sess = at.append(pd.bdate_range("2026-12-22", "2027-06-30")); fd.uf.sessions = lambda: sess
    import evbook; bill = evbook.tbill() * 252; by = {}
    for i in u: by.setdefault(int(m.a[i]), []).append(dict(sym=str(e["j"][i]), cik="", entry=str(at[m.a[i] + 1].date()) if m.a[i] + 1 < T else "", score=float(g[i]), half=float(e["hsc"][i]), why=""))
    t0 = int(np.searchsorted(days, np.datetime64("2014-01-01"))) - 1; L = json.loads(json.dumps(fd.BLANK)) | {"cash": 1e5, "equity": 1e5, "peak": 1e5, "since": 1.0}; ret = np.zeros(T); gone = 0; b = fd.replace(fd.BOOK, halt_pct=99); start = time.time()
    for t in range(t0, T):
        d = str(at[t].date()); names = {*L["positions"], *(o["sym"] for o in L["orders"])}
        if t > t0:   # a day without a print is a flat bar without volume, as Yahoo shows it
            q = {s: pos[int(s)] for s in names}; bars = {s: pd.Series(dict(open=C[t, k], high=C[t, k], low=C[t, k], close=C[t, k], volume=float(P[t, k]), prev=np.nan, div=0., split=0.)) for s, k in q.items() if t <= m.LAST[J[k]]}; was = L["equity"]; fd.play(b, L, bars, bill[t], d)
            for s, p in list(L["positions"].items()):
                if s in bars: k = q[s]; x = C[:t + 1, k][P[:t + 1, k]][-25:]; p |= dict(idle=0, closes=[float(v) for v in x])
                else:
                    p["idle"] += 1
                    if p["idle"] >= fd.GONE: fd.drop(L, s, d); gone += 1
            ret[t] = L["equity"] / was - 1
        fd.memory = lambda d=d, t=t: (None, dict(through=d, picks=by.get(t, []))); new = fd.decide(at[t], L); L["orders"] = sorted([o for o in L["orders"] if o["sym"] not in {n["sym"] for n in new}] + new, key=lambda o: -o.get("score", 9))
    z = np.load(HERE / "review_us_fundamentals/data/cmp.npz"); r = z["G2"][list(z["nm"]).index(str(("50-300", .98, 21, 20)))]; yr = m.yr
    for nm, x in (("live account", ret), ("reviewer, repaired", r)): v = x[yr >= 2016]; c = np.cumprod(1 + v); print(f"{nm}: {100 * (c[-1] ** (252 / len(v)) - 1):.1f}% a year, Sharpe {v.mean() / v.std() * 252 ** .5:.2f}, fall {100 * (1 - c / np.maximum.accumulate(np.r_[1, c])[1:]).max():.0f}%", {int(y) % 100: round(100 * float(np.prod(1 + x[yr == y]) - 1)) for y in range(2016, 2027)})
    n = [t for t in L["trades"] if t["closed"] >= "2016"]; print("daily corr", np.corrcoef(ret[yr >= 2016], r[yr >= 2016])[0, 1].round(4), "trades", len(n), "win %", round(100 * np.mean([t["ret_pct"] > 0 for t in n]), 1), "no longer trading", gone, round(time.time() - start), "s")


def fixture():
    """seven real reports of December 2026 with the SEC's and Yahoo's answers, cut to what the module reads, and what the lab made of them"""
    from lemma.forwardtest import filing_drift as fd, us_filings as uf, stock_book as sb
    m = lab(); w, raw, tot, g = scored(m); e = m.e; z = {}; meta = []; f = OUT / "bars_fixture.pkl"; pick = dict(VRA="2026-12-10", LAKE="2026-12-10", LOVE="2026-12-10", HOFT="2026-12-11", BUKS="2026-12-11", IMMR="2026-12-14", GENC="2026-12-14")
    if not f.exists(): pd.to_pickle(sb.yahoo([*pick, "IWM", "SPY", "^IRX"], pd.Timestamp("2025-08-20")), f)
    bars = pd.read_pickle(f); need = {t for v in fd.config()["tags"].values() for t in v} | {"EntityCommonStockSharesOutstanding"}; buys = pd.read_parquet(m.O19 / "buys.parquet", columns=["cik", "kd", "val", "ten", "ins"], filters=[("kd", ">=", pd.Timestamp("2026-08-01", tz="UTC"))])
    o27 = pickle.load(open(LAB / "data/model_2027.pkl", "rb"))
    for s, b in bars.items(): x = b[b.index >= ("2025-08-20" if s in pick or s == "IWM" else "2026-12-01")]; z[f"bars_{s}"] = x[["open", "high", "low", "close", "volume", "prev", "div", "split"]].to_numpy("f4"); z[f"days_{s}"] = x.index.to_numpy().astype("datetime64[D]").astype("i4")
    pack = lambda o: np.frombuffer(gzip.compress(json.dumps(o, separators=(",", ":")).encode(), 9), "u1")
    for s, day in pick.items():
        i = next(i for i in range(len(w)) if m.YS[e["j"][w[i]]] == s and str(m.days[m.a[w[i]]]) == day); q = w[i]; cik = str(m.ciks[e["j"][q]]).zfill(10); a = fd._at(day)
        d = json.loads(gzip.decompress(kept(f"facts/{cik}.gz", lambda: gzip.compress(uf._get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"))))); R = json.loads(gzip.decompress(kept(f"sub/{cik}.gz", lambda: gzip.compress(uf._get(f"https://data.sec.gov/submissions/CIK{cik}.json")))))["filings"]["recent"]
        cut = {ns: {t: {"units": {u: [{k: x[k] for k in ("end", "start", "val", "accn", "form", "filed") if k in x} for x in xs if "2021-06-01" <= x["filed"] <= day] for u, xs in v["units"].items()}} for t, v in f_.items() if t in need} for ns, f_ in d["facts"].items() if ns in ("us-gaap", "dei")}
        rep = next(x for x, fo, fi in zip(R["accessionNumber"], R["form"], R["filingDate"]) if fo in fd.FORMS and fi == day); full, less = fd.accounts(d, rep, day), fd.accounts({"facts": cut}, rep, day); assert all(np.array_equal(full[k], less[k], equal_nan=True) for k in full), s
        use = [k for k, (fo, fi) in enumerate(zip(R["form"], R["filingDate"])) if "2026-05-01" <= fi <= "2026-12-22" and fo in ("8-K", "4", *fd.FORMS)]; col = ("form", "acceptanceDateTime", "items", "accessionNumber", "filingDate"); b_ = buys[(buys.cik == m.ciks[e["j"][q]]) & (buys.kd.dt.date <= pd.Timestamp(day).date())]
        z[f"facts_{s}"], z[f"filed_{s}"], z[f"x_{s}"], z[f"answers_{s}"], z[f"answers27_{s}"] = pack({"facts": cut}), pack({"filings": {"recent": {c: [R[c][k] for k in use] for c in col}}}), m.X[q], raw[i], np.array([float(v[0]) for v in m.apply(o27, m.X[[q]], m.nm).values()])
        meta.append(dict(sym=s, day=day, cik=cik, report=rep, score=float(g[i]), total=float(tot[i]), mc=float(m.mc[q]), px=float(m.px[q]), hs=float(m.hs[q]), hsc=float(e["hsc"][q]), buys=[dict(kd=r.kd.isoformat(), val=r.val, ten=bool(r.ten), ins=r.ins, cik=cik) for r in b_.itertuples()]))
    z["names"] = m.nm.astype(str); z["meta"] = pack(meta); t = ROOT / "tests/fixtures/round20/filing_drift.npz"; np.savez_compressed(t, **z); print("fixture", os.path.getsize(t), {x["sym"]: (round(x["score"], 4), len(x["buys"])) for x in meta})


if __name__ == "__main__": globals()[STEP]()
