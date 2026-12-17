"""plan mm (SVG user units) <-> photo JPG pixel (original orientation 15088x14602)"""
import pickle, numpy as np
A=pickle.load(open('/home/claude/plan-mista/work/photo_ecc.pkl','rb'))['A_quarter']  # plan mm -> rotated quarter px
W,H=15088,14602
def plan_to_rotfull(p):
    q=np.atleast_2d(p)@A[:,:2].T+A[:,2]; return q*4+1.5
def plan_to_jpg(p):
    r=plan_to_rotfull(p); return np.c_[W-1-r[:,1], r[:,0]]   # u (col), v (row)
def jpg_to_plan(uv):
    uv=np.atleast_2d(uv); r=np.c_[uv[:,1], W-1-uv[:,0]]; q=(r-1.5)/4
    return (q-A[:,2])@np.linalg.inv(A[:,:2]).T
