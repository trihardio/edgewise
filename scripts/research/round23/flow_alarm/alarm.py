"""The alarm, ready to port: one number a day from an account's daily returns and its planned swings (swings_pct_a_year in ../paper_gap_2/pass_drop.csv)."""
SWINGS = 1.25


def alarm(ret_pct, swings_pct_a_year):
    """ret_pct: daily returns in percent, oldest first. The state holds for the next day."""
    line, total, top, held = SWINGS * swings_pct_a_year, 0.0, 0.0, True
    for r in ret_pct:
        total += r
        top = max(top, total)
        under = top - total
        held = under <= line if held else under < line / 2
    return {"state": "held" if held else "stopped", "under_top_pct": round(top - total, 1), "line_pct": round(line, 1), "back_at_pct": round(line / 2, 1)}


if __name__ == "__main__":
    assert alarm([], 16)["state"] == "held"
    assert alarm([10, -20], 16)["state"] == "held" and alarm([10, -20.1], 16)["state"] == "stopped"          # line 20
    assert alarm([10, -21, 10], 16)["state"] == "stopped" and alarm([10, -21, 11.5], 16)["state"] == "held"          # back under 10
    print("ok")
