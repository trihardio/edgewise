"""The two claimed books and the attempts to break them. Vote Book = rolling choice of chain2.py. With events = the same plus round 19's event book as a third
family from January 2025, the first January after a full calendar year of disclosure titles."""
from chain2 import *
R = table(); PK = choose(R); W = np.load(ME / "data/W_vote.npy"); q = lambda W, **k: run([], W=W, **{**KW, **k})["2011":]
EV = {f"{P}|{H}|{K}": (P, H, K) for P in ("P", "Pg") for H in ("H8", "H10") for K in (10, 15, 20)}
def events_family(k=1., cap=1e8):
    X = {n: run(event(P, H, K), start="2022-01-01", k=k, cap=cap)["2023-07":] for n, (P, H, K) in EV.items()}; out = np.zeros((T, N), "float32"); pk = {}
    for y in (2025, 2026, 2027):
        pk[y] = max(X, key=lambda n: X[n][:str(y - 1)].mean() / X[n][:str(y - 1)].std())
        if y <= YR[-1]: V = np.zeros((T, N), "float32"); P, H, K = EV[pk[y]]; run(event(P, H, K), start="2022-01-01", k=k, cap=cap, wout=V); out[YR == y] = V[YR == y]
    return out, pk
def withE(W, E): on = (YR >= 2025)[:, None]; return np.where(on, 2 / 3 * W + E / 3, W).astype("float32")
if __name__ == "__main__":
    E, pe = events_family(); WE = withE(W, E); np.save(ME / "data/W_voteE.npy", WE); np.save(ME / "data/E.npy", E); print("event picks", pe)
    r, t, i = run([], W=W, full=True, **KW); r = r["2011":]; i = i["2011":]; full("VOTE BOOK", r); t = t[t.tin >= at("2011-01-01")]; z = t.sort_values("ret")
    print(f"   invested {i.inv.mean():.2f}, names {i.npos.mean():.1f}, turnover a year {i.turn.mean() * 243:.1f}, trades {len(t)}, win {100 * (t.ret > 0).mean():.0f}%, mean {100 * t.ret.mean():.1f}%, median {100 * t.ret.median():.1f}%, mean without best 5% {100 * z.ret[:int(.95 * len(z))].mean():.1f}%, sessions held {(t.tout - t.tin).median():.0f}, entry days {t.tin.nunique()}, stock most often held {pd.Series(COLS[t.j.astype(int)]).value_counts().head(3).to_dict()}")
    rE, tE, iE = run([], W=WE, full=True, **KW); rE = rE["2011":]; full("VOTE BOOK + EVENTS from 2025", rE)
    pass
    print("== stress, vote book then with events"); 
    for n, k in (("Rp 1 bn", dict(cap=1e9)), ("Rp 5 bn", dict(cap=5e9)), ("Rp 20 bn", dict(cap=2e10)), ("one session late", dict(lag=1)), ("sells 10% of daily value, impact .5", dict(sadv=.1, imp=.5)), ("  same at Rp 1 bn", dict(sadv=.1, imp=.5, cap=1e9)), ("  same at Rp 5 bn", dict(sadv=.1, imp=.5, cap=5e9)), ("same choices, 2x costs", dict(k=2.)), ("no bills on idle money", dict(rate=0.)), ("band 2%", dict(band=.02)), ("band 0.5%", dict(band=.005))): show(n, q(W, **k), n in ("Rp 1 bn", "same choices, 2x costs")); show("      + events", q(WE, **k), False)
    R2 = table(2.); W2 = book(choose(R2), 2.); full("2x costs, voters and overlays chosen again", q(W2, k=2.)); E2, _ = events_family(2.); full("   + events, 2x", q(withE(W2, E2), k=2.), False)
    print("== without its best names"); p = t.groupby("j").pnl.sum().sort_values(ascending=False)
    for n in (5, 10, 20): V = W.copy(); V[:, p.index[:n].astype(int)] = 0; show(f"never owning its {n} best stocks", q(V), False)
    print("best:", {str(COLS[int(j)])[4:]: round(100 * v) for j, v in p.head(10).items()}); v2 = np.where(m("v20") < 3e9, 0, W); show("only names over Rp 3 bn a day", q(v2), False)
