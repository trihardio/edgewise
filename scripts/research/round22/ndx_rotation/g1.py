"""First families: fixed composites, 10 names, monthly, equal weight, five start days; and what the weighting does."""
from sim import *
MOM = ["sr252", "rm126", "r126_21", "hi252"]; QUAL = ["f_cfoa", "f_fcfa", "f_cbop", "f_qdgm"]; EARN = ["ear2", "f_qdni", "f_qdom", "f_sue"]; GRO = ["f_qsg", "f_r40", "f_sug"]; TEXT = ["r252_21", "hi252", "f_sue", "ear", "f_gpa", "f_qsg", "-iss12", "-f_acc", "i_net"]
show("QQQ", qqq); show("SPY", spy); rng = np.random.default_rng(0); off = range(0, 21, 4)
fam = dict(ew_all=None, random=None, r252_21=["r252_21"], textbook=TEXT, mom=MOM, qual=QUAL, earn=EARN, grow=GRO, mom_qual=MOM + QUAL, mom_qual_earn=MOM + QUAL + EARN, all5=MOM + QUAL + EARN + GRO, size=["lmc"], mq_size=MOM + QUAL + ["lmc"] * 4)
for nm, ks in fam.items():
    S = np.zeros((T, K)) if nm == "ew_all" else rng.random((T, K)) if nm == "random" else comp(ks); N = 200 if nm == "ew_all" else 10
    for a, b in ((2011, 2018), (2019, 2026)): show(f"{nm} {a}", X := run(S, N, 21, keep=N if nm in ("ew_all", "random") else 20, offs=off, start=2011), a=a, b=b)
for how in ("eq", "iv", "scap", "cap"):
    for nm in ("mom_qual_earn", "mom_qual"): show(f"{nm} {how}", run(comp(fam[nm]), 10, 21, keep=20, offs=off, how=how)); print("   turnover a year", round(run.turn, 1))
log("g1 fixed composites", 19, "12 score families and 3 more weightings, 10 names, monthly, keep to rank 20", "see NOTES")
