#!/usr/bin/env python3
"""Generate the L4 case with the tutorial driver's own case generation
(mesh study, level 4: refinement factor 8, dt = 2.5e-5/8), then make it
restart-safe and write only what is needed.
Set SOLIDS4FOAM_ROOT to the source tree that holds the tutorial."""
import argparse, json, os, re, sys
from pathlib import Path
sys.path.insert(0, os.path.join(os.environ["SOLIDS4FOAM_ROOT"], "tutorials/fluidSolidInteraction/3dTube/verification/scripts"))
import tube_3d_verification as v

CORES = 46
ref = json.loads(v.REFERENCE_FILE.read_text())
args = argparse.Namespace(time_scheme="backward", solid_preconditioner="hypre",
                          coupling="robin", levels=[4], cores=str(CORES),
                          quick=False, reuse=False, study="mesh")
(level, factor, dt), = v.sweep_levels(args, ref, "mesh")
assert (level, factor) == (4, 8) and abs(dt - 3.125e-6) < 1e-18, (level, factor, dt)
end = float(ref["end_time_s"])
name = f"robin_backward_mesh{level}"
v.WORK_ROOT.mkdir(parents=True, exist_ok=True)
case = v.prepare_case(name, "robin", factor, dt, end, args, ref, CORES)
settings = v.run_settings("robin", factor, dt, end, args, ref, CORES)
(case / "verification_settings.planned.json").write_text(json.dumps(settings, indent=2) + "\n")

control = case / "system/controlDict"
v.replace_entry(control, "startFrom", "latestTime", True)
v.replace_entry(control, "writeInterval", "0.0005", True)   # 160 steps
v.replace_entry(control, "purgeWrite", "2", True)
text = control.read_text()
# Drop function objects the driver does not use (fluid wall forces, solid force history)
for fo in ("solidForce", "forces"):
    text, n = re.subn(rf"^    {fo}\n    \{{.*?^    \}}\n", "", text, flags=re.M | re.S)
    assert n == 1, fo
control.write_text(text)
print(case, level, factor, dt,
      v.cell_count(v.block_mesh_dict(case, "fluid")),
      v.cell_count(v.block_mesh_dict(case, "solid")))
