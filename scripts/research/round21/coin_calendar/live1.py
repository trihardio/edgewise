"""Would the open Telegram page have told us in time? Each Binance event of the book against the channel's posts. Also writes the event list for the reviewer, and checks KuCoin's publication time against the dates in its texts."""
from swap4 import *
a = ev(pd.read_parquet(D / "reopen_raw.parquet")); a["utc"] = [T0 + pd.Timedelta(hours=int(h)) for h in a.h]; a["net168"] = [np.nan if (g := trade(int(i), int(h), 168, -1)) is None else round(g.sum(), 4) for i, h in zip(a.i, a.h)]
a[["utc", "src", "kind", "cs", "age", "net168", "title"]].to_csv(HERE / "reopen_events.csv", index=False)
t = pd.read_parquet(D / "binance_announcements.parquet"); lag = []
for x in a[a.src == "binance"].itertuples():
    p = t[(t.ts > pd.Timestamp(x.ms, unit="ms", tz="UTC") - pd.Timedelta(hours=6)) & (t.ts < pd.Timestamp(x.ms, unit="ms", tz="UTC") + pd.Timedelta(days=3)) & t.text.str.contains(rf"\({re.escape(x.cs)}\)|\b{re.escape(x.cs)}\b") & t.text.str.contains("complet|integrat", case=False)]; lag.append((x.utc.year, x.cs, (p.ts.iloc[0].timestamp() - x.ms / 1000) / 60 if len(p) else np.nan))
g = pd.DataFrame(lag, columns=["y", "c", "m"]); print("binance events", len(g), "found on Telegram", int(g.m.notna().sum()), "minutes after the site: median", round(g.m.median(), 1), "90th", round(g.m.quantile(.9), 1)); print(g.groupby("y").m.agg(["size", "count", "median"]).round(1).to_string())
r = []
for f in (D / "kc/body").glob("*.txt"):
    s = f.read_text(encoding="utf8", errors="replace").split("\t")
    if len(s) < 3 or not re.search("complet", s[1], re.I) or not re.search(SWX := "swap|migrat|rebrand|ticker", s[1], re.I): continue
    d = re.findall(r"((?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d)", s[2]); r += [min(((pd.Timestamp(q) - pd.Timestamp(int(s[0]), unit="ms")).total_seconds() / 86400 for q in d), key=abs)] if d else []
r = np.array(r); print("KuCoin 'completed' texts with a date", len(r), "nearest date minus publication, days: 10/50/90%", np.quantile(r, [.1, .5, .9]).round(1) if len(r) else "", "share more than 1.5 days after publication", (r > 1.5).mean().round(2) if len(r) else "")
