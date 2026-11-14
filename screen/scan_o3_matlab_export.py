"""Scale-free scan of the O3 column against MATLAB's randn streams: for every seed in the detector's
MATLAB export (1,105 seeds x 16,000 draws, ~/.cache/rngdetect/matlab_export) and every window, the
absolute correlation with a stretch of O3 values. A recipe a + b*randn would give ~1.000.
Not runnable from this repository alone (needs that export); the output is saved in o3_matlab_export_scan.txt.
Usage: python scan_o3_matlab_export.py ../fig1e.csv"""
import csv
import sys
from pathlib import Path

import numpy as np

exp = Path.home() / ".cache/rngdetect/matlab_export"
arr = np.memmap(exp / "randn.bin", dtype="<f8", mode="r").reshape(-1, 16000)
seeds = [int(s) for s in (exp / "seeds.txt").read_text().split()]
o3 = np.array([float(r["O3 Conc. (ppm)"]) if r["O3 Conc. (ppm)"] else np.nan for r in csv.DictReader(open(sys.argv[1]))])
nfft = 32768
for label, seg in (("O3 Time 1-600", o3[:600]), ("O3 Time 1500-1953", o3[1499:1953]), ("O3 Time 1700-1953", o3[1699:1953])):
    seg = seg - seg.mean()
    seg /= np.linalg.norm(seg)
    L = len(seg)
    S = np.fft.rfft(seg[::-1], nfft)
    best = (0, None, None)
    for k, seed in enumerate(seeds):
        z = np.asarray(arr[k])
        if np.isnan(z).any():
            continue
        c = np.fft.irfft(np.fft.rfft(z, nfft) * S, nfft)[L - 1:16000]
        zc = np.concatenate([[0], np.cumsum(z)])
        zz = np.concatenate([[0], np.cumsum(z * z)])
        den = np.sqrt(np.maximum(zz[L:] - zz[:-L] - (zc[L:] - zc[:-L]) ** 2 / L, 1e-12))
        r = c[:len(den)] / den
        i = int(np.argmax(np.abs(r)))
        if abs(r[i]) > best[0]:
            best = (abs(r[i]), seed, i)
    print(f"{label}: best |correlation| {best[0]:.3f} (seed {best[1]}, start draw {best[2]}) over {len(seeds)} seeds")
