"""Statement 7: 'this account will be up n days from now'. How sure can a set of books be, and after how long?
Account: the green_days panel (62 reviewed books of rounds 14 to 21, in dollars), equal risk, weights made each January from earlier days only, 2x costs. Books were chosen with
hindsight, so every answer is shown for the return as tested and for half and a quarter of it (the same swings).
Two counts: what happened from every start day, and 20,000 futures made of 20-day blocks. Beside it the plain formula: sure = normal(Sharpe x root of years)."""
from core import *
from scipy.stats import norm

G = RS / "round22/green_days"

if __name__ == "__main__":
    r = pd.read_parquet(G / "data/R2.parquet").astype(float)
    pl = pd.read_csv(G / "data/books.csv", index_col=0).place
    bad = {"insider", "mlbook", "lockup", "twpub", "twmain", "twtpex", "grain", "farm", "phys", "volopt", "asone", "calmnot", "crashnet", "cascade"}   # as ruled out by lab green_days
    r = r[[c for c in r if c not in bad]]
    out = []
    for y in range(2022, 2027):
        h = r[(r.index < f"{y}-01-01") & (r.index >= f"{y - 4}-01-01")]
        ok = h.columns[(h.notna().sum() > 400) & (h.std() > 0)]
        v = h[ok].std() * 365 ** .5
        w = 1 / v.clip(lower=.03)
        w = w / w.sum()
        z = r.loc[f"{y}", ok].fillna(0) @ w
        out.append(z)
    p = pd.concat(out)
    p = p[p.index <= "2026-12-20"]
    p.rename("ret").rename_axis("date").to_csv(DATA / "s7_account.csv")
    sh = p.mean() / p.std() * 365 ** .5
    print(f"books {r.shape[1]}, account 2022 to {p.index[-1].date()}: {100 * ((1 + p).prod() ** (365 / len(p)) - 1):.1f}% a year, swings {100 * p.std() * 365 ** .5:.1f}%, Sharpe {sh:.2f}, worst fall {100 * ((1 + p).cumprod() / (1 + p).cumprod().cummax() - 1).min():.1f}%")
    rng = np.random.default_rng(1)
    H_ = (1, 7, 30, 91, 182, 365, 730)
    R = []
    for cut in (1., .5, .25, 0.):
        q = (p - p.mean() * (1 - cut)).to_numpy()
        S = q.mean() / q.std() * 365 ** .5
        n = len(q)
        row = dict(kept=f"{int(100 * cut)}%", sharpe=S, a_year=100 * ((1 + q).prod() ** (365 / n) - 1))
        for h in H_:
            cs = np.r_[0, np.cumsum(np.log1p(q))]
            real = (cs[h:] - cs[:-h] > 0).mean() if h < n else np.nan
            k = int(np.ceil(h / 20))
            st = rng.integers(0, n - 20, (20000, k))
            b = np.log1p(q)[(st[:, :, None] + np.arange(20)).reshape(20000, -1)[:, :h]].sum(1)
            row[f"{h}d"] = f"{100 * real:.0f}/{100 * (b > 0).mean():.0f}/{100 * norm.cdf(S * np.sqrt(h / 365)):.0f}"
        R.append(row)
    print("share of starts that ended up: happened / made of blocks / formula")
    table(R)
    print("\nyears a book must run to be up with 80, 90, 95, 99% (formula), by Sharpe")
    table([dict(sharpe=s, **{f"{int(100 * c)}%": (norm.ppf(c) / s) ** 2 for c in LEVELS}) for s in (.5, 1, 1.5, 2, 3)])
    print("\nproof a claim needs: blocks without one miss (or with one) before the lower bound (90% sure) passes the claim")
    rows = []
    for c in LEVELS:
        n0 = next(n for n in range(1, 5000) if 1 - beta.ppf(.9, 1, n) >= c)
        n1 = next(n for n in range(2, 9000) if 1 - beta.ppf(.9, 2, n - 1) >= c)
        rows.append(dict(claim=int(100 * c), no_miss=n0, one_miss=n1, years_weekly=n0 / 52, years_monthly=n0 / 12, years_quarterly=n0 / 4))
    table(rows)
