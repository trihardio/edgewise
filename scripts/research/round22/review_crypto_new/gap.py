"""Why my strict chain differs from the lab's: coins, one at a time."""
from exact import *
labz = np.load(ROOT / "scripts/research/round22/crypto_new/data/panel.npz"); lc = set(labz["cols"]); inl = np.array([s in lc for s in cols]); lab = pd.read_csv(ROOT / "scripts/research/round22/crypto_new/returns_gate_crowd_strict.csv", index_col=0, parse_dates=True).ret
U = uni(); t0 = idx >= "2024-01-01"; miss = U[t0][:, ~inl].sum(0); s = pd.Series(miss, cols[~inl]).sort_values(ascending=False); print("top-100 coin-days by coins the lab does not have", s[s > 0].to_dict(), "share", round(miss.sum() / U[t0].sum(), 4))
qb = np.where(inl[None], base, np.nan); vr2 = pd.DataFrame(qb).rank(axis=1, ascending=False).values; UL = vr2 <= 100; Fz = pool118()
def full(U, nm):
    R = {}
    for k, x in Fz.items(): w = smooth(daily(x, U)); R["+" + k] = sim(w, drift=True, a="2023-11-01"); R["-" + k] = sim(-w, drift=True, a="2023-11-01")
    R = pd.DataFrame(R); pick = choose(R); W = weights(Fz, U, pick); r = sim(W, drift=True); print(nm, st(r), "corr lab", round(r.corr(lab), 3)); return pick, W, r
p1, W1, r1 = full(U, "all coins     "); p2, W2, r2 = full(UL, "lab coins only"); print(p2)
labp = {2024: "-daysgn14 -lsr_chg3 -longusers_chg3 -oiuser_chg14 -daysgn21 -longusers_chg7 -oiuser_chg30 -daysgn7 -oiuser_chg7 +zsum60", 2025: "+oi_per_vol +oi_per_user +oi60 +oi30 +oi45 +oi7 +oi21 +shortusers_chg14 -lsr_chg30 +oi14", 2026: "+oi_per_vol +oi7 +oi30 +oi60 +oi45 +share7 +oi21 +oi14 +oi3 +oi_per_user"}
labp = {k: v.split() for k, v in labp.items()}
for nm, u in (("all coins, lab's picks", U), ("lab coins, lab's picks", UL)): w = weights(Fz, u, labp); r = sim(w, drift=True); print(nm, st(r), "corr lab", round(r.corr(lab), 3))
d = ((r2 - lab).abs()).sort_values(ascending=False).head(6); print((d * 100).round(2).to_dict())
