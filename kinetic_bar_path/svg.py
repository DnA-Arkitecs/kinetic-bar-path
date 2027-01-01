"""Dark-mode publication SVG overlay for 60fps dual-attempt sagittal bar-path comparison."""
from __future__ import annotations

import html

from .physics import ComparisonReport


def render_comparison_svg(r: ComparisonReport, width: int = 860, height: int = 340) -> str:
    plot_x0, plot_y0, plot_w, plot_h = 68, 62, 340, 232

    def map_pt(x_cm: float, y_cm: float) -> tuple[float, float]:
        # x range: -7.5 cm (shoulders, left) to +4.5 cm (hips, right)
        # y range: -1.0 cm to +30.0 cm
        px = plot_x0 + ((x_cm + 7.5) / 12.0) * plot_w
        py = plot_y0 + plot_h - ((y_cm + 1.0) / 31.0) * plot_h
        return round(px, 1), round(py, 1)

    pts_a = " ".join(f"{ map_pt(s.x_cm, s.y_cm)[0] },{ map_pt(s.x_cm, s.y_cm)[1] }" for s in r.attempt_a.samples)
    pts_b = " ".join(f"{ map_pt(s.x_cm, s.y_cm)[0] },{ map_pt(s.x_cm, s.y_cm)[1] }" for s in r.attempt_b.samples)
    zero_x, _ = map_pt(0.0, 0.0)
    _, chest_y = map_pt(0.0, 0.0)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="60fps Plate-Calibrated Bench J-Curve Physics">',
        '  <rect width="100%" height="100%" rx="12" fill="#0D1117" stroke="#30363D" stroke-width="1.5"/>',
        '  <text x="24" y="30" fill="#E6EDF3" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="14" font-weight="700">kinetic-bar-path · 60fps 450.0mm Plate-Calibrated J-Curve Telemetry (117.5 kg / 259 lb)</text>',
        f'  <rect x="{plot_x0}" y="{plot_y0}" width="{plot_w}" height="{plot_h}" rx="8" fill="#161B22" stroke="#30363D"/>',
        f'  <line x1="{zero_x}" y1="{plot_y0}" x2="{zero_x}" y2="{plot_y0 + plot_h}" stroke="#30363D" stroke-dasharray="4 4"/>',
        f'  <line x1="{plot_x0}" y1="{chest_y}" x2="{plot_x0 + plot_w}" y2="{chest_y}" stroke="#30363D" stroke-dasharray="4 4"/>',
        f'  <text x="{plot_x0 + 10}" y="{plot_y0 + 18}" fill="#8B949E" font-family="ui-monospace, monospace" font-size="11">&lt;- Shoulders (-x cm)</text>',
        f'  <text x="{plot_x0 + plot_w - 115}" y="{plot_y0 + 18}" fill="#8B949E" font-family="ui-monospace, monospace" font-size="11">Hips (+x cm) -&gt;</text>',
        f'  <polyline fill="none" stroke="#F85149" stroke-width="3" points="{pts_a}"/>',
        f'  <polyline fill="none" stroke="#3FB950" stroke-width="3" points="{pts_b}"/>',
    ]

    metrics = [
        ("#58A6FF", "$ uvx --from git+https://github.com/DnA-Arkitecs/kinetic-bar-path kinetic-bar-path --demo"),
        ("#8B949E", f"Calibration : IPF {r.calibration.plate_diameter_mm:.1f}mm / {r.calibration.plate_diameter_px:.1f}px = {r.calibration.mm_per_px:.4f} mm/px @ 60fps"),
        ("#F85149", f"Attempt 1   : +{r.attempt_a.horizontal_shift_at_sticking_cm:.1f} cm hip drift -> v_min={r.attempt_a.min_sticking_vy_ms:.2f} m/s (STALLED)"),
        ("#3FB950", f"Attempt 2   : {r.attempt_b.horizontal_shift_at_sticking_cm:.1f} cm back to shoulders -> v_peak={r.attempt_b.peak_concentric_vy_ms:.2f} m/s (LOCKOUT)"),
        ("#79C0FF", f"J-Curve Fix : {r.jcurve_shift_delta_cm:.1f} cm net horizontal shift -> {r.shoulder_torque_delta_pct:.1f}% shoulder torque"),
        ("#D29922", f"ATP-PCr     : {r.rest_seconds:.0f}s rest -> ~{r.pcr_recovery_pct:.1f}% phosphocreatine recovery (geometry > rest)"),
        ("#8B949E", "Refs: Madsen & McLaughlin (1984) MSSE; Harris et al. (1976) Pflugers Arch"),
    ]
    tx, ty = 430, 84
    for col, txt in metrics:
        lines.append(
            f'  <text x="{tx}" y="{ty}" fill="{col}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5">{html.escape(txt)}</text>'
        )
        ty += 31

    lines.append("</svg>")
    return "\n".join(lines) + "\n"
