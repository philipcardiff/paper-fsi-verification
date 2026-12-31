import sys; sys.path.insert(0,"../hronturek_gmsh_v2_runs/analysis"); sys.dont_write_bytecode=True
import ht_coupled_analysis as h, numpy as np
from pathlib import Path
c=h.history(Path("checks/fsi3_L1_from4_same")); x=h.history(Path("checks/fsi3_L1_from4_half"))
cr=lambda a:h.crossings(a["t"][(a["t"]>4)&(a["t"]<=6)],a["uy"][(a["t"]>4)&(a["t"]<=6)])
C,X=cr(c),cr(x); print("FSI3 L1 from t = 4 s, half step minus control, per u_y period\nperiod starts (s)",np.round(C,4)); print("time shift (1e-6 s)",np.round((X-C)*1e6,2))
for q in("ux","uy","drag","lift"):
    t=lambda a:a["t"] if q[0]=="u" else a["tf"]
    a=h.period_stats(t(c),c[q],C); b=h.period_stats(t(x),x[q],X); print(q,"amplitude difference (%)",np.round(100*(b[:,1]/a[:,1]-1),4))
