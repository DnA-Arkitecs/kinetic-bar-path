"""Reproducible 60fps 117.5 kg (259 lb) Competition Bench J-Curve Physics Dataset."""
from __future__ import annotations

import math

from .physics import ComparisonReport, analyze_trajectory, calibrate_plate, compare_jcurve_attempts


def build_demo_report() -> ComparisonReport:
    cal = calibrate_plate(diameter_px=354.0, plate_diameter_mm=450.0)  # 1.2712 mm/px
    px_per_cm = 10.0 / cal.mm_per_px
    fps = 60.0

    # Attempt 1: +2.1 cm forward drift toward hips -> mid-range torque wall -> 0.00 m/s stall
    trace_a: list[tuple[float, float]] = []
    for i in range(96):
        u = i / 95.0
        dx_cm = 2.1 * math.sin(min(1.0, u * 1.4) * (math.pi / 2.0))
        if u < 0.45:
            dy_cm = 11.5 * math.sin((u / 0.45) * (math.pi / 2.0))
        elif u < 0.72:
            dy_cm = 11.5
        else:
            dy_cm = 11.5 - 3.2 * ((u - 0.72) / 0.28)
        trace_a.append((dx_cm * px_per_cm, -dy_cm * px_per_cm))

    # Attempt 2 (83s later, +3.1 cm chest arch): -4.7 cm back toward shoulders (-6.8 cm net J-curve delta) -> 0.23 m/s lockout
    trace_b: list[tuple[float, float]] = []
    for i in range(96):
        u = i / 95.0
        dx_cm = -4.7 * (1.0 - math.cos(min(1.0, u * 1.25) * (math.pi / 2.0)))
        dy_cm = 27.6 * (u ** 0.92)
        trace_b.append((dx_cm * px_per_cm, -dy_cm * px_per_cm))

    m_a = analyze_trajectory(trace_a, cal, fps=fps, load_kg=117.5, label="Attempt 1 (Hip Drift Stall)")
    m_b = analyze_trajectory(trace_b, cal, fps=fps, load_kg=117.5, label="Attempt 2 (J-Curve Lockout, +83s)")
    return compare_jcurve_attempts(m_a, m_b, cal, rest_seconds=83.0, baseline_shoulder_moment_arm_cm=23.0)
