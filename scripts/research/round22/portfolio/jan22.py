"""Step 5: books picked each January from earlier years only: the old pool against the pool with this round's changes, and with the `later` books. Then random menus of the same shape."""
from mix22 import *
R, R2, T, D = data()
no = {"flow1", "listing1", "kick", "prize", "etf", "drain", "paper", "phys", "macro", "tcarry", "volopt", "wcoin", "widx", "wus", "six", "btc4", "slowidr", "slowusd", "calmnot", "reportv", "myq", "hkq", "sgq", "grain", "farm", "twmain", "twtpex", "twpub", "leaders", "pyramid", "nrank", "state", "rescue", "lean_hist"}
new = {"lean_all", "lean_two", "vote_new", "vote_new1", "three_new", "venue_new", "crash_new", FN, "wsnap_new"}; same = {"lean_old", "vote_old", "three_old0", FO, "venue_old", "crash_old", "leanokx2", "leaders_r", "pyramid_r", "nrank_r", "state_r", "rescue_r", "nine_r", "ninelist_r"}; dup = {"leanc", "lean", "leanokx", "vote", "voteplus", "nthree", "filing", "fast", "fasth", "venue", "crashnet", "idx9", "flow2", "fast_x", "fresh_x", "fast_d", "fresh_d", "freshplain_d"} - {FO, FN}
base = [n for n in OLD if n in T.index and n not in no | dup] + ["flowc"]; OLDP = base + sorted(same); NEWP = base + sorted((same - {"lean_old", "vote_old", "three_old0", FO, "venue_old", "crash_old", "leanokx2"}) | new); LATE = NEWP + [n for n in NAMES if WHEN[n] == "later" and n not in ("oap", "ovn", "scare", "notice", "china")]


def pick(y, k, pool, by):
    """best past return over cash per unit of risk (or best past return), shrunk by T/(T+2), one of a family, no twin of 0.7, k a place"""
    h = R.loc[:f"{y-1}-12-31", pool]; h = h.loc[:, h.notna().sum() >= 364]; Y = h.rolling(5).sum(); v = np.maximum(Y.std() * 73 ** .5, FLOOR); yrs = h.notna().sum() / 365; e = (h.mean() * 365 - CASH) * yrs / (yrs + 2); q = (e / v if by == "sharpe" else e).sort_values(ascending=False); C = Y.corr(min_periods=200); out = []
    for b in q.index[q > 0]:
        if sum(PL[b] == PL[o] for o in out) < k and all(not C.loc[b, o] >= .7 for o in out) and not any(b in F and set(out) & F for F in FAMILY): out.append(b)
    return out


if __name__ == "__main__":
    rows = []
    for k in (2, 3):
        for by in ("sharpe", "ret"):
            for nm, pool in (("old forms", OLDP), ("with this round's changes", NEWP), ("and the later books", LATE)):
                menu = {y: pick(y, k, pool, by) for y in range(2022, 2028)}
                for acc, (cap, fc, fu) in dict(steady=(C35, 1., 1.), aggressive=(C40, 2., 1.)).items(): x = chain(R, menu, cap, fc, fu); s = summ(x); rows.append(dict(k=k, by=by, pool=nm, account=acc, yr=s["yr"], sr=s["sr"], dd=s["dd"], wm=s["wm"], x2=summ(chain(R2, menu, cap, fc, fu))["yr"], years=s["years"], menu2027=" ".join(menu[2027])))
    q = pd.DataFrame(rows); q.to_csv(P / "rolling_menus.csv", index=False); print(q.drop(columns=["menu2027"]).to_string(index=False)); print(q[q.account == "steady"][["k", "by", "pool", "menu2027"]].to_string(index=False)); print(q.groupby(["account", "pool"])[["yr", "sr", "dd", "x2"]].mean().round(2).to_string())
    rng = np.random.default_rng(22); mine = summ(chain(R, N6, C40, 2.))
    for nm, pool in (("now", NEWP), ("with later", LATE)):
        H = {p: [n for n in pool if PL[n] == p] for p in PLACES}; z = [summ(chain(R, [str(a) for p in PLACES for a in rng.choice(H[p], 2, replace=False)], C40, 2.)) for _ in range(150)]
        print(f"150 random menus ({nm}), aggressive size: median {np.median([a['yr'] for a in z]):.0f}% a year, Sharpe {np.median([a['sr'] for a in z]):.2f}, fall {np.median([a['dd'] for a in z]):.0f}; the changed six beat {100*np.mean([a['yr'] < mine['yr'] for a in z]):.0f}% on return, {100*np.mean([a['sr'] < mine['sr'] for a in z]):.0f}% on Sharpe")
