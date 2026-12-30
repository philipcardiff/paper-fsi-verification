"""Dominant period and band amplitude of the axis-pressure oscillation: Hann-windowed spectrum of (signal - 0.4 ms average) over 0.6-4.6 ms at z = 25, 30 mm,
peak between 3 and 8 kHz; band rms 3-8 kHz in % of the inlet pressure (window-corrected). Runs with the same inlet table are comparable."""
import sys; from pathlib import Path; sys.dont_write_bytecode = True
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import osc, osc_table as ot
def band(H, i):
    d = ot.dev(H, i, 6e-4, 4.6e-3); t = np.arange(6e-4, 4.6e-3, 5e-6); v = np.interp(t, *d); v = v-v.mean(); w = np.hanning(len(t)); n = 2**16
    X = abs(np.fft.rfft(v*w, n))**2; f = np.fft.rfftfreq(n, 5e-6); b = (f > 3e3) & (f < 8e3)
    return 1e3/f[b][X[b].argmax()], 100/osc.P*np.sqrt(2*X[b].sum()/n/(w**2).sum())
print("\nBAND"); print("case, period z25 (ms), band rms z25 (%), period z30, band rms z30 | linear model, same scheme")
import json
for l, H in [("linear exact", ot.model("ramp", "exact", None))]: print(l, "%.4f %.3f  %.4f %.3f" % (*band(H, 4), *band(H, 5)))
for c in "W1 W2 M2d3 M2d4 M3d2 W3 M3d4 M3d5 M4d3 W4 M4d5 W5 W4hooke W3euler W2smooth W3smooth W3smooth2".split():
    p = ot.D/"wedge"/c
    if not (p/"qoi.csv").exists(): continue
    m = json.loads((p/"axi_settings.json").read_text()); A = osc.cp.read_openfoam(str(p/"axis_pressure.p.xz")); B = ot.model(m["inlet"], m["time_scheme"], m["delta_t_s"])
    print(f"{c:10s}", "%.4f %.3f  %.4f %.3f" % (*band(A, 4), *band(A, 5)), " | %.4f %.3f  %.4f %.3f" % (*band(B, 4), *band(B, 5)))
