"""How often it speaks against how often it is right. Reads the saved walk-forward scores of the other scripts (data/s*.parquet) and prints one block a statement:
every call, then the surest 50, 20, 10, 5 and 1% (cut set by earlier years' scores only), then the thresholds that asked for 80, 90, 95 and 99%.
usage: curves.py <first year> <file stem> [<file stem> ...]   -> data/curves_<first stem>.csv"""
from core import *


def surest(d, first, frac):
    out = []
    for y in range(first, 2027):
        a = d[d.end < pd.Timestamp(y, 1, 1)]
        b = d[d.t.dt.year == y]
        if len(a) >= 100 and len(b):
            out.append(b[b.p >= np.quantile(a.p, 1 - frac)])
    return pd.concat(out) if out else d.iloc[:0]


def block(d, first, name):
    b = d[d.t.dt.year >= first]
    months = max(1, (b.t.max() - b.t.min()).days / 30.4)
    R = [dict(call=name, ask="every", **show(b, months=months))]
    for f in (.5, .2, .1, .05, .01):
        R.append(dict(call=name, ask=f"surest {100 * f:.0f}%", **show(surest(d, first, f), months=months)))
    for lev in LEVELS:
        for c in (0., .9):
            R.append(dict(call=name, ask=f"{100 * lev:.0f}% {'proved' if c else 'average'}", **show(chain(d, lev, first, c), months=months)))
    return R


if __name__ == "__main__":
    first, stems, R = int(sys.argv[1]), sys.argv[2:], []
    for s in stems:
        d = pd.read_parquet(DATA / f"{s}.parquet")
        R += block(d, first, s)
    R = pd.DataFrame(R)
    R.to_csv(DATA / f"curves_{stems[0]}.csv", index=False)
    R = R[R.n > 0]
    for s, g in R.groupby("call", sort=False):
        print(s)
        print(g.drop(columns=["call", "med", "years"]).to_string(index=False, float_format=lambda v: f"{v:.1f}"))
