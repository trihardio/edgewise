"""The app's own signals for each daily IDX rule file on every stock of the panel. sig.py <stem> ... ; writes data/sig_<stem>.npz."""
import sys
import time

from base import *  # noqa: F403

m = panel(); patch(m); T = Table(m)
print("names", len(T.k), "days", len(T.days), T.days[0].date(), T.days[-1].date(), flush=True)
for stem in sys.argv[1:]:
    t0, sp, n = time.time(), spec_of(stem), m["C"].shape
    ent, xl, sd = np.zeros(n, bool), np.zeros(n, bool), np.full(n, np.nan, "float32")
    for j in T.k:
        df, k = bars(m, j)
        try:
            s = build_signals(sp, df)
        except Exception as e:  # noqa: BLE001
            print("  failed", T.cols[j], len(k), repr(e)[:100]); continue
        ent[k, j], xl[k, j], sd[k, j] = s["long_entry"].to_numpy(bool), np.asarray(s["exit_long"], bool), s["stop_dist"].to_numpy(float)
    np.savez_compressed(DATA / f"sig_{stem}.npz", ent=ent, xl=xl, sd=sd)
    print(stem, "signals", int(ent.sum()), "liquid", int((ent & m["liq"].to_numpy()).sum()), round(time.time() - t0), "s", flush=True)
