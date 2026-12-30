#!/usr/bin/env python3
"""Residuals of the ACCEPTED iterate of every time step, from the solver log. usage: accept.py <case> ...
Limits: r1, r2 1e-6 (coupling, all-measure test); Robin pressure and leakage flux 1e-5. Lists every step with any of the four above its limit, and the message of the solver."""
import re, sys
K = (("FSI relative residual1 norm", "r1", 1e-6), ("FSI residual2 norm", "r2", 1e-6), ("Robin pressure residual", "rp", 1e-5), ("Robin leakage-flux residual", "rq", 1e-5))
for c in sys.argv[1:]:
    st, t = [], None
    for s in open(c+"/log.solids4Foam", errors="replace"):
        if s.startswith("Time = "):
            x = s.split()[2].rstrip(",")
            if x != t: t = x; st.append(dict(t=t, n=0, stall=""))
        elif st and s.startswith("FSI relative residual1"): st[-1]["n"] += 1; st[-1]["r1"] = float(s.split()[-1])
        elif st and "Robin FSI iterations stalled" in s: st[-1]["stall"] = "stalled"
        elif st:
            for k, n, _ in K[1:]:
                if s.startswith(k): st[-1][n] = float(s.split()[-1])
    st = [x for x in st if x["n"]]; bad = [x for x in st if any(x.get(n, 0) > l for _, n, l in K)]
    print("CASE", c.split("/verification")[0].replace("/3dTube", "").split("/")[-1], "steps", len(st), "above", len(bad), "stalled", sum(x["stall"] != "" for x in st), "| max accepted", " ".join(f"{n} {max(x.get(n, 0) for x in st):.3g}" for _, n, _ in K), "| steps above, each:", " ".join(f"{n} {sum(x.get(n, 0) > l for x in st)}" for _, n, l in K))
    for x in bad[:12]: print("    t", x["t"], "it", x["n"], " ".join(f"{n}={x[n]:.3g}" for _, n, _ in K if n in x), x["stall"])
