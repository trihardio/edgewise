"""Which facts does the jump ranking need? Adds to data/jr.npz: price and volume only; accounts only; price and accounts (no filing history, no insiders) = what the live code of Filing Drift can already read"""
import sys; sys.argv = ["jr2", "x", "k8_x.npz"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from jr import *
z_ = dict(np.load(W / "jr.npz")); px = [ix[n] for n in ("day0", "gap", "vs", "m5", "m21", "m63", "m126", "m252", "hi52", "sd60", "trd", "lmc", "to", "lp", "pr_day0", "pr_age")]; ac = [q for q, n in enumerate(nm) if n[:2] in ("f_", "v_")]
for n, cs in (("price", px), ("accounts", ac + [ix["day0"], ix["lmc"]]), ("price_accounts", px + ac)): z_[n] = rel(np.mean([ridge(J, H, 1.01, cols=np.array(cs)) for H in (21, 42)], 0), J)
np.savez(W / "jr.npz", **z_); print(list(z_))
