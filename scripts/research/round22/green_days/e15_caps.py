"""Without carry, and with less money allowed in one book: monthly decisions again, then the green shares, the account without Filing Drift, and December."""
from stag import *
import lib
rows = {}; A, B_ = ("erc", "minvar", "half", "money"), ("half", "money")
def decide(k, book, nc):
    p = H / f"data/monthly_{k}_{int(100*book)}{'_nc' if nc else ''}.pkl"
    if not p.exists():
        g, cap = RULE[k]; out = {}; bad = CARRY if nc else set(); hp, re = [n for n in HP if n not in bad], [n for n in REAL if n not in bad]
        for d in pd.date_range("2021-01-01", "2027-01-01", freq="MS"):
            Z = R2.loc[:d - pd.Timedelta(days=1)]; o = {}
            for pn, pl in (("hedged", hp), ("all", re)):
                for t in T:
                    ns, ex, _ = menu(Z, 2100, pl, t)
                    for h in A:
                        try: o[pn, t, h] = weights(Z, 2100, ns, ex, h, g, cap, book).to_dict() if ns else {}
                        except ValueError: o[pn, t, h] = {}
            out[d] = o
        pickle.dump(out, open(p, "wb"))
    return pickle.load(open(p, "rb"))
if __name__ == "__main__":
    for k in ("calm", "rich"):
        g = RULE[k][0]
        for book, nc in ((.35, True), (.2, True), (.12, True), (.08, True), (.12, False)):
            raw = decide(k, book, nc)
            for pn, pools in (("hedged", ("hedged",)), ("all + hedged", ("hedged", "all"))):
                for hn, hows in (("calm ways", ("erc", "minvar")), ("all ways", A), ("dollars", B_)):
                    S = units(k, pools, hows, raw=raw); x = run(R2, S, g); s = green(x, True); Z = R2.copy(); Z[["fast", "fasth", "filing"]] = 0; q = green(run(Z, S, g)); w = S.loc["2027-01-01"]; w = w[w > 0]; a = shape(w, g); m = w * money(w.index, g); de = R1.loc["2026-12-01":"2026-12-20", S.columns].fillna(0) @ S.loc["2026-12-01"]
                    rows[f"{k} {pn}, {hn}, {100*book:.0f}%{' no carry' if nc else ''}"] = {c: s[c] for c in ("yr", "sr", "dd", "day", "week", "month", "wd", "wm", "rm", "years")} | {"yr1": green(run(R1, S, g))["yr"], "noFD_sr": q["sr"], "noFD_yr": q["yr"], "money": 100 * m.sum(), "top": 100 * m.max(), "n": int((m > .002).sum()), "crash": a["crash"], "dec1x": 100 * de.sum()}
    t = pd.DataFrame(rows).T; t.to_csv(H / "data/e15.csv"); print(t.map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string())
