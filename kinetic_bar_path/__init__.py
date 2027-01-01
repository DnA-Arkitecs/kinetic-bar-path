"""kinetic-bar-path: 60fps plate-calibrated barbell kinematics, J-curve torque & PCr recovery."""
from .physics import (
    IPF_PLATE_DIAMETER_MM,
    AttemptMetrics,
    Calibration,
    ComparisonReport,
    SamplePoint,
    analyze_trajectory,
    calibrate_plate,
    compare_jcurve_attempts,
    pcr_recovery_fraction,
    shoulder_torque_delta_pct,
)
from .svg import render_comparison_svg

__version__ = "0.1.0"
__all__ = [
    "IPF_PLATE_DIAMETER_MM",
    "Calibration",
    "SamplePoint",
    "AttemptMetrics",
    "ComparisonReport",
    "calibrate_plate",
    "analyze_trajectory",
    "shoulder_torque_delta_pct",
    "pcr_recovery_fraction",
    "compare_jcurve_attempts",
    "render_comparison_svg",
    "__version__",
]
