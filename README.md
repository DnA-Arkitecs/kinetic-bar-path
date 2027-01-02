# kinetic-bar-path

[![CI](https://github.com/DnA-Arkitecs/kinetic-bar-path/actions/workflows/ci.yml/badge.svg)](https://github.com/DnA-Arkitecs/kinetic-bar-path/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-334155)
![Zero Runtime Deps](https://img.shields.io/badge/runtime%20deps-0-14532D)
![License: MIT](https://img.shields.io/badge/license-MIT-334155)

**`60fps` `450.0 mm`-plate-calibrated barbell trajectory, velocity (`m/s`), sagittal J-curve shoulder torque, and `ATP-PCr` recovery analyzer.**

**Interactive Browser Playground (zero install):** https://dna-arkitecs.github.io/kinetic-bar-path/

![60fps Plate-Calibrated J-Curve Telemetry](assets/demo.svg)

Most gym bar-path apps draw uncalibrated pixel lines with no physical scale and no joint-torque math. Because an IPF/USAPL competition `20 kg` or `25 kg` plate has an exact **`450.0 mm` diameter**, a side-view `60fps` camera frame gives an immediate physical scale (`mm/px`) with zero external sensors.

`kinetic-bar-path` converts `60fps` `(x_px, y_px)` traces into smoothed centimeter trajectories, concentric velocity (`m/s`), sticking-point stall detection, sagittal shoulder flexion moment-arm torque deltas, and post-attempt `ATP-PCr` resynthesis estimates—and renders a clean SVG overlay.

### Run in 3 Seconds (Zero Clone Required)

```bash
# Replay the calibrated 117.5 kg (259 lb) 60fps bench J-curve autopsy via uvx:
uvx --from git+https://github.com/DnA-Arkitecs/kinetic-bar-path kinetic-bar-path --demo

# Analyze your own 60fps (x_px, y_px) CSV trace and export JSON or SVG:
uvx --from git+https://github.com/DnA-Arkitecs/kinetic-bar-path kinetic-bar-path --csv lift.csv --plate-px 354 --fps 60 --load-kg 117.5 --json
```

AI coding agents can read [`llms.txt`](llms.txt) directly for CLI flags and Python function signatures.

## Primary Biomechanics & Physiology References

1. **Madsen, N. & McLaughlin, T. (1984).** *Kinematic factors influencing performance and injury risk in the bench press exercise.* **Medicine & Science in Sports & Exercise**, `16(4): 376–381`. Driving the bar back toward the glenohumeral axis (`-x_cm`, the **J-curve**) shortens the sagittal shoulder flexion moment arm (`-27%` torque demand across a `-6.8 cm` horizontal shift) versus pressing straight up or drifting toward the hips (`+2.1 cm`).
2. **Harris, R. C. et al. (1976).** *The time course of phosphorylcreatine resynthesis during recovery of the quadriceps muscle in man.* **Pflügers Archiv**, `367(2): 137–142`. At `83 s` rest after a maximal effort, fast-phase `ATP-PCr` recovery sits near `~62%`—proving a make immediately following a failed rep is driven by **bar-path leverage correction**, not full metabolic recovery.

## Python API

```python
from kinetic_bar_path import calibrate_plate, analyze_trajectory, compare_jcurve_attempts, render_comparison_svg

cal = calibrate_plate(diameter_px=354.0, plate_diameter_mm=450.0)  # 1.2712 mm/px
attempt = analyze_trajectory(xy_pixels, cal, fps=60.0, load_kg=117.5, label="Set 1")
print(attempt.stalled, attempt.horizontal_shift_at_sticking_cm, attempt.peak_concentric_vy_ms)
```

## Tests

```bash
pytest -q
```

MIT Licensed · Built by Richman Chea ([DnA Arkitecs](https://github.com/DnA-Arkitecs), 2025 USAPL 60 kg Junior National Champion).
