"""Coindar events by kind: the coin less the average coin around (A) the post, (B) 00:00 UTC of the event day, known before, (C) the end of the event day."""
from cc import *; from cats import cats
z = pd.read_parquet(D / "cal.parquet"); z = z[z.kind != "month"].copy(); top = z.groupby("sym").name.transform(lambda s: s.value_counts().index[0]); z["pubh"] = np.ceil((z.ts - T0).dt.total_seconds() / 3600 + .02).astype(int); z["d0h"] = ((z.d0 - T0).dt.total_seconds() / 3600).astype(int); z["d1h"] = ((z.d1 - T0).dt.total_seconds() / 3600).astype(int); z["cats"] = z.title.map(cats)
z = z.explode("cats").rename(columns={"cats": "cat"}); z["lead"] = z.d0h - z.pubh; z.to_parquet(D / "calx.parquet")
def rep(q, tag): line(panel(q.drop_duplicates(["i", "h"])), tag, pre=(168, 24), post=(6, 24, 72, 168))
u = z.drop_duplicates(["i", "id", "title"]); rep(u.assign(h=u.pubh), "ALL post"); a = u[u.lead >= 0]; rep(a.assign(h=a.d0h), "ALL day0"); rep(a.assign(h=a.d1h + 24), "ALL day end")
for c, g in z.groupby("cat"):
    rep(g.assign(h=g.pubh), c + " A post"); q = g[g.lead >= 0]; rep(q.assign(h=q.d0h), c + " B day0"); rep(q.assign(h=q.d1h + 24), c + " C end")
