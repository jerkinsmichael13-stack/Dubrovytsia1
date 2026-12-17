set -e
cd /home/claude/plan-mista
rm -f v6/nudges.pkl
python3 scripts/v6_streets.py; python3 scripts/v6_build.py; python3 scripts/v6_nudge.py
python3 scripts/v6_streets.py; python3 scripts/v6_build.py
python3 scripts/v6_export.py
python3 scripts/v6_harmonize.py v6/plan-mista-data.js v6/plan-mista-data.h.js
python3 scripts/v6_geomaudit.py v6/plan-mista-data.h.js v6/audit/geom_v6.csv v6
