"""How much smaller the held book is than the wanted one, and is it still hedged."""
from d1_checks import *
for b in ALL:
    B = load(b); H = acct(B, own(B, .05, size="now"), "edge", detail=True)[3]; s = B["d"] >= B["start"]; W, H = B["W"][s], H[s]; g = lambda x: np.abs(x).sum(1); r = pd.Series(g(H)) / pd.Series(g(W)).replace(0, np.nan); y = pd.Series(r.to_numpy(), B["d"][s]).groupby(B["d"][s].year).mean().round(3).tolist()
    H0 = acct(B, live(b, B), detail=True)[3][s]; print(f"{b:10} held/wanted gross {r.mean():.3f} by year {y} | net exposure: wanted {W.sum(1).mean():+.3f} sd {W.sum(1).std():.3f}, held {H.sum(1).mean():+.3f} sd {H.sum(1).std():.3f}, today's form sd {H0.sum(1).std():.3f} | names wanted {(W != 0).sum(1).mean():.0f} held {(H != 0).sum(1).mean():.0f}, trades a day {(np.abs(np.diff(H, axis=0) ) > 0).sum(1).mean():.0f} | largest single short: held {H.min():.3f}, today's {H0.min():.3f}", flush=True)
