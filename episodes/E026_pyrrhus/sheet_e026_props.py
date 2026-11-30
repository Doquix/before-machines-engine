"""E026 pose and prop sheet: every new period item, checked against its CARRY line before any scene code."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pyr
from pyr import *
from PIL import Image
print('installed parts:', pyr.install_parts(force=('pyr_helm',)))
im = Image.new('RGBA', (W, H), PARCH + (255,)); lay = new_layer(); pn = Pen(lay, cam=False)
pn.text(540, 44, 'E026 PERIOD KIT: PYRRHUS AND HIS WAR ELEPHANTS', 34, INK, 'Black')
pn.text(540, 82, 'pose sheet against the CARRY lines (light from screen right)', 22, MUTED, 'Bold')

# row 1: the two signatures, big
pn.text(540, 124, '1  SIGNATURES: PYRRHUS (horned crest, purple cloak)  |  APPIUS (blind, white toga)', 22, INK, 'Black')
GY = 600; K = 1.15
fig(pn, 150, GY, K, 1, R.pose('idle', torso=2), 'pyrrhus26', 'determined')
pn.text(150, GY + 30, 'PYRRHUS', 22, INK, 'Black')
fig(pn, 380, GY, K, 1, R.pose('idle', torso=1), 'pyrrhus26_bare', 'worried', held_helmet=True)
pn.text(380, GY + 30, 'HELMET UNDER L ARM', 20, INK, 'Black')
mesh_here(pn, M.get('pyr_helmet'), 620, 420, M.rot(0.55, 0.15, 0), 1.3)
pn.text(610, GY + 30, 'HOOK HELMET (3D)', 20, INK, 'Black')
import props as PRP
PRP.tag(pn, 610, 520, 'PROP ONLY', 22, rot_=-4)
appius_in_litter(pn, 900, GY, 0.82, speak=0.7, step=0.1)
pn.text(900, GY + 30, 'APPIUS IN LITTER, SONS', 20, INK, 'Black')

# row 2: the armies
pn.text(540, 668, '2  ROMAN LEGIONARY 280 BC  |  EPIROTE PHALANGITE  |  THE FRIEND  |  CINEAS', 22, INK, 'Black')
GY2 = 1140
fig(pn, 120, GY2, K, 1, R.pose('idle', torso=2), 'rleg26a', 'determined', shield='scutum', spear='hasta', spear_ang=-math.pi / 2 - 0.15)
pn.text(120, GY2 + 30, 'HASTATUS', 20, INK, 'Black')
fig(pn, 330, GY2, K, 1, R.pose('idle', torso=2), 'rleg26b', 'worried', shield='scutum', spear='hasta', spear_ang=-math.pi / 2 - 0.1)
pn.text(330, GY2 + 30, 'LEGIONARY B', 20, INK, 'Black')
# the phalangite on his own layer, framed: the full length sarissa runs out of the top of his panel (it continues to
# about 6 m), so nothing crosses the row titles and the spear is never drawn broken
lay2 = new_layer(); pn2 = Pen(lay2, cam=False)
fig(pn2, 560, GY2, K, 1, R.pose('idle', torso=2, thF=8, thB=-6), 'epi26a', 'determined', shield='pelta', spear='sarissa')
from PIL import ImageDraw
TOP = 712
ImageDraw.Draw(lay2).rectangle([0, 0, lay2.width, TOP * SS], fill=(0, 0, 0, 0))
pn.line([(462, TOP), (658, TOP)], MUTED, 2)
pn.line([(462, TOP), (462, TOP + 26)], MUTED, 2); pn.line([(658, TOP), (658, TOP + 26)], MUTED, 2)
lay.alpha_composite(lay2)
pn.text(560, 1196, 'sarissa runs out of frame: about 6 m long', 15, MUTED, 'Bold')
pn.text(560, GY2 + 30, 'PHALANGITE', 20, INK, 'Black')
fig(pn, 760, GY2, K, 1, R.pose('idle', torso=2, uaF=60, faF=90), 'friend26', 'happy')
pn.text(760, GY2 + 30, 'FRIEND', 20, INK, 'Black')
fig(pn, 960, GY2, K, 1, R.pose('idle', torso=1), 'envoy26', 'worried')
pn.text(960, GY2 + 30, 'CINEAS (ENVOY)', 20, INK, 'Black')

# row 3: elephant and horse
pn.text(540, 1226, '3  WAR ELEPHANT (Capena plate)  |  ROMAN HORSE: CALM, REAR, BOLT', 22, INK, 'Black')
war_elephant(pn, 300, 1700, 0.62, 1, ph=0.2, walk=0.6, trunk=0.0)
pn.text(300, 1730, 'ELEPHANT, TOWER, MAHOUT', 20, INK, 'Black')
for i, u in enumerate((0.0, 0.4, 0.85)):
    cav_horse(pn, 680 + i * 170, 1520, 0.62, -1, u=u)
pn.text(850, 1550, 'CALM / REAR (about the hind hooves) / BOLT', 18, INK, 'Black')
war_elephant(pn, 860, 1880, 0.38, -1, trunk=1.0, ear=1.0, eye='wild', tower=True)
pn.text(860, 1900, 'TRUMPETING', 18, INK, 'Black')
bx = 520; by = 1880; K3 = 0.62
pn.line([(bx - 77 * K3, by), (bx + 77 * K3, by)], INK, 3)
pn.text(bx, by + 18, '1 m', 18, INK, 'Black')
flatten(im, lay)
out = os.path.join(ROOT, 'docs', 'reference', 'e026_period_props.png'); im.convert('RGB').save(out); print(out)
