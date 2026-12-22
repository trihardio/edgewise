"""Attacks on the profit data, fills, limits, delisting, size and the trading day."""
from lib import *
m = prep(panel()); T = clean(m, tables()); F = filed(); T["ttm_x"] = T.ttm_c.where(T.ttm_c.notna(), T.ttm_l); o = {"bad_share_tables": [str(k) for k, v in T.groupby("m").shares_off.mean().items() if v > .5]}
def go(n, S, **k):
    r = {}
    for w, (a, b) in dict(design=W1, sealed=W2).items():
        kw = dict(k) | (dict(a="2022-05-01") if k.get("late") else {}); kw.pop("late", None); a = kw.pop("a", a) if w == "design" else a; kw.pop("a", None)
        e, t = book(m, S, a, b, **kw); r[w] = st(e) | dict(years=years(e), n=len(t), lock=e.attrs["lock"], dead=int((t.why == "dead").sum())); r["_" + w] = e
    o[n] = {k: v for k, v in r.items() if k[0] != "_"}; print(n, *[(float(r[w]["cagr"]), float(r[w]["sharpe"]), float(r[w]["dd"]), r[w]["years"].get(2025)) for w in ("design", "sealed")], r["design"]["lock"], r["sealed"]["lock"], flush=True); return r
base = score(m, *profits(m, T)); go("base", base)
S1 = score(m, *profits(m, T, ep="ttm_l", su="ttm_l")); go("shares_from_listing", S1); go("shares_from_listing_2x", S1, k=2.)
S2 = score(m, *profits(m, T, ep="ttm_c", su="ttm_c")); go("base_from_2022_05", base, late=1); go("profit_added_up_from_reports_2022_05", S2, late=1); go("same_2x", S2, late=1, k=2.)
go("ep_listing_sue_reports_2022_05", score(m, *profits(m, T, ep="ttm_l", su="ttm_c")), late=1)
go("strict_upload_date", score(m, *profits(m, T, pit=F))); go("strict_upload_date_listing_shares", score(m, *profits(m, T, pit=F, ep="ttm_l", su="ttm_l"))); go("one_month_later_table", score(m, *profits(m, T, lag=1, ep="ttm_l", su="ttm_l")))
go("base_from_2021_12", base, a="2021-12-01"); go("next_open_from_2021_12", base, fill="open", a="2021-12-01"); go("limits_none", base, limits=None); go("limits_loose_as_lab", base, limits="lab"); go("rights_lost", base, rights=False); go("dead_worth_0", base, dead=0.)
for c, z in ((1e8, .05), (1e9, .05), (5e9, .05), (2e10, .05)): go(f"account_{c / 1e9:g}bn_5pct_of_day", base, cap=c, part=z)
Uz = m["U"] & (m["C"] >= 200); go("price_200_up", score(m, *profits(m, T), U=Uz)); go("not_near_zero_ep_neg", score(m, *profits(m, T), U=m["U"] & (m["v20"] >= 5e9)))
save("attacks", o)
