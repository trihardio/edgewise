"""Listing Decay Short with exits shaped for hit rate. Design years only (before 2024-07-01), bars sealed."""
import json, os
os.environ["SEAL"] = "1"; os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import passrun  # noqa: E402

V = {f"full T{t}": {"target_r": t, "part_pct": 0.0, "part_r": 9.0, "be_r": 99.0} for t in (0.5, 0.75, 1.0, 1.5)}
V |= {f"half {p} rest 2, BE {b}": {"part_r": p, "be_r": b} for p, b in ((0.5, 0.5), (0.75, 0.75), (0.5, 1.0), (1.0, 1.0))}
if __name__ == "__main__":
    for nm, p in V.items():
        t = passrun.run_spec("x2", {"name": nm, "p": p}, "design")
        o = []
        for sl in ("choose", "check"):
            a = passrun.score_slice("x2", t, sl)
            o.append(f"{sl}: win {a['win']*100:.0f}% (needs {a['be_win']*100:.0f}%) {a['meanR']:+.3f}R n{a['n']} {a['ret_yr']:+.1f}%/yr dd {a['dd']:.1f}")
        print(f"{nm:24}", " | ".join(o), flush=True)
