"""Writes rules.json for coin_rank.py: the range levels measured on earlier years, and the chance of each grade. The chance shown is the LOWER of two measurements, side by side in the file:
the hand-made Flow score (facts chosen with these years in view) and the score whose facts were picked blind each January."""
import json

from ranges import _cfg, _dn, _up, days, H, np, pd, TOP

A, B = pd.read_json(H / "data/chances_flowmix.json"), pd.read_json(H / "data/chances_blind_clean.json")
ch = {}
for s in ("long", "short"):
    ch[s] = {}
    for g in "ABCDF":
        a, b = (T[(T.side == s) & (T.grade == g)].iloc[0] for T in (A, B))
        ch[s][g] = dict(beats=round(min(a.beats, b.beats)), wins=round(min(a.win, b.win)), avg_net=round(min(a.avg, b.avg), 1), avg_win=round(min(a.avg_win, b.avg_win), 1), avg_loss=round(min(a.avg_loss, b.avg_loss), 1))
        print(s, g, "hand-made: beats %.0f wins %.0f avg %+.1f | blind: beats %.0f wins %.0f avg %+.1f" % (a.beats, a.win, a.avg, b.beats, b.win, b.avg))
out = {}
for y in range(2022, 2028):
    e = (days.get_loc(pd.Timestamp(f"{y}-01-01")) if y < 2027 else len(days)) - 9
    m = (np.arange(len(days)) < e)[:, None] & TOP[200]
    q = lambda v, p: round(float(np.quantile(v[m][np.isfinite(v[m])], p)), 4)
    out[str(y)] = dict(mix=_cfg["mix"], up95=q(_up, .95), up98=q(_up, .98), dn95=q(_dn, .05), dn98=q(_dn, .02), chances=ch)
(H / "rules.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print({y: {k: v[k] for k in ("up95", "up98", "dn95", "dn98")} for y, v in out.items()})
