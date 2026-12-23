"""Same net, other coins: perps that only Bybit lists and that never entered the lab's panel. Universe and volatility from their own bars."""
from fnet import *
import warnings; warnings.filterwarnings("ignore")
def own(load, syms, minq, age, top, idx15, tn, costf):
    """Point-in-time universe and hourly volatility from 15m bars alone. Returns bars dict, U, V."""
    nd = tn//96; B, Q, V_ = {}, np.zeros((len(syms), nd)), np.full((len(syms), nd), np.nan)
    for a, s in enumerate(syms):
        d = load(s); d = d[~d.index.duplicated()].reindex(idx15); B[a] = d.astype(np.float32); Q[a] = np.nansum(d.quote_volume.to_numpy().reshape(nd, 96), 1); c = d.close.to_numpy()[3::4]; r = np.append(np.nan, np.log(c[1:]/c[:-1])); r = np.clip(r, -.5, .5); v = pd.Series(r).rolling(720, min_periods=240).std().to_numpy()[23::24]; V_[a, 1:] = v[:-1]
    med = pd.DataFrame(Q.T).rolling(14, min_periods=10).median().shift(1).to_numpy().T; n = np.concatenate([np.zeros((len(syms), 1)), np.cumsum(Q > 0, 1)[:, :-1]], 1); med = np.where((med >= minq) & (n >= age), med, np.nan); rk = pd.DataFrame(-med).rank(axis=0).to_numpy(); return B, rk <= top, V_.astype(np.float32)
if __name__ == "__main__":
    u = panel.universe(); t = lambda s: s.astype(str) == "True"; have = set(C.symbol); u = u[(u.exchange == "bybit") & t(u.use_series) & ~t(u.exclude_suggested) & ~t(u.not_a_coin)]; u = u[~u.symbol.isin(have)]; syms = u.symbol.tolist(); print(len(syms), "Bybit-only coins outside the panel")
    fb = dict(zip(u.symbol, zip(pd.to_datetime(u.first_traded_bar, utc=True), pd.to_datetime(u.last_traded_bar, utc=True))))
    def ld(s): d = pd.read_parquet(panel.HERE/"bybit/15m"/f"{s}.parquet", columns=["open", "high", "low", "close", "quote_volume"]); d.index = d.index.as_unit("us"); return d[(d.index >= fb[s][0]) & (d.index < fb[s][1]+pd.Timedelta(hours=1))]
    for mq in (5e5, 2e6):
        B, U_, V = own(ld, syms, mq, 30, 40, ix, T4, None); print("coins a day by year", {y: round(U_[:, DYR == y].sum(0).mean(), 1) for y in range(2021, 2027)})
        ps = [(m, 1, 0, 48, None) for m in (5, 7, 10, 14)]; x = run(ps, top=20, uni_=U_, bars_=lambda i: B[i], cost=.00055+.0010, ids=range(len(syms)), tv_=V, fund=False)
        for p in ps: line("fresh_bybit", f"minqv{mq:.0e} {p}", x[p], 2021)
