"""Print summary.json and demo_account.json as compact tables (writes report.txt next to them)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
from common import OUT

S = json.loads((OUT / "summary.json").read_text())
D = json.loads((OUT / "demo_account.json").read_text()) if (OUT / "demo_account.json").exists() else {}
out = []
p = out.append
for key, r in S.items():
    kind, side, uni = key.split("|")
    p(f"\n=== {kind} {side} | universe: {uni} | {r['sample']} | {r['span_years']} yrs ===")
    p(f"{'arm':20}{'plans':>8}{'fills':>8}{'fill%':>6}{'R/plan':>8}{'t':>6}{'R/fill':>8}{'win%':>6}{'BE%':>6}{'net%/fill':>10}{'fills/yr':>9}{'fee R':>7}{'fund R':>7}")
    for a in ("limit_hold", "limit_prot", "market_hold", "market_prot", "limit_hold_1dbars", "limit_prot_1dbars"):
        if a in r:
            s = r[a]
            p(f"{a:20}{s['plans']:>8}{s['fills']:>8}{s['fill%']:>6}{s['R/plan']:>8.3f}{s['t']:>6.2f}{s['R/fill']:>8.3f}{s['win%']:>6}{s['BE win%']:>6}{s['net%/fill']:>10.3f}{s['fills/yr']:>9.0f}{s['fees R/fill']:>7.3f}{s['funding R/fill']:>7.3f}")
    p(f"prot - hold {r['prot_minus_hold']}   limit - market (hold) {r['limit_minus_market_hold']}   limit - market (prot) {r['limit_minus_market_prot']}")
    p(f"{'year':9}{'plans':>8}{'fill%':>6}{'hold R/plan':>12}{'t':>6}{'prot R/plan':>12}{'t':>6}{'prot-hold':>10}{'t':>6}")
    for y, v in r["by_year"].items():
        h, q, d = v["hold"], v["prot"], v["prot_minus_hold"]
        p(f"{y:9}{h['plans']:>8}{h['fill%']:>6}{h['R/plan']:>12.3f}{h['t']:>6.2f}{q['R/plan']:>12.3f}{q['t']:>6.2f}{d['diff']:>10.3f}{d['t']:>6.2f}")
    for g, v in (r.get("control2") or {}).items():
        for st, c in v.items():
            if c:
                p(f"control 2 ({g}, {st}): {c['plans']} plans, real {c['real R/plan']:+.3f}, random-limit {c['ctrl R/plan']:+.3f} (sd over 200 draws {c['ctrl sd over draws']}), "
                  f"fill {c['real fill%']}% vs {c['ctrl fill%']}%, R/fill {c['real R/fill']:+.3f} vs {c['ctrl R/fill']:+.3f}, diff {c['real-ctrl']:+.4f} t {c['t']}, draws>=real {c['draws >= real']}/{c['of']}")
if D:
    p("\n=== demo account (100,000 USDT, config/risk.yaml) ===")
    for k, v in D.items():
        p(f"{k:38} final {v['final']:>10.0f} ret {v['return%']:>8}% CAGR {v['CAGR%']:>7}% maxDD {v['maxDD%']:>6}% trades/yr {v['trades/yr']:>6.0f} R/trade {v['R/trade']:+.3f} win {v['win%']}% halts {v['halts']} blocked {v['blocked']}")
(OUT / "report.txt").write_text("\n".join(out))
print("\n".join(out))
