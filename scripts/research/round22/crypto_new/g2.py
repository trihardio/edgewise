"""Follow the forced side: is it more than momentum and funding?"""
from base import *
P = Pan("2023-08-01"); x = pd.read_parquet(D / "gate_liq.parquet"); pv = lambda c: x.pivot_table(index="t", columns="coin", values=c, aggfunc="last").astype(float)
L, S, O = pv("long_liq_usd"), pv("short_liq_usd"), pv("open_interest_usd"); U = P.uni(100); a = "2023-10-25"
def z(F, U=U):
    X = pd.DataFrame(np.where(U, F, np.nan)); r = X.rank(axis=1); return ((r.sub(r.mean(axis=1), axis=0)).div(r.std(axis=1), axis=0)).to_numpy()
def resid(F, Cs, U=U):
    Y = z(F, U); Z = [np.nan_to_num(z(c, U)) for c in Cs]; out = np.full(Y.shape, np.nan)
    for t in range(len(Y)):
        m = ~np.isnan(Y[t])
        if m.sum() < 20: continue
        A = np.column_stack([np.ones(m.sum())] + [q[t, m] for q in Z]); b, *_ = np.linalg.lstsq(A, Y[t, m], rcond=None); out[t, m] = Y[t, m] - A @ b
    return out
lc = pd.DataFrame(np.log(P.c)); mom = {n: (lc.shift(1) - lc.shift(1 + n)).to_numpy() for n in (1, 3, 7, 14, 30)}
vol = lc.diff().rolling(30).std().shift(1).to_numpy(); fund = pd.DataFrame(P.fp).rolling(7).mean().shift(1).to_numpy(); has = P.fact(O.notna().astype(float).where(O.notna()))
print("members with Gate data", (U & ~np.isnan(has)).sum(1)[-1100::200])
if __name__ == "__main__":
    for n in (7, 14, 30):
        l, s, o = L.rolling(n, min_periods=1).sum(), S.rolling(n, min_periods=1).sum(), O.rolling(n, min_periods=1).mean().where(lambda v: v > 1e4); F = -P.fact((l - s) / o)
        H = 14; Um = U & ~np.isnan(F)
        line(P, sleeves(F, U, H), f"follow liq {n}d hold {H}", a)
        line(P, sleeves(np.roll(F, 1, 0), U, H), "  one day later", a)
        for q in (7, 14, 30): line(P, sleeves(mom[q], Um, H), f"  momentum {q}d same coins", a)
        line(P, sleeves(-fund, Um, H), "  low funding", a); line(P, sleeves(-vol, Um, H), "  calm", a)
        line(P, sleeves(resid(F, [mom[n], mom[3], fund, vol]), U, H), "  residual of mom, funding, vol", a)
        line(P, sleeves(F, P.uni(100, memes=False), H), "  no memes", a); line(P, sleeves(F, U, H), "  2x costs", a, 2.0)
