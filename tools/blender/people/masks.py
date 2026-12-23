"""Lip and nail outlines from MPFB's CC0 mask pictures, cut to the parts that matter.  python3 -I masks.py <data>"""
import sys, os, json, zlib, base64
import numpy as np
from PIL import Image
out, blob = {}, b""
for n in ("lips", "fingernails"):
    a = np.asarray(Image.open("%s/textures/mpfb_%s.jpg" % (sys.argv[1], n)).convert("L")).astype(np.uint8)[::-1]
    a = np.where(a < 14, 0, a)
    if n == "lips":
        a[:, :1300] = 0
    ys, xs = np.nonzero(a > 60)
    y0, y1, x0, x1 = ys.min() - 6, ys.max() + 7, xs.min() - 6, xs.max() + 7
    y0, x0 = max(y0, 0), max(x0, 0)
    c = np.ascontiguousarray(a[y0:y1, x0:x1])
    out[n] = [int(x0), int(y0), *c.shape]
    blob += c.tobytes()
    print(n, out[n])
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "masks.b85"), "w").write(json.dumps(out) + "\n" + base64.b85encode(zlib.compress(blob, 9)).decode())
