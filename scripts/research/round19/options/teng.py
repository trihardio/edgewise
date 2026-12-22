"""Engine T: prices from REAL Deribit trades (tape.py smiles). Entry 12:00 UTC on the smile of the trades printed 08:00-12:00,
minus the measured half-spread x an era factor; daily 08:00 marks from that day's trades; settlement at the delivery price."""
from eng import *
from scipy.stats import norm
EH = int(__import__("os").environ.get("ENTRY_H", "4"))   # hours after 08:00 UTC at which the fill happens; 4 = strictly after every trade used
ERA = {2019: 2.0, 2020: 1.6, 2021: 1.4, 2022: 1.3, 2023: 1.1}      # spread multiplier before 2024 (see spread_era.py)
class Tape:
    def __init__(s, c):
        C = coin(c); s.C = C; o = pd.read_parquet(H / f"data/smile_{c}.parquet"); s.e, s.m = {}, {}
        for r in o.itertuples(): (s.e if r.kind == "e" else s.m)[(r.day, r.day + r.tau)] = (r.a0, r.a, r.b, r.cc, r.bs, r.n)
        p = pd.read_parquet(H / f"data/perp_{c}.parquet").iloc[:, 0]; s.S9 = p.reindex(C.ix + pd.Timedelta(hours=EH)).to_numpy()
        s.exp = {}
        for (d, E) in s.e: s.exp.setdefault(d, []).append(E - d)
TP = {}
def tp(c):
    if c not in TP: TP[c] = Tape(c)
    return TP[c]
def val(par, K, cl, S, tau, C):
    a0, a, b, cc, bs, _ = par; T = max(tau, .02) / 365; F = S * np.exp(bs * T); z = np.clip(np.log(K / F) / (a0 * T ** .5), -3, 3); iv = np.clip(a + b * z + cc * z * z, .08, 5)
    s = iv * T ** .5; d1 = np.log(F / K) / s + s / 2; call = F * norm.cdf(d1) - K * norm.cdf(d1 - s); put = call - F + K; cv = S / F
    v = np.maximum(np.where(cl, call, put), 0) * cv; otm = np.maximum(np.where(K >= F, call, put), 0) * cv; dl = np.where(cl, norm.cdf(d1), norm.cdf(d1) - 1); ad = np.where(K >= F, norm.cdf(d1), norm.cdf(-d1))
    h = C.cal.hs[np.clip(np.searchsorted(sim.DBUCKETS, ad, side="right") - 1, 0, 5), 0 if tau < 10 else 1] * otm
    return v, h, dl, iv
def pick(c, i, tenor, tol):
    x = [t for t in tp(c).exp.get(i, []) if abs(t - tenor) <= tol]; return min(x, key=lambda t: abs(t - tenor)) if x else None
_LAST = {}
@lru_cache(maxsize=None)
def tpath(c, i, tenor, legs, hold=None, hedge=False, hm=1.0, fm=1.0, info=False):
    """tenor = real days to a listed expiry (pick()). None if there is no entry smile."""
    A = tp(c); C = A.C; par = A.e.get((i, i + tenor)); hold = tenor if hold is None else hold
    if par is None or i + hold >= len(C.S): return None
    S0 = A.S9[i]; step = grid_step(c, S0) if c != "SOL" else (5.0 if S0 >= 100 else 1.0); T = (tenor - EH / 24) / 365; F = S0 * np.exp(par[4] * T); K = []
    for cl, d, q in legs:
        s = par[1]
        for _ in range(8): k = strike_for_delta(F, T, s, d, cl); z = np.clip(np.log(k / F) / (par[0] * T ** .5), -3, 3); s = float(np.clip(par[1] + par[2] * z + par[3] * z * z, .08, 5))
        K.append(round(k / step) * step)
    K = np.array(K); cl = np.array([l[0] for l in legs]); q = np.array([l[2] for l in legs], float); em = (2.0 if c == "SOL" else ERA.get(C.ix[i].year, 1.0)) * hm   # SOL spreads measured at 1.0 to 2.9 x ETH (sol_spread.py)
    fee = lambda S, v, r: np.minimum(r * S, CAP * v) * fm
    v, h, dl, iv = val(par, K, cl, S0, tenor - EH / 24, C); cost = np.abs(q) @ (np.minimum(h * em, v) + fee(S0, v, FEE)); prev = v @ q; credit = -prev; pnl = np.zeros(hold); D = dl @ q; Sp = S0; stale = 0
    if hedge: cost += abs(D) * S0 * PERP * fm
    pnl[0] -= cost
    for j in range(1, hold + 1):
        S = C.S[i + j]; tau = tenor - j
        if tau == 0: v = np.where(cl, np.maximum(S - K, 0), np.maximum(K - S, 0)); h = 0 * v
        else:
            m = A.m.get((i + j, i + tenor)); stale += m is None; par = m or par; v, h, dl, iv = val(par, K, cl, S, tau, C)
        pnl[j - 1] += v @ q - prev; prev = v @ q
        if j == hold: pnl[j - 1] -= np.abs(q) @ (np.minimum(h * em, v) + fee(S, v, DFEE if tau == 0 else FEE))
        if hedge:
            pnl[j - 1] += -D * (S - Sp) + D * Sp * C.fund[i + j]; Dn = dl @ q if j < hold else 0.; pnl[j - 1] -= abs(Dn - D) * S * PERP * fm; D = Dn
        Sp = S
    return (pnl / S0, dict(K=K, credit=credit / S0, cost=cost / S0, stale=stale, atm=par[1], S0=S0)) if info else pnl / S0
if __name__ == "__main__":   # tape vs model on the same weeks
    for c in sys.argv[1:] or ("BTC", "ETH"):
        C = coin(c)
        for k in ("-STD", "-STDh", "IB50/10", "IC30/10", "-P25", "STD", "C50"):
            for T, tol in ((7, 0), (28, 7)):
                r = []
                for i, t in enumerate(C.ix):
                    if t.dayofweek != 4: continue
                    n = pick(c, i, T, tol)
                    if n is None: continue
                    a = tpath(c, i, n, STR[k.rstrip("h")], hedge=k.endswith("h")); b = path(c, i, n, STR[k.rstrip("h")], hedge=k.endswith("h"))
                    if a is not None and b is not None: r.append((a.sum() * 100, b.sum() * 100))
                r = np.array(r); print(c, k, T, "n", len(r), "tape", r[:, 0].mean().round(3), "model", r[:, 1].mean().round(3), "corr", np.corrcoef(r.T)[0, 1].round(3))
