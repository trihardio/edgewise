import env, pandas as pd
t = pd.read_csv(env.HERE / "pass_drop.csv"); print(t.groupby("judged_with")[["planned_passes_pct", "years_alone_to_know"]].median().round(1).to_csv(sep="|"))
print("paper alone says almost nothing (planned passes under 5 points more often than luck):", (t.planned_passes_pct - t.no_edge_passes_pct < 5).sum(), " ".join(t[t.planned_passes_pct - t.no_edge_passes_pct < 5].account))
print("tested years to know under 40:", (t.years_alone_to_know < 40).sum()); print(t[["ends_31mar27", "keeps_31mar27", "ends_31dec27", "keeps_31dec27", "no_edge_passes_pct", "planned_passes_pct", "years_alone_to_know", "that_fall_ends_a_sound_book_pct"]].describe().round(1).to_csv(sep="|"))
print("expected passes: none has an edge %.1f, all as planned %.1f" % (t.no_edge_passes_pct.sum() / 100, t.planned_passes_pct.sum() / 100))
