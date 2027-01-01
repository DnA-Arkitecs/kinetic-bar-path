"""Unit tests for kinetic-bar-path calibration, kinematics, torque delta, PCr curve, and CLI."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from kinetic_bar_path import (
    analyze_trajectory,
    calibrate_plate,
    pcr_recovery_fraction,
    render_comparison_svg,
    shoulder_torque_delta_pct,
)
from kinetic_bar_path.cli import main as cli_main
from kinetic_bar_path.demo import build_demo_report


def test_ipf_plate_calibration_exact():
    cal = calibrate_plate(354.0, 450.0)
    assert round(cal.mm_per_px, 4) == 1.2712


def test_invalid_calibration_raises():
    with pytest.raises(ValueError):
        calibrate_plate(0.0)


def test_demo_jcurve_physics_matches_biomechanical_invariants():
    rep = build_demo_report()
    assert rep.attempt_a.stalled is True
    assert rep.attempt_b.stalled is False
    assert rep.attempt_a.horizontal_shift_at_sticking_cm > 1.5
    assert rep.attempt_b.horizontal_shift_at_sticking_cm < -3.5
    assert -7.5 <= rep.jcurve_shift_delta_cm <= -6.0
    assert -30.0 <= rep.shoulder_torque_delta_pct <= -23.0
    assert 60.0 <= rep.pcr_recovery_pct <= 65.0
    assert rep.attempt_b.peak_concentric_vy_ms >= 0.20


def test_pcr_recovery_bounds():
    assert pcr_recovery_fraction(0.0) == 0.0
    assert 0.60 <= pcr_recovery_fraction(83.0) <= 0.65
    assert pcr_recovery_fraction(300.0) > 0.95


def test_shoulder_torque_direction():
    assert shoulder_torque_delta_pct(2.1, -4.7, 23.0) < -25.0
    assert shoulder_torque_delta_pct(0.0, 3.0, 23.0) > 10.0


def test_svg_and_cli_json_and_csv(tmp_path: Path, capsys):
    svg_p = tmp_path / "demo.svg"
    rc = cli_main(["--demo", "--json", "--svg", str(svg_p)])
    assert rc == 0
    assert svg_p.exists() and "<svg" in svg_p.read_text(encoding="utf-8")
    out = json.loads(capsys.readouterr().out)
    assert out["attempt_a"]["stalled"] is True
    assert out["attempt_b"]["stalled"] is False

    csv_p = tmp_path / "lift.csv"
    rows = ["x_px,y_px"] + [f"{-i * 0.4},{500 - i * 3.5}" for i in range(40)]
    csv_p.write_text("\n".join(rows), encoding="utf-8")
    rc2 = cli_main(["--csv", str(csv_p), "--plate-px", "354", "--fps", "60", "--json"])
    assert rc2 == 0
    csv_out = json.loads(capsys.readouterr().out)
    assert csv_out["stalled"] is False
    assert csv_out["total_vertical_rom_cm"] > 15.0
