"""Every daily IDX file with a market gate, a strength floor and exits that let winners run; everything here can be written in the rule language.
idx_grid.py <stem> ... ; writes data/grid_<stem>.npz (daily returns from 2010, one column a version). Same-day ties: strongest first."""
import itertools
import time

from base import *  # noqa: F403

GATES = ["none", "bull", "notbear", "br40", "br50", "bull+br50"]
EXITS = ["file", "file, no time limit", "trail 2.5 or ma100, stop 5", "trail 3.5 or ma100, stop 4", "trail 5 or ma200, stop 5", "ma50, stop 4"]
STRONG = [None, 1.0, 1.5]                                        # roc(close, 252) / hist_vol(close, 250, 242)


def prepare(m):
    z = exit_lines(m); C = m["C"].to_numpy("float32"); bad = np.errstate(invalid="ignore")
    with bad:
        g = {"none": np.ones(len(C), bool), "bull": (m["reg"] > 0).to_numpy(), "notbear": (m["reg"] >= 0).to_numpy(), "br40": (m["br"].above50 > .4).to_numpy(), "br50": (m["br"].above50 > .5).to_numpy()}
        g["bull+br50"] = g["bull"] & g["br50"]
        ln = lambda k, ma: (C < z["h22"] - k * z["a22"]) | (C < z[ma])
        X = {EXITS[2]: (ln(2.5, "ma100"), 5), EXITS[3]: (ln(3.5, "ma100"), 4), EXITS[4]: (ln(5, "ma200"), 5), EXITS[5]: (C < z["ma50"], 4)}
        S = z["mom"] / (z["vol"] * np.sqrt(242))
    return g, X, z["a14"], S


if __name__ == "__main__":
    m = panel(); T = Table(m); g, X, a14, S = prepare(m); names = list(itertools.product(GATES, EXITS, STRONG))
    for stem in sys.argv[1:]:
        t0 = time.time(); z = np.load(DATA / f"sig_{stem}.npz"); sig = {k: z[k] for k in z.files}; man0 = manage_of(spec_of(stem)); out = []
        plain = dict(man0, tstop=None, soft=None, be=None, parts=[], locks=[], trail=None)
        for gn, ex, st in names:
            gate = g[gn][:, None] & (S > st) if st else g[gn]
            if ex == EXITS[0]: t = trades(T, sig, man0, gate, every=True)
            elif ex == EXITS[1]: t = trades(T, sig, dict(man0, tstop=None, soft=None), gate, every=True)
            else: t = trades(T, sig, plain, gate, xl=X[ex][0], sd=X[ex][1] * a14, every=True)
            out.append(row(T, t, order=S))
        np.savez_compressed(DATA / f"grid_{stem}.npz", r=np.array([o[0] for o in out]).T, n=[o[1] for o in out], win=[o[2] for o in out], R=[o[3] for o in out], avg=[o[4] for o in out],
                            names=np.array([" | ".join(map(str, n)) for n in names]))
        print(stem, len(names), "versions", round(time.time() - t0), "s", flush=True)
