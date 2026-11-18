# Reproducing data in "Nitrogen fixation in a non-equilibrium spatially distributed electric field" with a random number generator

**Summary**

- In the paper's Source Data (sheet "Figure 1e", gas concentrations against time), **1,620 published cells reproduce to the printed 4 decimals** from MATLAB's `rng(0)` normal stream: NO2 at Time 1–719 s, NO at Time 1–712 s, and NO2 at Time 1759–1947 s.
- Each recipe is `a + b * randn` with round parameters (for example `4.71 + 5.82 * randn` for the first 719 NO2 values). The two baseline blocks draw from overlapping stream positions.
- The paper presents Fig. 1e as concentrations "measured using the HC-PCF based PTS with a temporal resolution of 1 Hz"; it does not say that any of these values were generated.
- Beyond the claimed cells: for 1,047 further NO2 values (Time 901–1947) and 930 NO values (Time 1001–1930), the published value minus the same stream's term leaves a smooth single-exponential curve that fits to the rounding level (`checks.py`, item 4). The O3 column did not match any stream checked.

## Paper

Shuyan Guo, Yuan Wang, Yuntian Guo, Bryan R. Goldsmith, Hao Zhao. "Nitrogen fixation in a non-equilibrium spatially distributed electric field". *Nature Communications* 17 (2026).
DOI: [10.1038/s41467-026-70272-y](https://doi.org/10.1038/s41467-026-70272-y) · Europe PMC: [PMC13099971](https://europepmc.org/article/PMC/PMC13099971)

## Table or Dataset

The values are in the paper's Source Data workbook (`41467_2026_70272_MOESM3_ESM.xlsx`), sheet `Figure 1e`: columns `Time (s)`, `NO2 Conc. (ppm)`, `NO Conc. (ppm)`, `O3 Conc. (ppm)`, one row per second, values printed to 4 decimals. `fig1e.csv` is a transcription of the whole sheet (`transcribe.py`). The negative values are as published.

What the paper says about Fig. 1e:

- Caption: "Evaluation of NO, NO2, and O3 concentrations during 1800 s. The plasma power is turned on at 600 s."
- Results: "the transient evolutions of NO, NO2, and O3 concentrations before absorption in the solution (Position I) are measured using the HC-PCF based PTS with a temporal resolution of 1 Hz (Fig. 1e)." Also: "the gas concentrations of these species before absorption continuously increase after a delay of around 600 s before reaching equilibrium".
- Data availability: "The authors declare that the data supporting this study are available within the paper and its supplementary information files." and "Source data are provided with this paper."

The article text has no sentence describing the Fig. 1e values as simulated or generated. Its 25 occurrences of "simulat" concern other analyses (kinetic and electric-field calculations).

## Finding

```matlab
rng(0);                                   % MATLAB default Mersenne Twister, seed 0
z = randn(13500, 1);                      % z(k) is the k-th draw
t = (1:719)';    NO2(t) = 4.71   + 5.82  * z(11505 + t);   % NO2, Time 1-719
t = (1:712)';    NO(t)  = 5.94   + 6.29  * z(11456 + t);   % NO,  Time 1-712
t = (1759:1947)';NO2(t) = 3009.963 - 10.62 * z(8799 + t);  % NO2, Time 1759-1947
% published value = round(value, 4)
```

- **Ranges.** Normal draws, no clipping: the baseline blocks contain negative concentrations (NO2 154 of 719, NO 132 of 712; `checks.py` item 2). The third block is a constant level of 3009.963 ppm plus noise with a negative scale.
- **Stream positions** (0-based draws before the first value): NO2 baseline 11505–12223, NO baseline 11456–12167, NO2 plateau 10557–10745. The NO2 and NO baseline blocks overlap: NO2 at Time *t* and NO at Time *t*+49 use the same draw (663 pairs, `checks.py` item 3).
- **Derived columns.** None; each column is its own recipe. The claimed cells use unrounded draws, rounded once to 4 decimals.
- **The rest of the series.** Between the baseline and the plateau the values follow `A*(1 - exp(-(Time-1-t0)/tau))` plus the same kind of term: NO2 with `-10.62 * z(8799 + t)`, NO with `+6.29 * z(11439 + t)` (`checks.py` item 4). Those curve parameters are fitted, not round, so these cells are described but not claimed.
- The paper does not say the values were simulated.

Run `python replay.py`; it ends with:

```
1620 of 1620 claimed cells reproduced at 4 decimals.
```

(per block: NO2 baseline 719 of 719, NO baseline 712 of 712, NO2 plateau 189 of 189.)

## Published vs generated values

Generated values are `a + b*z`, rounded to 4 decimals here; `compare.csv` holds the exact values and differences for all 908 rows.

<table>
<tr><th rowspan="2">Time (s)</th><th colspan="2">NO2 Conc. (ppm)</th><th colspan="2">NO Conc. (ppm)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>7.5184</td><td>7.5184</td><td>-1.9252</td><td>-1.9252</td></tr>
<tr><td>2</td><td>9.7167</td><td>9.7167</td><td>2.6616</td><td>2.6616</td></tr>
<tr><td>3</td><td>-7.1724</td><td>-7.1724</td><td>6.3203</td><td>6.3203</td></tr>
<tr><td>4</td><td>1.7808</td><td>1.7808</td><td>8.0169</td><td>8.0169</td></tr>
<tr><td>5</td><td>-3.9384</td><td>-3.9384</td><td>3.443</td><td>3.4430</td></tr>
<tr><td colspan="5">…</td></tr>
<tr><td>712</td><td>5.0813</td><td>5.0813</td><td>-4.8282</td><td>-4.8282</td></tr>
<tr><td>719</td><td>9.0234</td><td>9.0234</td><td>–</td><td>–</td></tr>
<tr><td colspan="5">…</td></tr>
<tr><td>1759</td><td>3020.3655</td><td>3020.3655</td><td>–</td><td>–</td></tr>
<tr><td>1760</td><td>3007.8325</td><td>3007.8325</td><td>–</td><td>–</td></tr>
<tr><td colspan="5">…</td></tr>
<tr><td>1946</td><td>2996.8696</td><td>2996.8696</td><td>–</td><td>–</td></tr>
<tr><td>1947</td><td>3032.1058</td><td>3032.1058</td><td>–</td><td>–</td></tr>
</table>

## Supporting observations

`python checks.py` prints each of these.

1. **Layout.** NO2 has 1,948 values, NO 1,931, O3 1,953, all with up to 4 decimals; the caption says "during 1800 s".
2. **Baseline.** The first 719 NO2 values have mean 4.460 and SD 5.710 ppm, with 154 negative (21%); NO 5.550 and 6.078, 132 of 712 negative (19%). O3 over Time 1–712 has mean 7.781, SD 8.411, 127 negative (18%). The paper gives "a detection limit of 10 ppm" for the instrument.
3. **Shared draws.** 663 NO2/NO pairs, NO2 at Time *t* and NO at Time *t*+49, give the same standardised draw to within 1.64e-05 (rounding level).
4. **Smooth curve after the rise.** Removing the stream term from NO2 (Time 901–1947) and from NO (Time 1001–1930) leaves `A*(1 - exp(-(Time-1-t0)/tau))` to a maximum residual of 5.13e-05 over 1,047 and 930 values. NO2: A = 3009.9630, t0 = 737.19, tau = 47.1270; NO: A = 3752.1480, t0 = 700.27, tau = 140.5212. The values' SD about the fitted curve is 10.20 ppm (NO2) and 6.15 ppm (NO) without the stream term and 2.9e-05 ppm with it. Three fitted parameters per column against about 1,000 values.
5. **Last values.** NO2 at Time 1948 (published 3014.873; recipe 3010.9417) and NO at Time 1931 (published 3745.6142; recipe 3762.8748) do not follow the recipes that fit the rows before them.
6. **Onset.** With the stream term removed the series is smooth from about Time 781 (NO2) and 741 (NO) (SD of second differences: NO2 Time 781–900, 23.78 published and 0.138 with the term removed; NO Time 741–780, 17.82 and 0.351); the single-exponential form holds from Time 816 (NO2) and 930 (NO).
7. **O3.** Best absolute correlation of the O3 baseline (Time 1–700) and plateau (Time 1700–1953) with any window of the stored seed-0 draws is 0.170 and 0.263. A scan against all 1,105 seeds of the detector's MATLAB `randn` export (16,000 draws each; `screen/o3_matlab_export_scan.txt`) gives a best correlation of 0.233 (Time 1–600), 0.251 (Time 1500–1953) and 0.322 (Time 1700–1953). A recipe would give about 1.000. The full `rngdetect screen` run on the O3 stretches (`screen/o3_out/`) hit its 600 s limit with no hit, so it does not cover every generator.
8. **Timing.** The caption puts power-on at 600 s. The fitted start of the exponential rise is Time 738 (NO2) and 701 (NO).

## Not explained

- **NO2 Time 720–~900 and NO Time 713–~1000.** The rising edge. The generator term appears to continue (item 6) but the noise-free curve is not a single exponential there, so these cells are not reproduced.
- **NO2 Time 901–1758 and NO Time 1001–1930.** Described by item 4 with fitted curve parameters, not reproduced from a round recipe. The curve ends are 3009.963 and 3752.148, both with three decimals. Where the NO2 curve has converged (Time 1759 onward) it reduces to the claimed constant. NO has not converged within the sheet.
- **Last values** of NO2 (Time 1948) and NO (Time 1931), item 5.
- **O3 column**, all rows: not matched by any stream checked (item 7); other generators are not excluded.
- **Why** the segments sit at different stream positions (NO2 baseline 11505, NO2 plateau 8799, NO baseline 11456, NO plateau 11439) and why the NO2 plateau term has a negative scale.
- **How the values entered the paper.** A reproduced value does not show how it got there. A processed-signal or smoothing step by the authors, or a simulated trace used as a placeholder, would each be consistent with what is documented here.

## Open checks

- Run `replay.m` in MATLAB. It regenerates the draws with `rng(0); randn(13500,1)` and reports how many equal the stored file. This was not run in MATLAB here (no MATLAB on the machine); under Octave it uses the stored draws.
- Compare with the instrument's raw trace and with the plotted Fig. 1e (not done).
- The original screen tested 53 sequences in this workbook and flagged only these two columns (`screen/rngdetect_run_meta.json`); the other sheets were not searched further by hand.

## Technical notes

- MATLAB's `randn` is a ziggurat transform of its Mersenne Twister; NumPy and Octave do not give its values (Octave's `randn` with the same state starts 0.7166, 1.2493, -0.8508, not 0.5377, 1.8339, -2.2588). `matlab_randn_seed0_draws.txt` therefore holds the first 13,500 draws of `rng(0); randn(16000,1)`, exported from MATLAB R2026b with the detector's export script. `replay.py` reads that file and needs only NumPy.
- Stream positions count `randn` draws, not 32-bit words.
- `rng(0)` is MATLAB's default stream (Mersenne Twister, seed 5489 internally).

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_70272_MOESM3_ESM.xlsx [Figure 1e], column 'NO2 Conc. (ppm)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 11505–12223 | — of 719 |
| F1B2 | 41467_2026_70272_MOESM3_ESM.xlsx [Figure 1e], column 'NO Conc. (ppm)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 11456–12167 | — of 712 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `fig1e.csv` | sheet "Figure 1e" of the Source Data, transcribed (all 2,015 rows) |
| `transcribe.py` | rebuilds `fig1e.csv` from `sources/` (needs openpyxl) |
| `matlab_randn_seed0_draws.txt` | first 13,500 draws of MATLAB's `rng(0); randn` |
| `replay.py` | recomputes the claimed cells (NumPy) and writes `compare.csv` |
| `replay.m` | the same in MATLAB; under Octave it reads the stored draws |
| `compare.csv` | published, generated and difference for each claimed row |
| `checks.py` | the supporting observations above (needs scipy) |
| `screen/` | the original `rngdetect` run metadata and findings; the O3 checks (`o3_columns.csv`, `o3_out/`, `scan_o3_matlab_export.py`, `o3_matlab_export_scan.txt`) |
| `requirements.txt`, `.gitignore` | dependencies; `sources/` is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was supported by the 2023 National Key Research and Development Program of China (2023YFE0120900) and Office of Fusion Energy Sciences General Plasma Science program (Award Number DE-SC-0020232)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
