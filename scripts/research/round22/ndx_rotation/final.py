"""The claim: 'Strongest Few'. Stress, luck, green days, pick statistics, returns file."""
from book import *
def exvol(W, n=63):
    o = np.zeros(T)
    for t in range(np.searchsorted(yr, 2013), T):
        k = np.flatnonzero(W[t] > .001)
        if len(k): x = R[t - n + 1:t + 1, k] @ W[t, k]; o[t] = x.std() * 252 ** .5
    return o
def atleast(W, m): X = np.where(W >= m, W, 0); s = X.sum(1, keepdims=True); return np.where(s > 0, X / np.maximum(s, 1e-9), 0).astype("f4")
def green(r): d = pd.Series(r, pd.to_datetime(days)); d = d["2014":]; w = (1 + d).resample("W").prod() - 1; m = (1 + d).resample("ME").prod() - 1; return f"green days {100 * (d > 0).mean():.0f}%, weeks {100 * (w > 0).mean():.0f}%, months {100 * (m > 0).mean():.0f}%, worst day {100 * d.min():.1f}% ({d.idxmin().date()}), worst month {100 * m.min():.1f}%"
def episodes(W, lo=.01):
    """one line for each stay of a name in the account: from the close it was bought to the close it was sold"""
    out = []; a = np.searchsorted(yr, 2014) - 1
    for k in range(K):
        on = W[a:, k] >= lo; 
        if not on.any(): continue
        e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
        for s, f_ in e.reshape(-1, 2): i, j = a + s + 1, min(a + f_ + 1, T - 1); out.append((str(NAME[k]), str(days[i]), str(days[j]), j - i, np.prod(1 + R[i + 1:j + 1, k]) - 1, np.prod(1 + qqq[i + 1:j + 1]) - 1, W[a + s:a + f_, k].mean(), f_ + a < T)) if j > i else None
    return pd.DataFrame(out, columns="name bought sold sessions ret qqq weight closed".split())
if __name__ == "__main__":
    r0, p = picked(); W = np.load(D / "book_D.npz")["W"]; r, to, n = trade(W); line("QQQ", qqq); line("Strongest Few", r, green(r)); print("QQQ:", green(qqq)); print("by year", years(r, 2014)); print("QQQ    ", years(qqq, 2014)); x = r[slice(*span(2014, 2026))]; Y = yr[slice(*span(2014, 2026))]
    for drop in ((2020,), (2020, 2026)): m = ~np.isin(Y, drop); print("without", drop, "a year %.1f%%" % (100 * ann(x[m])), "QQQ %.1f%%" % (100 * ann(qqq[slice(*span(2014, 2026))][m])))
    for lab, a, b in (("2014-19", 2014, 2019), ("2020-26", 2020, 2026), ("2021-25", 2021, 2025)): line(lab, r, a=a, b=b)
    for m in (.02, .03, .05): q, t2, n2 = trade(atleast(W, m)); line(f"drop places under {100 * m:.0f}%", q, f"turnover {t2:.1f}, names {n2:.1f}")
    W2 = atleast(W, .03); v = exvol(W2); G = pd.Series(np.cumsum(np.log1p(qqq))); up = (G > G.rolling(200).mean()).values
    for tg in (.25, .30, .35): s = np.clip(tg / np.maximum(v, .05), 0, 1); s = np.round(s, 1); q, t2, _ = trade(W2, scale=s); line(f"3%+ places, swings held at {100 * tg:.0f}%", q, f"turnover {t2:.1f}, share owned {s[span(2014, 2026)[0]:].mean():.2f}")
    q, t2, _ = trade(W2, scale=np.where(up, 1., .5)); line("3%+, half when QQQ<200d", q, f"turnover {t2:.1f}")
    e = episodes(W2); c = e[e.closed]; print(f"stays {len(e)}, closed {len(c)}: won {100 * (c.ret > 0).mean():.0f}%, beat QQQ {100 * (c.ret > c.qqq).mean():.0f}%, average {100 * c.ret.mean():.1f}% (QQQ {100 * c.qqq.mean():.1f}%), median {100 * c.ret.median():.1f}%, average loser {100 * c.ret[c.ret <= 0].mean():.1f}%, average winner {100 * c.ret[c.ret > 0].mean():.1f}%, sessions {c.sessions.mean():.0f}"); e.to_csv(D / "stays.csv", index=False)
    con = np.zeros(K); L = np.vstack([W2[:-1] * (R[1:] - qqq[1:, None]), np.zeros(K)])[span(2014, 2026)[0]:]; con = L.sum(0); o = np.argsort(-con); print("points over QQQ by name:", [(str(NAME[k]), round(100 * con[k])) for k in o[:10]], "...", [(str(NAME[k]), round(100 * con[k])) for k in o[-5:]], "all", round(100 * con.sum()))
    # block bootstrap of 63-session blocks: how often does the account beat QQQ held at the same swings, and how deep can a three-year stretch go
    rng = np.random.default_rng(0); q = qqq[slice(*span(2014, 2026))]; b = bil[slice(*span(2014, 2026))]; k = (x - b).std() / (q - b).std(); y = b + k * (q - b); nb = len(x) // 63; w = []; dd = []; loss = []
    for _ in range(4000): i = (rng.integers(0, len(x) - 63, nb)[:, None] + np.arange(63)).ravel(); w.append(np.log1p(x[i]).sum() > np.log1p(y[i]).sum()); j = i[:756]; eq = np.cumprod(1 + x[j]); dd.append((1 - eq / np.maximum.accumulate(eq)).max()); loss.append(eq[-1] < 1)
    dd = np.array(dd); print(f"resampled quarters: beats QQQ at the same swings (x{k:.2f}) in {100 * np.mean(w):.0f}%; three years: loses money {100 * np.mean(loss):.0f}%, falls over 40% {100 * (dd > .4).mean():.0f}%, over 50% {100 * (dd > .5).mean():.0f}%")
    pd.DataFrame({"date": days, "ret": r})[yr >= 2014].to_csv(Path(__file__).parent / "returns_strongest_few.csv", index=False); np.savez(D / "final_D.npz", W=W, W2=W2); log("final checks", 7, "smallest place, swing limits, half gate", "see report")
