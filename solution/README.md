# Task 3.6 · Autonomous CNT characterization

The agent drives the organizer’s `temtwin` simulator and produces diameter distributions in the organizer’s NPZ format. It conducts a wide survey, nominates elongated features from camera pixels, centers promising locations using image shift, and selects magnification, defocus and exposure for the next measurement. It blanks the beam during stage motion and uses 80 kV in the simulator.

## Public benchmark

The [organizer’s scorer](results/benchmark/organizer_scores.txt) evaluated all 25 public specimens. Each imaging policy had a 12-frame budget.

| Policy | Mean final Wasserstein-1 (nm) | Mean instrument time (s) |
| --- | ---: | ---: |
| Active survey and targeted imaging | **1.499** | **20.86** |
| Fixed high-magnification fields | 1.697 | 36.80 |
| Reactor log only | 1.701 | 0.00 |

Active imaging reduced mean error by 12% and instrument time by 43% relative to fixed imaging. It contributed 37 confidence-filtered measurements across 12 specimens. The median visible segment length among those measurements was 18 nm. The remaining specimens retained their reactor-log distributions.

[Wasserstein distance over instrument time](results/benchmark/wasserstein_vs_time.png) carries the last available estimate forward after a run ends.

## Run locally

From this directory, the local runtime and runner are ready on this Mac.

```sh
./run.sh --samples S4 S8 S15 --frames 12 --pixels 384 \
  --policies active fixed prior --calibration results/calibration.json --out results/check

./run.sh --frames 12 --pixels 384 --policies active fixed prior \
  --calibration results/calibration.json --out results/reproduction

python3 report.py results/reproduction --plot
```

Set `TEM_PYTHON` to an interpreter with NumPy and SciPy if needed. The report also uses Matplotlib for plots. For a fresh install, create a Python environment, install `numpy scipy matplotlib` and `tomli` for Python before 3.11, then use `python3 -m pip install ../../../repositories/cab-ucf/tem_sim/py`. The TEM extension requires Rust. Use `--no-score` for blind prediction and `--save-frames` to retain the camera inputs.

### Prior and stopping options

- `--prior {mixture,rbf}` — prior model. **`mixture` (default)** is a
  parametric-mixture prior: it places the main CNT population at 
  `0.85 x catalyst_nm` (log-width σ ≈ 0.24) and, when that median is below 
  ~2.5 nm, adds a double-wall peak at `1.35x` with weight `0.6 x feed`. 
  Its five constants are fitted on the training distributions only. 
  `rbf` keeps the legacy kernel-ridge prior.
- `--max-empty-surveys N` — return the prior after `N` consecutive surveys
  that nominate no target, so budget is not wasted on specimens where
  imaging is unlikely to help. Off by default.
- `--min-expected-gain NM` — raise the early-stop threshold so the run ends
  once two successive successful fields change the CDF by less than `NM`.

## Measurement and validation

- At zero instrument seconds, the agent predicts diameter quantiles from the reactor log using the 33 organizer training specimens. Target geometry is used only by the simulator and the separate scoring code.
- At high magnification, the detector looks for persistent parallel wall fringes and converts their spacing using the frame’s pixel-size readout. It estimates projected length from the contiguous visible wall segment and flags clipping at the detector boundary.
- The training audit matched image detections to simulator tubes. It fitted a wide-tube outer-diameter correction and selected the confidence threshold and image weight by leave-one-specimen-out evaluation. The calibrated estimate retains prior mass for poorly visible tubes. Calibration is used in the reported distribution. The acquisition decisions use the raw image measurements.
- The fixed control samples predetermined fields with the same high-resolution detector and calibration. The reactor-log control acquires no frames. Comparisons use the same specimens and a maximum of 12 camera frames per imaging policy. Acquisition time includes stage motion and camera exposure from an already loaded specimen.

## Literature measurement protocol (`--detector protocol`)

The default detector follows the published TEM practice for measuring nanotube
diameters, instead of the legacy "strongest paired fringes" rule.

- **Two diameters per tube.** The two strongest dark minima across the tube are
  the wall bands; their centre-to-centre spacing is the **inner** diameter.
  The **outer** diameter is read at the outer edge of each wall band, where the
  contrast rises steepest into the bright Fresnel fringe outside the wall. The
  next dark minima further out ("outermost minima") are recorded separately as
  `outer_minima_diameter_nm`. `Tube.diameter_nm` reports the outer diameter.
- **Scherzer setting.** Measurement optics use the extended Scherzer defocus
  `-1.2 sqrt(Cs lambda)`: −77.5 nm at 80 kV and −83.7 nm at 60 kV with Cs = 1 mm.
  `--voltage-kv 60` switches the whole run (including `ht` in `acquire`) to 60 kV
  and recomputes the defocus; `--detector legacy` restores the old fixed
  −28/−42/−65 nm recipes for comparison.
- **Straight-segment check.** The matched segment is split into three
  longitudinal blocks and re-measured with the full-segment wall positions as
  hints. A tube is accepted only if both diameters and the wall centre repeat
  in all three blocks, so bent, broken or overlapping tubes are rejected.
- **Suspended check.** Detected tube strips are geometrically masked out and the
  remaining background is scored for amorphous-film speckle in the 0.5–1.4 /nm
  band, normalised against clean vacuum frames. Tubes over a hole score near
  zero; tubes lying on support film score higher and are flagged
  `suspended=False`.
- **FFT cross-check.** The wall-to-wall repeat distance is re-derived from the
  autocorrelation of the transverse profile and compared with the direct
  reading; a mismatch sets `fft_ok=False`.

`require_straight`, `require_fft` and `require_suspended` control which checks
reject a detection rather than only flagging it (straightness is required by
default).

## Validation: old detector vs protocol

`python3 validate_protocol.py --frames 3` runs both detectors on the **same**
camera frames. All 33 training specimens, 3 target fields each (99 frames) at
Scherzer defocus, 80 kV. Every detection is matched geometrically to a simulator
`truth.tubes` segment and compared with the true outer *and* inner diameters.
Results in [`protocol_validation.json`](../output/results_data/protocol_validation.json)
and `protocol_validation.csv`.

| | Legacy detector | Protocol detector |
| --- | ---: | ---: |
| Detections / matched | 168 / 158 (94%) | 158 / 144 (91%) |
| vs true **outer** — bias | **−1.44 nm** | **+0.13 nm** |
| vs true **outer** — MAE | 1.47 nm | 0.19 nm |
| vs true **inner** — bias | +0.50 nm | +0.15 nm |
| vs true **inner** — MAE | 0.59 nm | 0.22 nm |

By true outer diameter (MAE against the outer diameter):

| True outer | n | Legacy | Protocol |
| --- | ---: | ---: | ---: |
| 0–2 nm | 18 / 13 | 0.27 nm | 0.43 nm |
| 2–4 nm | 28 / 22 | 0.83 nm | 0.24 nm |
| 4–6 nm | 4 / 7 | 0.90 nm | 0.13 nm |
| ≥6 nm | 108 / 102 | 1.86 nm | 0.15 nm |

The legacy detector locks onto the two strongest fringes, which on multi-wall
tubes are the *innermost* walls, so it effectively reports the inner diameter
and under-reads the outer diameter by more the thicker the tube. On single-wall
tubes (outer = inner) the two detectors agree, and below 2 nm the legacy reading
is slightly closer because the protocol's outer-edge search adds about +0.4 nm
on walls separated by only a pixel or two.

Check pass rates on matched protocol detections: straight 100%, FFT 90%,
suspended 71% (many training fields genuinely sit on support film), all three
65%, mean confidence 0.94.

Limitations of this validation: it is an offline detector-accuracy test, not an
end-to-end scoring run — ground truth is used to pick targets and to match
detections. Segment-level recall (0.24 legacy, 0.22 protocol over 644 truth
segments in frame) counts every truth segment in the field, including ones too
faint, too short or too overlapped to be measurable. The suspended-check
reference table is calibrated on simulator vacuum frames at 80 kV and would need
re-measuring on a real microscope or at 60 kV.

## Outputs

- [Benchmark](results/benchmark/) contains the distributions, instrument-time traces, detection metadata, plot, and organizer scores.
- [Training calibration](results/calibration.json) records the fitted width correction and weighting. [Training audit](results/training_audit.csv) lists the paired-wall detections and accessible simulator matches. To reproduce it, run `python3 calibrate.py --frames 12 --survey-c2 20.0 --out audit.csv` with `temtwin` importable, then `python3 fit_calibration.py audit.csv calibration.json`. The archived audit uses the original survey intensity setting of 20.0. The final agent uses 20.8 after a training-only comparison of target yield.
- `trace.csv` records Wasserstein-1 distance, instrument seconds, settings and detections after each frame. `tubes.csv` records apparent and calibrated diameters, visible lengths, confidence and coordinates.

On crowded or faint fields, fringes can merge, disappear, or be confused with the support. No image update is made when the detector yields no acceptable pair. Length values describe the visible projected segment. Full contour lengths, live microscope behavior, and the encrypted final set have yet to be verified.
