import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
exec(open('/home/claude/plan-mista/scripts/template_frontage.py').read().split('# --- calibrate')[0].replace("print(k,len(v)","0 and print(k,len(v)"))
from collections import Counter
S1=pickle.load(open(OUT+'work/final_build_stage1.pkl','rb'))
log=Counter()
massU=unary_union([g for p,g in S1['mer']])
tm=[]
for L in CLs:
    if L.length<40 or not L.buffer(30).intersects(massU): continue
    for side in (-1,1): tm+=detect(L,side,0.55,massU)
tm=nms(tm); log['шаблон уздовж вулиці (NCC≥0.55)']=len(tm)
zone_of={}
import csv
for z in csv.DictReader(open(OUT+'merged_zones.csv')):
    for i in z['ids'].split(): zone_of[i]=z['zone']
def mass_of(pt):
    for p,g in S1['mer']:
        if g.contains(pt): return p['id']
    return ''
new_kept=[]
for d in tm:
    m=mass_of(Point(d['c'])); new_kept.append(dict(R=d['R'],p2=d['ncc'],conf0='шаблон',origin='шаблон',mass=m,zone=zone_of.get(m,'')))
for k in S1['kept']:
    big=k['R'].area>300
    if big and not (k['p2']>=0.9 and k['f']['aspect']<2): log['RF: відкинуто як злиті (>300 м²)']+=1; continue
    if any(k['R'].intersects(t['R'].buffer(1.0)) for t in new_kept): log['RF: збіг з шаблоном']+=1; continue
    if k['p2']<0.6: log['RF: відкинуто (суворіший поріг)']+=1; continue
    new_kept.append(k); log['RF: залишено']+=1
# small-mass rule recomputed with new detections
cnt=Counter(k['mass'] for k in new_kept)
big_keep=[(p,g) for p,g in S1['mer'] if g.area<=650 and cnt[p['id']]<=1]
ids={p['id'] for p,g in big_keep}; new_kept=[k for k in new_kept if k['mass'] not in ids]
S1.update(kept=new_kept,added=[],big_keep=big_keep)
pickle.dump(S1,open(OUT+'work/final_build_stage1.pkl','wb'))
for k,v in log.items(): print(k,v)
print('kept total',len(new_kept),'small masses',len(big_keep))
