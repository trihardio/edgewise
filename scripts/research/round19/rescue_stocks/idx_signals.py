"""Signal days of every weak IDX rule (exact DSL engine, `build_signals`) on each stock of round 14's panel -> data/idx_sig.parquet (sym, day, rule)."""
import sys, time
from multiprocessing import Pool
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]
import os; OFF = os.environ.get("IDX_SRC", "")   # "_off" = the exchange's own daily files (2021-11 on, delisted stocks included)
PANEL = HERE / "data/panel_off.parquet" if OFF else ROOT / "scripts/research/round14/w1_idx_bear/cache/panel.parquet"
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts/research/round15/w5_other_existing")]
import warnings; warnings.filterwarnings("ignore")
STEMS = """idx-elliott-wave3-swing-v10 idx-elliott-wave3-swing-v11 idx-harmonic-prz-swing-v2 idx-calm-uptrend-v3 idx-calm-uptrend-v4 idx-calm-uptrend-v5
idx-turtle-breakout-sweep idx-turtle-breakout-sweep-v2 idx-near-high-squeeze-release-momentum idx-daily-prior-day-high-break idx-daily-gap-down-reversal
idx-recovery-leaders idx-52w-high-hold-v10 idx-52w-high-hold-alt-v4""".split()
def init():
    global S, build
    import common as C; from edgewise.backtest import engine; from edgewise.strategies.spec import load_spec
    C.pin_idx_regime(); S = {s: load_spec(ROOT / f"strategies/{s}.yaml") for s in STEMS}; build = engine.build_signals
def work(sym):
    d = pd.read_parquet(PANEL, filters=[("sym", "==", sym)])
    d = d[(d.high >= d.low) & (d.close > 0)]; d.index = pd.DatetimeIndex(d.day).tz_localize("Asia/Jakarta").tz_convert("UTC"); df = d[["open", "high", "low", "close", "volume"]].copy()
    df.attrs["symbol"] = sym if ":" in sym else "IDX:" + sym; out = []
    if len(df) < 60: return None
    for s, sp in S.items():
        try: m = build(sp, df)["long_entry"].to_numpy(bool)
        except Exception as e: out.append(pd.DataFrame({"sym": [sym], "day": [pd.NaT], "rule": [f"ERR {s} {str(e)[:60]}"]})); continue
        if m.any(): out.append(pd.DataFrame({"sym": sym, "day": d.day.to_numpy()[m], "rule": s}))
    return pd.concat(out) if out else None
if __name__ == "__main__":
    syms = sorted(pd.read_parquet(PANEL, columns=["sym"]).sym.unique())
    if len(sys.argv) > 1: syms = syms[:int(sys.argv[1])]
    t = time.time()
    with Pool(2, init) as p: r = [x for x in p.imap_unordered(work, syms, 8) if x is not None]
    r = pd.concat(r); e = r[r.day.isna()]; print("errors", e.rule.value_counts().head().to_dict()); r = r.dropna()
    r.to_parquet(HERE / f"data/idx_sig{OFF}{'_t' if len(sys.argv) > 1 else ''}.parquet"); print(len(syms), f"{time.time() - t:.0f}s"); print(r.groupby("rule").agg(n=("sym", "size"), first=("day", "min"), last=("day", "max")).to_string())
