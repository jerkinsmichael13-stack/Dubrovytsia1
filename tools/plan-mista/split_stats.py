import pickle, csv, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT='/home/claude/plan-mista/'
B=pickle.load(open(OUT+'work/buildings.pkl','rb')); S=pickle.load(open(OUT+'work/split.pkl','rb'))
orig=[p for p,g in B if not p['merged_mass'] and 'not_a_building' not in p['flags']]
rows=[]
for p in orig: rows.append(dict(id=p['id'],source='план (окремий будинок)',confidence='',area_m2=p['area_m2'],width_m=p['width_m'],length_m=p['length_m']))
for f in S: rows.append(dict(id=f['id'],source='пропозиція поділу',confidence=f['confidence'],area_m2=f['area_m2'],width_m=f['width_m'],length_m=f['length_m']))
with open(OUT+'buildings_proposal_stats.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def s(x): x=np.array(x); return f'n={len(x)}, медіана {np.median(x):.0f} м², 10–90 %: {np.percentile(x,10):.0f}–{np.percentile(x,90):.0f}, <15: {(x<15).sum()}, >400: {(x>400).sum()}'
ao=[p['area_m2'] for p in orig]; asp=[f['area_m2'] for f in S]
print('план окремі:',s(ao)); print('пропозиція:',s(asp))
for c in ('висока','середня','низька'): print(c, s([f['area_m2'] for f in S if f['confidence']==c]))
print('W/L proposal median', np.median([f['width_m'] for f in S]), np.median([f['length_m'] for f in S]))
print('W/L orig median', np.median([p['width_m'] for p in orig]), np.median([p['length_m'] for p in orig]))
print('total proposal area', sum(asp), 'merged area', sum(p['area_m2'] for p,g in B if p['merged_mass']))
fig,ax=plt.subplots(figsize=(9,4.5),dpi=110); bins=np.logspace(np.log10(10),np.log10(1000),40)
ax.hist([ao,asp],bins=bins,label=['окремі будинки з плану','пропозиція поділу злитих мас'],color=['#b5543a','#4a7ab5'],alpha=.8)
ax.set_xscale('log'); ax.set_xlabel('площа, м²'); ax.set_ylabel('кількість'); ax.legend(); ax.set_title('Площі будинків: план і пропозиція поділу')
plt.tight_layout(); plt.savefig(OUT+'previews/buildings_proposal_hist.png')
