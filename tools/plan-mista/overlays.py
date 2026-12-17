import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, numpy as np, csv, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pyproj import Transformer
import model
G=pickle.load(open('/home/claude/plan-mista/work/feats_geo.pkl','rb')); O=pickle.load(open('/home/claude/plan-mista/work/osm_utm.pkl','rb'))
COL={'Будинки':'#b5543a','Вулиці':'#ffffff','Польові дороги і дороги':'#ffffff','Вода':'#8ab0c8','Релігійні споруди':'#d4a017','Заліззні дороги':'#295d66','Мости':'#c9a227','Ділянки':'#e9e0d0'}
S,D,rows=model.load(); f=model.build('tps',0.03); P=f(S)
def draw(ax,ext,title,fn,lab=True):
    x0,x1,y0,y1=ext
    ax.set_facecolor('#f4f1ea')
    for L in ['Ділянки','Вода','Вулиці','Польові дороги і дороги','Заліззні дороги','Мости','Будинки','Релігійні споруди']:
        for g in G:
            if g['layer']!=L: continue
            for r,c in zip(g['rings_utm'],g['closed']):
                if r[:,0].max()<x0 or r[:,0].min()>x1 or r[:,1].max()<y0 or r[:,1].min()>y1: continue
                if c: ax.fill(r[:,0],r[:,1],color=COL[L],lw=0.3 if L in('Вулиці','Польові дороги і дороги') else 0,ec='#c8beb4',alpha=0.85 if L!='Ділянки' else 0.5)
                else: ax.plot(r[:,0],r[:,1],color=COL[L],lw=1)
    for o in O:
        t=o['tags']
        for g in o['geoms']:
            if g[:,0].max()<x0 or g[:,0].min()>x1 or g[:,1].max()<y0 or g[:,1].min()>y1: continue
            if 'building' in t: ax.plot(g[:,0],g[:,1],'k',lw=0.35)
            elif 'highway' in t and t['highway'] not in('footway','path','steps'): ax.plot(g[:,0],g[:,1],color='#8a2be2',lw=0.9)
            elif 'waterway' in t or t.get('natural')=='water': ax.plot(g[:,0],g[:,1],color='#0050ff',lw=0.8)
            elif t.get('railway') in('rail','razed','abandoned'): ax.plot(g[:,0],g[:,1],color='#008000',lw=1.2,ls='--' if t['railway']!='rail' else '-')
        if lab and 'highway' in t and t.get('name') and o['geoms']:
            g=o['geoms'][0]; m=len(g)//2
            if x0<g[m,0]<x1 and y0<g[m,1]<y1 and (x1-x0)<2500: ax.text(g[m,0],g[m,1],t['name'].replace('вулиця','вул.'),fontsize=6,color='#5a1a9a',clip_on=True)
    ax.plot(D[:,0],D[:,1],'o',mfc='none',mec='red',ms=7)
    ax.quiver(P[:,0],P[:,1],D[:,0]-P[:,0],D[:,1]-P[:,1],color='red',angles='xy',scale_units='xy',scale=1,width=0.002)
    for r,d in zip(rows,D):
        if x0<d[0]<x1 and y0<d[1]<y1 and (x1-x0)<2500: ax.text(d[0]+8,d[1]+8,r['id'],fontsize=6,color='red',clip_on=True)
    ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.set_title(title,fontsize=10)
    ax.ticklabel_format(useOffset=False,style='plain'); ax.tick_params(labelsize=6)
    plt.savefig(fn,bbox_inches='tight'); plt.close()
views=[((466800,472300,5710250,5715750),'Весь план (TPS) поверх OSM: заливка — план, лінії — OSM (фіолетові — дороги, чорні — будинки), червоні кола — контрольні точки','overlay_00_all.jpg',(16,16)),
 ((469450,470450,5712950,5713950),'Центр: Макарівська, Миру, Воробинська, костел, Миколаївська церква','overlay_01_centre.jpg',(14,14)),
 ((469400,470400,5713750,5714900),'Північ: Воробинська, Поштова, Армійська','overlay_02_north.jpg',(12,14)),
 ((468500,469700,5712900,5713900),'Захід: Макарівська (західний відрізок), Ставкова','overlay_03_west.jpg',(14,12)),
 ((469000,470500,5711500,5713000),'Південь: Нова, Миру, міст, вузькоколійка','overlay_04_south.jpg',(14,14))]
for ext,t,fn,fs in views:
    fig,ax=plt.subplots(figsize=fs,dpi=100); draw(ax,ext,t,'/home/claude/plan-mista/previews/'+fn)
