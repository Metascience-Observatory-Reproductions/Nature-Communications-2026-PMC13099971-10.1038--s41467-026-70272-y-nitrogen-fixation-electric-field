"""Consistency checks on sheet 'Figure 1e' (NO2, NO, O3 concentrations vs time) that go beyond replay.py.

Uses the stored MATLAB draws (matlab_randn_seed0_draws.txt) and scipy for curve fits.
Run:  python checks.py
"""
import csv
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "fig1e.csv", encoding="utf-8")))
col = lambda k: np.array([float(r[k]) if r[k] != "" else np.nan for r in rows])
no2, no, o3 = col("NO2 Conc. (ppm)"), col("NO Conc. (ppm)"), col("O3 Conc. (ppm)")
z = np.array([float(l) for l in open(HERE / "matlab_randn_seed0_draws.txt") if not l.startswith("#")])
HALF = 5e-5 + 1e-9

print("1. Layout of the sheet")
for name, key in (("NO2", "NO2 Conc. (ppm)"), ("NO", "NO Conc. (ppm)"), ("O3", "O3 Conc. (ppm)")):
    cells = [r[key] for r in rows if r[key] != ""]
    dec = max(len(c.split(".")[-1]) if "." in c else 0 for c in cells)
    print(f"   {name}: {len(cells)} values (Time 1-{len(cells)}); at most {dec} printed decimals")

print("\n2. Baseline segment (the first 719 NO2 / 712 NO values), as published")
for name, v, n in (("NO2", no2, 719), ("NO", no, 712), ("O3", o3, 712)):
    s = v[:n]
    print(f"   {name}: mean {s.mean():6.3f}, SD {s.std(ddof=1):5.3f}, negative values {int((s < 0).sum())} of {n} "
          f"({100 * (s < 0).mean():.0f}%), minimum {s.min():.4f}   (paper: detection limit '10 ppm')")

print("\n3. The two baseline blocks share draws: NO2 at Time t and NO at Time t+49 use the same draw")
# NO2 Time t uses z[11505 + t - 1], NO Time u uses z[11456 + u - 1]; equal draw when u = t + 49
t = np.arange(1, 663 + 1)
zn2 = (no2[t - 1] - 4.71) / 5.82
zno = (no[t + 49 - 1] - 5.94) / 6.29
print(f"   {len(t)} pairs, max |z from NO2 - z from NO| = {np.abs(zn2 - zno).max():.2e} (rounding of 4 decimals gives ~1e-5)")

print("\n4. After the rise: published value minus the generator term leaves a smooth curve")
def curve(v, b, pos, lo, hi, A0, tau0, name):
    n = np.arange(lo, hi)                        # 0-based rows
    S = v[n] - b * z[pos + n]                    # the published value with the generator term removed
    f = lambda p: p[0] * (1 - np.exp(-(n - p[1]) / p[2])) - S
    res = least_squares(f, [A0, 700.0, tau0], xtol=1e-15, ftol=1e-15, gtol=1e-15)
    A, t0, tau = res.x
    print(f"   {name}: Time {lo + 1}-{hi}: value = A*(1 - exp(-(Time-1-t0)/tau)) {b:+g}*z[{pos}+Time-1] "
          f"with A={A:.4f}, t0={t0:.2f}, tau={tau:.4f}")
    print(f"      max |residual| = {np.abs(res.fun).max():.2e} over {len(n)} values "
          f"(printed rounding step 1e-04, half-step 5e-05); SD of the published values about the fitted curve: "
          f"{np.std(v[n] - (S - res.fun)):.2f} ppm without the generator term, {np.std(res.fun):.1e} ppm with it")
    return res.x
pn2 = curve(no2, -10.62, 8799, 900, 1947, 3009.963, 47.0, "NO2")
pno = curve(no, 6.29, 11439, 1000, 1930, 3752.0, 140.0, "NO ")
print("   (3 fitted parameters against the ~1,000 values each; the generator terms have no fitted parameter beyond their scale.)")

print("\n5. The last value of each column does not follow its recipe")
r = 1947
print(f"   NO2 Time {r + 1}: published {no2[r]}, curve + generator term {pn2[0]*(1-np.exp(-(r-pn2[1])/pn2[2])) - 10.62*z[8799+r]:.4f}")
r = 1930
print(f"   NO  Time {r + 1}: published {no[r]}, curve + generator term {pno[0]*(1-np.exp(-(r-pno[1])/pno[2])) + 6.29*z[11439+r]:.4f}")

print("\n6. Onset rows: where the published value minus the generator term is smooth")
sd2 = lambda x: np.std(np.diff(x, 2))
for name, v, b_, pos, p, ranges in (("NO2", no2, -10.62, 8799, pn2, ((701, 740), (741, 780), (781, 900))),
                                   ("NO", no, 6.29, 11439, pno, ((701, 740), (741, 780), (781, 900)))):
    for lo, hi in ranges:
        n = np.arange(lo - 1, hi)
        S = v[n] - b_ * z[pos + n]
        print(f"   {name} Time {lo}-{hi}: SD of second differences {sd2(v[n]):6.2f} (published) vs {sd2(S):6.3f} (generator term removed)")
    n = np.arange(719 if name == "NO2" else 712, 1000)
    S = v[n] - b_ * z[pos + n]
    dev = np.abs(S - p[0] * (1 - np.exp(-(n - p[1]) / p[2])))
    late = np.nonzero(dev > 1e-3)[0]
    print(f"   {name}: single-exponential curve agrees to 1e-3 from Time {n[late.max()] + 2} on; "
          f"earlier rows deviate from it by up to {dev.max():.0f} ppm (the early rise has another shape)")

print("\n7. O3: correlation with windows of the stored seed-0 draws (first 13,500 of MATLAB's rng(0) randn)")
for name, seg in (("baseline Time 1-700", o3[:700]), ("plateau Time 1700-1953", o3[1699:1953])):
    seg = seg - seg.mean(); seg = seg / np.linalg.norm(seg); L = len(seg)
    best = 0.0
    for k in range(0, len(z) - L):
        w = z[k:k + L]
        c = abs(np.dot(seg, w - w.mean()) / np.linalg.norm(w - w.mean()))
        best = max(best, c)
    print(f"   O3 {name}: best |correlation| over all {len(z) - L} windows = {best:.3f} (a recipe would give ~1.000)")

print("\n8. Timing against the paper")
print("   Fig. 1e caption: 'The plasma power is turned on at 600 s'; text: concentrations 'continuously increase after a delay of around 600 s'.")
print(f"   Fitted start of the single-exponential rise (t0 + 1): NO2 Time {pn2[1] + 1:.0f}, NO Time {pno[1] + 1:.0f};"
      f" the sheet ends at Time 1948 (NO2), 1931 (NO), 1953 (O3) against the caption's 1800 s.")
