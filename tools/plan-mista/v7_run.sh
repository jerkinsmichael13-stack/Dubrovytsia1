set -e
cd /home/claude/plan-mista
cp v6_backup_f84bd91/nudges.pkl v7/nudges.pkl   # keep the v6 street nudges (path466, path679)
python3 scripts/v7_streets.py; python3 scripts/v7_build.py; python3 scripts/v7_nudge.py
python3 scripts/v7_streets.py; python3 scripts/v7_build.py
python3 scripts/v7_export.py
python3 scripts/v7_harmonize.py v7/plan-mista-data.js v7/plan-mista-data.h.js
python3 scripts/v7_post.py v7/plan-mista-data.h.js v7/plan-mista-data.final.js v6_backup_f84bd91/plan-mista-data.h.js
python3 scripts/v6_geomaudit.py v7/plan-mista-data.final.js v7/geom_v7.csv v7
python3 scripts/v7_check.py v7/plan-mista-data.final.js v7/check_v7.csv
