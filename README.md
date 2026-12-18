# Autonomous TEM Carbon Nanotube Characterization

**Microscopy Hackathon 3 · Challenge 3.6** — estimate nanotube diameter distributions from 12 camera frames per specimen.
**Team:** Dinesh Krishnakumar, Sritej Kumbar — TU Darmstadt

### ▶ Start here: [**2-page summary (PDF)**](output/HACKATHON_2Page_Summary.pdf)

Everything below is detail. For depth, read the [40-page full report](output/CNT_3_6_Full_Report.pdf).

---

## The result

The reactor log does most of the work. Imaging only helps once the detector measures diameters the way the TEM literature does.

**3 seeds (11, 19, 23) × 25 held-out specimens, 12 frames, 80 kV:**

| Strategy | W1 (nm) | 95% CI | Paired vs prior |
|---|---:|---|---|
| Prior (reactor log only) | 0.437 | 0.284–0.600 | baseline |
| **Active + Bayesian update** | **0.383** | 0.250–0.525 | **−0.054 nm (−0.111 to −0.012)** |
| Active + CDF blend update | 0.527 | 0.388–0.673 | +0.090 nm (worse) |
| Fixed high-magnification fields | 0.748 | 0.639–0.879 | +0.312 nm (worse) |

Better on 15 of 25 specimens, worse on 8, tied on 2, and improves all three seeds. The gain is **12% of the prior's error — small but statistically significant**, not a large win.

The switch that made it work: the old detector locked onto the inner walls of multiwall tubes. Measuring the outer wall edge at Scherzer defocus cut outer-diameter error from **1.47 to 0.19 nm MAE** (99 identical frames, matched to simulator truth), which flipped the Bayesian update from "not significant" to a real gain.

## How it works

1. **Prior** — reactor log → mixture distribution (0.85 × catalyst rule; constants fitted on training only)
2. **Survey** — low-mag frames on a seeded grid; find line-like features
3. **Target** — image-shift to a candidate; pick Thin/Balanced/Wide optics
4. **Measure** — protocol detector: wall minima (inner), wall edge into the Fresnel fringe (outer), plus straight/FFT/suspended checks
5. **Update** — Bayesian posterior on spread and second population; repeat or stop

## Honest limits

- Only **3.7 tubes measured per run**; 24% of active runs find no tube at all.
- Detector recall is still ~22% of truth segments, and ~70% of the frame budget goes to surveys.
- Internal held-out W1 against simulator quantiles — not a new organiser encrypted-set score.

## Run it

```bash
~/temenv/bin/python -m pytest tests/ -q          # 43 passed, no simulator needed

~/temenv/bin/python solution/agent.py \          # needs temtwin, see SETUP.md
  --data /path/to/tem_cnt_data --split eval --samples S4 S8 S15 \
  --policies active prior --prior mixture --update posterior \
  --detector protocol --frames 12 --pixels 384 --seed 19 --out results/check
```

Writes `active.npz` (1000 diameter quantiles per specimen), `trace.csv` and `tubes.csv`. Works on your own dataset — layout and blind-run instructions in [SETUP.md](SETUP.md).

## Repository

| Path | Contents |
|---|---|
| `output/` | PDFs, video, result tables (`results_data/`) and figures |
| `solution/` | The agent: `agent.py`, detector `measure.py`, prior `prior.py`, physics `physics.py` |
| `tests/` | 43 unit tests |
| `archive_code/` | Report builders, multi-seed evaluation, archived originals |

Also in `output/`: [protocol report](output/TEM_Diameter_Protocol_Report.pdf) (why the detector changed) and [imaging-artifact study](output/TEM_Twin_Artifacts_Report.pdf) (measured defocus, beam damage, support film, tilt). The video, technical guide and notebook document the earlier legacy-detector baseline. Written details: [HACKATHON_SUMMARY.md](HACKATHON_SUMMARY.md), [solution/README.md](solution/README.md), [docs/](docs/).

Simulator: <https://github.com/cab-ucf/tem_sim> · Datasets: <https://github.com/cab-ucf/tem_cnt_data>
