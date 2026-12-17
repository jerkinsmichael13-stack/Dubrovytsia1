import numpy as np, csv
from scipy.interpolate import RBFInterpolator
def load(path='/home/claude/plan-mista/control_points.csv', excl=()):
    rows=[r for r in csv.DictReader(open(path)) if r['id'] not in excl]
    S=np.array([[float(r['svg_x']),float(r['svg_y'])] for r in rows]); D=np.array([[float(r['utm_e']),float(r['utm_n'])] for r in rows])
    return S,D,rows
C0=np.array([1100.,1058.]); SC=1000.
QW={'A':1.0,'B':2.0,'C':4.0,'D':6.0}
def build(kind='tps',smooth=0.1,excl=(),path='/home/claude/plan-mista/control_points.csv',weighted=True):
    S,D,rows=load(path,excl=excl)
    if kind=='tps':
        sm=np.array([smooth*(QW[r['quality']] if weighted else 1.0) for r in rows])
        f=RBFInterpolator((S-C0)/SC,D,kernel='thin_plate_spline',smoothing=sm,degree=1)
        return lambda q: f((np.atleast_2d(np.asarray(q,float))-C0)/SC)
    order=2 if kind=='poly2' else 1
    def feat(s):
        x,y=((np.atleast_2d(s)-C0)/SC).T; c=[np.ones_like(x),x,y]
        if order==2: c+=[x*x,x*y,y*y]
        return np.c_[tuple(c)]
    Cf=np.linalg.lstsq(feat(S),D,rcond=None)[0]; return lambda q: feat(np.asarray(q,float))@Cf

def build_inverse(f, margin=300, n=45):
    """UTM -> plan mm, by fitting a TPS to a dense grid of the forward map (plan area + margin)."""
    xs=np.linspace(-margin,2204+margin,n); ys=np.linspace(-margin,2117+margin,n)
    P=np.array([(x,y) for x in xs for y in ys]); U=f(P)
    u0=U.mean(0)
    g=RBFInterpolator((U-u0)/1000.,P,kernel='thin_plate_spline',smoothing=0,degree=1,neighbors=60)
    return lambda q: g((np.atleast_2d(np.asarray(q,float))-u0)/1000.)
