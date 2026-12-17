import numpy as np
COL={'Будинки':'#b5543a','Вулиці':'#333333','Польові дороги і дороги':'#999999','Вода':'#3b7fc4','Релігійні споруди':'#d4a017','Заліззні дороги':'green','Мости':'orange','Ділянки':'#888888'}
def draw(ax,F,X=lambda p:p,layers=None,lw=0.6,alpha=1):
    for f in F:
        L=f['layer']
        if layers and L not in layers: continue
        c=COL.get(L)
        if not c: continue
        for r,cl in zip(f['rings'],f['closed']):
            P=X(r)
            if L in('Будинки','Релігійні споруди') and cl: ax.fill(P[:,0],P[:,1],color=c,lw=0,alpha=alpha)
            elif L=='Ділянки': ax.plot(P[:,0],P[:,1],color=c,lw=lw*0.4,alpha=alpha)
            else: ax.plot(P[:,0],P[:,1],color=c,lw=lw,alpha=alpha)
