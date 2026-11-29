import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import zn
from lib import *
import world25 as W25, mesh3d as M
import rig as R
print(zn.install_parts())
FLAT = W25.Cam3(0, 0, -3600, 0, F=3600, horizon=0, cx=0)
from PIL import Image
im = Image.new('RGBA', (W, H), PARCH + (255,)); lay = new_layer(); pn = Pen(lay, cam=False)
for i, u in enumerate((1.0, 0.5, 0.0)):
    m = zn.zhugenu_mesh(u, caught=u > 0.02, groove=u < 0.8, cut=(i == 1))
    M.draw_mesh(pn, FLAT, m, (300 + 0, 250 + i * 260, 0), zn.xrot(1), scale=3.2)
outs = ['zn_keeper', 'zn_scholar', 'zn_palace', 'zn_wife']
for i, o in enumerate(outs):
    x = 150 + i * 260; y = 1500
    xb = dict(u=1.0, caught=True, draw=zn.flat_draw(x, y, 1.6, FLAT))
    zn.ming(pn, x, y, 1.6, -1, out=o, expr='determined', xbow=xb if i % 2 == 0 else None)
M.draw_mesh(pn, FLAT, zn.mesh('rifle'), (760, 300, 0), M.rot(0.2, 0, 0), scale=2.2)
M.draw_mesh(pn, FLAT, zn.mesh('book'), (760, 640, 0), M.rot(0, 1.15, 0), scale=4)
M.draw_mesh(pn, FLAT, zn.mesh('jar'), (900, 860, 0), M.rot(0, -0.2, 0), scale=6)
flatten(im, lay); im.convert('RGB').save('/tmp/kit_test.png'); print('ok')
