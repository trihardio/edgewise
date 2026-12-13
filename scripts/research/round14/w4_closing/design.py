"""Step 5: DESIGN report (entries 2021-11-01..2022-06-30 only), controls, finalist selection.
Writes design.md, design.json, finalists.json and looks.json (sha256 of finalists.json). Never reads a validation row."""
import hashlib, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core, controls, stats

LO, HI = pd.Timestamp("2021-11-01"), core.DESIGN_END
MONTHS = 8.0
CELLS = [f"A_X{x}_D{d}" for x in (15, 20, 25) for d in (1, 2, 3, 4)] + [f"{e}_X{x}_D1" for e in "BC" for x in (15, 20, 25)]


def job(a):
    cell, t, entry, D = a
    return cell, controls.run(t, entry, D, LO, HI, cell)


def gates(m, c):
    g = {"n>=30": m["n"] >= 30, "days>=20": m["days"] >= 20, "meanR>0": m["meanR"] > 0, "p05>0": m["p05"] > 0,
         "pf>=1.2": m["pf"] >= 1.2, "2x>0": m["meanR2x"] > 0}
    if c:
        g["beats_a"] = m["meanR"] > c["a_p95"]
        g["beats_b"] = m["meanR"] > c["b_p95"]
    return g


if __name__ == "__main__":
    t = pd.read_parquet(core.WORK / "trades.parquet")
    t = t[t["date"] <= HI]                               # design entries only, from here on
    drops = int((t["cell"] == "DROP_corp").sum())
    t = t[t["cell"] != "DROP_corp"].copy()
    controls.load_shared()
    t["regime"] = [controls.regime_of(d) for d in t["date"]]
    t["year"] = t["date"].dt.year
    t["month"] = t["date"].dt.strftime("%Y-%m")
    strict = {c: t[(t["cell"] == c) & t["gate"]] for c in CELLS}
    allsig = {c: t[t["cell"] == c] for c in CELLS}
    met = {c: stats.metrics(strict[c], MONTHS, len(allsig[c])) for c in CELLS}
    with ProcessPoolExecutor(4, initializer=controls.load_shared) as ex:
        ctl = dict(ex.map(job, [(c, strict[c], c[0], int(c[-1])) for c in CELLS]))
    out, rows, ok = {}, [], []
    for c in CELLS:
        m, k = met[c], ctl[c]
        g = gates(m, k)
        out[c] = {"metrics": m, "controls": k, "gates": g, "all_signals_meanR": float(allsig[c]["R"].mean()), "all_signals_n": len(allsig[c]),
                  "by_month": stats.by(strict[c], "month"), "by_regime": stats.by(strict[c], "regime"), "pass": all(g.values())}
        if out[c]["pass"]:
            ok.append((m["p05"], c))
        rows.append(f"| {c} | {m['n']} ({m['fill_rate']:.0%}) | {m['days']} | {m['win']:.1%} ({m['be_win']:.1%}) | {m['meanR']:+.3f} [{m['p05']:+.3f}, {m['p95']:+.3f}] | {m['pf']:.2f} | "
                    f"{m['net_pct']:+.2f} / {m['gross_pct']:+.2f} | {m['meanR2x']:+.3f} | {m['meanR_no_best5']:+.3f} | {k['a_p95']:+.3f} / {k['b_p95']:+.3f} | {m['dd25']:.0%} | "
                    f"{'PASS' if out[c]['pass'] else 'fail: ' + ','.join(x for x, v in g.items() if not v)} |")
    fin = [c for _, c in sorted(ok, reverse=True)[:3]]
    hdr = ("| Version | Trades (fill rate) | Days | Win % (break-even %) | Mean R [p05, p95] | PF | Net % / gross % a trade | Mean R at 2x | Mean R w/o best 5% symbols | Control p95 (a / b) | DD at 0.25% risk | Design gates |\n"
           "|---|---|---|---|---|---|---|---|---|---|---|---|")
    md = f"# W4 design results (entries 2021-11-01..2022-06-30; strict set = full order fits the volume gate)\n\nDropped corporate-action rows: {drops}\n\n{hdr}\n" + "\n".join(rows) + "\n"
    (core.HERE / "design.md").write_text(md)
    json.dump(out, open(core.HERE / "design.json", "w"), indent=1, default=float)
    json.dump({"finalists": fin, "versions_tried": len(CELLS), "selected_by": "design bootstrap p05 of mean R among versions passing every design gate"}, open(core.HERE / "finalists.json", "w"), indent=1)
    sha = hashlib.sha256((core.HERE / "finalists.json").read_bytes()).hexdigest()
    json.dump({"design_look": "done", "finalists_sha256": sha, "validation_looks": 0}, open(core.HERE / "looks.json", "w"), indent=1)
    print("finalists:", fin, "| passes:", len(ok), "| drops", drops)
    for c in CELLS:
        m, k = met[c], ctl[c]
        print(f"{c:9s} n={m['n']:4d} R={m['meanR']:+.3f} p05={m['p05']:+.3f} pf={m['pf']:.2f} 2x={m['meanR2x']:+.2f} ctl={k['a_p95']:+.2f}/{k['b_p95']:+.2f} {'PASS' if out[c]['pass'] else ''}")
