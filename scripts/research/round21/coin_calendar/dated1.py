"""Binance notices with the effective date in the title, by kind: the coin before and after 06:00 UTC of that date (rule changes are switched between 03:00 and 10:00) and from the notice."""
sys_path = __import__("sys").path; sys_path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "round20/wildcard")); from notice_ev import T, coins, base as B2; from cc import *
KIND = dict(margin_off=r"margin.*(will )?delist|removal of.*margin|cease.*margin", loan_off=r"loan.*(delist|remov|cease)", pair_off=r"removal of (spot )?trading pairs", delist=r"will delist", tick=r"tick size", tier=r"margin tier|leverage", fund=r"funding rate|settlement freq", coll=r"collateral ratio", swap=r"token swap|rebrand|redenominat|contract swap|contract migration", monit=r"monitoring tag", upgrade=r"network upgrade|hard fork", support_off=r"cease support|deposits and withdrawals|wallet maintenance", hodler="hodler", launchpool="launchpool", index=r"index price|mark price", addcoll=r"collateral assets")
r = []
for x in T.itertuples():
    k = [a for a, p in KIND.items() if re.search(p, x.title, re.I)]
    if not k: continue
    t = pd.Timestamp(x.ms, unit="ms", tz="UTC"); d = re.findall(r"20\d\d-\d\d-\d\d", x.title); e = pd.Timestamp(d[-1], tz="UTC") + pd.Timedelta(hours=6) if d else None
    if e is not None and not -1 <= (e - t).total_seconds() / 86400 <= 45: e = None
    for c in coins(x.title):
        for a in k: r.append(dict(kind=a, c=c, i=B2[c], pub=t, eff=e, title=x.title[:140]))
z = pd.DataFrame(r); z.to_parquet(D / "dated.parquet")
for a, g in z.groupby("kind"):
    q = g.assign(h=np.ceil(hour_ := (g["pub"] - T0).dt.total_seconds() / 3600 + .02).astype(int)); line(panel(q.drop_duplicates(["i", "h"])), a + " PUB"); q = g.dropna(subset=["eff"])
    if len(q) > 10: q = q.assign(h=((pd.to_datetime(q.eff, utc=True) - T0).dt.total_seconds() / 3600).astype(int)).drop_duplicates(["i", "h"]); line(panel(q[pd.to_datetime(q.eff, utc=True) > q["pub"]]), a + " EFF")
