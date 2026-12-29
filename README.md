# Reproducing data in "Vehicle Sideslip Angle Estimation Using Deep Reinforcement Learning Combined with Unscented Kalman Filter" with a random number generator

**Summary**

- All 973 values of the `rollangle` column of Table S1, "Test Data under Steady-State Cornering Condition" (Supplementary Materials, pages 1–21), equal a step-shaped level plus 0.2 × `randn`, where `randn` is MATLAB's normal generator after `rng(21)`, drawn once per row in table order. Every generated value, printed the way the table prints numbers, gives exactly the published text.
- The level moves in steps of 0.02° and changes by at most one step between consecutive rows (265 runs). It is held in single precision before the noise is added; 15 of the 973 cells need that to round to the printed digits.
- The paper presents Table S1 as measured test data from the test vehicle, and plots it as the "test" curve against the 8-DOF model in Figure 2b, "Validation results of steady-state cornering condition". It does not say that any test values were simulated or had noise added.
- The pink "test" line of Figure 2b follows Table S1 more closely than the same levels with other noise draws: in 383 of 608 pixel columns its middle lies within 0.08° of Table S1, against 194–237 columns for eight other seeds.
- No other column of the 14 supplementary tables (including Table S1's `ay` column) is reproduced by the streams searched.

## Paper

Liguang Wu, Wei Wang, Penghui Li, Yueying Zhu. "Vehicle Sideslip Angle Estimation Using Deep Reinforcement Learning Combined with Unscented Kalman Filter". *Sensors* 25(24), 7489 (2025). DOI: [10.3390/s25247489](https://doi.org/10.3390/s25247489). Europe PMC: [PMC12736524](https://europepmc.org/article/PMC/PMC12736524).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the Supplementary Materials from the article page, <https://www.mdpi.com/article/10.3390/s25247489/s1> (also in the PMC Open Access copy, `sensors-25-07489-s001.zip`, which holds `sensors-4007953-supplementary.pdf`). Open the PDF at page 1: Table S1, "Test Data under Steady-State Cornering Condition", has the columns `Time`, `ay` and `rollangle` and runs to page 21 (973 rows, Time 0.01 to 9.73). The reproduced cells are the whole `rollangle` column. `table_s1_steady_state_cornering.csv` in this repository is a transcription of all of Table S1 (with the PDF page of each row), so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Sensors-2025-PMC12736524-10.3390--s25247489-steady-cornering-roll-angle.git
   cd Sensors-2025-PMC12736524-10.3390--s25247489-steady-cornering-roll-angle
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay rebuilds MATLAB's `randn` (the ziggurat method) on the raw 32-bit outputs of the Mersenne Twister, which NumPy's legacy `RandomState(21)` supplies unchanged between NumPy versions. `replay.m` needs GNU Octave or MATLAB.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Table S1 rollangle, rows 1-973: level + 0.2 * z, z = MATLAB randn after rng(21), draws 0-972
   first draws z(1:4): -1.9457 -0.7922 0.2342 -2.7008
   within half a unit of the last printed digit: 973 of 973
   largest |published - generated|: 4.99e-06
   973 of 973 cells reproduced (generated value printed as Excel General, 8 characters, equals the published text).
   ```
   Success is the last line `973 of 973 cells reproduced ...` and exit status 0. It writes `compare.csv`, with the published value, the generated value and their difference for every row.
5. **Check it by hand, without this repository's code.** In MATLAB:
   ```matlab
   rng(21)
   z = randn(8, 1);
   x = 0.1 + 0.2 * z(4:8);    % rows 4-8 of Table S1, where the level is 0.10
   fprintf('%.6f\n', x)
   ```
   Output, computed from draws 4–8 of `rng(21); randn` as exported by MATLAB itself (`rngdetect_replay_kit/matlab_matlab_normal_seed21_3-16.txt`):
   ```
   -0.440167
   -0.124812
   -0.063516
   -0.081730
   0.183028
   ```
   These equal Table S1, page 1, `rollangle` at Time 0.04 (−0.44017), 0.05 (−0.12481), 0.06 (−0.06352), 0.07 (−0.08173) and 0.08 (0.183028), each printed to 8 characters. (GNU Octave's own `randn` is a different algorithm and gives other numbers.)
6. **The other language.** `octave --no-gui replay.m` (or `replay.m` in MATLAB) prints, as its last line, `973 of 973 cells reproduced in MATLAB/Octave (printed as Excel General, 8 characters).`

## Table S1

Table S1 is the first of 14 tables in the supplementary PDF. Tables S1, S3 and S5 are captioned "Test Data" (steady-state cornering, double lane change, central area steering); Tables S2, S4 and S6 are the "8-DOF Data" for the same conditions; Tables S7–S14 are DRL-UKF results. Table S1 samples every 0.01 s; Table S2 every 0.025 s.

What the paper says about these data:

- 2.3. Validation of Model Effectiveness: "The established vehicle model is validated using steady-state cornering, steering angle pulse, and central zone steering operating conditions." and "The same conditions as those of the test vehicle, such as vehicle speed and steering wheel angle (converted to wheel angle), are input into the vehicle model. A comparison between the model simulation results and the vehicle test results is shown in Figure 2, Figure 3 and Figure 4. It can be seen from the above comparisons that the 8-DOF model proposed in this paper is in good agreement with the key indicators of the actual vehicle."
- Figure 2 caption: "Validation results of steady-state cornering condition: (a) lateral acceleration; (b) body roll angle." Panel b's legend names the two curves "test" and "8-DOF".
- Supplementary Materials: "Table S1. Test Data under Steady-State Cornering Condition; Table S2. 8-DOF Data under Steady-State Cornering Condition".
- Data Availability Statement: "The original contributions presented in this study are included in the Supplementary Materials."

The paper's simulations are the 8-DOF model (Table S2 for this condition) and a Carsim/Simulink co-simulation for the observer. Section 3.2.1, Initialization Parameters, lists sensor noise levels for the filter's covariance matrices (for the measured roll angle, 0.1°/s). No sentence says that noise was added to the test data or that Table S1 was generated.

## Finding

One MATLAB program generates the whole column. It draws 973 standard normal numbers after `rng(21)` and adds 0.2 times each, in order, to a level that moves in steps of 0.02°:

```matlab
% Table S1, rollangle column (973 rows, Time 0.01 to 9.73 s): a step-shaped level in steps of
% 0.02 deg plus 0.2 * randn, drawn in row order after rng(21).

rng(21)                     % Mersenne Twister, seed 21
z = randn(973, 1);          % one draw per table row: draws 1-973

% The level, as [level, number of consecutive rows] pairs in time order (265 runs).
runs = [
  0.12 3; 0.10 14; 0.12 1; 0.10 5; 0.12 7; 0.10 3; 0.08 1; 0.06 2;
  0.04 1; 0.02 2; 0.00 2; -0.02 2; -0.04 1; -0.06 2; -0.08 10; -0.06 2;
  -0.04 2; -0.02 2; 0.00 3; 0.02 4; 0.04 10; 0.02 56; 0.04 13; 0.02 5;
  0.00 4; -0.02 26; -0.04 8; -0.02 7; 0.00 9; 0.02 14; 0.00 1; 0.02 1;
  0.00 12; -0.02 9; -0.04 8; -0.02 4; 0.00 8; 0.02 2; 0.00 1; 0.02 2;
  0.00 2; 0.02 1; 0.00 9; 0.02 18; 0.04 1; 0.02 16; 0.04 5; 0.06 12;
  0.04 7; 0.02 10; 0.00 7; -0.02 43; 0.00 6; 0.02 7; 0.00 8; -0.02 15;
  -0.04 17; -0.06 11; -0.04 5; -0.02 2; 0.00 3; 0.02 2; 0.04 2; 0.06 2;
  0.08 2; 0.10 3; 0.12 2; 0.14 3; 0.16 3; 0.18 3; 0.20 3; 0.22 2;
  0.24 4; 0.26 2; 0.28 3; 0.30 2; 0.32 2; 0.34 3; 0.36 2; 0.38 2;
  0.40 3; 0.42 2; 0.44 4; 0.46 2; 0.48 2; 0.50 2; 0.52 2; 0.54 2;
  0.56 1; 0.58 3; 0.60 3; 0.62 2; 0.64 3; 0.66 2; 0.68 3; 0.70 3;
  0.72 1; 0.74 2; 0.76 3; 0.78 2; 0.80 2; 0.82 1; 0.84 2; 0.86 2;
  0.88 2; 0.90 2; 0.92 2; 0.94 2; 0.96 2; 0.98 3; 1.00 2; 1.02 2;
  1.04 2; 1.06 3; 1.08 2; 1.10 3; 1.12 2; 1.14 2; 1.16 2; 1.18 3;
  1.20 2; 1.22 3; 1.24 2; 1.26 2; 1.28 3; 1.30 3; 1.32 2; 1.34 2;
  1.36 3; 1.38 2; 1.40 2; 1.42 2; 1.44 2; 1.46 2; 1.48 3; 1.50 2;
  1.52 2; 1.54 2; 1.56 2; 1.58 3; 1.60 4; 1.62 2; 1.64 3; 1.66 2;
  1.68 3; 1.70 3; 1.72 2; 1.74 1; 1.76 1; 1.78 2; 1.80 3; 1.82 2;
  1.84 2; 1.86 2; 1.88 2; 1.90 7; 1.92 3; 1.94 3; 1.96 2; 1.98 2;
  2.00 2; 2.02 1; 2.04 1; 2.06 1; 2.08 2; 2.10 1; 2.12 2; 2.14 2;
  2.16 2; 2.18 2; 2.20 1; 2.22 2; 2.24 3; 2.26 3; 2.28 2; 2.30 3;
  2.32 2; 2.34 2; 2.36 3; 2.38 2; 2.40 3; 2.42 3; 2.44 2; 2.46 3;
  2.48 2; 2.50 2; 2.52 2; 2.54 3; 2.56 4; 2.58 2; 2.60 2; 2.62 4;
  2.64 2; 2.66 2; 2.68 4; 2.70 7; 2.72 8; 2.74 2; 2.76 2; 2.78 2;
  2.80 1; 2.82 2; 2.84 1; 2.86 3; 2.88 2; 2.90 2; 2.92 2; 2.94 3;
  2.96 1; 2.98 2; 3.00 2; 3.02 1; 3.04 1; 3.06 1; 3.08 2; 3.10 1;
  3.12 2; 3.14 1; 3.16 1; 3.18 1; 3.20 1; 3.22 2; 3.24 1; 3.26 1;
  3.28 3; 3.30 2; 3.32 2; 3.34 1; 3.36 2; 3.38 3; 3.40 2; 3.42 2;
  3.44 4; 3.46 15; 3.48 7; 3.50 3; 3.52 1; 3.50 2; 3.52 4; 3.54 2;
  3.56 1; 3.58 1; 3.60 1; 3.62 2; 3.64 2; 3.66 3; 3.68 4; 3.70 1;
  3.72 2; 3.74 2; 3.76 1; 3.78 4; 3.80 4; 3.82 4; 3.84 1; 3.86 10;
  3.88 3; 3.90 11; 3.88 1; 3.90 4; 3.92 3; 3.94 2; 3.96 2; 3.98 2;
  4.00 2;
];
level = single(repelem(runs(:, 1), runs(:, 2)));   % the level is held in single precision

% rollangle = level + 0.2 * z (added in double precision)
rollangle = double(level) + 0.2 * z;

% Table S1 prints each value in Excel's General format, 8 characters wide.
dlmwrite('generated_rollangle.csv', rollangle, 'precision', '%.15g');
```

- **Noise.** Normal, standard deviation 0.2° (`0.2 * randn`), one draw per row.
- **Stream positions.** Draws 0–972 (0-based) of a fresh `rng(21)` stream, row *i* of the table taking draw *i* − 1. No draw is skipped.
- **Level.** A step trace in multiples of 0.02°, from −0.08° to 4.00°; it stays between −0.08° and 0.12° up to 4.5 s and then rises. `derive_levels.py` reads it off the table as published − 0.2 × draw, rounded to 0.02, and writes `levels.csv`. It is close to, but not the same as, the 8-DOF curve of Table S2 (observation 7 below).
- **Printing.** Table S1 shows each value as Excel's "General" format does in an 8-character cell (5 decimals for negative values below 1 in size, 6 otherwise, trailing zeros dropped).
- No column is derived from another. The paper does not say that these values were simulated.

See "How to reproduce" for running and checking it.

## Published vs generated values

The first 8 rows, the first row of every second PDF page and the last 5 rows; `compare.csv` has all 973. "Generated" is the exact output printed as the table prints it; "diff" is published − generated before that rounding.

| row | PDF page | Time (s) | draw | level | rollangle, published | rollangle, generated | diff |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0.01 | 0 | 0.12 | -0.26915 | -0.26915 | -3.22e-06 |
| 2 | 1 | 0.02 | 1 | 0.12 | -0.03844 | -0.03844 | -3.95e-06 |
| 3 | 1 | 0.03 | 2 | 0.12 | 0.166837 | 0.166837 | 1.16e-07 |
| 4 | 1 | 0.04 | 3 | 0.1 | -0.44017 | -0.44017 | -2.53e-06 |
| 5 | 1 | 0.05 | 4 | 0.1 | -0.12481 | -0.12481 | 1.99e-06 |
| 6 | 1 | 0.06 | 5 | 0.1 | -0.06352 | -0.06352 | -3.63e-06 |
| 7 | 1 | 0.07 | 6 | 0.1 | -0.08173 | -0.08173 | -2.04e-07 |
| 8 | 1 | 0.08 | 7 | 0.1 | 0.183028 | 0.183028 | 3.35e-07 |
| 93 | 3 | 0.93 | 92 | 0.02 | -0.12176 | -0.12176 | 2.95e-06 |
| 189 | 5 | 1.89 | 188 | -0.04 | -0.21919 | -0.21919 | 4.27e-07 |
| 285 | 7 | 2.85 | 284 | 0.02 | -0.28894 | -0.28894 | -2.31e-06 |
| 381 | 9 | 3.81 | 380 | -0.02 | 0.047439 | 0.047439 | -3.72e-07 |
| 477 | 11 | 4.77 | 476 | 0.04 | -0.11774 | -0.11774 | 1.67e-06 |
| 573 | 13 | 5.73 | 572 | 0.84 | 1.172124 | 1.172124 | -3.72e-07 |
| 669 | 15 | 6.69 | 668 | 1.68 | 1.595675 | 1.595675 | 1.62e-07 |
| 765 | 17 | 7.65 | 764 | 2.54 | 2.545461 | 2.545461 | 1.18e-07 |
| 861 | 19 | 8.61 | 860 | 3.42 | 3.332284 | 3.332284 | -3.84e-07 |
| 957 | 21 | 9.57 | 956 | 3.9 | 4.097763 | 4.097763 | -9.69e-08 |
| 969 | 21 | 9.69 | 968 | 3.96 | 4.346599 | 4.346599 | -2.02e-07 |
| 970 | 21 | 9.7 | 969 | 3.98 | 3.556196 | 3.556196 | 2.32e-07 |
| 971 | 21 | 9.71 | 970 | 3.98 | 3.984982 | 3.984982 | -3.78e-07 |
| 972 | 21 | 9.72 | 971 | 4 | 3.748616 | 3.748616 | 3.09e-07 |
| 973 | 21 | 9.73 | 972 | 4 | 4.006314 | 4.006314 | -4.64e-07 |

## Figure 2 compared with Table S1 and Table S2

Figure 2b is a raster image in the article PDF (page 10). `make_overlays.py` calibrates its axes from the labelled ticks at the frame (Time 0 and 10 s, roll angle −1 and 5°; 1 pixel = 0.026°), finds the pink "test" line and the blue dashed "8-DOF" line by colour, and compares them column by column with the tables.

| panel | plotted | file values | pixel columns | agree | tolerance | same levels, other seeds: agree |
|---|---|---|---:|---:|---|---:|
| Fig. 2b | pink 'test' line (middle of the line in each pixel column) | Table S1 rollangle, 973 values (973 reproduced) | 608 | 383 | 3 px (0.079 deg) | 194-237 |
| Fig. 2b | dashed blue '8-DOF' line (middle of the dash in each pixel column) | Table S2 rollangle, 390 values (none reproduced) | 438 | 438 | 3 px (0.079 deg) | – |

- **Test line (Table S1).** The pink line has the same shape as Table S1: flat with spikes up to about ±0.5° until 4.5 s, then rising to about 4° at 9.7 s. In 383 of 608 pixel columns the middle of the line is within 3 pixels (0.08°) of the middle of Table S1's values in that column (median offset 2.2 pixels). The same levels with the noise of eight other seeds agree in 194–237 columns (median offset 3.9–4.6 pixels), so the figure follows Table S1's own noise draws. The image is 728 pixels wide for 973 samples, and narrow spikes are drawn shorter than the table's values, so not every column agrees.
- **8-DOF line (Table S2).** The dashed blue line is within 3 pixels of Table S2's rollangle in all 438 pixel columns where it is visible.

## Figure overlays

Left: the published panel. Right: the same panel with Table S1's rollangle (red; all 973 values reproduced by the generator) and Table S2's rollangle (blue, under the published dashed line) drawn in the figure's own axis calibration.

![Fig. 2b: published, and with the Table S1 and Table S2 values drawn on top](overlays/figure_2b_overlay.png)

Fig. 2b of Wu et al. 2025 (CC BY 4.0), with the Table S1 and Table S2 values drawn on top.

## Supporting observations

`python checks.py` prints:

```
1. Table S1 has 973 rows on PDF pages 1-21, Time 0.01 to 9.73 s in steps of 0.01 s (all 972 steps equal: True).
2. rollangle - 0.2 * z (z = MATLAB randn after rng(21), row i <-> draw i) lies within 4.99e-06 of a multiple of 0.02 in all 973 rows; the printed values carry 4 to 6 decimals, so the half-unit of the last printed digit is 5e-5 to 5e-7. With the level as a double, 958 of 973 rows are within that half-unit; the other 15 are within it once the level is held in single precision (replay.py).
3. For comparison, with randn after rng(s) for s in 1, 2, 3, 7, 20, 22, 42, 5489, or with rng(21) and a scale of 0.1, 0.19, 0.21 or 0.25 instead of 0.2, at most 3 of 973 rows lie within 1e-5 of a multiple of 0.02 (expected by chance: about 1).
4. The level (levels.csv) has 265 runs from -0.08 to 4.00 deg; between consecutive rows it changes by +0.02 229 times, by -0.02 35 times and never by more. It stays between -0.08 and 0.12 deg up to 4.5 s, then rises to 4.00 deg at 9.73 s.
5. rollangle minus level: mean 0.0020, SD 0.2052 deg (0.2 x the SD of the draws, 1.0261).
6. Printed form: 973 of 973 generated values, written in Excel's General format in an 8-character cell, give exactly the published text (published lengths [5, 6, 7, 8] characters; shorter ones end in zeros that General drops).
7. Table S2 (8-DOF, 390 rows every 0.025 s), interpolated to Table S1's times, differs from the level by mean 0.035, SD 0.068, largest |difference| 0.243 deg: the level is not the 8-DOF output rounded to 0.02.
8. Table S1 ay: all 973 values are multiples of 0.005 (largest deviation 2.3e-13); the column is not reproduced by any stream tried (search_other_columns.py; screen/).
9. Fig. 2b, pink 'test' line (middle of the line in each pixel column): 383 of 608 pixel columns within 3 px (0.079 deg) of Table S1 rollangle, 973 values (973 reproduced); median |offset| 2.2 px. The same levels with other noise draws agree in 194-237 columns (median |offset| 3.9-4.6 px).
10. Fig. 2b, dashed blue '8-DOF' line (middle of the dash in each pixel column): 438 of 438 pixel columns within 3 px (0.079 deg) of Table S2 rollangle, 390 values (none reproduced).
```

## Earlier versions

A Europe PMC search for the authors and for the paper's topic (sideslip angle, deep reinforcement learning, unscented Kalman filter) found no preprint, thesis or conference version.

## Not explained

- **Table S1 `ay`.** All 973 values are multiples of 0.005 and none is reproduced. `search_other_columns.py` (output in `screen/search_other_columns_output.txt`) and a CPU `rngdetect screen` of the six test-data columns of Tables S1, S3 and S5 (`screen/test_data_columns/`) find no stream behind it; the screen's 27 hits are all windows of the rollangle column. Figure 2a, which plots it, was not compared.
- **Tables S2–S14.** None of their 33 columns matches MATLAB `randn` or `rand` for the 16 seeds searched (offsets 0–11,800), in the first or last 200 rows. Other generators, seeds or recipes were not tried beyond the original screen.
- **Where the level comes from.** The level is a smooth step trace with 0.02° resolution, stored in single precision. It is not Table S2 rounded (differences up to 0.24°). Whether it is a recorded signal or something else cannot be told from the paper.
- Some cells of Tables S7–S12 are printed as `#######` (a value too wide for its cell); they are kept as text in `supplementary_tables/`.

## Open checks

- Compare Figure 2a (lateral acceleration) with Table S1 `ay`, and Figures 3–4 with Tables S3–S6.
- The original data file behind Table S1 (an Excel sheet, from the printed format) is not public.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-file screen, 2026-12-19).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- **MATLAB's `randn`.** `rng(21)` seeds the Mersenne Twister with 21 (the same state as NumPy's `RandomState(21)`). `randn` turns pairs of 32-bit outputs into normal draws with a 256-layer ziggurat; `replay.py` and `zig_randn_from_state.m` rebuild it. Its 973 draws agree with draws exported from MATLAB to within 6e-15, and with those draws all 973 cells also print as published.
- **Single-precision level.** With the level as an exact double (e.g. 0.08), 15 rows land just past a rounding boundary (for example row 482: 0.4306765 would print as 0.430677, published 0.430676). With `single(0.08)` = 0.0799999982 added to the double-precision noise, all 973 rows print as published. Doing the whole sum in single precision does not reproduce them (29 rows differ).
- **Rounding rule.** `replay.py` counts a cell only when the generated value, formatted as Excel's General format in an 8-character cell, gives the same text as the table; all 973 are also within half a unit of the last printed digit.
- **The screen's blocks.** The screen matched 27 windows of the column, each as a constant plus 0.2 × draw ("Generator details" below; 397 values). They are pieces of this one stream at row = draw, overlap one another and cover 318 distinct rows; this repository reproduces all 973. For `matlab:normal` the kit reads draws exported from MATLAB itself rather than NumPy's polar method.
- **Search method.** If two consecutive rows share a level, (value₂ − value₁)/(draw₂ − draw₁) equals the scale 0.2 exactly; `search_other_columns.py` counts repeated ratios over all stream offsets.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.1 + 0.2 * draw` | — | 3–16 | 14 of 14 |
| F2B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `-0.04 + 0.2 * draw` | — | 436–452 | 17 of 17 |
| F2B2 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `-0.06 + 0.2 * draw` | — | 453–463 | 11 of 11 |
| F3B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `3.46 + 0.2 * draw` | — | 866–880 | 15 of 15 |
| F3B2 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `3.46 + 0.2 * draw` | — | 871–880 | 10 of 10 |
| F4B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.02 + 0.2 * draw` | — | 79–91 | 13 of 13 |
| F4B2 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `-0.08 + 0.2 * draw` | — | 46–55 | 10 of 10 |
| F4B3 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.04 + 0.2 * draw` | — | 69–78 | 10 of 10 |
| F5B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `3.8599999 + 0.1999998 * draw` | — | 933–942 | 10 of 10 |
| F5B2 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `3.9000001 + 0.2000001 * draw` | — | 946–955 | 10 of 10 |
| F5B3 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `3.8599999 + 0.1999998 * draw` | — | 933–942 | 10 of 10 |
| F5B4 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `3.9000001 + 0.2000001 * draw` | — | 946–954 | 9 of 9 |
| F6B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.02 + 0.2 * draw` | — | 92–134 | 43 of 43 |
| F6B2 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.02 + 0.2 * draw` | — | 104–133 | 30 of 30 |
| F6B3 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.02 + 0.2 * draw` | — | 92–102 | 11 of 11 |
| F7B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `-0.02 + 0.2 * draw` | — | 157–182 | 26 of 26 |
| F8B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.02 + 0.2 * draw` | — | 207–220 | 14 of 14 |
| F8B2 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0 + 0.2 * draw` | — | 223–234 | 12 of 12 |
| F8B3 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0 + 0.2 * draw` | — | 198–206 | 9 of 9 |
| F8B4 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0 + 0.2 * draw` | — | 226–234 | 9 of 9 |
| F9B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0 + 0.2 * draw` | — | 272–280 | 9 of 9 |
| F10B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.02 + 0.2 * draw` | — | 300–315 | 16 of 16 |
| F10B2 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.02 + 0.2 * draw` | — | 284–298 | 15 of 15 |
| F10B3 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.06 + 0.2 * draw` | — | 321–331 | 11 of 11 |
| F11B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `-0.02 + 0.2 * draw` | — | 357–379 | 23 of 23 |
| F11B2 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `0.02 + 0.2 * draw` | — | 340–349 | 10 of 10 |
| F12B1 | sensors-4007953-supplementary.pdf, Table S1 rollangle | `matlab:normal`, seed 21, value = `-0.02 + 0.2 * draw` | — | 380–399 | 20 of 20 |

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
| `README.md` | this file |
| `table_s1_steady_state_cornering.csv` | Table S1 transcribed (row, PDF page, Time, ay, rollangle) |
| `supplementary_tables/` | Tables S2–S14 transcribed, for the search and Figure 2b |
| `levels.csv` | the level of the rollangle column, as runs (written by `derive_levels.py`) |
| `derive_levels.py` | reads the level off Table S1 |
| `replay.py` | regenerates the column with NumPy and compares every cell; writes `compare.csv` |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed21_state.txt` | the same in MATLAB / GNU Octave |
| `compare.csv` | published, generated and diff for all 973 rows |
| `checks.py` | supporting observations |
| `search_other_columns.py` | searches all columns of Tables S1–S14 for level + k × draw |
| `screen/` | output of that search and of `rngdetect screen` on the test-data columns |
| `make_overlays.py`, `overlays/figure_2b_overlay.png`, `figure_comparison.csv` | Figure 2b compared with Tables S1 and S2 |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `readme_table.py` | prints the table in "Published vs generated values" |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research was funded by the Scientific research project of CATARC Automotive Test Center (Tianjin) Co., Ltd. (TJKY2527006)."
