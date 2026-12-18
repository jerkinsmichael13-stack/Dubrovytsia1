"""v9: audit problems new in v9 against the same audits run on v8 (v9/base/*.csv). usage: python3 v9_auditdiff.py"""
import csv, collections
B = '/home/claude/plan-mista/v9/'
def rows(f): return list(csv.DictReader(open(f)))
for a, b in (('base/geom.csv', 'geom_v9.csv'), ('base/check.csv', 'check_v9.csv')):
    A, N = rows(B + a), rows(B + b)
    ca, cn = collections.Counter(r['kind'] for r in A), collections.Counter(r['kind'] for r in N)
    print('==', b)
    for k in sorted(set(ca) | set(cn)):
        if ca[k] != cn[k]: print(f'  {k}: {ca[k]} -> {cn[k]}')
    old = [(r['kind'], float(r['x']), float(r['y'])) for r in A]
    for r in N:
        if r['kind'].startswith('волосяна'): continue
        x, y = float(r['x']), float(r['y'])
        if not any(k == r['kind'] and abs(x - ox) < 5 and abs(y - oy) < 5 for k, ox, oy in old): print('   new:', r['kind'], r['detail'], round(x), round(y))
