import sys
f=sys.argv[1]; s=open(f).read()
fn='''
def configure_tight_tolerances(case: Path, coupling: str) -> None:
    """Tighten every iterative tolerance, to bound the iterative error."""
    fluid = case / "system/fluid/fvSolution"
    text = fluid.read_text()
    text, count = re.subn(r"(relTol\\s+)(1e-03|0\\.001)\\s*;", r"\\g<1>1e-06;", text)
    if count != 3:
        fail(f"Expected three relTol 1e-3 entries, found {count}")
    text, count = re.subn(r"(tolerance\\s+)1e-06\\s*;", r"\\g<1>1e-09;", text)
    if count != 1:
        fail("Expected one pressure tolerance 1e-6")
    text, count = re.subn(r"((?:relTol|tolerance)\\s+)1e-5\\s*;", r"\\g<1>1e-7;", text)
    if count != 2:
        fail("Expected the PIMPLE residualControl")
    fluid.write_text(text)
    solid = case / "system/solid/fvSolution"
    text, count = re.subn(
        r'snes_rtol\\s+"1e-6"\\s*;',
        'snes_rtol "1e-9";\\n            ksp_rtol "1e-8";', solid.read_text())
    if count != 1:
        fail("Expected one snes_rtol")
    solid.write_text(text)
    changed = 0
    for properties in sorted((case / "constant").glob("fsiProperties*")):
        text, count = re.subn(
            r"(outerCorrTolerance\\s+)1e-0?6\\s*;", r"\\g<1>1e-8;", properties.read_text())
        properties.write_text(text)
        changed += count
    if not changed:
        fail("Expected outerCorrTolerance 1e-6")

'''
a="def prepare_case("; assert s.count(a)==1; s=s.replace(a,fn.lstrip()+"\n"+a)
a="    configure_coupling(case, coupling)\n"; assert s.count(a)==1; s=s.replace(a,a+"    configure_tight_tolerances(case, coupling)\n")
open(f,'w').write(s)
