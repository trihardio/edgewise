"""The do-not-hold accounts and the Shared Coin Account on 25 December, rebuilt from the books they follow."""
import env, json, pandas as pd
from lemma.forwardtest import coin_ban as cb
S = env.HERE / "data/snap_0824/forward-bot"; L = lambda n: json.load(open(S / f"{n}.json")); w = lambda j: pd.Series({s: p["qty"] * p["price"] / j["equity"] for s, p in j["positions"].items()}, dtype=float)
got = json.load(open(env.ROOT / "data/cache/coin_ban/2026-12-25.json"))["removed"]
for rule, live, own in (("crypto-flow-book-v2-ban", "flow_v2", "flow_v2_ban"), ("crypto-winner-picker-ban", "ml_picker", "ml_picker_ban")):
    base = pd.read_parquet(env.HERE / f"data/w25_{live}.parquet").iloc[:, 0]; base = base[base.abs() > 1e-9]; bad = got.get(rule) or next((v for k, v in got.items() if live.split("_")[-1] in k or live in k), {})
    x = pd.concat([w(L(own)), cb.ban(base, set(bad))], axis=1, keys=["live", "again"]).fillna(0); print(own, "banned", bad, "coins", len(L(own)["positions"]), "likeness %.4f" % x.corr().iloc[0, 1], "gaps %.4f" % (x.live - x.again).abs().sum())
j = L("shared_coins"); q = pd.DataFrame({k: b["qty"] for k, b in j["books"].items()}).fillna(0); own = pd.Series({s: p["qty"] for s, p in j["positions"].items()}); px = pd.Series({k: v if isinstance(v, (int, float)) else v[0] for k, v in j["px"].items()})
gap = (q.sum(axis=1).sub(own, fill_value=0).abs() * px.reindex(q.index.union(own.index)).fillna(0)).sum(); print("shared: books' parts against its positions, dollars apart: %.2f" % gap)
F = {"crypto-flow-book-v2": "flow_v2", "crypto-flow-machine": "flow_machine", "crypto-ml-book": "ml_book", "crypto-winner-picker": "ml_picker", "crypto-miner-all": "miner_all", "crypto-big-money-lean": "big_money_lean", "crypto-unlock-jump-short": "unlock_short", "crypto-team-fund-exit": "team_fund_exit"}
for r, f in F.items():
    b = j["books"][r]; m = pd.Series({f"BINANCE:{s}.P" if ":" not in s else s: p["qty"] * b["scale"] for s, p in L(f)["positions"].items()}); p = pd.concat([m, pd.Series(b["qty"])], axis=1).fillna(0); d = ((p[0] - p[1]).abs() * px.reindex(p.index).fillna(0)).sum(); print("  ", f, "scale %.4f" % b["scale"], "dollars apart %.1f" % d, b.get("state"))
