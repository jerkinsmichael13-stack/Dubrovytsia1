import numpy as np, pickle
from pyproj import Transformer
a=np.vstack([np.load('/home/claude/plan-mista/work/cl_bb025.npy'),np.load('/home/claude/plan-mista/work/cl_bb028.npy')])
O=pickle.load(open('/home/claude/plan-mista/work/osm_utm.pkl','rb'))
R=[g for o in O if o['id']==1460708791 for g in o['geoms']][0]  # UTM
P=np.load('/home/claude/plan-mista/work/affine_icp.npy'); M=P[:2]; t=P[2]; inv=lambda g:(np.atleast_2d(g)-t)@np.linalg.inv(M); fwd=lambda g:np.c_[g,np.ones(len(g))]@P
Rp=inv(R)
def fitline(pts):
    c=pts.mean(0); u,s,vt=np.linalg.svd(pts-c); return c,vt[0]
def sel(pts,xr,yr=(-1e9,1e9)):
    return pts[(pts[:,0]>xr[0])&(pts[:,0]<xr[1])&(pts[:,1]>yr[0])&(pts[:,1]<yr[1])]
def inter(l1,l2):
    (c1,d1),(c2,d2)=l1,l2; A=np.c_[d1,-d2]; s=np.linalg.solve(A,c2-c1); return c1+s[0]*d1
def densify(p,step=1.0):
    out=[p[0]]
    for q0,q1 in zip(p[:-1],p[1:]):
        n=max(1,int(np.linalg.norm(q1-q0)/step))
        for k in range(1,n+1): out.append(q0+(q1-q0)*k/n)
    return np.array(out)
Rd=densify(Rp)
res={}
# plan segments
pw=fitline(sel(a,(10,260),(1700,1900))); pd=fitline(sel(a,(320,450),(1540,1740))); pe=fitline(sel(a,(700,1150),(1500,1900)))
pe2=fitline(sel(a,(1250,1650),(1850,2050))); pne=fitline(sel(a,(1800,1960),(1680,1980)))
ow=fitline(sel(Rd,(10,260),(1800,2000))); od=fitline(sel(Rd,(350,450),(1650,1840))); oe=fitline(sel(Rd,(700,1150),(1600,1900)))
oe2=fitline(sel(Rd,(1250,1550),(1850,2000))); one=fitline(sel(Rd,(1700,1780),(1700,1930)))
res['rail_W_bend']=(inter(pw,pd),inter(ow,od))
res['rail_top_bend']=(inter(pd,pe),inter(od,oe))
res['rail_E_bend']=(inter(pe2,pne),inter(oe2,one))
for k,(p,o) in res.items(): print(k,p.round(1),o.round(1),'UTM',fwd(o[None])[0].round(1))
pickle.dump({k:(p,fwd(o[None])[0]) for k,(p,o) in res.items()},open('/home/claude/plan-mista/work/railpts.pkl','wb'))
