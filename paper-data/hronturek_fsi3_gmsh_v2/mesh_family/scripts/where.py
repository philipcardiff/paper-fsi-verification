import sys, re, numpy as np
def rd(p, vec=False):
    t = open(p).read()
    m = re.search(r"internalField\s+nonuniform\s+List<(\w+)>\s*\n?(\d+)\s*\n?\(", t)
    n = int(m.group(2)); body = t[m.end():]
    if vec:
        a = np.array(re.findall(r"\(([^()]*)\)", body[:n*80])[:n], dtype=object)
        return np.array([list(map(float, s.split())) for s in a])
    return np.array(body.split(")")[0].split(), dtype=float)
d = sys.argv[1]
C = rd(d + "/constant/C", True)
for f in ("skewness", "nonOrthoAngle", "cellAspectRatio"):
    try: v = rd(d + "/constant/" + f)
    except Exception as e: continue
    i = np.argsort(v)[::-1][:5]
    print(f, " ".join(f"{v[k]:.3f}@({C[k,0]:.4f},{C[k,1]:.4f})" for k in i))
