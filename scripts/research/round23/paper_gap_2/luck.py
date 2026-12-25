"""Is each coin account's result inside its tested spread? Its result so far without the one-off cost of opening, against every tested window of the same length.
Then the group: how often would this many tested books be down together?  SNAP=<folder name> luck.py"""
import env, sys
import numpy as np, pandas as pd
import accounts as ac
R = {k: r for k, r in ac.load().items()}
def windows(r, days):
    """Results of every window of `days` days (a part of a day counts by the square root of its length)."""
    n, part = int(days), days - int(days); v = np.log1p(r.asfreq("D").fillna(0).to_numpy()); c = np.r_[0, v.cumsum()]
    full = c[n:] - c[:-n] if n else np.zeros(len(c)); m = min(len(full), len(v) - n + 1) - 1
    return np.expm1(full[:m] + (v[n:n + m] * np.sqrt(part) if part > 1e-6 else 0))
def rows(names=None):
    out = []
    for k, (file, _, plan) in ac.A.items():
        if not k.startswith(("crypto", "watched")): continue
        L = env.ledger(file); ds = [d for d in L.get("days") or [] if isinstance(d, dict) and "cost" in d]
        first = next((i for i, d in enumerate(ds) if d.get("gross")), None)
        if first is None: continue
        a, b, eq0 = ds[first]["t"], max(L["last"] or 0, ds[-1]["t"]), (L.get("balance0") or 1e5)
        lots = [x["opened"] for x in (L.get("shorts") or []) + (L.get("lots") or []) if isinstance(x, dict) and x.get("opened")]
        event = "loop" in L or "daily" in L or "hour" in L or "next_look" in L          # these rewrite the day's row at every look
        if event and lots: a = min([*lots, *(d["t"] for d in ds[:0])]); a = min(a, L["since"] + 0 * a) if L.get("trades") else a
        opened = 0. if event else ds[first]["cost"] / 1e3
        days = (b - a) / 86400
        if days < .15: continue
        pnl = 100 * (L["equity"] / eq0 - 1); r = R[k]; w = 100 * windows(r[r.index >= "2022"], days); x = pnl + opened
        live = np.abs(w) > 1e-9; w = w[live] if live.mean() < .9 else w                # an event book is compared with windows in which it held something
        out.append(dict(book=file, days=days, pnl=pnl, opened=-opened, moved=x, sd=w.std(), pct=100 * (w < x).mean(), worst=np.quantile(w, .05), n=len(w)))
    return pd.DataFrame(out).sort_values("pnl")
if __name__ == "__main__":
    t = rows(); print(t.round(2).to_csv(sep=" ", index=False))
    names = [k for k, v in ac.A.items() if v[0] in set(t.book)]; print("sum of results $%.0f, one-off opening cost $%.0f" % (1e3 * t.pnl.sum(), 1e3 * t.opened.sum()))
    W = pd.DataFrame({k: R[k].asfreq("D").fillna(0) for k in names}).loc["2024":"2026-11-30"].dropna(axis=1, thresh=300)
    n = 2; roll = np.expm1(np.log1p(W).rolling(n).sum()).dropna(how="all").iloc[::1]; roll = roll.where(roll.abs() > 1e-7)      # a book without a position is not counted
    down, k = (roll < 0).sum(axis=1) / roll.notna().sum(axis=1), ac.A
    got = (t.moved < 0).mean(); print(f"books {len(t)}, down without the opening cost {(t.moved<0).sum()}, with it {(t.pnl<0).sum()}; tested {n}-day windows with at least that share of the holding books down: {100*(down>=got).mean():.1f}% (median {100*down.median():.0f}%, most {100*down.max():.0f}%)")
    z = (t.moved / t.sd).mean(); Z = (roll / roll.std()).mean(axis=1); print(f"mean result in units of each book's own swing {z:.2f}; tested windows: sd {Z.std():.2f}, share as bad or worse {100*(Z<=z).mean():.0f}%")
    eq = roll.mean(axis=1) * 100; me = t.moved.mean(); print(f"mean result {me:.2f}% ; tested mean of all books in {n} days: sd {eq.std():.2f}, share worse {100*(eq<me).mean():.0f}%")
    C = W.corr(); u = C.to_numpy()[np.triu_indices(len(C), 1)]; ev = np.linalg.eigvalsh(C.fillna(0))[::-1]
    print(f"daily correlation of the tested books: mean {np.nanmean(u):.2f}, median {np.nanmedian(u):.2f}; first factor {100*ev[0]/len(C):.0f}% of the swings; independent bets {len(C)**2/np.sum(ev**2):.1f} of {len(C)}")
