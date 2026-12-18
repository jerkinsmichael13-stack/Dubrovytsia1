set -e
cd /home/claude/plan-mista   # scripts read/write here; input v10b/v9.js = plan-mista-data.js of main (v9)
python3 scripts/v10b_tidy.py v10b/v9.js v10b/tidy1.js v10b/tidy_log.json
python3 scripts/v10b_streets.py v10b/tidy1.js v10b/streets1.js v10b/streets_log.json v10b/v9.js
python3 scripts/v10b_cemetery.py v10b/streets1.js v10b/sketch/cemetery_sketch_v10reg.json v10b/cem.geojson v10b/cem_log.json
python3 scripts/v10b_apply.py v10b/streets1.js v10b/cem.geojson v10b/apply1.js v10b/apply_log.json
python3 scripts/v8_dod.py /home/claude/dubrovytsia1-v10b v10b/apply1.js v10b/dod_base.js > /dev/null
python3 scripts/v10b_dod.py /home/claude/dubrovytsia1-v10b v10b/dod_base.js v10b/dod.js
cp v10b/apply1.js /home/claude/dubrovytsia1-v10b/plan-mista-data.js; cp v10b/dod.js /home/claude/dubrovytsia1-v10b/plan-mista-dod.js
python3 scripts/v6_geomaudit.py v10b/apply1.js v10b/audit/geom_v10b.csv v10b/audit > v10b/audit/geom.log 2>&1
python3 scripts/v7_check.py v10b/apply1.js v10b/audit/check_v10b.csv > v10b/audit/check.log 2>&1
