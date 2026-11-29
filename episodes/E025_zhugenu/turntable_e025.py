"""E025 turntable sheet: crossbow and rifle meshes at front, three quarter, edge and back, at three distances."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
import zn
from lib import *
import world25 as W25, mesh3d as M
from PIL import Image
FLAT = W25.Cam3(0, 0, -3600, 0, F=3600, horizon=0, cx=0)
im = Image.new('RGBA', (W, H), PARCH + (255,)); lay = new_layer(); pn = Pen(lay, cam=False)
pn.text(540, 54, 'E025 TURNTABLE: 3D PROPS', 40, INK, 'Black')
views = [('SIDE', 0.0, 0.0), ('3/4', 0.62, -0.42), ('FRONT', math.pi / 2 - 0.15, -0.3), ('BACK 3/4', math.pi - 0.62, -0.42)]
xb = zn.zhugenu_mesh(1.0, True, False)
for i, (nm, yaw, pit) in enumerate(views):
    x = 150 + i * 260
    M.draw_mesh(pn, FLAT, xb, (x + 20, 300, 0), M.rot(yaw, pit, 0), scale=2.2)
    pn.text(x, 430, nm, 22, INK, 'Black')
# three distances (phone sizes): full width, medium, small
for j, sc in enumerate((5.0, 2.4, 1.0)):
    M.draw_mesh(pn, FLAT, xb, (560 if j == 0 else (250 if j == 1 else 820), 700 if j == 0 else 980, 0), zn.xrot(1), scale=sc)
pn.text(540, 1080, 'crossbow at 5x, 2.4x, 1x (1x = in a full shot)', 22, INK, 'Bold')
rf = zn.mesh('rifle')
for i, (nm, yaw, pit) in enumerate([('SIDE', 0.0, 0.0), ('3/4', 0.5, -0.3), ('FROM ABOVE', 0.2, -1.0)]):
    M.draw_mesh(pn, FLAT, rf, (300 + (i % 2) * 120, 1240 + i * 150, 0), M.rot(yaw, pit, 0), scale=2.2)
    pn.text(90, 1240 + i * 150, nm, 20, INK, 'Black', anchor='lm')
pn.text(540, 1720, 'rifle: generic 1860s lever action, no maker marks', 22, INK, 'Bold')
flatten(im, lay)
out = os.path.join(ROOT, 'docs', 'reference', 'e025_turntable.png'); im.convert('RGB').save(out); print(out)
