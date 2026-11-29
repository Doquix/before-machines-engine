"""E025 pose and prop sheet: every new period item, checked against its CARRY line before any scene code."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
import zn
from lib import *
import world25 as W25, mesh3d as M, rig as R
from PIL import Image
FLAT = W25.Cam3(0, 0, -3600, 0, F=3600, horizon=0, cx=0)
im = Image.new('RGBA', (W, H), PARCH + (255,)); lay = new_layer(); pn = Pen(lay, cam=False)
pn.text(540, 54, 'E025 PERIOD KIT: MING REPEATING CROSSBOW', 38, INK, 'Black')
pn.text(540, 96, 'pose sheet against the CARRY lines (light from screen right)', 24, MUTED, 'Bold')

# row 1: the lever cycle, large, cutaway on the middle state
pn.text(540, 150, '1  LEVER CYCLE (zhuge nu, about 60 cm)', 28, INK, 'Black')
lab = [('PUSH FORWARD', 'notch drops over the string', dict(u=1.0, caught=True, groove=False)),
       ('PULL BACK', 'string drawn, next bolt drops', dict(u=0.45, caught=True, groove=True, cut=True)),
       ('END OF PULL', 'string slips free: it fires', dict(u=0.0, caught=False, groove=False, fly=60))]
for i, (a, b, st) in enumerate(lab):
    cx = 190 + i * 350; cy = 330
    m = zn.zhugenu_mesh(st['u'], st['caught'], st['groove'], 9 if i < 2 else 8, st.get('cut', False), bolt_fly=st.get('fly'))
    M.draw_mesh(pn, FLAT, m, (cx + 40, cy, 0), zn.xrot(1, 0.55, -0.35), scale=2.6)
    pn.text(cx, cy + 150, a, 24, RUST, 'Black'); pn.text(cx, cy + 178, b, 19, INK, 'Bold')

# row 2: carry and action poses (Keeper)
pn.text(540, 556, '2  KEEPER: CARRY, PUSH, PULL, SHOOT', 28, INK, 'Black')
pn.text(540, 588, 'lunge to shoot, muzzle a little up (1843 Zhili training album); right hand at the tail, left on the lever', 20, MUTED, 'Bold')
GY = 960; K = 1.25; xs = [150, 410, 670, 930]
poses = [('CARRY', R.pose('idle', torso=2), dict(u=1.0, caught=True), 'neutral'),
         ('PUSH', R.pose('idle', torso=-4, thF=10, thB=-10), dict(u=1.0, caught=False), 'determined'),
         ('PULL', R.pose('idle', torso=5, thF=12, thB=-8), dict(u=0.35, caught=True, groove=True), 'determined'),
         ('SHOOT', R.pose('brace', torso=8, head=-6, thF=40, shF=-8, thB=-32, shB=-12), dict(u=0.0, caught=False, fly=58, tilt=0.14), 'determined')]
for x, (nm, p, st, ex) in zip(xs, poses):
    st = dict(st); st['draw'] = zn.flat_draw(x, GY, K, FLAT)
    zn.ming(pn, x, GY, K, 1, p=p, out='zn_keeper', expr=ex, xbow=st)
    pn.text(x, GY + 34, nm, 24, INK, 'Black')

# row 3: the others (every look different), and the scale bar
GY3 = 1460
pn.text(540, 1060, '3  WHO IT WAS FOR (framed waist up in the video)', 28, INK, 'Black')
others = [('zn_scholar', 'SCHOLAR', 'worried', dict(u=1.0, caught=True)), ('zn_palace', 'PALACE WOMAN', 'determined', dict(u=0.5, caught=True, groove=True)),
          ('zn_wife', 'HOUSEHOLD', 'determined', dict(u=1.0, caught=True, groove=False))]
for i, (o, nm, ex, st) in enumerate(others):
    x = 160 + i * 300; st = dict(st); st['draw'] = zn.flat_draw(x, GY3, K, FLAT)
    zn.ming(pn, x, GY3, K, 1, p=R.pose('idle', torso=3), out=o, expr=ex, xbow=st)
    pn.text(x, GY3 + 34, nm, 22, INK, 'Black')
bx = 950; by = 1480
pn.line([(bx - 77 * K, by), (bx + 77 * K, by)], INK, 3)
for xx in (bx - 77 * K, bx + 77 * K): pn.line([(xx, by - 8), (xx, by + 8)], INK, 3)
pn.text(bx, by + 24, '1 m', 20, INK, 'Black')

# row 4: hook props and inserts
pn.text(540, 1545, '4  HOOK RIFLE, MANUAL, POISON', 28, INK, 'Black')
pn.rect(40, 1575, 500, 1720, fill=(160, 124, 86), outline=INK, width=3)               # door lintel board
M.draw_mesh(pn, FLAT, zn.mesh('rifle'), (230, 1612, -10), M.rot(0, 0, 0), scale=1.6)
for px, py in ((150, 1626), (330, 1622)):     # pegs project from the wall UNDER the rifle; the rifle rests on them
    pn.rect(px - 7, py, px + 7, py + 16, fill=(120, 86, 54), outline=INK, width=2.5)
    pn.ell(px, py + 16, 9, 5, fill=(150, 112, 72), outline=INK, width=2.5)
pn.text(280, 1745, 'lever action rifle on pegs', 18, INK, 'Bold')
M.draw_mesh(pn, FLAT, zn.mesh('book'), (700, 1650, 0), M.rot(0, 1.2, 0), scale=2.6)
pn.text(700, 1745, 'manual, crossbow page', 18, INK, 'Bold')
M.draw_mesh(pn, FLAT, zn.mesh('jar'), (960, 1680, 0), M.rot(0, -0.25, 0), scale=4.0)
mb = M.Mesh(); zn.bolt_into(mb, 0, 0, 0, poison=True); mb.done()
M.draw_mesh(pn, FLAT, mb, (930, 1585, 0), M.rot(0.3, 0, -0.5), scale=3.2)
pn.text(950, 1745, 'tip in aconite', 18, INK, 'Bold')
pn.text(540, 1840, 'house rule: robes and skirts stop at the knee (real ones reached the ankle); those figures are framed waist up', 17, MUTED, 'Bold')
flatten(im, lay)
out = os.path.join(ROOT, 'docs', 'reference', 'e025_period_props.png')
im.convert('RGB').save(out); print(out)
