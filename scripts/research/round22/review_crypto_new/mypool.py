"""My own reading of the 118: liquidation imbalance over 9 windows x 5 scalings, and head counts / open interest / ratios with their changes. Both directions."""
from eng import *
def pool():
    P = {}; hd = np.where((LU + SU) > 0, LU + SU, np.nan); oi = np.where(OI > 0, OI, np.nan); d = L - S
    for n in (3, 7, 14, 30, 60):
        P[f"liq_oi_{n}"] = roll(d, n) / roll(oi, n); P[f"liq_vol_{n}"] = roll(d, n) / roll(q, n); P[f"liq_tot_{n}"] = roll(d, n) / np.where(roll(L + S, n) > 0, roll(L + S, n), np.nan)
        P[f"liq_sqrt_{n}"] = roll(d, n) / np.sqrt(roll(oi, n)); P[f"liq_day_{n}"] = roll(d / oi, n)
    lv = {"heads": np.log(hd), "perhead": np.log(oi / hd), "oivol": np.log(oi / np.where(roll(q, 30) > 0, roll(q, 30), np.nan)), "ls": np.log(np.where((LU > 0) & (SU > 0), LU / SU, np.nan))}
    for k, v in lv.items():
        for n in (1, 5, 20): P[f"{k}_{n}"] = roll(v, n)
        for n in (3, 7, 14, 30, 60): P[f"d{k}_{n}"] = v - lag(v, n)
    P["toplsr_5"] = roll(np.log(np.where((TLA > 0) & (TSA > 0), TLA / TSA, np.nan)), 5); P["dtoplsr_7"] = np.log(np.where((TLA > 0) & (TSA > 0), TLA / TSA, np.nan)) - lag(np.log(np.where((TLA > 0) & (TSA > 0), TLA / TSA, np.nan)), 7)
    return {k: lag(v) for k, v in P.items()}
def chain(books, k=10, start="2023-11-01", key=None):
    """Each 1 January keep the k best past Sharpes, trade their mean weights."""
    R = {n: sim(W, a=start) for n, W in books.items()}; R = pd.DataFrame(R); W = np.zeros((T, N)); pick = {}
    for y in (2024, 2025, 2026):
        p = R[:f"{y - 1}-12-31"]; s = (p.mean() / p.std()).sort_values(ascending=False); pick[y] = list(s.index[:k]); m = idx.year == y
        for b in pick[y]: W[m] += books[b][m] / k
    return W, pick, R
if __name__ == "__main__":
    U = uni(); B = {}
    for k, x in pool().items():
        w = book(x, U).astype("float32"); B["+" + k] = w; B["-" + k] = -w
    print("books", len(B)); W, pick, R_ = chain(B); s = (R_["2024":].mean() / R_["2024":].std() * 365 ** .5); print("pool sharpe quantiles", s.quantile([.1, .5, .9]).round(2).to_dict())
    for y, p in pick.items(): print(y, p)
    print("gross", np.abs(W).sum(1)[idx >= "2024-01-01"].mean()); r = sim(W); print("net", st(r)); print("2x", st(sim(W, 2))); print("drift", st(sim(W, drift=True))); print("gross ret", st(sim(W, 0, fund=False)))
    for k in (5, 20, 30): W2, _, _ = chain(B, k); print(k, st(sim(W2)))
    r.rename("ret").to_csv(D / "my_chain.csv"); np.save(D / "W_my.npy", W.astype("float32"))
