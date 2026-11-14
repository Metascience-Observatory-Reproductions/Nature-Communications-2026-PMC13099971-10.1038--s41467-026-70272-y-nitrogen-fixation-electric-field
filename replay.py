"""Compare sheet 'Figure 1e' of the paper's Source Data with MATLAB's seeded normal stream.

The three recipes below are  value = a + b * z[position + (Time - 1)]  where z is the stream of
`randn` draws after `rng(0)` in MATLAB (draw 1 = 0.5377, 1.8339, -2.2588 ...). MATLAB's `randn`
(a ziggurat transform of its Mersenne Twister) has no NumPy equivalent, so the first 13,500 draws
are read from matlab_randn_seed0_draws.txt, exported from MATLAB R2026b. replay.m regenerates them
in MATLAB with `rng(0); randn(13500, 1)` and checks them against the file.

Writes compare.csv (published, generated = exact a + b*z, diff = published - generated) and exits
non-zero unless every claimed cell equals the generated value rounded to the 4 printed decimals
(|published - generated| <= 5e-5).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOL = 5e-5 + 1e-9          # half the printed rounding step (4 decimals), plus float slack

z = np.array([float(l) for l in open(HERE / "matlab_randn_seed0_draws.txt") if not l.startswith("#")])
assert len(z) == 13500 and abs(z[0] - 0.5377) < 1e-4 and abs(z[2] + 2.2588) < 1e-4   # MATLAB's rng(0) randn

rows = list(csv.DictReader(open(HERE / "fig1e.csv", encoding="utf-8")))

# (column, label, first Time (s), last Time (s), stream position of the first value, a, b)
BLOCKS = [
    ("NO2 Conc. (ppm)", "baseline", 1, 719, 11505, 4.71, 5.82),
    ("NO Conc. (ppm)", "baseline", 1, 712, 11456, 5.94, 6.29),
    ("NO2 Conc. (ppm)", "plateau", 1759, 1947, 8799, 3009.963, -10.62),
]

cols = ["NO2 Conc. (ppm)", "NO Conc. (ppm)"]
short = {"NO2 Conc. (ppm)": "NO2", "NO Conc. (ppm)": "NO"}
gen = {c: {} for c in cols}       # Time -> (generated, label)
for col, label, t0, t1, pos, a, b in BLOCKS:
    for t in range(t0, t1 + 1):
        gen[col][t] = (a + b * z[pos + t - 1], label)

out, tally = [], {}
for r in rows:
    t = int(r["Time (s)"])
    if not any(t in gen[c] for c in cols):
        continue
    rec = {"Time (s)": t}
    for c in cols:
        s = short[c]
        pub = float(r[c]) if r[c] != "" else None
        g = gen[c].get(t)
        rec[f"{s}_block"] = g[1] if g else ""
        rec[f"{s}_published"] = r[c]
        rec[f"{s}_generated"] = repr(float(g[0])) if g else ""
        if g and pub is not None:
            d = pub - g[0]
            rec[f"{s}_diff"] = "0" if d == 0 else f"{d:.2e}"
            k = tally.setdefault((c, g[1]), [0, 0])
            k[1] += 1
            k[0] += abs(d) <= TOL
        else:
            rec[f"{s}_diff"] = ""
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

ok = n = 0
for (c, label), (k_ok, k_n) in tally.items():
    print(f"{c} {label}: {k_ok} of {k_n} cells reproduced")
    ok += k_ok
    n += k_n
print(f"\n{ok} of {n} claimed cells reproduced at 4 decimals.")
sys.exit(0 if ok == n else 1)
