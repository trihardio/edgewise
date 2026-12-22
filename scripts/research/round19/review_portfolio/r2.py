"""Attacks on history: crash correlation, date shifts, future weights, double counting, menu hindsight, thin years, December."""
from base import *
import base, contextlib
R = panel(); T = lambda x: " ".join(f"{k} {v}" for k, v in more(x).items())
def place_ret(R, w=None, a="2011-01-01"):
    return pd.DataFrame({p: R[b][a:END].fillna(0).mean(axis=1) for p, b in dict(cr=["flow2", "listing2"], id=["leaders", "nrank", "state"], us=["engineA", "cef"]).items()})
p = place_ret(R); q = p["2022":]
print("== correlation between places: 1, 5, 21-day sums; then on the worst tenth of 5-day windows of each")
for k in (1, 5, 21): c = q.rolling(k).sum().corr(); print(k, "cr-id %.2f cr-us %.2f id-us %.2f" % (c.iloc[0, 1], c.iloc[0, 2], c.iloc[1, 2]), "| id-us since 2011 %.2f" % p.iloc[:, 1:].rolling(k).sum().corr().iloc[0, 1])
f5 = q.rolling(5).sum().dropna(); g5 = p.rolling(5).sum().dropna()
for x in f5: s = f5[f5[x] <= f5[x].quantile(.1)]; print("  when", x, "is in its worst tenth, 5-day mean of all, %:", (100 * s.mean()).round(1).to_dict(), "normal", (100 * f5.mean()).round(1).to_dict())
s = g5[g5.us <= g5.us.quantile(.05)]; print("  since 2011, US worst 5%%: IDX mean %.1f%% against %.1f%%; corr inside %.2f" % (100 * s.id.mean(), 100 * g5.id.mean(), s.corr().loc["id", "us"]))
for a, b in (("2011-08-01", "2011-10-05"), ("2015-05-01", "2015-09-30"), ("2018-09-20", "2018-12-26"), ("2020-02-19", "2020-03-24"), ("2022-01-01", "2022-06-30")): print("  ", a, b, (100 * ((1 + R.loc[a:b, ["leaders", "nrank", "state", "nthree", "pyramid", "engineA", "cef", "flow2", "listing2"]]).prod(min_count=1) - 1)).round(0).to_dict())
for a, (menu, f, cap) in ACC.items():
    print("==", a); x, W = run(R, menu, f, cap)
    fut = lambda R_, y, *z: alloc(R, 2027, *z)                            # one set of weights that has seen everything
    print("  weights that DID see the future:", T(run(R, menu, f, cap, alloc_fn=fut)[0]))
    late = lambda R_, y, m_, s_, c_, r_: alloc(R, max(y - 1, 2022), m_, s_, c_, r_) if y > 2022 else alloc(R, y, m_, s_, c_, r_)
    print("  weights a year old:", T(run(R, menu, f, cap, alloc_fn=late)[0]))
    Z = R.copy(); ids = [c for c in R if PLACE[c] == "id"]; uss = [c for c in R if PLACE[c] == "us"]
    for nm, k1, k2 in (("IDX one day earlier", -1, 0), ("US one day later", 0, 1), ("IDX -1, US +1", -1, 1)):
        Z = R.copy(); Z[ids] = R[ids].shift(k1); Z[uss] = R[uss].shift(k2); d = more(run(Z, menu, f, cap)[0]); print("  dates:", nm, {k: d[k] for k in ("yr", "sr", "dd")})
    print("  from 2023 only (new books live):", T(run(R, menu, f, cap, years=range(2023, 2027))[0]))
    if a == "moonshot":
        for out in ("pyramid", "leaders", "nthree"): print("  without", out, T(run(R, [m for m in menu if m != out], f, cap)[0]))
    m, u = alloc(R, 2026, menu, f, cap); u.index = [n for n in u.index]; k = (1 + R.loc["2026-12-01":"2026-12-21"]).prod() - 1; k["flow2"], k["listing2"] = -.0184, -.049
    dec = float((u * u.index.map(PLACE).map(m) * k[u.index]).sum()); g = (1 + x).prod() * (1 + dec); print("  December 1-21 %.1f%%; growth to 21 Dec %.1f%% a year" % (100 * dec, 100 * (g ** (365 / (len(x) + 21)) - 1)))
    cr = u[[n for n in u.index if PLACE[n] == "cr"]]; print("  crypto peak notional / crypto money: %.1f (flow 1.5x, listing 2.0x a unit); smallest-account IDX rupiah a book: Rp %.0fm" % (float((cr * pd.Series(dict(flow2=1.5, listing2=2.))).sum()), dict(steady=46, aggressive=21, moonshot=14)[a] * 1e3 * m["id"] / 3 / usd_per_idr()[:END].iloc[-1] / 1e6))
    # one bad day like 2025-10-10, every coin at its own worst price
    print("  2025-10-10 at worst prices, share of account: %.0f%%; same day at closes %.1f%%" % (-100 * m["cr"] * (cr["flow2"] * .27 + cr["listing2"] * .46), 100 * x["2025-10-10"]))
