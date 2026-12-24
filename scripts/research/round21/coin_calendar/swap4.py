"""Reopen Fade, cleaned. Two events, each at the first full hour after an exchange says it is DONE: (A) a token swap, migration, merger, rebrand or redenomination is completed; (B) a coin is integrated on one more network and its deposits open.
Campaigns, plain wallet maintenance and notices whose coin is only the network are out. Luck: the same coins on other days, and other coins of the same age."""
import itertools; import svc1; from svc1 import *; import swap2 as S2; from swap2 import bk, roll, tr, _t, P, fst
AMB = {"USDT", "USDC", "FDUSD", "TUSD", "USD1", "PYUSD", "EURI", "XUSD", "U", "RLUSD", "BTC", "WBTC", "ETH", "WETH", "BNB"}
def raw():
    R = list(svc1.R)
    f = D / "Bitget_Announcements.parquet"
    if f.exists(): b = pd.read_parquet(f); R += [("bitget", int(t.timestamp() * 1000), x.split(" | ")[0][:200]) for t, x in zip(b.ts, b.text)]
    r = []
    for src, ms, t in R:
        if not re.search(r"\b(complet|conclud|has been|have been|finish|now open|resum|reopen)", t, re.I) or re.search(r"campaign|reward|airdrop distribution|competition|promotion|listing vote|futures.*(system|settlement)|bstock|dividend|tokenized", t, re.I): continue
        if re.search(r"token swap|contract swap|mainnet swap|migrat|rebrand|redenominat|merger|token merge|ticker|token upgrade|crypto migration", t, re.I): k = "swap"; m = re.findall(r"\(\s*\$?([A-Z0-9]{1,12})\s*\)", t) or [w for w in re.findall(r"\b[A-Z0-9]{2,12}\b", t) if w not in {"OKX", "API", "THE", "AND"}]
        elif re.search(r"integrat", t, re.I) and re.search(r"deposit|network", t, re.I): k = "net"; m = re.findall(r"[Ii]ntegration of [^(]{1,60}\(\s*([A-Z0-9]{1,12})\s*\)", t) + re.findall(r"\(\s*([A-Z0-9]{1,12})\s*\)[^(]{0,12}(?:and|,)", t)
        else: continue
        r += [(src, ms, k, c, t) for c in dict.fromkeys(m) if c in base and c not in AMB]
    e = pd.DataFrame(r, columns=["src", "ms", "kind", "cs", "title"]); e["i"] = e.cs.map(base).astype(int); e["h"] = np.ceil(e.ms / 3.6e6 - T0.timestamp() / 3600 + .02).astype(int); return e.sort_values("h").drop_duplicates(["src", "title", "cs"])
def ev(e, gap=14 * 24):
    q = first(e, gap); q = q[(q.h > 200) & (q.h < NH - 200)]; q = q[[np.isfinite(arr(int(i))[0][int(h)]) for i, h in zip(q.i, q.h)]]; q = ok(panel(q)); q["age"] = (q.h - fst[q.i.values]) / 24; return q.sort_values("h").reset_index(drop=True)
FN = {"any": lambda q: q, "age 30+": lambda q: q[q.age >= 30], "age 60+": lambda q: q[q.age >= 60], "not down 10% in 24 h": lambda q: q[~(q.p24 < -.1)]}
G = list(itertools.product(FN, (72, 168, 336), ("majors", "alts", "none"), ("eq", "vol")))
def mat(q, **kw): return np.array([bk(FN[c[0]](q), c[1], c[2], c[3], **kw) for c in G])
def report(nm, q, y0=2022, save=None, nl=60):
    Y = YR[YR >= y0]; a0 = np.flatnonzero(YR == 2020)[0] + 60; A = mat(q); sh = A[:, a0:].mean(1) / (A[:, a0:].std(1) + 1e-9) * 365 ** .5; print("=====", nm, len(q), "events", q.groupby("y").size().to_dict(), "| versions", len(G), "positive", (sh > 0).mean().round(2), "median Sharpe", np.median(sh).round(2))
    for H in (72, 168, 336): T = []; bk(q, H, "majors", "eq", T=T, w=.05); T = np.array(T); tline(T, f"  {H}h majors"); s = np.sort(T[:, 1]); print("     median", round(100 * np.median(s), 2), "without best 5", round(100 * s[:-5].mean(), 2), "worst", s[:3].round(2).tolist(), "by year", P((100 * pd.Series(T[:, 1]).groupby(YR[(T[:, 0] // 24).astype(int)]).mean()).round(1)))
    for K in (1, 5, 10, len(G)): r, pk = roll(A, y0, K, a0); print("  ROLL", K, P(st(r)), P(yrs(r, Y)))
    r, pk = roll(A, y0, 5, a0); real = np.prod(1 + r) - 1; print("  picks", {y: G[p[0]] for y, p in pk.items()}); yy = P(yrs(r, Y)); b = max(yy, key=yy.get); print("  without", b, P(st(r[Y != b])))
    if save: pd.DataFrame(dict(date=day[YR >= y0].strftime("%Y-%m-%d"), ret=r)).to_csv(HERE / save, index=False)
    for lab, kw in (("costs x2", dict(mult=2.)), ("6 h late", dict(late=6)), ("24 h late", dict(late=24)), ("stop 25%", dict(stop=.25))): x, _ = roll(mat(q, **kw), y0, 5, a0); print(f"    {lab:10s}", P(st(x)), P(yrs(x, Y)))
    rng = np.random.default_rng(4); live = np.array([i for i in range(NC) if np.isfinite(fst[i])]); lst = np.array([hour(t) for t in C.last_traded_bar])
    for how in ("same coins, other days", "other coins of the same age"):
        lk, m = [], []
        for _ in range(nl):
            z = q[["i", "h", "age"]].copy()
            if how[0] == "s": z["h"] = np.clip(z.h + rng.choice([-1, 1], len(z)) * rng.integers(20 * 24, 120 * 24, len(z)), 300, NH - 400)
            else:
                ii, hh = [], []
                for a, h in zip(z.age.values, z.h.values):      # a coin that had the same age within 60 days of the event
                    t = h - fst - a * 24; c = live[(np.abs(t[live]) < (60 * 24 if a < 200 else 1e9)) & (fst[live] + a * 24 * .95 < lst[live] - 200)]; j = rng.choice(c) if len(c) else live[0]; ii.append(j); hh.append(int(fst[j] + a * 24) if a < 200 else int(np.clip(h + rng.integers(-720, 720), 300, NH - 400)))
                z["i"], z["h"] = ii, np.clip(hh, 300, NH - 400)
            z = z[[np.isfinite(arr(int(i))[0][int(h)]) for i, h in zip(z.i, z.h)]]; z = panel(z); z["age"] = (z.h - fst[z.i.values]) / 24; z = z.sort_values("h"); lk.append(np.prod(1 + roll(mat(z), y0, 5, a0)[0]) - 1); T = []; bk(z, 168, "majors", "eq", T=T, w=.05); m.append(np.mean([t[1] for t in T]))
            if len(_t) > 60000: _t.clear()
        print(f"  LUCK {how}: total mean", round(100 * np.mean(lk), 1), "95th", round(100 * np.quantile(lk, .95), 1), "best", round(100 * max(lk), 1), "real", round(100 * real, 1), "| 168h trade mean", round(100 * np.mean(m), 2), "95th", round(100 * np.quantile(m, .95), 2), flush=True)
    return r
if __name__ == "__main__":
    e = raw(); print(e.groupby(["kind", "src"]).size().to_dict()); e.to_parquet(D / "reopen_raw.parquet"); a = ev(e)
    for k, z in a.groupby(["kind", "src"]): line(z, str(k), (168, 24), (24, 72, 168))
    old = a[a.age >= 60]; line(old, "all, age 60+", (168, 24), (24, 72, 168)); [line(z, f"  {y}", (168, 24), (24, 72, 168)) for y, z in a.groupby("y")]
    report("BOTH", a, save="returns_reopen_fade.csv"); report("BOTH, perps 60+ days old", old, save="data/reopen_old.csv"); report("NEW NETWORK only", a[a.kind == "net"], nl=20); report("SWAP only", a[a.kind == "swap"], nl=20)
