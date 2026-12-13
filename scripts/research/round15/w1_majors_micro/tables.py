"""Markdown tables for report.md from out/design_*.json and out/validation.json. Writes out/tables.md."""
from __future__ import annotations

import json

import lib

ENTRY = {"E1": "market", "E2": "limit", "E3": "stop"}


def f(x, d=3):
    try:
        return "nan" if x != x else (f"{x:+.{d}f}" if d == 3 else f"{x:.{d}f}")
    except TypeError:
        return str(x)


def desc(v: dict) -> str:
    side = "long" if v["side"] == 1 else "short"
    extra = []
    if v.get("vol"):
        extra.append("vol gate")
    if v.get("be"):
        extra.append(f"BE+{v['tR']:.0f}R")
    if v.get("regimes"):
        extra.append("regime " + "/".join(v["regimes"]))
    extra.append(f"z{v['z']}" + (f" k{v['k']}" if v["fam"] == "F1" else ""))
    if v.get("S_atr", 0.75) != 0.75:
        extra.append(f"stop {v['S_atr']}ATR min {v['S_min']*100:.1f}%")
    return f"{v['fam']} {side} {ENTRY[v['entry']]} ({', '.join(extra)})"


def ctl(r: dict, k: str) -> str:
    x = r.get(f"ctrl_{k}_mean_p95")
    return f(x[1]) if x else "not run"


def design_rows(res: list[dict]) -> list[str]:
    rows = ["| ID | Version | Signals | Trades | Fill | Win | BE win | Mean R 1x | Mean R 2x | PF | Boot 5th | Net %/tr "
            "| Trades/yr | Ctrl a p95 | Ctrl b p95 | BTC R | ETH R | Bull | Mixed | Bear | Fast bear | Design pass |",
            "|" + "---|" * 22]
    for r in res:
        v, s1, s2 = r["v"], r["s1"], r["s2"]
        if not s1.get("n"):
            rows.append(f"| {v['id']} | {desc(v)} | 0 | 0 |" + " |" * 19)
            continue
        reg = r["cells"]["regime"]
        fb = r["cells"]["fast"]
        cell = lambda d, k: f"{d[k]['meanR']:+.2f} ({d[k]['n']})" if k in d else "-"
        fail = [k for k, x in r["check"].items() if k != "PASS" and not x
                and not (k.startswith("beats_ctrl") and not r.get("ctrl_a_mean_p95"))]
        rows.append(f"| {v['id']} | {desc(v)} | {s1['signals']} | {s1['n']} | {s1['fill']:.2f} | {s1['win']:.2f} | "
                    f"{s1['be_win']:.2f} | {f(s1['meanR'])} | {f(s2['meanR'])} | {s1['pf']:.2f} | {f(s1['boot5'])} | "
                    f"{s1['net_pct']:+.3f} | {s1['per_year']:.0f} | {ctl(r, 'a')} | {ctl(r, 'b')} | {f(s1['by_sym'].get('BTC', float('nan')))} | "
                    f"{f(s1['by_sym'].get('ETH', float('nan')))} | {cell(reg, 'bull')} | {cell(reg, 'mixed')} | "
                    f"{cell(reg, 'bear')} | {cell(fb, '1.0')} | {'PASS' if r['check']['PASS'] else 'fail: ' + ', '.join(fail)} |")
    return rows


if __name__ == "__main__":
    out = []
    for name in ("round1", "round2a", "round2b"):
        p = lib.OUT / f"design_{name}.json"
        if p.exists():
            out += [f"\n### Design, {name}\n"] + design_rows(json.loads(p.read_text()))
    (lib.OUT / "tables.md").write_text("\n".join(out) + "\n")
    print("rows", len(out))
