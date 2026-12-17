set -e
cd /home/claude/plan-mista
python3 scripts/v5_base_streets.py /home/claude/plan-mista/v5/streets_base.pkl | cut -c1-150
python3 scripts/v5_streets.py | head -1
python3 scripts/v5_build.py | tail -2
python3 scripts/v5_fixstreets.py
python3 scripts/v5_build.py
