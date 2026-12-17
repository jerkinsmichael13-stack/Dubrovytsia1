"""v6: trace a bright road band on the aerial photo from a start point in a start direction.
usage: python3 v6_trace.py x y dx dy maxlen out.npy"""
import sys, numpy as np, rasterio, pickle
from scipy.ndimage import gaussian_filter, map_coordinates
x, y, dx, dy, maxlen, out = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
ds = rasterio.open('/home/claude/plan-mista/photo_georef.tif'); A = gaussian_filter(ds.read(1).astype(float), 2.0); T = ds.transform
fr = pickle.load(open('/home/claude/plan-mista/v3/parcels.pkl', 'rb'))['frame'].buffer(-22)
from shapely.geometry import Point
def val(p): c, r = ~T * (p[0], p[1]); return map_coordinates(A, [[r], [c]], order=1)[0]
d = np.array([dx, dy]); d /= np.linalg.norm(d); p = np.array([x, y]); pts = [p.copy()]; n = np.array([-d[1], d[0]])
for it in range(int(maxlen // 5)):
    q = p + d * 5
    offs = np.arange(-5, 5.01, 0.7); vals = [np.mean([val(q + n * o + d * k) for k in (-2, 0, 2)]) for o in offs]
    q = q + n * offs[int(np.argmax(vals))] * 0.5
    nd = (q - p) / np.linalg.norm(q - p); d = 0.75 * d + 0.25 * nd; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]])
    p = q
    if not fr.contains(Point(p)): break
    pts.append(p.copy())
np.save(out, np.array(pts)); print(len(pts), np.array(pts)[[0, -1]].round(1))
