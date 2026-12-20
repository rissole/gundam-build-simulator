# Build-design checks

Generators and coverage checks for the build-step CSVs. Run from the repository root:
`python3 design/game/build-checks/check_foot_steps.py .`

Foot, leg and hip: `check_foot_steps.py`, `check_leg_steps.py`, `check_hip_steps.py`; generators `gen_*_steps.py` regenerate the CSVs from their step tables (edit the generator, not the CSV).
