"""The Vote Book one session sooner with a wider band against the book as it runs: yearly choice of the band, average of bands, double costs, bigger accounts, orders later, random changes of the same size. ev(table)."""
from eng import *
BANDS = (.01, .015, .02, .025, .03, .035, .04, .045, .05)
def shuffled(W, H, rng):
    X = H.copy()
    for t in np.flatnonzero((W != H).any(1)): i = np.flatnonzero((W[t] > 0) | (H[t] > 0)); X[t, i] = np.maximum(0, H[t, i] + rng.permutation(W[t, i] - H[t, i]))
    return X
def odds(r, b, y0="2011", n=2000, k=20):
    """share of redrawn histories (blocks of 20 sessions) in which the change does not help at equal risk, and the t of the daily gap"""
    r, b = r[y0:].to_numpy(), b[y0:].to_numpy(); rng = np.random.default_rng(1); T = len(r); g = r * b.std() / r.std() - b; i = (rng.integers(0, T - k, (n, T // k))[:, :, None] + np.arange(k)).reshape(n, -1); q = lambda v: v[i].mean(1) / v[i].std(1); return float((q(r) <= q(b)).mean()), g.mean() / g.std() * T ** .5
def green(r): m = lambda f: 100 * ((1 + r).groupby(r.index.to_period(f)).prod() > 1).mean(); a = r[r != 0]; return f"green days {100 * (a > 0).mean():.0f}% weeks {m('W'):.0f}% months {m('M'):.0f}% worst day {100 * r.min():.1f}% best {100 * r.max():.1f}%"
def episodes(s, H, y0="2011"):
    """round trips of one stock in the account: gain in % of the account, price only"""
    F = np.asarray(s.a["F"], "float64"); O = np.asarray(s.a["O"], "float64"); R = np.zeros_like(F); R[1:] = F[1:] / F[:-1] - 1; o = []; a = s.at(y0 + "-01-01")
    for j in np.flatnonzero((H[a:] > 0).any(0)):
        h = H[:, j] > 0; st_ = np.flatnonzero(h[1:] & ~h[:-1]) + 1; en = np.flatnonzero(~h[1:] & h[:-1]) + 1
        for x in st_[st_ >= a]:
            e = en[en > x]; e = int(e[0]) if len(e) else s.T - 1; px = F[e - 1] if e >= s.T - 1 or not O[e, j] > 0 else O[e]; o.append((x, e, 100 * (px[j] * .9975 / (O[x, j] * 1.0015) - 1), 100 * float((H[x:e, j] * np.nan_to_num(R[x + 1:e + 1, j])).sum()), s.names[j]))
    return pd.DataFrame(o, columns=["a", "b", "pct", "pts", "code"])
def choose(R, y1=2013):
    """2011-12 at the live band of 1%, then the band with the best Sharpe over bills on all earlier years"""
    return pd.concat([R[.01][str(Y)] if Y < y1 else R[pickb(R, Y)][str(Y)] for Y in range(2011, 2027)])
def pickb(R, Y): x = R["2011":str(Y - 1)].sub(EX["2011":str(Y - 1)], axis=0); return (x.mean() / x.std()).idxmax()
def ev(w, costs=(1., 2.), save=True):
    global EX
    s = D(w); EX = s.ser(s.rate); W = np.load(s.path / "W5i.npy").astype("float64"); H = np.load(s.path / ("W5h.npy" if (s.path / "W5h.npy").exists() else "W5.npy")).astype("float64"); print(f"===== {w}: rows {s.T}, last day {s.days[-1].date()}, names wanted ever {(W > 0).any(0).sum()}")
    for cx in costs:
        q0 = s.account(H, cx=cx); live = q0["ret"]; R = pd.DataFrame({b: s.account(W, cx=cx, band=b)["ret"] for b in BANDS}); RH = pd.DataFrame({b: s.account(H, cx=cx, band=b)["ret"] for b in BANDS}); c = choose(R); m = R.mean(axis=1); print(f"--- cost {cx}"); line("as it runs (held, band 1%)", live); line("sooner, band 1%", R[.01], live)
        for b in (.02, .03, .04, .05): line(f"sooner, band {b:.0%}", R[b], live, years=False)
        line("bands only, chosen each January", choose(RH), live); line("SOONER, band chosen each January", c, live); print("     bands", [round(100 * pickb(R, Y), 1) for Y in range(2013, 2027)]); line("sooner, mean of nine bands", m, live)
        for n_, r in (("chosen", c), ("mean", m)): p, t = odds(r, live); print(f"  {n_}: history redrawn, change does not help {p:.1%}, t of the daily gap {t:.1f}; years better at equal risk {sum(st(r, live, str(Y))['eq'] > 0 for Y in ()) or int((((1 + r['2011':] * live['2011':].std() / r['2011':].std()).groupby(r['2011':].index.year).prod()) > ((1 + live['2011':]).groupby(live['2011':].index.year).prod())).sum())} of 16; without the best year {st(r[r.index.year != 2021])['cagr']:.1f}% (as it runs {st(live[live.index.year != 2021])['cagr']:.1f}%), without 2021 and 2025 {st(r[~r.index.year.isin((2021, 2025))])['cagr']:.1f}% ({st(live[~live.index.year.isin((2021, 2025))])['cagr']:.1f}%); 2019-26 dSh {st(r, live, '2019')['dsh']:+.2f}")
        if cx == 1:
            print("  as it runs:", green(live["2011":])); print("  chosen    :", green(c)); print("  mean      :", green(m["2011":]))
            for L_ in (1, 2, 3, 5): line(f"  sooner band 3%, orders {L_} later", s.account(W, band=.03, lag=L_)["ret"], live, years=False)
            for cap in (1e9, 5e9): line(f"  as it runs, Rp {cap / 1e9:.0f} bn", s.account(H, cap=cap)["ret"], None, years=False); line(f"  sooner band 3%, Rp {cap / 1e9:.0f} bn", s.account(W, cap=cap, band=.03)["ret"], None, years=False)
            rng = np.random.default_rng(7); z = [st(s.account(shuffled(W, H, rng), band=.01)["ret"], live)["dsh"] for _ in range(8)]; print(f"  the same changes dealt to other wanted names (8): {np.mean(z):+.2f}, best {max(z):+.2f}; real, band 1%: {st(R[.01], live)['dsh']:+.2f}")
            q = s.account(W, band=.03, H=True); e = episodes(s, q["H"]); e0 = episodes(s, s.account(H, H=True)["H"]); i = s.at("2011-01-01")
            for n_, x, k in (("as it runs", e0, q0), ("sooner band 3%", e, q)): print(f"  {n_}: round trips {len(x)}, stocks {x.code.nunique()}, won {100 * (x.pct > 0).mean():.0f}%, mean {x.pct.mean():+.1f}% median {x.pct.median():+.1f}%, mean loss {x.pct[x.pct <= 0].mean():.1f}%, held {(x.b - x.a).median():.0f} sessions; turnover {k['turn'][i:].mean() * 243:.1f} a year, invested {k['inv'][i:].mean():.0%}")
        if save: pd.DataFrame({"live": live, "chosen": c, "mean": m, "sooner1": R[.01], "sooner3": R[.03]})["2011":].to_csv(ME / f"data/sooner_{w}_cx{cx:.0f}.csv", index_label="date")
    trials(f"sooner {w}", 20 * len(costs), "one session sooner, nine bands, held and intended")
if __name__ == "__main__":
    for w in sys.argv[1:]: ev(w)
