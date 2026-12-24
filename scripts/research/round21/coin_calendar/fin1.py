"""Last checks: Bitget as one more venue, KuCoin upgrades the paper book Upgrade Fade never saw, and the Reopen Fade at 1x, 2x, 3x with the chance of losing half."""
from swap4 import *
if __name__ == "__main__":
    b = pd.read_parquet(D / "Bitget_Announcements.parquet"); b["t"] = b.text.str.split(" | ", regex=False).str[0].str[:200]; u = b.text.str[:500]; q = b[u.str.contains(r"swap|migrat|rebrand|redenominat|merger|ticker", case=False) & u.str.contains(r"\b(?:complet|has been|have been|finish|resum|reopen)", case=False) & ~u.str.contains(r"campaign|reward|dividend|rtoken|bitget swap|stock|cfd|giveaway|competition", case=False)]; r = []
    for ts, x in zip(q.ts, q.text.str[:500]):
        for c in dict.fromkeys(re.findall(r"\(\s*\$?([A-Z0-9]{1,12})\s*\)", x) + re.findall(r"#([A-Z0-9]{2,12})\b", x)):
            if c in base and c not in AMB: r.append(("bitget", int(ts.timestamp() * 1000), "swap", c, x[:120]))
    g = pd.DataFrame(r, columns=["src", "ms", "kind", "cs", "title"]); print("bitget posts", len(b), {int(k): int(v) for k, v in b.groupby(b.ts.dt.year).size().items()}, "matching", len(q), "coin events", len(g)); a = ev(raw_old := pd.read_parquet(D / "reopen_raw.parquet"))
    if len(g):
        g["i"] = g.cs.map(base).astype(int); g["h"] = np.ceil(g.ms / 3.6e6 - T0.timestamp() / 3600 + .02).astype(int); n = ev(g.sort_values("h")); key = {}
        for i, h in zip(a.i, a.h): key.setdefault(int(i), []).append(h)
        n["new"] = [not any(abs(h - k) < 14 * 24 for k in key.get(int(i), [])) for i, h in zip(n.i, n.h)]; line(n[n.new], "bitget, new to the book", (168, 24), (24, 72, 168)); line(n[~n.new], "bitget, same event", (168, 24), (24, 72, 168)); [print("  ", t) for t in n[n.new].title.head(6)]
    s = pd.read_parquet(D / "svc_ev.parquet"); s = s[(s.kind == "up") & ~s.done & (s.src == "kucoin")]; up = pd.read_parquet(W / "up_all.parquet"); key = {}
    for i, h in zip(up.i, up.h): key.setdefault(int(i), []).append(h)
    s["new"] = [not any(-72 <= k - h <= 240 for k in key.get(int(i), [])) for i, h in zip(s.i, s.h)]
    for d in (0, 24, 48):
        for nm, z in (("known", s[~s.new]), ("NEW", s[s.new])):
            z = ok(panel(first(z.assign(h=z.h + d)))); line(z, f"kucoin upgrade +{d}h {nm}", (168, 24), (24, 72, 168)); T = [(h, x.sum()) for i, h in zip(z.i, z.h) if (x := trade(int(i), int(h), 168, -1)) is not None]; tline(np.array(T), "     short 168h net")
    f = pd.read_csv(HERE / "returns_reopen_fade.csv"); r = f.ret.values; rng = np.random.default_rng(2); print("days in a trade", round((r != 0).mean(), 2))
    for L in (1, 2, 3):
        m = 0
        for _ in range(2000): k = rng.integers(0, len(r) - 20, 55); p = np.cumprod(1 + L * np.concatenate([r[a_:a_ + 20] for a_ in k])); m += (p / np.maximum.accumulate(np.r_[1, p])[1:]).min() < .5
        print(f"{L}x", P(st(L * r)), "chance of losing half within 3 years %", round(m / 20, 1))
    v = arr(BT)[0][:ND * 24:24][YR >= 2022]; bt = np.diff(np.log(v), append=np.log(v[-1])); bt = np.exp(bt * r.std() / bt.std()) - 1; print("Bitcoin at the same swings", P(st(bt))); print("last trades", [(f"{T0 + pd.Timedelta(hours=int(x.h)):%y-%m-%d}", x.cs, x.kind) for x in a.tail(6).itertuples()])
