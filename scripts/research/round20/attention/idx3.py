"""IDX book: breakouts people are looking up. One account (Rp 100m), S slots of equal size. Decide after the close of t (views labelled to 19:00 UTC that day, out by 23:40 UTC), buy at the open of t+1.
Costs: 0.15% buy, 0.25% sell, one tick a side, 100-share lots; no buy when the open is locked at the upper limit, no sale while locked at the lower limit; a stock without a print for 60 sessions is
written down by half. Attention = today's rank of the stock's jump in views among all stocks with an article (known that night)."""
from lib2 import *
D = RES / "round19/idx52w/data/np"; ld = lambda k: np.load(D / f"{k}.npy", allow_pickle=True); idx = pd.DatetimeIndex(ld("P_idx")).tz_localize(None).normalize(); cols = [str(c).split(":")[-1] for c in ld("F_cols")]
Cf, OO, HH, LL, C, RW, val, U, tick, ara, nosell, br = (ld(k) for k in ("P_Cf", "P_O", "P_H", "P_L", "P_C", "P_R", "F_val", "F_U", "P_tick", "P_ara", "P_nosell", "F_br")); T, N = Cf.shape; ara, nosell = ara.astype(bool), nosell.astype(bool); RF = pd.DataFrame(RW).ffill().to_numpy(); ratio = RF / Cf
cal = pd.date_range("2015-05-02", idx[-1]); pos = cal.searchsorted(idx, side="right") - 1; ok = pos >= 0


def views():
    V = pd.DataFrame(0., cal, cols)
    for p in ("wiki_idx_id", "wiki_idx_en"):
        for f in (ME / "data" / p).glob("*.parquet"): x = pd.read_parquet(f).pivot_table(index="d", columns="id", values="h", aggfunc="sum"); x.index = pd.to_datetime(x.index); V = V.add(x.reindex(index=cal, columns=cols).fillna(0), fill_value=0)
    return V[cols]


V = views(); m28 = V.rolling(28).mean(); wk8 = sum(V.shift(7 * i) for i in range(1, 9)) / 8; v3, v7 = V.rolling(3).sum(), V.rolling(7).sum(); live = m28 >= 3
F = {"a3": np.log((v3 + 6) / (sum(v3.shift(7 * i) for i in range(1, 9)) / 8 + 6)), "a7": np.log((v7 + 12) / (V.rolling(56).sum().shift(7) / 8 + 12)), "a28": np.log((m28 + 2) / (V.rolling(84).mean().shift(28) + 2)), "yoy28": np.log((m28 + 2) / (m28.shift(364) + 2))}
valm = pd.DataFrame(val).rolling(20).median().to_numpy(); un = U.astype(bool) & (valm > 2e9); A = {}
for k, x in F.items():
    y = np.full((T, N), np.nan); y[ok] = x.where(live).to_numpy()[pos[ok]]; A[k] = pd.DataFrame(np.where(un, y, np.nan)).rank(axis=1, pct=True).to_numpy()
A["mix"] = (A["a3"] + A["a28"] + np.where(np.isnan(A["yoy28"]), .5, A["yoy28"])) / 3; has = np.isfinite(A["a3"])
c = pd.DataFrame(Cf); lr = np.log(c).diff().fillna(0); sd = np.sqrt((lr ** 2).rolling(60).mean()).shift(1).to_numpy(); r126 = c.pct_change(126).to_numpy(); lrn = lr.to_numpy(); ma = {n: c.rolling(n, min_periods=n).mean().to_numpy() for n in (20, 50)}; lo20 = c.rolling(20).min().shift(1).to_numpy()
EV = {"new250": ld("F_newhi").astype(bool), "new50": ld("F_new50").astype(bool), "bigup": lrn > 2.5 * sd}; EV["any"] = EV["new50"] | EV["bigup"]


def sim(cand, score, H, S=10, exit="time", k=1.0, start="2016-07-01", reg=None, cap=1e8, detail=False):
    """cand: bool T x N on the deciding close; score picks when slots are short. exit: time = H sessions; ma20/ma50/lo20 = first close under it (or 250 sessions)"""
    a = idx.searchsorted(pd.Timestamp(start)); cash, hold, eq, tr = cap, {}, np.empty(T - a), []; X = {"ma20": ma[20], "ma50": ma[50], "lo20": lo20}.get(exit); prev = cap
    for t in range(a, T):
        for j in list(hold):                                                                # sales at today's open, decided last night
            h = hold[j]; o = OO[t, j]
            if h["out"] and o > 0 and not nosell[t, j]:
                p = o * (1 - k * tick[t, j]) * (1 - k * .0025); cash += h["n"] * p; tr.append((h["t"], t, j, p / h["p"] - 1)); del hold[j]
        if t > a:
            y = t - 1
            if reg is None or reg[y]:
                q = np.flatnonzero(cand[y] & un[y]); q = q[np.argsort(-score[y, q], kind="stable")] if len(q) else q
                for j in q:
                    if len(hold) >= S: break
                    if j in hold or ara[t, j] or not OO[t, j] > 0: continue
                    p = OO[t, j] * (1 + k * tick[t, j]) * (1 + k * .0015); want = min(prev / S, cash, .05 * valm[y, j] * 1.0); lot = 100 * ratio[t, j] if ratio[t, j] > 0 else 0; n = np.floor(want / p / lot) * lot if lot > 0 else 0   # raw price x 100 shares, in adjusted units
                    if n > 0: cash -= n * p; hold[j] = dict(n=n, p=p, t=t, out=False, last=t)
        for j, h in hold.items():
            if C[t, j] > 0: h["last"] = t
            elif t - h["last"] == 60: h["n"] *= .5
            h["out"] = h["out"] or t - h["t"] + 1 >= (H if exit == "time" else 250) or (X is not None and Cf[t, j] < X[t, j])
        prev = cash + sum(h["n"] * Cf[t, j] for j, h in hold.items()); eq[t - a] = prev
    x = pd.Series(eq, idx[a:]).pct_change().fillna(0); return (x, tr, eq) if detail else x


if __name__ == "__main__":
    # test of the engine: one stock, known prices, by hand
    j = cols.index("BBRI"); t0 = idx.searchsorted(pd.Timestamp("2024-03-01")); e = np.zeros((T, N), bool); e[t0, j] = True; x, tr, _ = sim(e, np.ones((T, N)), 5, S=1, start="2024-01-02", detail=True); q = tr[0]; hand = OO[q[1], j] * (1 - tick[q[1], j]) * .9975 / (OO[t0 + 1, j] * (1 + tick[t0 + 1, j]) * 1.0015) - 1; assert q[0] == t0 + 1 and q[1] == t0 + 6 and abs(q[3] - hand) < 1e-9, (q, hand); print("engine check ok", round(hand, 4))
    rng = np.random.default_rng(1); noise = rng.random((T, N)); out, base = {}, {}; bull = br > .5
    for ev, M in EV.items():
        for ex, H in (("time", 5), ("time", 10), ("time", 21), ("ma20", 0), ("ma50", 0)):
            for rg in (0, 1):
                for S in (5, 10): b = f"{ev} {ex}{H or ''} reg{rg} S{S}"; base[b] = sim(M & has, noise, H, S, ex, reg=bull if rg else None)
                for at in ("a3", "a28", "yoy28", "mix"):
                    for th in (.6, .8):
                        for S in (5, 10):
                            n = f"{ev} {ex}{H or ''} reg{rg} S{S} {at}>{th}"; out[n] = sim(M & (A[at] > th), A[at], H, S, ex, reg=bull if rg else None); log("idx_break_att", n, out[n], 245)
        kk = [n for n in out if n.startswith(ev + " ")]; print(ev, "median cagr", round(np.median([st(out[n], 245)["cagr"] for n in kk]), 1), "sr", round(np.median([st(out[n], 245)["sr"] for n in kk]), 2), "| same without attention cagr", round(np.median([st(base[n], 245)["cagr"] for n in base if n.startswith(ev + " ")]), 1), "sr", round(np.median([st(base[n], 245)["sr"] for n in base if n.startswith(ev + " ")]), 2), flush=True)
    O_ = pd.DataFrame(out); O_.to_parquet(ME / "out/idx3.parquet"); pd.DataFrame(base).to_parquet(ME / "out/idx3_base.parquet"); s = O_.apply(lambda v: st(v, 245)["sr"]); p = s.index.str.split()
    for j, nm in ((1, "exit"), (2, "regime"), (3, "slots"), (4, "attention")): print(nm, s.groupby([q[j] for q in p]).median().round(2).to_dict())
    for n in s.sort_values(ascending=False).index[:4]: show(n, O_[n], 245)
