# Autonomous TEM Carbon Nanotube Characterization

**Hackathon:** Microscopy Hackathon 3 | **Challenge:** 3.6  
**Team:** Dinesh Krishnakumar, Sritej Kumbar — TU Darmstadt  
**Goal:** Estimate tube diameter distributions from 12 camera frames

---

## The Take-Home

The reactor log does most of the work. The legacy detector then made imaging useless — but a literature TEM diameter protocol fixes its outer-width bias, and **with the protocol the Bayesian imaging update now beats the prior significantly, though modestly**.

**3 seeds (11, 19, 23) × 25 held-out specimens, 12 frames, 80 kV:**

| Strategy (protocol detector) | W1 (nm) | 95% CI | Paired vs prior |
|---|---:|---|---|
| **Prior (reactor log only)** | 0.437 | 0.284–0.600 | baseline |
| **Active + Bayesian update** | **0.383** | 0.250–0.525 | **−0.054 nm (−0.111 to −0.012)** |
| Active + CDF blend update | 0.527 | 0.388–0.673 | +0.090 nm (+0.035 to +0.151) |
| Fixed high-magnification fields | 0.748 | 0.639–0.879 | +0.312 nm (+0.219 to +0.405) |

The Bayesian update is better on 15 of 25 specimens, worse on 8, tied on 2, and improves all three seeds individually (0.370, 0.420, 0.359 vs 0.437). Under the **legacy detector** the same evaluation gave prior 0.437, Bayesian 0.417 (paired −0.019 nm, CI −0.074 to +0.025, not significant), CDF 0.470, fixed 0.437.

The gain over the prior is about 12% of its mean error, so the honest claim is small but statistically significant — not a large win. The CDF blend and fixed imaging remain worse than the prior.

---

## What Changed: Literature Diameter Protocol

The default detector (`solution/measure.py: measure_protocol`) now follows published TEM practice:

- **Inner diameter:** centre-to-centre spacing of the two dark wall minima.
- **Outer diameter:** outer edge of each wall band at the steepest rise into the bright Fresnel fringe. Stored as `Tube.diameter_nm`; the next dark minima outside are recorded separately as `outer_minima_diameter_nm`.
- **Scherzer optics:** measurement frames use extended Scherzer defocus, Cs = 1 mm: −77.5 nm at 80 kV, −83.7 nm at 60 kV (optional `--voltage-kv 60`). Magnification and exposure are unchanged.
- **Checks:** straight-segment check required by default; FFT/autocorrelation wall-spacing check and suspended-over-hole background check recorded as flags.
- **Legacy preserved:** `measure()` and `--detector legacy` restore the old detector and −28/−42/−65 nm defocus recipes.

### Detector-only validation (step 3)

Both detectors on the **same** 99 training frames (33 specimens × 3 frames at Scherzer focus, 80 kV), matched to simulator truth:

| | Legacy | Protocol |
|---|---:|---:|
| Detections / matched | 168 / 158 (94%) | 158 / 144 (91%) |
| Outer bias | −1.44 nm | **+0.13 nm** |
| Outer MAE | 1.47 nm | **0.19 nm** |
| Inner bias | +0.50 nm | **+0.15 nm** |
| Inner MAE | 0.59 nm | **0.22 nm** |
| Segment recall (644 truth segments) | 0.241 | 0.219 |

The old detector locked onto the strongest dark fringes — the inner walls of multiwall tubes — and under-read outer widths by more the thicker the tube. The protocol fixes that, but finds slightly fewer tubes and is worse below 2 nm (0.43 vs 0.27 nm outer MAE).

**Caveat:** step 4 compares the bundled protocol (new detector + Scherzer optics) against the stored legacy baseline (old detector + legacy defocus). Step 3 is the detector-only comparison on identical frames. Both are internal held-out W1 measurements, not a new organiser encrypted-set score.

---

## The Agent (5 Steps)

1. **Prior** – Reactor log (catalyst, temperature, feed, time) → parametric mixture distribution (0.85 × catalyst rule, double-wall peak, σ = 0.22)
2. **Survey** – Low-mag frame on a seeded grid; find line-like features
3. **Target** – Shift beam to a target; choose Thin/Balanced/Wide zoom
4. **Measure** – Protocol detector: wall minima for inner diameter, wall edge into Fresnel fringe for outer diameter, plus straight/FFT/suspended checks
5. **Update** – Bayesian posterior update (peak fixed by reactor log; updates spread and second population), or CDF blend; repeat or stop

---

## Results and Limitations

**Protocol 3-seed run:**
- Mean detected tubes per active run: **3.73**; **18 of 75 active runs (24%) found no tube**.
- Fixed fields: mean 2.51 tubes/run; 1 of 75 runs found none.
- Mean instrument time: active **21.2 s**, fixed **36.8 s**, prior 0 s.
- Check pass rates on matched protocol detections: straight 100%, FFT 90.3%, suspended 70.8%, all three 64.6%, mean confidence 0.94.

**Legacy detector calibration (why the old imaging failed):**
- Recall 12.2% (78 of 641 tubes in view); width bias −0.20 nm (thin) to −1.38 nm (wide).
- Legacy seed-19 budget: 213 of 299 frames (71%) were surveys; 30 of 86 targeted frames found a tube; 9 of 25 runs found none; average 2 tubes/run.

**Key insight:** with only ~3.7 tubes per run, a more accurate detector is necessary but not sufficient. The protocol makes the Bayesian update's small corrections converge in the right direction; recall, selection bias and a strong fixed baseline are the next bottlenecks.

Data:
- [`output/results_data/multiseed_eval.json`](output/results_data/multiseed_eval.json) — protocol 3×25×4 evaluation
- [`output/results_data/multiseed_paired_analysis.json`](output/results_data/multiseed_paired_analysis.json) — specimen-level paired intervals
- [`output/results_data/multiseed_eval_legacy.json`](output/results_data/multiseed_eval_legacy.json) — legacy baseline
- [`output/results_data/protocol_validation.json`](output/results_data/protocol_validation.json) — step-3 detector validation

---

## Code

**Main files:**
- `solution/prior.py` – Mixture model from reactor log and Bayesian posterior update
- `solution/measure.py` – Literature protocol detector (`measure_protocol`) and legacy detector (`measure`)
- `solution/agent.py` – Scherzer optics, `--detector protocol|legacy`, `--voltage-kv 80|60`
- `solution/validate_protocol.py` – Step-3 detector validation on identical frames
- `archive_code/multiseed_eval.py` – 3-seed evaluation with bootstrap CIs
- `tests/` – 43 unit tests (including 11 protocol tests)

**Tests:** 43 passing
```bash
~/temenv/bin/python -m pytest tests/ -q
```

---

## To Reproduce

**Unit tests (no simulator):**
```bash
~/temenv/bin/python -m pytest tests/ -q
# Output: 43 passed
```

**Full 3-seed protocol evaluation (~2.5 h, requires temtwin):**
```bash
# See SETUP.md for simulator build
~/temenv/bin/python archive_code/multiseed_eval.py \
  --cnt-data ~/repositories/cab-ucf/tem_cnt_data \
  --seeds 11 19 23 --frames 12 --pixels 384 \
  --detector protocol --voltage-kv 80
```

**Detector-only validation (step 3):**
```bash
~/temenv/bin/python solution/validate_protocol.py --frames 3
```

**Single quick run:**
```bash
~/temenv/bin/python solution/agent.py \
  --data ~/repositories/cab-ucf/tem_cnt_data \
  --split eval --policies active prior \
  --prior mixture --detector protocol --frames 12 --seed 19
```

---

## Read More

- **Video (2 min):** [`output/CNT_3_6_video.mp4`](output/CNT_3_6_video.mp4) — earlier iteration; numbers predate the protocol update
- **2-page summary (submission-ready):** [`output/HACKATHON_2Page_Summary.pdf`](output/HACKATHON_2Page_Summary.pdf)
- **Protocol report:** [`output/TEM_Diameter_Protocol_Report.pdf`](output/TEM_Diameter_Protocol_Report.pdf)
- **Imaging-artifact study:** [`output/TEM_Twin_Artifacts_Report.pdf`](output/TEM_Twin_Artifacts_Report.pdf)
- **Full report:** [`output/CNT_3_6_Full_Report.pdf`](output/CNT_3_6_Full_Report.pdf) (40 pages, including the dataset rules, the defocus/Fresnel experiment, the two detector approaches, the imaging-artifact study and the protocol results)
- **Technical guide:** [`output/CNT_3_6_Explanation_and_Improvements.pdf`](output/CNT_3_6_Explanation_and_Improvements.pdf)
- **Technical summary:** [`HACKATHON_SUMMARY.md`](HACKATHON_SUMMARY.md)
- **Agent/protocol details:** [`solution/README.md`](solution/README.md)
- **How to run:** [`SETUP.md`](SETUP.md)

---

## Why This Matters

1. **Data insight** – Diameter ∝ catalyst size (0.85×, 0.5% consistent) gives a free prior that removes ~74% of the old error.
2. **Statistics** – A mixture prior plus Bayesian update, evaluated on 3 seeds × 25 specimens with paired bootstrap intervals.
3. **Autonomous systems** – Survey → target → measure → update loop on the organiser's simulator, without ground-truth access during runs.
4. **Measurement science** – Testing the detector against simulator truth revealed the legacy detector was measuring inner walls. Fixing it with a literature protocol cut outer MAE from 1.47 to 0.19 nm and changed the end-to-end verdict for the Bayesian update from "not significant" to a small significant gain.
5. **Honest reporting** – The gain is modest (12% of prior error); 24% of active runs find no tube, and CDF blending/fixed imaging remain worse.

---

## Links

- Simulator: <https://github.com/cab-ucf/tem_sim>
- Datasets: <https://github.com/cab-ucf/tem_cnt_data>
- Challenge: Microscopy Hackathon 3, Challenge 3.6

---

**Hackathon:** December 15–17, 2026  
**Repository:** `github.com/sqldinosaur/3.6_ML4M_CNTTEM_Final`  
**Evaluation:** 3 seeds, 25 specimens, real simulator, 43 unit tests

---

*Team: Dinesh Krishnakumar, Sritej Kumbar (TU Darmstadt)*
