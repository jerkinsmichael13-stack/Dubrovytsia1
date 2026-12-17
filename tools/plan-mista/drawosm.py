import pickle
def draw(ax,O,lw=1.0,bcol='#c07050',labels=True,names=False):
    for o in O:
        t=o['tags']
        for g in o['geoms']:
            if 'building' in t: ax.fill(g[:,0],g[:,1],color=bcol,lw=0,alpha=0.8)
            elif 'highway' in t:
                major=t['highway'] in('primary','secondary','tertiary','residential','unclassified','living_street')
                ax.plot(g[:,0],g[:,1],'k',lw=lw*1.3 if major else lw*0.4)
            elif 'waterway' in t or t.get('natural')=='water': ax.plot(g[:,0],g[:,1],'b',lw=lw)
            elif 'railway' in t: ax.plot(g[:,0],g[:,1],'g',lw=lw*2)
        if labels and t.get('amenity')=='place_of_worship':
            g=o['geoms'][0]; ax.plot(g[:,0].mean(),g[:,1].mean(),'r*',ms=12); ax.text(g[:,0].mean(),g[:,1].mean(),t.get('name','')[:22],color='r',fontsize=8)
        if names and 'highway' in t and t.get('name') and o['geoms']:
            g=o['geoms'][0]; m=len(g)//2
            ax.text(g[m,0],g[m,1],t['name'].replace('вулиця','').replace('провулок','пров.'),fontsize=6,color='darkgreen')
