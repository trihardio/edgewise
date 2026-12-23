"""Self-check (score rebuilt on cut data), the 2026 calendar of each switch, the plain mix with rebalancing costs, cost doubling, and trials.csv."""
from rot import *
F, Y, cash, idx, R, B, on, off = setup(); W = dials(F, R); X = F.X
for cut in ("2015-06-30", "2020-03-20", "2026-02-10"):
    f2 = feats(F.loc[:cut], Y.loc[:cut]); W2 = dials(F.loc[:cut], rank(f2)); d = (W2.iloc[-250:] - W.loc[:cut].iloc[-250:]).abs().max().max(); assert d < 1e-9, d
print("score rebuilt on data cut at three dates: identical")
sw = {"200-day": X > X.rolling(200).mean(), "50/200": X.rolling(50).mean() > X.rolling(200).mean(), "breadth>40%": F.br50 > .4, "dial local 6/4": W["local|h6/4"] > .5, "dial br+y+i 6/4": W["br+y+i|h6/4"] > .5}
print("IHSG 2026", {m: int(v) for m, v in X["2025-12":].resample("ME").last().set_axis([str(d)[:7] for d in X["2025-12":].resample("ME").last().index]).items()}, "peak", str(X["2025-10":].idxmax())[:10])
for k, s in sw.items(): s = s.astype(int); c = s["2025-10":].diff().fillna(0); print(f"{k:16s} now {'ON' if s.iloc[-1] else 'OFF'}; since Oct 2025:", " ".join(("on " if v > 0 else "off ") + str(d)[2:10] for d, v in c[c != 0].items())[:330])
m = pd.Series(idx.month, idx).reindex(on["2011":].index); first = m != m.shift(1)
def fixed(s, o):
    a, z = on["2011":], off[o].reindex(on["2011":].index).fillna(0); w = s; out = []
    for x, y, f in zip(a, z, first):
        c = 0.
        if f: c = abs(w - s) * (.012 if o != "cash" else .007); w = s
        t = w * (1 + x) + (1 - w) * (1 + y); out.append(t - 1 - c); w = w * (1 + x) / t
    return pd.Series(out, a.index)
print(line("books alone 2011-26", on["2011":]), "excess Sh", met(on["2011":] - cash.reindex(on["2011":].index))["sh"])
for s, o in ((.6, "sg"), (.7, "sg"), (.8, "sg"), (.7, "cash")): z = fixed(s, o); print(line(f"fixed {s:.0%} books, rest {o}, monthly", z), "excess Sh", met(z - cash.reindex(z.index))["sh"], yrs(z) if s == .6 else "")
T = []
def add(fam, n, best, med, note): T.append((fam, n, best, med, note))
for f, n in (("gate1_10", "each of 533 states as the entry gate of the leaders rule"), ("sp1", "score as entry gate or forced exit, three stock rankings"), ("ve1", "veto on new buys when yields rise or the rupiah falls"), ("sl1", "size of new positions by score"), ("tr1", "trailing line by score, follow-through and foreign-flow gates"), ("bd1", "wide baskets switched by the score")):
    q = mets(pd.read_parquet(D / f"{f}_ret.parquet").astype(float)["2008":]); add(n, len(q), round(q.sh.max(), 2), round(q.sh.median(), 2), "Sharpe, 2008-26, full sample")
q = mets(pd.read_parquet(D / "rot.parquet")["2011":]); add("rotation between the four books and an off-asset", len(q), round(q.sh.max(), 2), round(q.sh.median(), 2), "Sharpe, 2011-26; books alone 2.02")
q = pd.read_csv(D / "states_table.csv"); add("533 single states timing the IHSG", 533, round(q.ex.max(), 2), round(q.ex.median(), 2), "Sharpe over cash, 2008-26; held 0.07")
q = pd.read_csv(D / "sw_table.csv"); q = q[q.on_l.between(.1, .95)]; add("533 single states switching the book mix, plus halves", 533, round(q.sh_l.max(), 2), round(q.sh_l.median(), 2), "Sharpe, 2019-26; books alone 2.35")
add("533 states timing LQ45, top 45 and next 100", 1599, .59, -.37, "Sharpe over cash, 2011-26"); add("EIDO long/flat and long/short, one-day and same-day fills", 1466, .37, -.16, "Sharpe, 2011-26")
q = pd.read_csv(D / "rebound.csv"); add("rebound after a breadth washout", len(q), round(q.t.max(), 1), round(q.t.median(), 1), "t over 6 to 52 events; best equals random days")
for a in (("wide index-like baskets in the real engine, five set-ups", 155, .62, .4, "chain, Sharpe; the same basket held 0.62"), ("49 dials on four index baskets, two off-assets, with baselines", 424, .54, .2, "chain, Sharpe over cash"), ("yearly voting of the best states", 48, 2.06, None, "chain; book mix alone 2.06"), ("ridge, pair products, nearest days", 32, None, None, "chain; at best equal to the held asset"), ("fixed score sets on four books", 104, 2.17, 2.0, "Sharpe; books alone 2.02"), ("EIDO short as hedge", 48, 2.09, 2.0, "Sharpe; books alone 2.02"), ("idle money in dollars, SPY, gold", 42, 2.2, 2.0, "Sharpe; money market 2.26"), ("rupiah bond trend", 8, .33, .2, "Sharpe over cash"), ("nine Asian country ETFs by local yield, currency, momentum", 71, .42, None, "Sharpe over bills; held 0.34"), ("stock kinds by regime (no costs)", 19, None, None, "description"), ("switches on 59,287 signals of the house IDX rules", 8, None, None, "description")): add(*a)
t = pd.DataFrame(T, columns=["family", "versions", "best", "median", "measure"]); t.to_csv(ME / "trials.csv", index=False); print("versions", int(t.versions.sum())); print(t.iloc[:, :4].to_string(index=False))
