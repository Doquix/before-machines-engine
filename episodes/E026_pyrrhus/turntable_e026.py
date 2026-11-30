"""E026 turntables: every new 3D prop at front, three quarter, edge and back, at three sizes (winding and detail check)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, ROOT)
from lib import *
import world25 as W25, mesh3d as M
from PIL import Image
FLAT = W25.Cam3(0, 0, -3600, 0, F=3600, horizon=0, cx=0)
items = [('pyr_helmet', 2.2, 0.15), ('scutum', 1.1, 0.0), ('pelta', 1.6, 0.0), ('litter', 0.75, 0.25)]
yaws = [0.0, 0.8, 1.57, 3.14]
im = Image.new('RGBA', (W, H), PARCH + (255,)); lay = new_layer(); pn = Pen(lay, cam=False)
pn.text(540, 50, 'E026 TURNTABLES: front, three quarter, edge, back', 34, INK, 'Black')
for r, (nm, sc, pitch) in enumerate(items):
    m = M.get(nm); cy = 260 + r * 380
    for c, yw in enumerate(yaws):
        M.draw_mesh(pn, FLAT, m, (135 + c * 270, cy, 0), M.rot(yw, pitch, 0), scale=sc)
    pn.text(540, cy + 165, nm.upper(), 24, RUST, 'Black')
# sizes row: helmet at three distances
for i, sc in enumerate((0.5, 1.0, 2.0)):
    M.draw_mesh(pn, FLAT, M.get('pyr_helmet'), (200 + i * 300, 1820, 0), M.rot(0.5, 0.15, 0), scale=sc)
flatten(im, lay)
out = os.path.join(ROOT, 'docs', 'reference', 'e026_turntables.png'); im.convert('RGB').save(out); print(out)
