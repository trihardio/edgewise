"""Snapshot.org votes: what does the coin do around the publication, the vote start (the token balance is counted there) and the vote end?"""
import json; from cc import *
mp = dict(l.split() for l in open(D / "snap/map.txt")); r = []
for f in sorted((D / "snap").glob("p_*.json")):
    sp = re.sub(r"_\d+$", "", f.stem[2:]); c = mp.get(sp)
    if c not in base: continue
    for p in json.load(open(f))["data"]["proposals"]: s = p["scores"] or [0]; r.append(dict(sp=sp, c=c, i=base[c], title=p["title"][:160], created=p["created"], start=p["start"], end=p["end"], votes=p["votes"], tot=p["scores_total"] or 0, top=max(s) / max(sum(s), 1e-9), pas=(s[0] or 0) / max(sum(s), 1e-9), ty=p["type"]))
z = pd.DataFrame(r).drop_duplicates(["sp", "title", "start"]); z.to_parquet(D / "gov.parquet"); print(len(z), z.c.nunique(), pd.to_datetime(z.created, unit="s").dt.year.value_counts().sort_index().to_dict(), "votes q", z.votes.quantile([.1, .5, .9]).tolist(), "delay h", ((z.start - z.created) / 3600).quantile([.1, .25, .5, .75, .9]).round(1).tolist())
z = z[z.votes >= 5]; H0 = T0.timestamp()
for nm in ("created", "start", "end"):
    z["h"] = np.ceil((z[nm] - H0) / 3600 + .02).astype(int); q = z.sort_values("votes").drop_duplicates(["i", "h"], keep="last"); q = q.assign(dd=q.h // 24).drop_duplicates(["i", "dd"], keep="last"); q = panel(q); print("==", nm); line(q, "all")
    v = q.votes / q.groupby("sp").votes.transform("median"); line(q[v > 2], "turnout over 2x median"); line(q[(q.start - q.created) > 20 * 3600], "start 20h+ after created"); line(q[(q.end - q.start) > 6 * 86400], "vote over 6 days")
    for k, rx in dict(buy=r"buy.?back|fee switch|burn|revenue|value accru", emi=r"emission|inflation|incentive|reward|gauge", treas=r"treasury|grant|fund|budget|compensation", tok=r"tokenomic|migrat|merge|rebrand|swap|redenom|supply", part=r"partner|deploy|launch|onboard|v[2-5]\b").items(): line(q[q.title.str.contains(rx, case=False)], k)
    for y, g in q.groupby("y"): line(g, f"  {y}")
