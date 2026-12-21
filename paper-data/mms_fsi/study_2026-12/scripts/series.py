#!/usr/bin/env python3
"""Run matrix of the MMS revision study (8 Dec 2026), Sonic.

  series.py list                 print every case: name n dt np args
  series.py make <name>|all      write the case directories under runs/
  series.py submit <name>|all    sbatch every case that has no DONE file and is not queued

Every case is pkg/case/makeCase.py output, run to t = 0.4.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.environ.get("MMS_ROOT", "."))  # runs/ is written here
MAKE = os.path.join(os.path.abspath(os.environ.get("MMS_CASE", os.path.join(HERE, "..", "..", "case"))), "makeCase.py")
ENV = os.path.abspath(os.environ.get("MMS_ENV", os.path.join(HERE, "env.sh")))

# Final configuration (26 Nov partitioned_final + all-measure test)
BASE = ['--pimpleExtra', 'fluxConsistentPatches (outlet);', '--nOuter', '2', '--ddtCorr', 'no',
        '--solidSurfGrad', '--solidSnesAtol', '1e-13']
EXACT0 = ['--exactOldTime']
ALL = ['--fsiExtra', 'requireAllResidualMeasures yes;', '--nOuterCorr', '1000']
# The solid SNES residual has a round-off floor of about 1e-14 (snes_atol 1e-13 is the
# tightest attainable); the fluid tolerance is tightened tenfold, the solid Krylov one 1e4-fold
TIGHTSOLV = ['--fluidTol', '1e-13', '--solidKspRtol', '1e-12']
NS = [16, 32, 64, 128]
DTS = [0.04, 0.02, 0.01, 0.005, 0.0025, 0.00125]


def tol(t, robin):
    """Outer tolerance; for Robin-Neumann the pressure and flux tolerances scale with it."""
    a = ['--outerTol', '%g' % t]
    if robin:
        a += ['--robinPTol', '%g' % t, '--robinFTol', '%g' % (10 * t)]
    return a


def np_for(n, dt):
    if n < 128:
        return 1
    return 8 if dt < 0.0025 else 4


CASES = []


def add(series, cpl, ns, dts, args, variant="full"):
    for n in ns:
        for dt in (dts if isinstance(dts, list) else [dts]):
            dt = (0.32 / n) if dt == "comb" else dt
            CASES.append(dict(series=series, cpl=cpl, n=n, dt=dt, args=args, variant=variant,
                              name="%s/n%d_dt%g" % (series, n, dt), np=1 if cpl == "fluid" else np_for(n, dt)))


for cpl in ("aitken", "robin"):
    C = cpl[0].upper()
    R = cpl == "robin"
    # --- Task 1: iterative convergence, combined refinement dt = 0.32/n
    add("c-%s-leg6" % C, cpl, NS, "comb", BASE + EXACT0 + tol(1e-6, R))
    add("c-%s-all6" % C, cpl, NS, "comb", BASE + EXACT0 + ALL + tol(1e-6, R))
    add("c-%s-all7" % C, cpl, [64, 128], "comb", BASE + EXACT0 + ALL + tol(1e-7, R))
    add("c-%s-all7ts" % C, cpl, [128], "comb", BASE + EXACT0 + ALL + tol(1e-7, R) + TIGHTSOLV)
    add("cf-%s-all6" % C, cpl, NS, "comb", BASE + EXACT0 + ALL + tol(1e-6, R), variant="flat")
    # --- Task 2: spatial at fixed dt, temporal at fixed mesh
    add("s-%s" % C, cpl, NS, 0.00125, BASE + EXACT0 + ALL + tol(1e-6, R))
    add("s-%s" % C, cpl, [128], 0.000625, BASE + EXACT0 + ALL + tol(1e-6, R))
    add("t-%s" % C, cpl, [64], [d for d in DTS if d != 0.00125], BASE + EXACT0 + ALL + tol(1e-6, R))
    # --- Task 3: smooth time factor, normal start-up
    add("c-%s-sin4" % C, cpl, NS, "comb", BASE + ALL + tol(1e-6, R), variant="sin4")
    # --- Task 4: ddtCorr
    add("c-%s-ddtc" % C, cpl, NS, "comb",
        [x if x != 'no' else 'yes' for x in BASE] + EXACT0 + ALL + tol(1e-6, R))

A = BASE + EXACT0 + ALL + tol(1e-6, False)
add("t-A", "aitken", [128], [0.02, 0.01, 0.005], A)
# Task 3a: normal start-up of the paper's MMS (no exact old-time solid displacements)
add("c-A-ns", "aitken", NS, "comb", BASE + ALL + tol(1e-6, False))
add("t-A-ns", "aitken", [64], DTS, BASE + ALL + tol(1e-6, False))
# Task 3b: sin4, spatial at fixed dt and temporal on n64
add("s-A-sin4", "aitken", NS, 0.00125, BASE + ALL + tol(1e-6, False), variant="sin4")
add("t-A-sin4", "aitken", [64], DTS, BASE + ALL + tol(1e-6, False), variant="sin4")
# Task 4: the other settings, one at a time (Aitken), and ddtCorr in time
add("t-A-ddtc", "aitken", [64], DTS, [x if x != 'no' else 'yes' for x in BASE] + EXACT0 + ALL + tol(1e-6, False))
add("c-A-nO1", "aitken", NS, "comb", [x if x != '2' else '1' for x in BASE] + EXACT0 + ALL + tol(1e-6, False) + ['--fsiExtra', 'allowUnconvergedCoupling yes;'])
add("t-A-nO1", "aitken", [64], DTS, [x if x != '2' else '1' for x in BASE] + EXACT0 + ALL + tol(1e-6, False) + ['--fsiExtra', 'allowUnconvergedCoupling yes;'])
add("c-A-noFC", "aitken", NS, "comb", BASE[2:] + EXACT0 + ALL + tol(1e-6, False))
add("c-A-noSSG", "aitken", NS, "comb", [x for x in BASE if x != "--solidSurfGrad"] + EXACT0 + ALL + tol(1e-6, False))

# Added after the first batch: the temporal checks on the finer mesh n128
R6 = BASE + EXACT0 + ALL + tol(1e-6, True)
add("t-R", "robin", [128], [0.02, 0.01, 0.005], R6)
add("t-A-ns", "aitken", [128], [0.02, 0.01, 0.005, 0.00125], BASE + ALL + tol(1e-6, False))
add("t-A-sin4", "aitken", [128], [0.02, 0.01, 0.005, 0.00125], BASE + ALL + tol(1e-6, False), variant="sin4")
add("s-A-sin4", "aitken", [128], 0.000625, BASE + ALL + tol(1e-6, False), variant="sin4")
add("t-A-ddtc", "aitken", [128], [0.02, 0.01, 0.005, 0.00125],
    [x if x != 'no' else 'yes' for x in BASE] + EXACT0 + ALL + tol(1e-6, False))

# Spatial study: dt/2 on every level, for a field-wise temporal extrapolation of the spatial errors
add("s-A", "aitken", [16, 32, 64], 0.000625, BASE + EXACT0 + ALL + tol(1e-6, False))
add("s-R", "robin", [16, 32, 64], 0.000625, R6)
add("s-A-sin4", "aitken", [16, 32, 64], 0.000625, BASE + ALL + tol(1e-6, False), variant="sin4")

# Fluid alone (exact interface motion), pimpleFluid with the final settings: is the n64 floor of the
# fluid temporal differences a fluid effect?
FL = ['--fluidModel', 'pimpleFluid', '--pimpleExtra', 'fluxConsistentPatches (outlet);', '--nOuter', '2',
      '--ddtCorr', 'no']
add("f-F", "fluid", [64], [0.02, 0.01, 0.005, 0.0025, 0.00125, 0.000625], FL)
add("f-F", "fluid", [128], [0.01, 0.005, 0.0025, 0.00125, 0.000625], FL)
add("f-F-dirU", "fluid", [64], [0.01, 0.005, 0.0025, 0.00125, 0.000625],
    ['--fluidModel', 'pimpleFluid', '--outlet', 'dirichletU', '--nOuter', '2', '--ddtCorr', 'no'])

add("f-F-nO10", "fluid", [64], [0.005, 0.0025, 0.00125, 0.000625], [x if x != '2' else '10' for x in FL])
add("f-F-ddtc", "fluid", [64], [0.005, 0.0025, 0.00125, 0.000625], [x if x != 'no' else 'yes' for x in FL])


# Added 8 Dec (second batch): the sin4 variant (normal start-up) as the paper's MMS. Coupling test and
# tolerance, the special settings one at a time, the Robin-Neumann spatial and temporal studies, and the
# temporal study with ddtCorr on (the default users keep).
S4A = BASE + ALL + tol(1e-6, False)
S4R = BASE + ALL + tol(1e-6, True)
DDTC = [x if x != 'no' else 'yes' for x in BASE]
for cpl in ("aitken", "robin"):
    C = cpl[0].upper()
    R = cpl == "robin"
    add("c-%s-sin4-leg6" % C, cpl, NS, "comb", BASE + tol(1e-6, R), variant="sin4")
    add("c-%s-sin4-all7" % C, cpl, [64, 128], "comb", BASE + ALL + tol(1e-7, R), variant="sin4")
add("s-R-sin4", "robin", NS, [0.00125, 0.000625], S4R, variant="sin4")
add("t-R-sin4", "robin", [128], [0.02, 0.01, 0.005], S4R, variant="sin4")
add("c-A-sin4-ddtc", "aitken", NS, "comb", DDTC + ALL + tol(1e-6, False), variant="sin4")
add("t-A-sin4-ddtc", "aitken", [128], [0.02, 0.01, 0.005, 0.00125], DDTC + ALL + tol(1e-6, False), variant="sin4")
add("c-A-sin4-nO1", "aitken", NS, "comb", [x if x != '2' else '1' for x in BASE] + ALL + tol(1e-6, False)
    + ['--fsiExtra', 'allowUnconvergedCoupling yes;'], variant="sin4")
add("c-A-sin4-noFC", "aitken", NS, "comb", BASE[2:] + ALL + tol(1e-6, False), variant="sin4")
add("c-A-sin4-noSSG", "aitken", NS, "comb", [x for x in BASE if x != "--solidSurfGrad"] + ALL + tol(1e-6, False),
    variant="sin4")


def makeargs(c):
    """makeCase.py arguments; the Robin tolerances are appended to --fsiExtra."""
    args, extra, i = [], [], 0
    src = c["args"]
    while i < len(src):
        if src[i] == '--fsiExtra':
            extra.append(src[i + 1])
            i += 2
        else:
            args.append(src[i])
            i += 1
    if extra:
        args += ['--fsiExtra', ' '.join(extra)]
    wi = 0.2 if abs(round(0.1 / c["dt"]) * c["dt"] - 0.1) > 1e-12 else 0.1
    return [sys.executable, MAKE, os.path.join(ROOT, "runs", c["name"]), '--coupling', c["cpl"],
            '--variant', c["variant"], '--nx', str(c["n"]), '--dt', repr(c["dt"]), '--end', '0.4',
            '--writeInterval', str(wi), '--np', str(c["np"]), '--env', ENV] + args


def select(key):
    return [c for c in CASES if key == "all" or c["series"] == key or c["name"] == key]


def queued():
    out = subprocess.run(["squeue", "-u", os.environ["USER"], "-h", "-o", "%j"],
                         capture_output=True, text=True).stdout
    return set(out.split())


if __name__ == "__main__":
    cmd, key = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "all")
    if cmd == "list":
        for c in select(key):
            print(c["name"], c["np"], " ".join(makeargs(c)[3:]))
        print(len(select(key)), "cases")
    elif cmd == "make":
        q = queued()
        for c in select(key):
            d = os.path.join(ROOT, "runs", c["name"])
            if os.path.exists(os.path.join(d, "DONE")) or ("mms:" + c["name"].replace("/", ":")) in q:
                continue
            subprocess.run(["rm", "-rf", d])
            subprocess.run(makeargs(c), check=True, stdout=subprocess.DEVNULL)
            with open(os.path.join(d, "ARGS"), "w") as fh:
                fh.write(" ".join(makeargs(c)) + "\n")
    elif cmd == "submit":
        q = queued()
        for c in select(key):
            d = os.path.join(ROOT, "runs", c["name"])
            jn = "mms:" + c["name"].replace("/", ":")
            if os.path.exists(os.path.join(d, "DONE")) or jn in q:
                continue
            steps = round(0.4 / c["dt"])
            # wall-time estimate: generous, cells x steps
            hrs = min(72, max(2, int(steps * c["n"] ** 2 / 2.0e5 / c["np"] ** 0.6) + 2))
            subprocess.run(["sbatch", "-J", jn, "-n", str(c["np"]), "-t", "%d:00:00" % hrs,
                            "--export=ALL,CASE=" + d, os.path.join(HERE, "run_one.slurm")], check=True)
