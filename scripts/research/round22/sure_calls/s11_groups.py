"""One call is a coin with a dent, a group of calls is not. 'These names as a group will do worse than the index (or make money)': all names the model is surest of on one day,
equal money. Counted by day, judged by blocks as long as the call. usage: s11_groups.py <first year> <stem> ..."""
from curves import *

if __name__ == "__main__":
    first, R = int(sys.argv[1]), []
    for s in sys.argv[2:]:
        d = pd.read_parquet(DATA / f"{s}.parquet", columns=["t", "end", "p", "hit", "net", "block"])
        d["net"] = d.net.clip(-3, 3)
        months = max(1, (d.t.max() - pd.Timestamp(first, 1, 1)).days / 30.4)
        for f in (1., .2, .05, .01):
            x = d[d.t.dt.year >= first] if f == 1 else surest(d, first, f)
            if not len(x):
                continue
            one = 100 * x.hit.mean()
            g = x.groupby("t").agg(net=("net", "mean"), n=("net", "size"), block=("block", "first")).reset_index()
            g = g[g.n >= 5]
            if len(g) < 5:
                continue
            g["hit"] = (g.net > 0).astype(float)
            r = show(g, months=months)
            R.append(dict(call=s, ask=f"{100 * f:.0f}%", names=g.n.median(), one=one, **{k: r[k] for k in ("n", "hit", "low", "blocks", "worst_year", "avg", "right", "wrong", "worst")}))
    R = pd.DataFrame(R)
    R.to_csv(DATA / f"s11_{sys.argv[2]}.csv", index=False)
    print(R.to_string(index=False, float_format=lambda v: f"{v:.1f}"))
