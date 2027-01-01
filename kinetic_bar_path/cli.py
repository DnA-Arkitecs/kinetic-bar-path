"""CLI entrypoint for kinetic-bar-path."""
from __future__ import annotations

import argparse
import csv
import dataclasses
import json
from pathlib import Path
from typing import Optional

from . import __version__
from .demo import build_demo_report
from .physics import analyze_trajectory, calibrate_plate
from .svg import render_comparison_svg


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="kinetic-bar-path", description="60fps 450mm-plate-calibrated barbell trajectory & J-curve torque analyzer.")
    ap.add_argument("--version", action="version", version=__version__)
    ap.add_argument("--demo", action="store_true", help="replay calibrated 60fps 117.5 kg (259 lb) bench J-curve comparison")
    ap.add_argument("--csv", type=Path, help="analyze a CSV file with x_px,y_px columns")
    ap.add_argument("--plate-px", type=float, default=354.0, help="pixel diameter of 450.0 mm plate (default: 354.0)")
    ap.add_argument("--plate-mm", type=float, default=450.0, help="physical plate diameter in mm (default: 450.0)")
    ap.add_argument("--fps", type=float, default=60.0, help="video frame rate (default: 60.0)")
    ap.add_argument("--load-kg", type=float, default=117.5, help="barbell load in kg (default: 117.5)")
    ap.add_argument("--svg", type=Path, help="write dark-mode comparison SVG overlay to path")
    ap.add_argument("--json", action="store_true", help="emit machine-readable JSON")

    args = ap.parse_args(argv)
    if args.csv:
        cal = calibrate_plate(args.plate_px, args.plate_mm)
        pts: list[tuple[float, float]] = []
        with args.csv.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                pts.append((float(row["x_px"]), float(row["y_px"])))
        res = analyze_trajectory(pts, cal, fps=args.fps, load_kg=args.load_kg, label=args.csv.stem)
        if args.json:
            print(json.dumps(dataclasses.asdict(res), indent=2))
        else:
            status = "STALLED" if res.stalled else "LOCKOUT"
            print(f"{res.label} [{status}] | scale={cal.mm_per_px:.4f} mm/px | ROM={res.total_vertical_rom_cm:.1f} cm | dx_stick={res.horizontal_shift_at_sticking_cm:+.2f} cm | v_min={res.min_sticking_vy_ms:.3f} m/s | v_peak={res.peak_concentric_vy_ms:.3f} m/s")
        return 0

    report = build_demo_report()
    if args.svg:
        args.svg.parent.mkdir(parents=True, exist_ok=True)
        args.svg.write_text(render_comparison_svg(report), encoding="utf-8")
    if args.json:
        payload = dataclasses.asdict(report)
        payload["attempt_a"].pop("samples", None)
        payload["attempt_b"].pop("samples", None)
        print(json.dumps(payload, indent=2))
    else:
        print(f"Calibration : {report.calibration.plate_diameter_mm:.1f} mm / {report.calibration.plate_diameter_px:.1f} px = {report.calibration.mm_per_px:.4f} mm/px")
        print(f"Attempt 1   : dx={report.attempt_a.horizontal_shift_at_sticking_cm:+.2f} cm | v_min={report.attempt_a.min_sticking_vy_ms:.2f} m/s | stalled={report.attempt_a.stalled}")
        print(f"Attempt 2   : dx={report.attempt_b.horizontal_shift_at_sticking_cm:+.2f} cm | v_peak={report.attempt_b.peak_concentric_vy_ms:.2f} m/s | stalled={report.attempt_b.stalled}")
        print(f"J-Curve Fix : {report.jcurve_shift_delta_cm:+.2f} cm net shift -> {report.shoulder_torque_delta_pct:+.1f}% sagittal shoulder moment-arm torque")
        print(f"ATP-PCr     : {report.rest_seconds:.0f}s rest -> {report.pcr_recovery_pct:.1f}% recovery")
    return 0
