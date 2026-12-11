"""DIAGNOSTIC ONLY (not part of the verdict): the 8 frozen specs with every bar-count window rescaled by 6/7 so it spans the same
number of SESSIONS on the replay window's 6-bar day as it does on the 7-bar day the rules were tuned on. Writes scaled_specs/."""
import ast
import copy
import sys
import yaml
import w1_common as w

CALL_ARGS = {"roc": [1], "ema": [1], "sma": [1], "efficiency": [1], "pct_rank": [1], "prev": [1], "bb_upper": [1],
             "atr": [0], "adx": [0], "rvol": [0], "squeeze": [0], "rsi": [1]}


def sc(n: int) -> int:
    return max(2, round(n * 6 / 7))


class T(ast.NodeTransformer):
    def visit_Call(self, node):
        self.generic_visit(node)
        name = getattr(node.func, "id", None)
        for pos in CALL_ARGS.get(name, []):
            if pos < len(node.args) and isinstance(node.args[pos], ast.Constant) and isinstance(node.args[pos].value, int) \
                    and node.args[pos].value >= 7:
                node.args[pos] = ast.Constant(sc(node.args[pos].value))
        return node

    def visit_BinOp(self, node):
        self.generic_visit(node)
        if isinstance(node.op, ast.Mult) and isinstance(node.right, ast.Constant) and node.right.value == 7 \
                and isinstance(node.left, ast.Call) and getattr(node.left.func, "id", "") == "sma":
            node.right = ast.Constant(6)  # the daily value = 7 bars x average bar value
        return node


def tx(e):
    return ast.unparse(T().visit(ast.parse(str(e), mode="eval"))) if isinstance(e, str) else e


out = w.HERE / "scaled_specs"
out.mkdir(exist_ok=True)
for s in w.STRATS:
    raw = yaml.safe_load((w.ROOT / "strategies" / f"idx-intraday-{s}-v3.yaml").read_text())
    r = copy.deepcopy(raw)
    r["indicators"] = {k: tx(v) for k, v in r["indicators"].items()}
    r["long"]["rules"] = [tx(x) for x in r["long"]["rules"]]
    for c in r["long"]["confluences"]["items"]:
        c["when"] = tx(c["when"])
    r["exit"]["exit_when"] = tx(r["exit"].get("exit_when"))
    if r["exit"]["stop"].get("type") == "atr":
        r["exit"]["stop"]["length"] = sc(r["exit"]["stop"]["length"])
    (out / f"idx-intraday-{s}-v3.yaml").write_text(yaml.safe_dump(r, sort_keys=False))
    print(s, r["long"]["rules"][-1], "|", r["exit"].get("exit_when"), "| stop", r["exit"]["stop"]["length"])
