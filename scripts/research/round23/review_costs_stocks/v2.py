"""Vote Book: where the gain comes from, luck, stress."""
from v1 import *
W = np.load(ME / "data/Wv_refit_1.npy"); W2 = np.load(ME / "data/Wv_refit_2.npy"); full = np.load(ME / "data/px.npz")
def two(n, w=W, **k):
    o, e = acct(w, .01, 0, **k), acct(w, .025, 1, **k); a, b = stat(o["ret"]), stat(e["ret"]); print(f"{n:32} live {a['cagr']}/{a['sharpe']}/{a['dd']} edge {b['cagr']}/{b['sharpe']}/{b['dd']}", diff(e["ret"], o["ret"]), flush=True)
base = acct(W, .01, 0); edge = acct(W, .025, 1)
line("to target 2.5%, entry 1%", acct(W, .025, 0, ent=.01)); line("edge 2.5%, entry 1%", acct(W, .025, 1, ent=.01)); line("to target 1%, entry 2.5%", acct(W, .01, 0, ent=.025)); line("edge 1%, entry 2.5%", acct(W, .01, 1, ent=.025))
two("raw Yahoo opens", P=X["Oraw"]); two("day average everywhere", P=np.where(np.isfinite(X["vw"]), X["vw"], X["O"])); two("filled at the close", P=X["C"]); two("one session late", lag=1); two("Rp 1 bn", cap=1e9); two("Rp 5 bn", cap=5e9); two("no interest on idle", rate=0 * rf); two("2x costs, own targets", w=W2, cx=2.); two("3x costs", cx=3.); two("0 costs", cx=0.)
for a, b in ((2011, 2015), (2016, 2020), (2021, 2026)):
    i = (yr >= a) & (yr <= b); print(a, b, stat(base["ret"], i)["cagr"], stat(edge["ret"], i)["cagr"], diff(edge["ret"], base["ret"], i))
for sk in (.5, .7, .8, .9):
    R = [acct(W, .01, 0, skip=sk, seed=s) for s in range(40)]; S = np.array([xs(r["ret"]) for r in R]); print(f"random skipping {sk}: turnover {np.mean([r['turn'][i0].mean()*243 for r in R]):.1f} xSharpe mean {S.mean():.2f} max {S.max():.2f}, cagr {np.mean([stat(r['ret'])['cagr'] for r in R]):.1f}, edge {xs(edge['ret']):.2f}")
R = [acct(W, .01, 0, skip=.8, ent=.025, seed=s) for s in range(40)]; S = np.array([xs(r["ret"]) for r in R]); print(f"random .8 and entry 2.5%: turnover {np.mean([r['turn'][i0].mean()*243 for r in R]):.1f} xSh mean {S.mean():.2f} max {S.max():.2f}")
d = pd.Series(edge["ret"], days)[i0]; print("green days", (d[d != 0] > 0).mean(), "worst", d.min(), d.idxmin()); lab = pd.read_csv(ME.parent / "costs_stocks/returns_vote_book_trade_to_edge.csv", parse_dates=["date"]).set_index("date")["ret"]; j = d.index.intersection(lab.index); print("lab file", len(lab), "corr", np.corrcoef(d[j], lab[j])[0, 1], stat(lab.reindex(days).fillna(0).to_numpy()))
