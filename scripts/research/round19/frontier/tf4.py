"""Reversal after taking out the common moves: each day at one hour, strip the top k shared factors (from 30 trailing days of hourly moves), fade what is left."""
from tf import *
P = hourly(); LR = np.log(P["o"]).diff(); LRz = LR.fillna(0).to_numpy(); OK = P["o"].notna().to_numpy(); ix = P["o"].index; QV = P["qv"].rolling(24 * 14, min_periods=120).median().shift(1).to_numpy() * 24
def signals(hour, k, looks=(24, 72, 168), W=24 * 30, minv=3e6):
    out = {n: {} for n in looks}; rows = np.where(ix.hour == hour)[0]
    for t in rows:
        if t < W: continue
        u = np.where(OK[t] & OK[t - 24 * 12] & (QV[t] > minv))[0]
        if len(u) < 25: continue
        X = LRz[t - W + 1:t + 1][:, u]; s = X.std(0) + 1e-6; Z = (X - X.mean(0)) / s
        w, v = np.linalg.eigh(Z.T @ Z / len(Z)); F = v[:, -k:] if k else np.zeros((len(u), 1))
        R = Z - Z @ F @ F.T                              # leftovers in units of each name's own hourly swing
        for n in looks: out[n][ix[t].normalize()] = pd.Series(-R[-n:].sum(0) / np.sqrt(n) / (R.std(0) + 1e-6), index=P["o"].columns[u])
    return {n: pd.DataFrame(d).T.reindex(columns=P["o"].columns) for n, d in out.items()}
if __name__ == "__main__":
    for k in (0, 1, 3, 6):
        for n in (24, 72, 168):
            line = []
            for H in (1, 3, 5):
                rs, cs = [], []
                for hour in (0, 6, 12, 18):
                    d = daily(P, hour); vol = d["ret"].rolling(20, min_periods=8).std().shift(1)
                    if (hour, k) not in globals().setdefault("C", {}): C[hour, k] = signals(hour, k)
                    r, c = book(legs(C[hour, k][n].reindex(d["o"].index), vol).rolling(H, min_periods=1).mean(), d); rs.append(r); cs.append(c)
                r = sum(rs)["2026-04-20":"2026-12-20"] / 4; c = sum(cs)["2026-04-20":"2026-12-20"] / 4
                line.append(f"H{H} gross {(r + c).mean() * 36500:4.0f} net {r.mean() * 36500:4.0f} sh {r.mean() / r.std() * 365 ** .5:5.2f}")
            print(f"factors {k} look {n:3d}h |", " | ".join(line))
