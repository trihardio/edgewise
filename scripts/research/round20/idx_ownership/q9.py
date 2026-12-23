"""When does the quarter's opening pay? The Quarter Opener's result each quarter against what was known the evening before: last 10 sessions, breadth, foreign flow, momentum's own recent return. Both eras."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig
W = ksig.frac(); Z = []
for era in ("old", "new"):
    old = era == "old"; m = panel_long.load() if old else panel.load(["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20", "fbuy", "fsell"])
    if old: m = {k: (v[(v.index < "2020-02-01") & (v.index >= "2010-01-01")] if hasattr(v, "index") else v) for k, v in m.items()}
    mv = 2e9 if old else 5e9; days = m["C"].index; C = m["C"].ffill(limit=5); u = (m["val20"] >= mv) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True)
    q = pd.Series(days.to_period("Q"), days); last = q != q.shift(-1); last.iloc[-1] = False; k0 = np.flatnonzero(last.values); st = "2010-12-20" if old else "2020-12-29"; k0 = k0[days[k0] >= st]
    S = r(ksig.at(W["FIB"], days).reindex(days).ffill(limit=45).reindex(columns=C.columns)) + sum(r(C / C.shift(k) - 1) for k in (60, 120, 240)) / 3; g = np.zeros(len(days), bool)
    for i in k0: g[i:i + 15] = True
    b, T, _ = lib.book(m, S, n=10, every=400, start=st, minval=mv, gate=pd.Series(g, days)); mk = m["mkt"]; ew = (1 + mk.fillna(0)).cumprod(); br = ((C > C.rolling(50).mean()) & u).sum(axis=1) / u.sum(axis=1); top = r(C / C.shift(120) - 1) > .8; mr = (C.pct_change().where(top.shift(1)).mean(axis=1) - mk).rolling(60).sum()
    if not old: nb = ((m["fbuy"] - m["fsell"]) * m["close"]).sum(axis=1); fl = nb.rolling(20).sum() / m["value"].sum(axis=1).rolling(20).sum()
    for i in k0:
        if i + 17 >= len(days): continue
        Z.append(dict(era=era, q=str(q.iloc[i + 1]), ret=((1 + b.iloc[b.index.get_loc(days[i]) + 1:b.index.get_loc(days[i]) + 17]).prod() - 1) * 100, l10=ew.iloc[i] / ew.iloc[i - 10] - 1, l60=ew.iloc[i] / ew.iloc[i - 60] - 1, breadth=br.iloc[i], above100=ew.iloc[i] / ew.iloc[i - 99:i + 1].mean() - 1, mom_ret=mr.iloc[i], flow=np.nan if old else fl.iloc[i], prev=np.nan))
z = pd.DataFrame(Z); z["prev"] = z.groupby("era").ret.shift(1); z.to_csv(panel.H / "out/q9.csv", index=False); t = lambda s: s.mean() / s.std() * len(s) ** .5 if len(s) > 3 else np.nan
for e, d in z.groupby("era"):
    print(e, len(d), "mean %.1f t %.1f up %.0f%%" % (d.ret.mean(), t(d.ret), (d.ret > 0).mean() * 100), "by start", d.groupby(d.q.str[-1]).ret.mean().round(1).to_dict())
for c in ("l10", "l60", "breadth", "above100", "mom_ret", "flow", "prev"):
    o = []
    for e, d in z.groupby("era"):
        d = d.dropna(subset=[c]); 
        if len(d) < 10: continue
        h = d[c] > (.5 if c == "breadth" else 0 if c != "flow" else d[c].median()); o.append(f"{e}: high {d.ret[h].mean():.1f} (n {h.sum()}, t {t(d.ret[h]):.1f}) low {d.ret[~h].mean():.1f} (n {(~h).sum()}, t {t(d.ret[~h]):.1f}) corr {d.ret.corr(d[c], method='spearman'):.2f}")
    print(c, "|", " | ".join(o)); lib.log("event", f"q9 condition {c}", "quarter opener split", "see out/q9.txt")
