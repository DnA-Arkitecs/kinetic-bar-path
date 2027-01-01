# AGENTS.md — kinetic-bar-path

## Commands
- Run tests: `python -m pytest -q`
- Run calibrated 60fps demo: `python -m kinetic_bar_path --demo`
- Regenerate hero SVG: `python -m kinetic_bar_path --demo --svg assets/demo.svg`

## Invariants
- Zero mandatory third-party runtime dependencies (pure Python 3.10+ stdlib).
- Physical calibration defaults to official IPF/USAPL `450.0 mm` competition plate diameter.
