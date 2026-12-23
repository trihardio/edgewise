"""Everything src/lemma/forwardtest/watched_winners.py needs from the lab and the review of Watched Winners. Start each through scripts/heavy.py.

    wire_watched_winners.py coins     coin bars and funding after 30 November 2026 (Binance, one request a coin for bars, about 510, plus funding) -> OUT/round17/data
    wire_watched_winners.py picks     the five versions of 2026 and 2027, with attention and without -> OUT/picks.json, and their daily returns -> OUT/history.json
    wire_watched_winners.py seed      what the IDX versions hold on 21 December 2026 and which US stocks they picked in the 65 sessions before -> OUT/seed.json
    wire_watched_winners.py config    article list, picks, history and seed -> config/round20/watched_winners*.json
    wire_watched_winners.py check     the live file against the reviewer's code on full panels, several days in each market
    wire_watched_winners.py fixture   tests/fixtures/round20/watched_winners.npz

Everything is the reviewer's own code (review_attention/i1.py, c1.py, u1.py, joint.py, none.py) on his panels; nothing is searched again.
New here: coin days of December 2026, and the choice of January 2027 on data to 21 December 2026.
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = Path(os.environ.get("WATCHED_OUT", ROOT / "data" / "cache" / "watched_winners" / "wire"))
CONFIG = ROOT / "config" / "round20"
sys.path[:0] = [str(HERE / "review_attention"), str(ROOT / "src")]
END = pd.Timestamp("2026-12-21")  # last day the choice of January 2027 reads
SEEDS = range(12)                 # random draws of the IDX book without attention, as in none.py
KEEP = 140                        # daily returns kept a version set: the money split reads 126


def dump(name, x):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(x), encoding="utf-8")


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def coins():
    """the reviewer's coin panel carried on from Binance's daily bars; the overlap must agree"""
    from lemma.forwardtest import flow_book as fb
    from lemma.screener.crypto import Binance, _get
    old = ROOT / "scripts/research/round17/data"
    names = ("open", "close", "qv", "fund_pnl")
    F = {n: pd.read_parquet(old / f"{n}.parquet") for n in names}
    live = set(Binance().perps())
    cols = [c for c in F["close"] if c.startswith("binance:")]
    last = F["close"].index[-1]
    want = [c for c in cols if c.split(":")[1] in live and np.isfinite(F["close"][c].iloc[-1])]
    start = last - pd.Timedelta(days=3)
    stop = pd.Timestamp("2026-12-23", tz="UTC")
    new = {n: {} for n in names}
    for c in want:
        s = c.split(":")[1]
        rows = _get(f"{Binance.base}/fapi/v1/klines", symbol=s, interval="1d", startTime=int(start.timestamp() * 1000), limit=40)
        i = pd.DatetimeIndex(pd.to_datetime([r[0] for r in rows], unit="ms", utc=True))
        for n, k in (("open", 1), ("close", 4), ("qv", 7)):
            new[n][c] = pd.Series([float(r[k]) for r in rows], i)
        time.sleep(0.1)
    paid = fb.paid([c.split(":")[1] for c in want], start.timestamp() + 60, stop.timestamp() + 60)
    for c in want:
        f = pd.Series({pd.Timestamp(r["fundingTime"], unit="ms", tz="UTC"): float(r["fundingRate"]) for r in paid[c.split(":")[1]]}, dtype=float)
        if len(f):
            new["fund_pnl"][c] = f.groupby((f.index.round("min") - pd.Timedelta(minutes=1)).floor("D")).sum()
    to = OUT / "round17/data"
    to.mkdir(parents=True, exist_ok=True)
    for n in names:
        x = pd.DataFrame(new[n]).sort_index()
        x = x[x.index < stop]
        both = F[n].index[F[n].index >= start]
        gap = (x.reindex(both)[want] / F[n].loc[both, want] - 1).abs() if n != "fund_pnl" else (x.reindex(index=both, columns=want) - F[n].loc[both, want]).abs()
        print(n, "days", x.index[0].date(), x.index[-1].date(), "coins", x.shape[1], "gap on the overlap: median", float(np.nanmedian(gap)), "largest", float(np.nanmax(gap)), flush=True)
        y = pd.concat([F[n], x[x.index > last].reindex(columns=F[n].columns)]).astype("float32")
        y.to_parquet(to / f"{n}.parquet")


def coin_module():
    """the reviewer's c1.py on the carried-on panel"""
    import rv
    keep, rv.RS = rv.RS, OUT
    try:
        import c1
    finally:
        rv.RS = keep
    return c1


def coin_ranks(c1):
    from rv import measures
    v2 = c1.v.reindex(pd.date_range(c1.v.index[0], c1.C.index[-1])).astype("float64")
    M = {k: pd.DataFrame({s: x[c1.sym[s]] for s in c1.use}).reindex(c1.C.index) for k, x in measures(v2).items()}
    ok = M["a3"].notna()
    R = {k: x.where(c1.u & ok).rank(axis=1, pct=True) for k, x in M.items()}
    R["mix"] = (sum(R[k].fillna(.5) for k in M) / 3).where(c1.u & ok).rank(axis=1, pct=True)
    return R, ok


def top(D, pre=None, years=(2026, 2027)):
    """the reviewer's chain(): five best Sharpes on all days before 1 January, days after END unread"""
    out = {}
    D = D[D.index <= END]
    for y in years:
        p = D[D.index.year < y]
        p = pd.concat([pre, p]) if pre is not None else p
        out[str(y)] = list((p.mean() / p.std()).fillna(-9).nlargest(5).index)
    return out


def tail(D, picks):
    """daily returns of a year's five, the last KEEP days up to END"""
    return {y: {d.date().isoformat(): round(float(r), 8) for d, r in D.loc[D.index <= END, k].mean(axis=1).tail(KEEP).items()} for y, k in picks.items()}


def picks():
    from joint import rd, wd
    P, H = {"watched": {}, "plain": {}}, {"watched": {}, "plain": {}}

    def put(book, market, D, pre=None):
        P[book][market] = top(D if market != "coin" else D.apply(wd), pre)
        H[book][market] = tail(D, P[book][market])
        print(book, market, P[book][market], flush=True)
    I, U = rd("idx_grid"), rd("us_grid")
    put("watched", "idx", I, rd("idx_grid_old")[I.columns])
    put("watched", "us", U)
    put("plain", "us", rd("us_base"))
    c1 = coin_module()
    R, ok = coin_ranks(c1)
    G = c1.grid(R)["2020-07":]
    old = rd("coin_grid")
    print("coin grid against the reviewer's to 30 November: largest gap", float((G.loc[old.index, old.columns] - old).abs().max().max()), flush=True)
    put("watched", "coin", G)
    put("plain", "coin", c1.grid({"none": ok.where(ok)}, ths=(None,))["2020-07":])
    import i1
    M, Mo = i1.att(), i1.att(True)
    own = [X["a3"].notna() & X["a28"].notna() & X["yoy28"].notna() for X in (M, Mo)]
    P["plain"]["idx"], runs = {"2026": [], "2027": []}, {"2026": [], "2027": []}
    old = rd("none_idx")
    for s in SEEDS:
        nz = pd.DataFrame(np.random.default_rng(s).random(i1.c.shape), i1.D, i1.N)
        G = [i1.grid({"none": (i1.liq & o).astype(float)}, rnd=nz) for o in own]
        D = G[0]["2016-07":]
        mine = top(D, G[1]["2008-12":"2013-08"])
        gap = (D.loc[D.index.year == 2026, mine["2026"]].mean(axis=1) - old.loc[old.index.year == 2026, f"art{s}"]).abs().max()
        print("seed", s, "gap to none.py in 2026", float(gap), mine, flush=True)
        for y, r in runs.items():
            P["plain"]["idx"][y] += [f"{k.replace(' 0.8 ', ' 0.6 ')}#{s}" for k in mine[y]]  # without attention the two bars are one version
            r.append(D[mine[y]].mean(axis=1).rename(s))
    H["plain"]["idx"] = {y: tail(pd.concat(r, axis=1), {y: list(SEEDS)})[y] for y, r in runs.items()}
    dump("picks.json", P)
    dump("history.json", H)


def idx_replay(keys, upto=END, first=0):
    """the live file's `step` on the reviewer's whole panel from 2006 on, against his C program; state at the close of `upto`"""
    import i1

    from lemma.forwardtest import watched_winners as ww
    M = i1.att()
    own = M["a3"].notna() & M["a28"].notna() & M["yoy28"].notna()
    R = i1.ranked(M, i1.liq & own) | {"none": (i1.liq & own).astype(float)}
    last = i1.D.get_loc(upto)
    before = np.vstack([np.full((1, len(i1.N)), np.nan, "f4"), i1.C[:-1]])
    D = {"o": i1.O, "c": i1.C, "p": before, "f": i1.fac, "ok": i1.tr > 0, "one": i1.H == i1.L, "ma20": i1.MA[20], "ma50": i1.MA[50],
         "C": pd.DataFrame(columns=[f"{n}.JK" for n in i1.N]), "days": i1.D}
    noise, books, worst = {}, {}, 0.0
    for key in keys:
        version, _, draw = key.partition("#")
        t0, by, th, b, ex, s = version.split()
        if draw and draw not in noise:
            noise = {draw: pd.DataFrame(np.random.default_rng(int(draw)).random(i1.c.shape), i1.D, i1.N)}
        S = (noise[draw] if draw else R[by]).where(i1.trig[t0] & (R[by] > float(th))).fillna(0)
        S = S.mul(i1.br.astype(float), axis=0) if b == "b1" else S
        theirs = i1.run(S, ex, int(s[1:])).to_numpy()
        S, book, mine = S.to_numpy("f4"), {"worth": 1e8, "cash": 1e8, "held": {}}, np.zeros(len(i1.D))
        for t in range(1, last + 1):
            wants = np.flatnonzero(S[t - 1] > 0)
            ww.step(book, key, D, t, list(wants[np.argsort(-S[t - 1][wants], kind="stable")]) if len(wants) else [])
            mine[t] = book["ret"]
        a = i1.D.searchsorted(pd.Timestamp("2016-07-01"))
        gap = np.abs(mine[a:last + 1] - theirs[a:last + 1])
        worst = max(worst, gap.max())
        print(key, "largest gap a day since 2016-07", f"{gap.max():.1e}", "in 2026", f"{gap[-230:].max():.1e}", "holds", len(book["held"]), flush=True)
        books[key] = ww.pack(book, D, last)
    print("worst", worst)
    return books


def us_rows(keys, n=70):
    """the reviewer's selections of the last n sessions, his own grid() with the account taken out"""
    import u1
    A = u1.feats()
    ok = np.isfinite(A["yoy28"]) & np.isfinite(A["a3"]) & np.isfinite(A["a28"])
    kept, real = [], u1.book
    u1.book = lambda sel, H, k=1.0: kept.append(sel[-n:].astype(bool)) or pd.Series(0.0, u1.D[-2:])
    try:
        names = list(u1.grid(A, ok)) + list(u1.grid(A, ok, base=True))
    finally:
        u1.book = real
    z = np.load(u1.U / "meta.npz", allow_pickle=True)
    sym = np.array([str(s) for s in z["YS"][u1.J]]) if "YS" in z else np.load(u1.U / "panel.npz", allow_pickle=True)["YS"][u1.J]
    sel = dict(zip(names, kept, strict=True))
    print("US picks without a Yahoo ticker", {k: int(sel[k][:, sym == ""].sum()) for k in keys if sel[k][:, sym == ""].any()}, flush=True)
    return u1, sym, {k: [" ".join(sorted(sym[row])) for row in sel[k]] for k in keys}, list(u1.D[-n:]), ok


def seed():
    P, H = load("picks.json"), load("history.json")
    every = lambda m: sorted({k for b in P.values() for y in b[m].values() for k in y})
    u1, _, rows, days, _ = us_rows(every("us"))
    assert days[-1] == END
    hold = {k: int(k.split()[-1][1:]) for k in rows}
    del u1
    books = idx_replay(every("idx"))
    dump("seed.json", {"model": {f"{b} {y} {m}": r for b in H for m in H[b] for y, r in H[b][m].items()},
                       "voters": {"day": f"{END:%Y-%m-%d}", "books": books},
                       "chosen": {"day": f"{END:%Y-%m-%d}", "rows": {k: r[-(hold[k] + 3):] for k, r in rows.items()}}})


def articles():
    """name -> its articles, and the first day with a reader when that is recent. The lab's lists of 23 December 2026."""
    AT = HERE / "attention" / "data"
    began = lambda *files: pd.concat([pd.read_parquet(f, columns=["d", "id"]) for f in files]).assign(d=lambda x: pd.to_datetime(x.d), id=lambda x: x.id.astype(str)).groupby("id").d.min()

    def entry(titles, first):
        first = max(pd.Timestamp(first), pd.Timestamp(0))
        return {"articles": titles} | ({"from": f"{first:%Y-%m-%d}"} if first > pd.Timestamp("2025-06-01") else {})
    idx, first = {}, began(AT / "wiki_idx_id.parquet", AT / "wiki_idx_en.parquet")
    for wiki in ("id", "en"):
        for i, t in pd.read_csv(AT / f"map_idx_{wiki}.csv", dtype=str).dropna().itertuples(index=False):
            if i in first and t not in [a[3:] for a in idx.get(i, []) if a[:2] == wiki]:
                idx.setdefault(i, []).append(f"{wiki}:{t}")
    out = {"idx": {f"{i}.JK": entry(a, first[i]) for i, a in sorted(idx.items())}}
    c1 = coin_module()
    mp = pd.concat([pd.read_csv(AT / "map_coinwiki.csv", dtype=str), pd.read_csv(AT / "map_coin_extra.csv", dtype=str)])
    titles = mp.groupby("id").title.apply(lambda x: [f"en:{t}" for t in dict.fromkeys(x)]).to_dict()
    titles["XRP"] = titles["XRP"] + titles["XRP2"]
    titles["MATIC"], titles["LUNA2"], titles["LUNC"] = titles["POL"], titles["LUNA"], titles["LUNA"]
    out["coin"] = {k.split(":")[1]: entry(titles[c1.sym[k]], c1.v[c1.sym[k]].first_valid_index()) for k in c1.use}
    U = ROOT / "scripts/research/round19/us_factory/data"
    z = np.load(U / "meta.npz", allow_pickle=True)
    days = pd.DatetimeIndex(z["days"].astype("datetime64[ns]"))
    at = days.get_loc(END)
    MC, P = (np.array(np.load(U / f"{k}.npy", mmap_mode="r")[at]) for k in ("MC", "Pf"))
    m = pd.read_csv(AT / "map_us.csv")
    first = began(*sorted((AT / "wiki_us").glob("*.parquet")), *sorted((AT / "wiki_us_top").glob("*.parquet")))
    first.index = first.index.astype(float).astype(int)
    us = {}
    for j, t in m.groupby("j").title:
        ticker = str(z["YS"][j])
        if j in first.index and ticker and z["LAST"][j] >= at - 5 and MC[j] > 4e8 and P[j] > 2:
            assert ticker not in us, ticker
            us[ticker] = entry([f"en:{x}" for x in dict.fromkeys(t)], first[j]) | {"shares": round(float(MC[j]) / float(P[j]))}
    out["us"] = dict(sorted(us.items()))
    return out


def config():
    P, A = load("picks.json"), articles()
    picks = {y: {b: {m: P[b][m][y] for m in P[b]} for b in P} for y in ("2026", "2027")}
    what = ("Made by scripts/research/round20/wire_watched_winners.py. articles: the lab's lists of 23 December 2026, used for 2026 and 2027. picks: the reviewer's January choice; "
            "2027 on data to 21 December 2026. watched = with attention, plain = the same menus without it. shares: outstanding on `made`.")
    x = {"what": what, "made": f"{END:%Y-%m-%d}", "picks": picks, "articles": A}
    text = json.dumps(x, ensure_ascii=False, indent=0).replace("\n", " ").replace('}, "', '},\n"')
    assert json.loads(text) == x
    (CONFIG / "watched_winners.json").write_text(text, encoding="utf-8")
    seeds = load("seed.json")
    missing = {n for k, r in seeds["chosen"]["rows"].items() for row in r[-5:] for n in row.split()} - set(A["us"])
    (CONFIG / "watched_winners_seed.json").write_text(json.dumps(seeds, separators=(",", ":")), encoding="utf-8")
    print({m: (len(a), sum(len(c["articles"]) for c in a.values()), sum("from" in c for c in a.values())) for m, a in A.items()}, "recently picked US names that are not on the list:", sorted(missing))
    print("bytes", {f.name: f.stat().st_size for f in CONFIG.glob("watched_winners*")})


def coin_frames(c1, n):
    """the reviewer's target weights of every version on the last n days, his own grid() with the account taken out"""
    R, ok = coin_ranks(c1)
    out, real = {}, c1.book
    for r, kw in ((R, {}), ({"none": ok.where(ok)}, {"ths": (None,)})):
        kept = []
        c1.book = lambda A, k=1.0, kept=kept: kept.append(np.asarray(A, dtype=float)[-n:]) or pd.Series(0.0, c1.C.index[-2:])
        try:
            names = list(c1.grid(r, **kw))
        finally:
            c1.book = real
        out |= dict(zip(names, kept, strict=True))
    return out


def check():
    """the live rules on the reviewer's full panels, with his page views: same coins, same stocks, same weights"""
    from rv import measures

    from lemma.forwardtest import watched_winners as ww
    P = load("picks.json")
    every = lambda m: sorted({k for b in P.values() for y in b[m].values() for k in y})
    c1 = coin_module()
    theirs, n = coin_frames(c1, 40), 40
    v2 = c1.v.reindex(pd.date_range(c1.v.index[0], c1.C.index[-1])).astype("float64")
    base = lambda x: x.rename(columns=lambda c: c.split(":")[1])
    M = {k: pd.DataFrame({s.split(":")[1]: x[c1.sym[s]] for s in c1.use}) for k, x in measures(v2).items()}
    W = ww.coin_weights(base(c1.C).tail(170), base(c1.QV).tail(170), M, every("coin"))
    print("coins, days", c1.C.index[-n].date(), c1.C.index[-1].date(), {k: float(np.abs(W[k].tail(n).to_numpy() - theirs[k]).max()) for k in W}, flush=True)
    u1, sym, rows, _, ok = us_rows(every("us"))
    live = u1.LAST >= u1.T - 1
    px = pd.DataFrame(u1.px[-420:], u1.D[-420:], sym)
    raw = px * (u1.Pf[-1] / u1.px[-1])
    raw = raw.where(np.isfinite(u1.R[-420:]) & (np.arange(u1.T)[-420:, None] <= u1.LAST[None]))
    keep = live & np.isfinite(raw.iloc[-1].to_numpy()) & np.isfinite(u1.MC[-1]) & (sym != "") & ~pd.Series(sym).duplicated(keep=False).to_numpy()
    DV = np.array(np.load(u1.U / "DV.npy", mmap_mode="r")[u1.a:, u1.J][-420:], dtype="f8")
    cols = sym[keep]
    f = lambda x: pd.DataFrame(np.asarray(x)[:, keep], u1.D[-420:], cols)
    close = f(raw)
    x = {"close": close, "open": close * f(u1.Of[-420:]), "volume": f(DV) / close, "div": close * 0, "split": close * 0}
    known = {s: {"shares": float(m / p), "articles": []} for s, m, p in zip(cols, u1.MC[-1][keep], u1.Pf[-1][keep], strict=True)}
    D = ww.us_signals(x, known)
    A = u1.measures(u1.usviews())
    for t in (-1, -6, -11, -21):
        mine, his = D["listed"].iloc[t] & ok[t][keep], (u1.uni & ok)[t][keep]
        print("US list", u1.D[t].date(), int(his.sum()), "names; different", int((mine.to_numpy() != his).sum()), flush=True)
    D["listed"] = pd.DataFrame((u1.uni & ok)[-420:][:, keep], u1.D[-420:], cols)
    M = {k: pd.DataFrame(v.to_numpy()[:, keep], v.index, cols) for k, v in A.items()}
    dead = set(sym[~keep])
    for k in every("us"):
        got = ww.us_select(k, ww.us_winners(D, " ".join(k.split()[:2]), 400), M)
        diff = [len(set(got.columns[r]) ^ (set(h.split()) - dead)) for r, h in zip(got.to_numpy(), rows[k][-20:], strict=True)]
        print("US", k, "last 20 sessions, picks a day", round(np.mean([len(h.split()) for h in rows[k][-20:]]), 1), "names different in all", sum(diff), "on the last session", diff[-1], flush=True)
    sel, at = {}, {s: i for i, s in enumerate(sym)}
    for k in every("us")[:4] + every("us")[-4:]:
        H = int(k.split()[-1][1:])
        if len(rows[k]) < H + 6:
            continue
        s = np.zeros((u1.T, u1.N), "f4")
        for d, h in zip(range(u1.T - len(rows[k]), u1.T), rows[k], strict=True):
            s[d, [at[q] for q in h.split()]] = 1
        sel[k] = u1.book(s, H)
        opens = pd.DataFrame(u1.op[-80:], u1.D[-80:], sym).loc[:, lambda x: ~x.columns.duplicated(keep=False)]
        last = len(opens) - 2
        print("US return", k, u1.D[-2].date(), "his", round(float(sel[k].iloc[-2]), 7), "mine", round(ww.us_return(rows[k][:-2], H, opens, last), 7), flush=True)


def digits(x, n):
    """rounded to n significant digits, so that the fixture stays small"""
    x = np.asarray(x, dtype="f8")
    with np.errstate(all="ignore"):
        k = 10.0 ** (n - 1 - np.floor(np.log10(np.abs(x))))
        return np.where(np.isfinite(k) & (x != 0), np.round(x * k) / k, x)


def fixture():
    """A small copy of the lab's data up to 31 October 2025, rounded, and what the reviewer's untouched code makes of it"""
    import rv
    E, P, rng, F = pd.Timestamp("2025-10-31"), load("picks.json"), np.random.default_rng(20), {}
    every = lambda b, m: sorted({k for y in P[b][m].values() for k in y})
    mini, AT, RS = OUT / "mini", rv.AT, rv.RS
    A = mini / "attention"
    (A / "wiki_us").mkdir(parents=True, exist_ok=True)
    early = E - pd.Timedelta(days=480)

    def cut(x):
        x = x.assign(d=pd.to_datetime(x.d), id=x.id.astype(str))
        return x[(x.d > early) & (x.d <= E)]

    def wide(x, ids):
        v = x.pivot_table(index="d", columns="id", values="h", aggfunc="sum").reindex(index=pd.date_range(early + pd.Timedelta(days=1), E), columns=ids)
        return v.fillna(-1).to_numpy("i4")
    # the join: real returns of the five versions of 2026, and the reviewer's own join() of them
    from joint import join, rd, wd
    I, U = rd("idx_grid"), rd("us_grid")
    parts = {"idx": I[P["watched"]["idx"]["2026"]].mean(axis=1), "us": U[P["watched"]["us"]["2026"]].mean(axis=1)}
    parts["coin"] = pd.Series({pd.Timestamp(d): r for d, r in load("history.json")["watched"]["coin"]["2026"].items()})
    parts["coin"] = pd.concat([rd("coin_grid")[P["watched"]["coin"]["2026"]].mean(axis=1)[: parts["coin"].index[0] - pd.Timedelta(days=1)], parts["coin"]])
    parts = {m: x["2025-06-01":"2026-12-18"] for m, x in parts.items()}
    his, _ = join({m: (q := wd(x.to_frame())[0] if m == "coin" else x, {2026: q}) for m, x in parts.items()}, start="2026-01-01")
    X = pd.DataFrame(parts)
    F |= {"join_days": X.index.to_numpy().astype("M8[D]"), "join_parts": X[["idx", "coin", "us"]].to_numpy("f8").round(7), "join_out_days": his.index.to_numpy().astype("M8[D]"), "join_out": his.to_numpy("f8")}
    print("join 2026", len(his), round(float((1 + his).prod() - 1), 4), flush=True)
    # IDX: 60 stocks with an article, 330 sessions
    Z = np.load(RS / "round19/review_idx52w/data/panel.npz", allow_pickle=True)
    days, names = pd.DatetimeIndex(Z["days"]), np.array([str(n) for n in Z["names"]])
    b = days.get_loc(E) + 1
    part = slice(b - 330, b)
    ids = cut(pd.concat([pd.read_parquet(AT / f"wiki_idx_{w}.parquet", columns=["d", "h", "id"]) for w in ("id", "en")]))
    busy = np.isin(names, ids.id.unique()) & (np.median(Z["val"][b - 60:b], axis=0) > 1e9)
    J = np.sort(rng.permutation(np.flatnonzero(busy))[:60])
    ids = ids[ids.id.isin(names[J])].groupby(["d", "id"], as_index=False).h.sum()
    adj, tr = Z["adj"][part][:, J], Z["traded"][part][:, J]
    raw = {k: np.nan_to_num(np.round(Z[k][part][:, J] / adj)).astype("i4") for k in "OHLC"}
    val = digits(Z["val"][part][:, J], 3).astype("f4")
    to = mini / "round19/review_idx52w/data"
    to.mkdir(parents=True, exist_ok=True)
    np.savez(to / "panel.npz", days=Z["days"][part], names=names[J], val=val, traded=tr, adj=adj, craw=raw["C"].astype("f4"), **{k: (np.where(v > 0, v, np.nan) * adj).astype("f4") for k, v in raw.items()})
    ids.to_parquet(A / "wiki_idx_id.parquet")
    ids.iloc[:0].to_parquet(A / "wiki_idx_en.parquet")
    rv.RS, rv.AT = mini, A
    import i1
    M = i1.att()
    R = i1.ranked(M, i1.liq & M["a3"].notna() & M["a28"].notna() & M["yoy28"].notna())
    keys, back = every("watched", "idx"), []
    for k in keys:
        t0, by, th, bull, ex, s = k.split()
        S = R[by].where(i1.trig[t0] & (R[by] > float(th))).fillna(0)
        back.append(i1.run(S.mul(i1.br.astype(float), axis=0) if bull == "b1" else S, ex, int(s[1:])).to_numpy())
    F |= {"idx_days": Z["days"][part].astype("M8[D]"), "idx_names": names[J], "idx_val": val, "idx_traded": tr, "idx_adj": adj, "idx_views": wide(ids, names[J]), "idx_keys": np.array(keys),
          "idx_returns": np.array(back)} | {f"idx_{k}": v for k, v in raw.items()}
    print("idx: days with a return", (np.array(back) != 0).sum(1), "breadth on", int(i1.br.iloc[-60:].sum()), flush=True)
    # US: 62 stocks, 330 sessions
    U = RS / "round19/us_factory/data"
    z = np.load(U / "meta.npz", allow_pickle=True)
    ud = pd.DatetimeIndex(z["days"].astype("datetime64[ns]"))
    b = ud.get_loc(E) + 1
    part = slice(b - 330, b)
    m = pd.read_csv(AT / "map_us.csv")
    ld = lambda k: np.load(U / f"{k}.npy", mmap_mode="r")
    cand = np.array([j for j in np.sort(m.j.unique()) if z["YS"][j] and z["LAST"][j] >= b and ld("MC")[b - 1, j] > 2e9 and np.isfinite(ld("P")[b - 330, j])])
    J = np.sort(rng.permutation(cand)[:62])
    r, gap = np.round(np.array(ld("R")[part][:, J], dtype="f8"), 4), np.round(np.nan_to_num(np.array(ld("O")[part][:, J], dtype="f8"), nan=1.0), 4)
    close = np.cumprod(1 + r, 0)
    close *= digits(ld("P")[b - 1, J], 4) / close[-1]
    share, dv = digits(ld("MC")[b - 1, J] / np.array(ld("P")[b - 1, J], dtype="f8"), 4), digits(np.nan_to_num(np.array(ld("DV")[part][:, J])), 2)
    to = mini / "round19/us_factory/data"
    to.mkdir(parents=True, exist_ok=True)
    for k, x in (("R", r), ("O", gap), ("P", close), ("MC", close * share), ("DV20", pd.DataFrame(dv).rolling(20, min_periods=5).mean().to_numpy())):
        np.save(to / f"{k}.npy", x.astype("f4"))
    np.savez(to / "meta.npz", days=z["days"][part], END=np.zeros(62, "i1"), LAST=np.full(62, 329), YS=z["YS"][J])
    pd.DataFrame({"j": range(62), "title": "x"}).to_csv(A / "map_us.csv", index=False)
    v = pd.concat([pd.read_parquet(f, columns=["d", "h", "id"]) for d in ("wiki_us", "wiki_us_top") for f in sorted((AT / d).glob("*.parquet"))])
    v = v[v.id.astype(float).astype(int).isin(J)]
    v = cut(v.assign(id=np.searchsorted(J, v.id.astype(float).astype(int)))).drop_duplicates(["d", "id"])
    v.to_parquet(A / "wiki_us/0.parquet")
    keys = every("watched", "us") + every("plain", "us")
    u1, sym, rows, _, _ = us_rows(keys)
    at = {q: i for i, q in enumerate(sym)}
    sel, back = np.zeros((len(keys), 330, 62), "f4"), []
    for i, k in enumerate(keys):
        for d, h in zip(range(260, 330), rows[k], strict=True):
            sel[i, d, [at[q] for q in h.split()]] = 1
        back.append(u1.book(sel[i], int(k.split()[-1][1:])).to_numpy()[-6:-1])
    F |= {"us_days": z["days"][part].astype("M8[D]"), "us_names": sym, "us_r": np.round(r * 1e4).astype("i4"), "us_gap": np.round(gap * 1e4).astype("i4"), "us_last": close[-1], "us_shares": share, "us_dv": dv.astype("f4"),
          "us_views": wide(v, [str(i) for i in range(62)]), "us_keys": np.array(keys), "us_sel": np.packbits(sel[:, 260:].astype(bool)), "us_returns": np.array(back)}
    print("us: picks a day", sel[:, 260:].sum(2).mean(1).round(1), flush=True)
    # coins: every coin with an article, 140 days
    D17 = RS / "round17/data"
    cl = pd.read_parquet(D17 / "close.parquet")
    i = cl.index.get_loc(E.tz_localize("UTC")) + 1
    for n in ("map_coinwiki", "map_coin_extra"):
        (A / f"{n}.csv").write_bytes((AT / f"{n}.csv").read_bytes())
    for n in ("wiki_coin", "wiki_coin_extra"):
        cut(pd.read_parquet(AT / f"{n}.parquet", columns=["d", "h", "id"])).to_parquet(A / f"{n}.parquet")
    to = mini / "round17/data"
    to.mkdir(parents=True, exist_ok=True)
    cl = cl.iloc[i - 140:i]
    cl = cl[[c for c in cl if c.startswith("binance:") and cl[c].notna().any()]]
    cl = pd.DataFrame(digits(cl, 5), cl.index, cl.columns)
    qv = pd.read_parquet(D17 / "qv.parquet").reindex(index=cl.index, columns=cl.columns)
    fund = pd.read_parquet(D17 / "fund_pnl.parquet").reindex(index=cl.index, columns=cl.columns)
    for n, x in (("close", cl), ("open", cl.shift(1)), ("qv", pd.DataFrame(digits(qv, 3), cl.index, cl.columns)), ("fund_pnl", fund.round(6))):
        x.to_parquet(to / f"{n}.parquet")
    import c1
    keys = every("watched", "coin") + every("plain", "coin")
    W = coin_frames(c1, 40)
    full = coin_frames(c1, 140)
    back = np.array([c1.book(full[k]).to_numpy()[-20:] for k in keys])
    F |= {"coin_days": cl.index.tz_localize(None).to_numpy().astype("M8[D]"), "coin_names": np.array([c.split(":")[1] for c in c1.use]), "coin_close": c1.C.to_numpy("f8"), "coin_qv": c1.QV.to_numpy("f4"), "coin_fund": c1.FP.to_numpy("f4"),
          "coin_views": np.nan_to_num(np.stack([c1.v[c1.sym[k]].reindex(pd.date_range(early + pd.Timedelta(days=1), E)).to_numpy("f8") for k in c1.use], 1), nan=-1).astype("i4"),
          "coin_keys": np.array(keys), "coin_weights": np.array([W[k] for k in keys]).astype("f4"), "coin_returns": back}
    print("coins held a day", (np.array([W[k] for k in keys]) > 0).sum(2).mean(1).round(1), flush=True)
    f = ROOT / "tests/fixtures/round20/watched_winners.npz"
    np.savez_compressed(f, **F)
    print({k: v.dtype.str + str(v.shape) for k, v in F.items()}, "bytes", f.stat().st_size)


if __name__ == "__main__":
    {"coins": coins, "picks": picks, "seed": seed, "config": config, "check": check, "fixture": fixture}[sys.argv[1]]()
