set -e
# v9: v7/v8 pipeline + the owner's sketch of 2026-12-18 (new streets, houses from his rectangles, oversized blocks replaced).
# Writes into /home/claude/plan-mista/v9/. Inputs of the sketch step: v9/sketch/*.png (his screenshots and our renderings, v9_shot.py).
cd /home/claude/plan-mista
SITE=${SITE:-/home/claude/dubrovytsia1-v9}
REF=${REF:-v9/reference_v8.js}          # data of v8 (main f5f61c3) — what "already exists" is judged against
python3 scripts/v9_sketch.py
python3 scripts/v9_newstreets.py $REF
python3 scripts/v9_place.py decide $REF
cp v6_backup_f84bd91/nudges.pkl v9/nudges.pkl   # keep the v6 street nudges (path466, path679)
python3 scripts/v9_streets.py; python3 scripts/v9_build.py; python3 scripts/v9_nudge.py
python3 scripts/v9_streets.py; python3 scripts/v9_build.py
post() {   # export -> harmonize -> post -> religious
  python3 scripts/v9_export.py
  python3 scripts/v7_harmonize.py v9/plan-mista-data.js v9/plan-mista-data.h.js
  python3 scripts/v7_post.py v9/plan-mista-data.h.js v9/plan-mista-data.final.js v6_backup_f84bd91/plan-mista-data.h.js
  python3 scripts/v8_religious.py v9/plan-mista-data.final.js $1 v4/plan-mista-data.js > v9/religious_$2.log
}
V9_PASS=1 post v9/plan-mista-data.pass1.js 1          # without the sketch houses: their placement needs the final streets
python3 scripts/v9_place.py place v9/plan-mista-data.pass1.js
V9_PASS=2 post v9/plan-mista-data.rel.js 2
python3 scripts/v9_names.py $REF v9/plan-mista-data.rel.js v9/plan-mista-data.names.js
sed '1s/версія 7/версія 9/' v9/plan-mista-data.names.js > v9/plan-mista-data.v9.js
python3 scripts/v8_dod.py $SITE v9/plan-mista-data.v9.js v9/plan-mista-dod.js
python3 scripts/v6_geomaudit.py v9/plan-mista-data.v9.js v9/geom_v9.csv v9
python3 scripts/v7_check.py v9/plan-mista-data.v9.js v9/check_v9.csv
python3 scripts/v9_verify.py $REF v9/plan-mista-data.v9.js
