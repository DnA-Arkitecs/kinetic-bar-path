"""Deterministic 60fps plate-calibrated barbell kinematics, J-curve shoulder moment-arm math,
and Harris et al. (1976) phosphocreatine (ATP-PCr) recovery modeling.

Coordinate convention (side-view sagittal plane, lifter head at left):
  - x_px / x_cm : horizontal displacement relative to chest touch point (0.0 cm).
                  Negative x (-cm) = bar drives BACK toward shoulders (J-curve).
                  Positive x (+cm) = bar drifts FORWARD toward hips (increases shoulder moment arm).
  - y_px / y_cm : vertical elevation above chest touch point (0.0 cm at chest, positive upward).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

IPF_PLATE_DIAMETER_MM = 450.0
GRAVITY_MS2 = 9.80665


@dataclass(frozen=True)
class Calibration:
    plate_diameter_mm: float
    plate_diameter_px: float
    mm_per_px: float


@dataclass(frozen=True)
class SamplePoint:
    frame: int
    t_s: float
    x_cm: float
    y_cm: float
    vy_ms: float


@dataclass(frozen=True)
class AttemptMetrics:
    label: str
    load_kg: float
    fps: float
    samples: tuple[SamplePoint, ...]
    peak_concentric_vy_ms: float
    min_sticking_vy_ms: float
    horizontal_shift_at_sticking_cm: float
    total_vertical_rom_cm: float
    stalled: bool


@dataclass(frozen=True)
class ComparisonReport:
    calibration: Calibration
    attempt_a: AttemptMetrics
    attempt_b: AttemptMetrics
    rest_seconds: float
    pcr_recovery_pct: float
    jcurve_shift_delta_cm: float
    shoulder_torque_delta_pct: float
    peak_velocity_gain_ms: float


def calibrate_plate(diameter_px: float, plate_diameter_mm: float = IPF_PLATE_DIAMETER_MM) -> Calibration:
    """Convert pixel diameter of an IPF/USAPL competition 20kg/25kg plate (450.0 mm) to mm/px."""
    if diameter_px <= 0 or plate_diameter_mm <= 0:
        raise ValueError("Plate pixel diameter and physical diameter in mm must be > 0.")
    return Calibration(
        plate_diameter_mm=float(plate_diameter_mm),
        plate_diameter_px=float(diameter_px),
        mm_per_px=float(plate_diameter_mm) / float(diameter_px),
    )


def shoulder_torque_delta_pct(
    dx_attempt_a_cm: float,
    dx_attempt_b_cm: float,
    baseline_shoulder_moment_arm_cm: float = 24.5,
) -> float:
    """Compute % change in sagittal shoulder flexion moment arm between two bar paths.

    Per Madsen & McLaughlin (1984), Med Sci Sports Exerc 16(4):376-381, driving the bar back
    toward the Glenohumeral axis (-x_cm) shortens the sagittal moment arm (r = r0 + dx),
    reducing required anterior-deltoid / clavicular-pec flexion torque at constant load.
    """
    if baseline_shoulder_moment_arm_cm <= 0:
        raise ValueError("baseline_shoulder_moment_arm_cm must be > 0.")
    tau_a = max(1.0, baseline_shoulder_moment_arm_cm + dx_attempt_a_cm)
    tau_b = max(1.0, baseline_shoulder_moment_arm_cm + dx_attempt_b_cm)
    return ((tau_b - tau_a) / tau_a) * 100.0


def pcr_recovery_fraction(rest_seconds: float, half_life_s: float = 59.5) -> float:
    """First-order fast/intermediate phosphocreatine resynthesis fraction in [0.0, 1.0].

    Calibrated to Harris et al. (1976), Pflugers Arch 367(2):137-142 (~62% recovery at 83s post-max effort).
    """
    if rest_seconds < 0:
        raise ValueError("rest_seconds must be >= 0.")
    if half_life_s <= 0:
        raise ValueError("half_life_s must be > 0.")
    k = math.log(2.0) / half_life_s
    return 1.0 - math.exp(-k * rest_seconds)


def analyze_trajectory(
    xy_px: Sequence[tuple[float, float]],
    calibration: Calibration,
    fps: float = 60.0,
    load_kg: float = 117.5,
    label: str = "Attempt",
    invert_y_screen_coords: bool = True,
) -> AttemptMetrics:
    """Analyze a concentric (chest-touch -> lockout/stall) 2D pixel trace at constant frame rate."""
    if fps <= 0:
        raise ValueError("fps must be > 0.")
    if len(xy_px) < 3:
        raise ValueError("At least 3 trajectory frames are required.")

    x0, y0 = xy_px[0]
    cm_per_px = calibration.mm_per_px / 10.0
    dt = 1.0 / fps

    raw_cm: list[tuple[float, float]] = []
    for x, y in xy_px:
        dx_cm = (x - x0) * cm_per_px
        dy_cm = ((y0 - y) if invert_y_screen_coords else (y - y0)) * cm_per_px
        raw_cm.append((dx_cm, dy_cm))

    # 3-tap symmetric smoothing on position to suppress single-pixel quantization noise at 60fps
    smoothed: list[tuple[float, float]] = []
    n = len(raw_cm)
    for i in range(n):
        if 0 < i < n - 1:
            sx = (raw_cm[i - 1][0] + 2.0 * raw_cm[i][0] + raw_cm[i + 1][0]) / 4.0
            sy = (raw_cm[i - 1][1] + 2.0 * raw_cm[i][1] + raw_cm[i + 1][1]) / 4.0
        else:
            sx, sy = raw_cm[i]
        smoothed.append((sx, sy))

    samples: list[SamplePoint] = []
    for i, (xc, yc) in enumerate(smoothed):
        if i == 0:
            vy_ms = ((smoothed[1][1] - smoothed[0][1]) / 100.0) / dt
        elif i == n - 1:
            vy_ms = ((smoothed[-1][1] - smoothed[-2][1]) / 100.0) / dt
        else:
            vy_ms = ((smoothed[i + 1][1] - smoothed[i - 1][1]) / 100.0) / (2.0 * dt)
        samples.append(SamplePoint(frame=i, t_s=round(i * dt, 4), x_cm=round(xc, 3), y_cm=round(yc, 3), vy_ms=round(vy_ms, 4)))

    # Evaluate midrange sticking zone (25%..85% of trace after initial press impulse)
    mid_start = max(1, int(n * 0.25))
    mid_end = max(mid_start + 1, int(n * 0.85))
    mid_slice = samples[mid_start:mid_end]
    sticking_pt = min(mid_slice, key=lambda s: s.vy_ms)
    peak_vy = max(s.vy_ms for s in samples)
    rom_cm = max(s.y_cm for s in samples) - min(s.y_cm for s in samples)
    # Stalled lift either drops to <=0.015 m/s without finishing full ROM or reverses downward
    final_y = samples[-1].y_cm
    peak_y = max(s.y_cm for s in samples)
    stalled = (sticking_pt.vy_ms <= 0.015 and final_y < peak_y - 1.0) or (peak_vy <= 0.08)

    return AttemptMetrics(
        label=label,
        load_kg=float(load_kg),
        fps=float(fps),
        samples=tuple(samples),
        peak_concentric_vy_ms=round(peak_vy, 3),
        min_sticking_vy_ms=round(sticking_pt.vy_ms, 3),
        horizontal_shift_at_sticking_cm=round(sticking_pt.x_cm, 2),
        total_vertical_rom_cm=round(rom_cm, 2),
        stalled=stalled,
    )


def compare_jcurve_attempts(
    attempt_a: AttemptMetrics,
    attempt_b: AttemptMetrics,
    calibration: Calibration,
    rest_seconds: float = 83.0,
    baseline_shoulder_moment_arm_cm: float = 24.5,
) -> ComparisonReport:
    dx_a = attempt_a.horizontal_shift_at_sticking_cm
    dx_b = attempt_b.horizontal_shift_at_sticking_cm
    torque_pct = shoulder_torque_delta_pct(dx_a, dx_b, baseline_shoulder_moment_arm_cm)
    pcr_pct = pcr_recovery_fraction(rest_seconds) * 100.0
    return ComparisonReport(
        calibration=calibration,
        attempt_a=attempt_a,
        attempt_b=attempt_b,
        rest_seconds=float(rest_seconds),
        pcr_recovery_pct=round(pcr_pct, 1),
        jcurve_shift_delta_cm=round(dx_b - dx_a, 2),
        shoulder_torque_delta_pct=round(torque_pct, 1),
        peak_velocity_gain_ms=round(attempt_b.peak_concentric_vy_ms - attempt_a.peak_concentric_vy_ms, 3),
    )
