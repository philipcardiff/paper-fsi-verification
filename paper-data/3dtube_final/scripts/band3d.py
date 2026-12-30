"""Band period and amplitude (band.py) of the 3-D runs, with the wedge run at the same mesh and step."""
import sys; from pathlib import Path; sys.dont_write_bytecode = True
import io, contextlib
sys.path.insert(0, str(Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()): from band import band, osc, ot
Q = ot.D/"quarter_tube"
for l, w in (("L1F0", "W1"), ("L2F0", "W2"), ("L2F0h", "M2d3"), ("L2IQ", "W2"), ("L3F0", "W3"), ("L3F0h", "M3d4"), ("L4F0", "W4")):
    A = osc.cp.read_openfoam(str(Q/l/"axis_pressure.p.xz")); B = osc.cp.read_openfoam(str(ot.D/f"wedge/{w}/axis_pressure.p.xz"))
    print(f"3-D {l:6s} z25 %.4f %.3f z30 %.4f %.3f" % (*band(A, 4), *band(A, 5)), f"| wedge {w:5s} z25 %.4f %.3f z30 %.4f %.3f" % (*band(B, 4), *band(B, 5)), "| max dev %.2f %.2f" % (osc.metrics(A)[0][1:8, 0].max(), osc.metrics(B)[0][1:8, 0].max()), "| corr z15-30 " + " ".join("%.4f" % ot.corr(A, B, i)[0] for i in (2, 3, 4, 5)))
