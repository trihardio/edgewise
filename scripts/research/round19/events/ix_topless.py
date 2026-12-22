from idx_chain import *
for lab, P_, H_ in (("2025 pick", (.05, True, 90, .25), (.08, 60)), ("60-session, gated", (.05, True, 60, .25), (.08, 60))):
    ev = events(P=P_, H=(*H_, False)); r, t, e = book(ev, 20, start="2024-01-02"); s = t.sort_values("ret"); print(lab, ix.stat(r), "P trades", (t.k == "P").sum())
    for k in (3, 5, 10):
        top = {c + str(d)[:10] for c, d in zip(s.tail(k).code, s.tail(k)["in"])}; bad = np.array([names[q.j] + str(D[int(q.i)])[:10] in top for q in ev.itertuples()]); r2, _, _ = book(ev[~bad], 20, start="2024-01-02"); print("  without best", k, bad.sum(), ix.stat(r2))
