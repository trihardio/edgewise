"""Books from the event scores (ev_s.parquet). A filing is acted on when its score is under the q-quantile of all scores of the 252 sessions before it; fill at the next open; IWM hedge; model borrow fee."""
from book import *
from pbook import feemat
import sys
A0 = int(np.searchsorted(days, np.datetime64("2015-01-01")))
def pick(e, col, q, side=-1, win=252):
    z = e[np.isfinite(e[col])].sort_values("k"); s = z[col].values; k = z.k.values; o = np.zeros(len(z), bool)
    for m in range(A0, T, 21):   # threshold renewed monthly from the year of scores before it
        a, b = np.searchsorted(k, m - win), np.searchsorted(k, m); c = np.searchsorted(k, m + 21)
        if b - a < 1000: continue
        o[b:c] = s[b:c] <= np.quantile(s[a:b], q) if side < 0 else s[b:c] >= np.quantile(s[a:b], 1 - q)
    return z[o]
if __name__ == "__main__":
    e = pd.read_parquet(W / "ev_s.parquet"); FE = feemat(); f = W / "evbook.npz"; Z = dict(np.load(f)) if f.exists() else {}
    for col in sys.argv[1:] or ["s_f", "s_fs"]:
        for q in (.005, .01, .02):
            p = pick(e, col, q)
            for H_ in (21, 42, 63, 126):
                for fc in ((.3, 9.) if H_ == 63 else (9.,)):
                    x = p[p.fee < fc]; S = run(wants(x.j.values, x.k.values, H_), -1, cap=.05, fee=FE, a0=A0); Z[f"{col}|{q}|{H_}|{fc}"] = S["ret"]; print(stats(S["ret"], S["t"], f"{col[2:]}|{q}|{H_}|{fc}")[0], f"| n {S['n'].mean():.0f} g {S['gross'].mean():.2f} b {25200 * S['borrow'].mean():.1f}% to {252 * S['turn'].mean():.0f}", flush=True)
    np.savez(f, **Z)
