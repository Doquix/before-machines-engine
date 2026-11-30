"""E026 Pyrrhus and his war elephants (structure H, story arc). Rig v2 cutout figures with anatomy.joints, world25
scenes, mesh3d props. Usage: python3 render_e26.py preview a b | still t1 t2 ... | strip | frames a b | qcjson
Screen direction: Pyrrhus's army and the elephants advance screen LEFT (f = -1); Rome stands on the left facing right.
Home set: the ship deck (shots 2, 4, 12, 24, 25, 26)."""
import math, os, sys, json, random, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [ROOT, HERE]
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from lib import *
from detail import shade, light
import lib
import rig as R, rig_cutout as C, world25 as W25, mesh3d as M, props as PR, emphasis as EM, actions as A
import pyr
from pyr import fig, war_elephant, cav_horse, appius_in_litter, mesh_here
PREVIEW = len(sys.argv) > 1 and sys.argv[1] == 'preview'
if PREVIEW: lib.SS = 1
CAM.drift = 0; CAM.set(0)
CUR = {'t': 0.0, 'qc': []}
def qc(kind, **kw): CUR['qc'].append(dict(t=kind, **kw))
def qbox(kind, x0, y0, x1, y1): qc(kind, box=[float(min(x0, x1)), float(min(y0, y1)), float(max(x0, x1)), float(max(y0, y1))])
_tag = PR.tag
def _tag_w(pn, x, y, text, sz=46, *a, **k):
    qc('text', px=sz * pn.T[0]); k['rot_'] = 0          # tags are never slanted (user rule from E026)
    return _tag(pn, x, y, text, sz, *a, **k)
PR.tag = _tag_w

WD = json.load(open(os.path.join(HERE, 'words.json')))
def on(word, n=1):
    c = 0
    for x in WD:
        if re.sub(r"[^a-z0-9']", '', x['w'].lower()) == word:
            c += 1
            if c == n: return x['t']
    raise KeyError((word, n))
END = WD[-1]['e'] + 1.0
FLAT = W25.Cam3(0, 0, -3600, 0, F=3600, horizon=0, cx=0)
def blink(x=0.0): return R.blink_at(CUR['t'], x * 0.0031) if hasattr(R, 'blink_at') else 0.0

def ke(t, keys, ease=eio):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t < t1:
            u = ease((t - t0) / (t1 - t0))
            return tuple(lerp(a, b, u) for a, b in zip(v0, v1)) if isinstance(v0, tuple) else lerp(v0, v1, u)
    return keys[-1][1]
def sm(x): x = clamp(x); return x * x * (3 - 2 * x)

def frame_cam(X, Z, Yt, Yb, st, sb, hy=900.0, F=3600.0, sx=540.0):
    """Camera so that world heights Yt..Yb at depth Z land on screen rows st..sb, subject column at sx."""
    k = (sb - st) / (Yb - Yt); zr = F / k
    cy = Yb - (sb - hy) / k
    return W25.Cam3(X - (sx - 540) / k, cy, Z - zr, 0.0, F, hy)

# ---------------- shot table (starts are measured word onsets) ----------------
SHOTS = [(0.0, 's1'), (on('and'), 's2'), (on('in'), 's3'), (on('landed'), 's4'), (on('and', 2), 's5'),
         (on('roman'), 's6'), (on('seen'), 's7'), (on('they'), 's8'), (on('and', 3), 's9'), (on('pyrrhus', 2), 's10'),
         (on('but'), 's11'), (on('and', 4), 's12'), (on('rome', 2), 's13'), (on('a'), 's14'), (on('to', 2), 's15'),
         (on('a', 2), 's16'), (on('rome', 3), 's17'), (on('when'), 's20'), (on('he', 2), 's21'), (on('destroy'), 's21b'),
         (on('we'), 's22'), (on('a', 4), 's23'), (on('a', 5), 's24'), (on('he', 3), 's25'), (on('and', 5), 's26')]
SLIDES = {on('in'), on('roman'), on('rome', 2), on('a', 2), on('we')}
DISSOLVES = {on('a', 4), on('a', 5)}
PUNCH = [(on('broke'), 0.05), (on('no', 2), 0.06), (on('6000'), 0.05), (on('epirus'), 0.06), (on('pyrrhic'), 0.07)]

# ---------------- palette ----------------
SKY_DUSK = ((92, 84, 118), (236, 168, 120)); SKY_DAY = ((132, 170, 204), (232, 224, 200))
SEA = (70, 104, 126); SEA_D = (52, 80, 100); SEA_DUSK = (84, 82, 106)
DECK = (166, 124, 80); DECK_D = (130, 94, 58); RAIL = (140, 100, 62)
GOLD_G = (196, 176, 112); GREEN_G = (122, 146, 88)

# ---------------- the home set: the ship deck (Kyrenia type, BM-P077) ----------------
def deck_group(scene, dusk=0.0, sail='full', rope=True, helmet=None, crowd=0, crowd_t=0.0, seed=3, damaged=False):
    """Deck from Z 500 to 4200, beam about 680 (4.4 m), rails at both sides, mast at Z 2600 with yard and sail."""
    def draw(pn, cam):
        def P(X, Y, Z):
            pr = cam.proj(X, Y, Z); return (pr[0], pr[1]) if pr else None
        col = lerpc(DECK, (120, 92, 80), dusk * .5); cd = lerpc(DECK_D, (88, 66, 64), dusk * .5)
        # deck planks
        z0, z1 = cam.z + 20, 4200
        pts = [P(-340, 0, z0), P(340, 0, z0), P(250, 0, z1), P(-250, 0, z1)]
        if None in pts: return
        pn.poly(pts, fill=col)
        for i in range(-6, 7):
            a = P(i * 52, 0, z0); b = P(i * 38, 0, z1)
            if a and b: pn.line([a, b], cd, 1.6)
        for zz in (900, 1500, 2200, 3000, 3800):
            if zz > z0:
                a = P(-330 + (zz - 500) * .024, 0, zz); b = P(330 - (zz - 500) * .024, 0, zz)
                if a and b: pn.line([a, b], shade(cd, .1), 1.0)
        # rails (bulwarks) on both sides
        for sx_ in (-1, 1):
            top = [P(sx_ * 340, -110, z0), P(sx_ * 250, -96, z1)]; bot = [P(sx_ * 340, 0, z0), P(sx_ * 250, 0, z1)]
            if None in top + bot: continue
            pn.poly([bot[0], top[0], top[1], bot[1]], fill=lerpc(RAIL, (96, 74, 70), dusk * .5), outline=INK, width=2.4)
            pn.line(top, light(RAIL, .2), 6); pn.line(top, INK, 1.4)
            for zz in range(700, 4200, 420):
                a = P(sx_ * (340 - (zz - 500) * .024), 0, zz); b = P(sx_ * (340 - (zz - 500) * .024), -104, zz)
                if a and b and zz > z0: pn.line([a, b], shade(RAIL, .3), 2.0)
        # mast, yard and sail
        mb = P(0, 0, 2600); mt = P(0, -1500, 2600)
        if mb and mt:
            w = 16 * (mb[0] - (P(-1, 0, 2600)[0])) / 1.0 if False else max(3, 22 * cam.F / (2600 - cam.z) / 3.6)
            pn.rect(mb[0] - w / 2, mt[1], mb[0] + w / 2, mb[1], fill=(122, 88, 54), outline=INK, width=2)
            yl, yr = P(-420, -1380, 2600), P(420, -1380, 2600)
            pn.line([yl, yr], INK, max(4, w * .8)); pn.line([yl, yr], (140, 100, 62), max(2, w * .5))
            if sail == 'full':
                bl, br = P(-400, -560, 2600), P(400, -560, 2600)
                bulge = 40 * cam.F / (2600 - cam.z) / 3.6
                sp = [yl] + [(lerp(yl[0], yr[0], u), yl[1] + 6 + bulge * .2 * math.sin(math.pi * u)) for u in (0.25, 0.5, 0.75)] + [yr, br] + \
                     [(lerp(br[0], bl[0], u), br[1] + bulge * math.sin(math.pi * u)) for u in (0.25, 0.5, 0.75)] + [bl]
                pn.poly(sp, fill=lerpc((232, 222, 196), (200, 170, 150), dusk), outline=INK, width=2.4)
                for u in (0.2, 0.4, 0.6, 0.8):
                    a = (lerp(yl[0], yr[0], u), yl[1] + 8); b = (lerp(bl[0], br[0], u), br[1] + bulge * math.sin(math.pi * u))
                    pn.line([a, b], (196, 184, 156), 1.4)
            elif sail == 'torn':     # storm damage: the yard snapped, the sail in rags
                mid = P(40, -1380, 2600); hang = P(250, -900, 2600)
                pn.line([yl, mid], INK, max(4, w * .8)); pn.line([yl, mid], (140, 100, 62), max(2, w * .5))
                pn.line([mid, hang], INK, max(4, w * .8)); pn.line([mid, hang], (140, 100, 62), max(2, w * .5))
                for j, (a_, b_) in enumerate(((-380, -40), (-260, -20), (-120, 0))):
                    top = P(a_, -1370, 2600); topb = P(a_ + 90, -1370, 2600)
                    L_ = 360 + 140 * (j % 2)
                    rag = [top, topb, P(a_ + 80, -1370 + L_, 2600), P(a_ + 50, -1370 + L_ - 50, 2600), P(a_ + 20, -1370 + L_ + 20, 2600)]
                    pn.poly(rag, fill=lerpc((232, 222, 196), (200, 170, 150), dusk), outline=INK, width=2)
            else:     # furled on the yard
                pn.line([yl, yr], (214, 200, 170), max(8, w * 1.2)); pn.line([yl, yr], INK, 1.2)
            for (a, b) in ((P(0, -1500, 2600), P(-330, 0, 900)), (P(0, -1500, 2600), P(330, 0, 900)), (P(0, -1500, 2600), P(0, -90, 4150))):
                if a and b: pn.line([a, b], (70, 56, 40), 1.6)
    scene.group(0, 2600, draw)
    if damaged:
        def dmg(pn, cam):
            def P(X, Y, Z):
                pr = cam.proj(X, Y, Z); return (pr[0], pr[1]) if pr else None
            a, b_ = P(250, -100, 1500), P(250, -100, 1900)        # a broken gap in the right rail, splintered ends
            c, d = P(250, 0, 1500), P(250, 0, 1900)
            if a and b_ and c and d:
                sea_c = lerpc(SEA, SEA_DUSK, dusk)
                pn.poly([a, b_, d, c], fill=lerpc((236, 200, 150), (210, 160, 130), dusk))
                for q in (a, b_):
                    pn.poly([q, (q[0] + 8, q[1] - 26), (q[0] + 2, q[1] - 12), (q[0] - 6, q[1] - 30), (q[0] - 4, q[1] + 6)], fill=(176, 136, 90), outline=INK, width=2)
            for (X0, Z0, X1, Z1) in ((-120, 1100, 60, 1600), (40, 2100, 160, 2500)):       # cracked planks
                e, g = P(X0, 0, Z0), P(X1, 0, Z1)
                if e and g: pn.line([e, ((e[0] + g[0]) / 2 + 10, (e[1] + g[1]) / 2), g], (60, 40, 26), 4)
            for (X, Z) in ((-60, 1300), (120, 1700), (-160, 2000)):                     # loose broken boards
                q = P(X, 0, Z); r_ = P(X + 90, 0, Z + 60)
                if q and r_: pn.line([q, r_], INK, 9); pn.line([q, r_], (176, 136, 90), 6)
        scene.group(0, 1700, dmg)
    if rope:
        def coil(pn, sx, sy, k):
            for i in range(4):
                pn.ell(sx, sy - (8 + i * 11) * k, (84 - i * 4) * k, (22 - i) * k, fill=(176, 150, 100), outline=INK, width=2 * k)
        scene.card(70, 1395, coil)

def sea_scene(dusk=0.0, eye=-170.0):
    top, bot = (lerpc(SKY_DAY[0], SKY_DUSK[0], dusk), lerpc(SKY_DAY[1], SKY_DUSK[1], dusk))
    sc = W25.Scene(top, bot)
    sc.ground(lerpc(SEA, SEA_DUSK, dusk), lerpc(SEA_D, shade(SEA_DUSK, .15), dusk))
    return sc

def italy_coast(sc, Z=26000, col=(118, 128, 120), show=1.0):
    if show > 0.01:
        sc.ridge(Z, lambda X: (260 + 180 * math.sin(X / 3000) + 90 * math.sin(X / 900)) * show, col)

# ---------------- people helpers ----------------
def Fig(sc, X, Z, out, f=1, store=None, **kw):
    def draw(pn, sx, sy, k):
        kw2 = dict(kw); kw2.setdefault('t', CUR['t']); kw2.setdefault('blink', blink(X))
        r = fig(pn, sx, sy, k, f, out=out, **kw2)
        if store is not None:
            hx, hy = r['J']['head']; store['head'] = (sx + hx * k, sy + hy * k, 46 * k); store['fig'] = (sx - 60 * k, sy - 300 * k, sx + 60 * k, sy)
    sc.card(X, Z, draw)

MINI = {'rome': dict(tunic=(200, 188, 160), helm=(190, 146, 70), shield=(150, 70, 46), crest=(50, 36, 60)),
        'epi': dict(tunic=(150, 60, 44), helm=(196, 150, 72), shield=(196, 150, 72), crest=None)}
def mini(pn, x, y, k, side='rome', spear='up', lean=0.0, f=1, seed=0):
    """Formation soldier (identical small figures are allowed in formations): simple but correct kit."""
    c = MINI[side]; rnd = random.Random(seed)
    pn.push(x, y, k)
    if abs(lean) > 0.01: pass
    sk = (214, 178, 142)
    pn.line([(-8, 0), (-6, -70)], INK, 9); pn.line([(8, 0), (6, -70)], INK, 9)
    pn.line([(-8, 0), (-6, -70)], sk, 5); pn.line([(8, 0), (6, -70)], sk, 5)
    if side == 'epi' and spear in ('up', 'level'):
        if spear == 'up':
            pn.line([(-30 * f, 60), (-30 * f - 30 * f, -880)], INK, 6); pn.line([(-30 * f, 60), (-30 * f - 30 * f, -880)], (178, 140, 92), 3)
            for yy in (-90, -150): pn.circ(-30 * f - 30 * f * (60 - yy) / 940, yy, 11, fill=(214, 178, 142), outline=INK, width=2.4)
        else: pn.line([(40 * f, -110), (40 * f + 700 * f, -150)], INK, 6); pn.line([(40 * f, -110), (40 * f + 700 * f, -150)], (178, 140, 92), 3)
    if side == 'rome' and spear == 'up':
        pn.line([(-34, 40), (-40, -290)], INK, 6); pn.line([(-34, 40), (-40, -290)], (178, 140, 92), 3)
        pn.poly([(-44, -290), (-40, -318), (-36, -290)], fill=(112, 116, 124), outline=INK, width=1.6)
        pn.circ(-36, -120, 11, fill=(214, 178, 142), outline=INK, width=2.4)
    pn.poly([(-28, -66), (28, -66), (24, -170), (-24, -170)], fill=c['tunic'], outline=INK, width=3)
    pn.circ(0, -210, 40, fill=sk, outline=INK, width=3)
    for ex in (-13, 13): pn.circ(ex * f if False else ex, -206, 5, fill=INK)
    pn.poly([(-42, -214), (-38, -244), (0, -262), (38, -244), (42, -214)], fill=c['helm'], outline=INK, width=3)
    if c['crest']:
        for dx in (-8, 0, 8): pn.line([(dx, -262), (dx * 1.6, -310)], c['crest'], 5)
    if side == 'rome':
        pn.ell(30, -110, 30, 58, fill=c['shield'], outline=INK, width=3); pn.line([(30, -164), (30, -56)], (176, 132, 84), 3)
    else:
        pn.circ(24, -150, 34, fill=c['shield'], outline=INK, width=3); pn.circ(24, -150, 6, fill=light(c['shield'], .2))
    pn.pop()

ROME_OUT = ('rleg26a', 'rleg26b', 'rleg26c'); EPI_OUT = ('epi26a', 'epi26b')
def soldier(pn, x, y, k, side, f, i, expr='determined', armed=True):
    """A formation soldier drawn with the same rig, kit and anatomy as every other character (never a flat token)."""
    t = CUR['t']
    if side == 'rome':
        fig(pn, x, y, k, f, R.pose('idle', torso=1), ROME_OUT[i % 3], expr, t=t + i, blink=blink(i * 37.0),
            shield='scutum' if armed else None, spear='hasta' if armed else None, spear_ang=-math.pi / 2 - 0.12)
    else:
        fig(pn, x, y, k, f, R.pose('idle', torso=1), EPI_OUT[i % 2], expr, t=t + i, blink=blink(i * 37.0),
            shield='pelta' if armed else None, spear='sarissa' if armed else None)

def rank(sc, side, X0, X1, Z, n, spear='up', f=1, jitter=0.0, back=0.0, seed=1, fall=0.0):
    rnd = random.Random(seed)
    offs = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random()) for _ in range(n)]
    def draw(pn, cam):
        for i in range(n):
            X = lerp(X0, X1, i / max(1, n - 1)) + offs[i][0] * jitter
            Zi = Z + offs[i][1] * jitter * 0.6 + back * (0.6 + 0.8 * offs[i][2])
            p = cam.proj(X, 0, Zi)
            if not p: continue
            ff = -f if (fall > 0 and offs[i][2] < fall * 2.4) else f        # men turning to run
            if fall > 0 and offs[i][2] < fall:      # knocked down in the rout (not dead): thrown on their backs, afraid
                A.draw_rotated(pn, p[0], p[1] - 24 * p[2], 90 * (1 if offs[i][0] > 0 else -1),
                               lambda pn_, p=p, i=i: soldier(pn_, p[0], p[1] - 24 * p[2], p[2], side, f, i, expr='terrified', armed=False))
            else:
                soldier(pn, p[0], p[1], p[2], side, ff, i, expr='terrified' if ff != f else 'determined', armed=(ff == f))
    sc.group((X0 + X1) / 2, Z, draw)

# ---------------- scenery ----------------
def plain(sc, season='summer', seed=1, river=False):
    g = GOLD_G if season == 'summer' else GREEN_G
    sc.ridge(30000, 2200, (150, 156, 170) if season == 'summer' else (176, 184, 200), seed=seed)
    if season == 'spring':     # snow on the far Apennine ridges carries the year (time inside the scene)
        sc.ridge(29000, lambda X: 1500 + 500 * math.sin(X / 4000 + 1) + 200 * math.sin(X / 1300), (238, 240, 246), seed=seed + 4)
    sc.ridge(16000, 900, (132, 140, 110) if season == 'summer' else (110, 132, 98), seed=seed + 1)
    sc.ridge(9000, 380, (166, 150, 96) if season == 'summer' else (126, 150, 92), seed=seed + 2)
    sc.ground(g, shade(g, .07))
    sc.tufts(140, -3000, 3000, 500, 12000, shade(g, .3), seed=seed, size=1.2)
    for i, (X, Z) in enumerate(((-1400, 5200), (1700, 6200), (-2600, 8000), (2400, 4400))):
        sc.card(X, Z, W25.oak(sc, seed + i, 1.3))
    for i, (X, Z) in enumerate(((-500, 1500), (650, 2200), (-900, 2900))):
        sc.card(X, Z, W25.rock(sc, seed + 10 + i, 1.2))

# ---------------- shots ----------------
def bg(col): return Image.new('RGBA', (W, H), col + (255,))

HOOK_Y = 780
def hook_white(t):
    """Shot 1: the horned helmet on white, already turning at frame 0."""
    im = bg((250, 248, 244)); lay = new_layer(); pn = Pen(lay, cam=False)
    yaw = 0.35 + 0.55 * sm(t / 1.6); sc = 3.6 + 0.4 * sm(t / 1.6)
    drop = (1 - sm(t / 0.45)) * -260                    # the helmet is already falling at frame 0
    pn.ell(540, HOOK_Y + 150, 380, 34, fill=(0, 0, 0, 30))
    for i, (dx, rz) in enumerate(((-170, 0.38), (170, -0.38))):      # two Roman shields crossed behind it: Rome beaten twice
        M.draw_mesh(pn, FLAT, M.get('scutum'), (540 + dx, HOOK_Y - 150, 60), M.rot(0, 0.1, rz), scale=2.5)
    M.draw_mesh(pn, FLAT, M.get('pyr_helmet'), (540, HOOK_Y + drop, 0), M.rot(yaw, 0.18, 0), scale=sc)
    flatten(im, lay)
    qbox('subject', 540 - 60 * sc, HOOK_Y - 120 * sc, 540 + 60 * sc, HOOK_Y + 30 * sc)
    return im

def deck_wide(t, cam, dusk=1.0, pyr_pose='slump', helmet_on_deck=True, expr='exhausted', sail='furled', coast=0.0):
    sc = sea_scene(dusk); italy_coast(sc, show=coast)
    deck_group(sc, dusk, sail)
    if helmet_on_deck:
        sc.card(-90, 1360, lambda pn, sx, sy, k: (mesh_here(pn, M.get('pyr_helmet'), sx / 1 if False else 0, 0, M.rot(0.9, 0.18, 0), 1.0) if False else
                                                 M.draw_mesh(pn, FLAT, M.get('pyr_helmet'), (sx, sy - 10 * k, 0), M.rot(0.9 + 0.0 * t, 0.18, 0), scale=k)))
    if pyr_pose == 'slump':
        Fig(sc, 70, 1370, 'pyrrhus26_bare', 1, p=R.pose('idle', torso=4, head=22, uaF=6, faF=40, uaB=-6, faB=-40), expr=expr, sit=True,
            look=(-0.2, 0.9))
    return sc.render(cam).convert('RGBA')

DECK_END = (0, 1360, -330, 40, 330, 1290)        # frame: helmet and Pyrrhus small on the deck
def deck_cam_open(t):
    """Shot 2: dolly out from the helmet (framed as on white) to the deck wide."""
    u = sm((t - 1.0) / (on('in') - 1.0))
    k_near = 3.6; zr_near = 3600 / k_near
    near = W25.Cam3(-90 - (540 - 540) / k_near, -130, 1360 - zr_near, 0, 3600, HOOK_Y + 0)
    far = frame_cam(-10, 1360, -330, 40, 330, 1290, hy=700)
    return W25.Cam3(lerp(near.x, far.x, u), lerp(near.y, far.y, u), lerp(near.z, far.z, u), 0, 3600, lerp(near.hy, far.hy, u))

def s1(t):
    """'He beat Rome twice': Pyrrhus in his horned helmet on the deck at dusk, two captured Roman shields at his feet,
    cloak in the wind, push in that is already moving at frame 0 (ease out)."""
    v = clamp(t / 1.57); u = 1 - (1 - v) ** 2
    sc = sea_scene(1.0); deck_group(sc, 1.0, 'full', rope=False)
    def shields(pn, sx, sy, k):
        for i, (dx, yaw, rz) in enumerate(((-170, -0.35, 0.25), (165, 0.4, -0.2))):
            M.draw_mesh(pn, FLAT, M.get('scutum'), (sx + dx * k, sy - 22 * k, 0), M.rot(yaw, 0.62, rz), scale=k * 0.8)
    sc.card(0, 1230, shields)
    Fig(sc, 0, 1300, 'pyrrhus26', -1, p=R.pose('idle', torso=-2, head=-6), expr='proud', wind=1.0, look=(-0.3, -0.2))
    cam = frame_cam(0, 1300, lerp(-450, -430, u), lerp(30, -60, u), 110, 1270, hy=720)
    im = sc.render(cam).convert('RGBA'); qbox('subject', 200, 110, 880, 1270)
    return im

def s2(t):
    im = deck_wide(t, deck_cam_open(t))
    qbox('subject', 240, 620, 820, 1290)
    return im

MAP = None
def s3(t):
    """Map: Epirus across the strait of Otranto to Tarentum (BM-P079)."""
    global MAP
    if MAP is None: MAP = Image.open(os.path.join(HERE, 'map_e26.png')).convert('RGBA')
    im = MAP.copy(); lay = new_layer(); pn = Pen(lay, cam=False)
    c_lon, c_lat, span = 18.4, 40.1, 6.0
    lat_px = span / H; lon_px = lat_px / math.cos(math.radians(c_lat))
    P = lambda lon, lat: ((lon - c_lon) / lon_px + W / 2, (c_lat - lat) / lat_px + H / 2)
    a = P(20.3, 39.45); b = P(17.24, 40.47)
    u = sm((t - (SHOTS[2][0] + 0.5)) / 1.6)
    pts = [(lerp(a[0], b[0], v), lerp(a[1], b[1], v) - 60 * math.sin(math.pi * v)) for v in np.linspace(0, u, 30)]
    if len(pts) > 1:
        for i in range(0, len(pts) - 1, 2): pn.line([pts[i], pts[i + 1]], (150, 40, 36), 7)
    pn.circ(*b, 12, fill=(150, 40, 36), outline=INK, width=3)
    pn.text(b[0] + 30, b[1] + 60, 'TARENTUM', 56, INK, 'Black')
    if t >= on('epirus'):
        e = PR.eoback(clamp((t - on('epirus')) / 0.25)) if hasattr(PR, 'eoback') else eoback(clamp((t - on('epirus')) / 0.25))
        pn.circ(*a, 16 * e, fill=(150, 40, 36), outline=INK, width=3)
        pn.text(a[0] - 190, a[1] - 60, 'EPIRUS', 56 * max(0.3, e), INK, 'Black')
    sh = pts[-1]
    pn.ell(sh[0], sh[1], 26, 10, fill=(120, 84, 50), outline=INK, width=3); pn.line([(sh[0], sh[1] - 6), (sh[0], sh[1] - 40)], INK, 3)
    pn.poly([(sh[0] - 16, sh[1] - 38), (sh[0] + 16, sh[1] - 38), (sh[0] + 12, sh[1] - 14), (sh[0] - 12, sh[1] - 14)], fill=(232, 222, 196), outline=INK, width=2)
    if t > on('epirus'):
        PR.tag(pn, 640, 560, 'EPIRUS = NW GREECE', 52, t=clamp((t - on('epirus')) / 0.25), rot_=-3)
    flatten(im, lay)
    qbox('subject', min(a[0], b[0]) - 40, min(a[1], b[1]) - 120, max(a[0], b[0]) + 40, max(a[1], b[1]) + 60)
    z = 1.0 + 0.03 * (t - SHOTS[2][0]); q = 1 / z          # slow zoom onto the crossing (map: zoom, not dolly)
    return im.transform((W, H), Image.AFFINE, (q, 0, 700 - 700 * q, 0, q, 700 - 700 * q), Image.BILINEAR)

def s4(t):
    """Deck by day, full: Pyrrhus at the bow (signature helmet), phalangites behind with sarissas upright."""
    sc = sea_scene(0.0); italy_coast(sc, show=0.8)
    deck_group(sc, 0.0, 'full', rope=False)
    for j, Z in enumerate((2200, 1850)):
        rank(sc, 'epi', -230, 230, Z, 5, 'up', f=-1, jitter=18, seed=j + 3)
    wind = 1.0
    Fig(sc, 60, 1150, 'pyrrhus26', -1, p=R.pose('idle', torso=-2), expr='proud', wind=wind, look=(-0.6, -0.1))
    u = sm((t - SHOTS[3][0]) / 2.6)
    cam = frame_cam(60, 1150, -440, -60, 240, 1290, hy=880, sx=lerp(560, 600, u))
    cam.z += -60 * u
    im = sc.render(cam).convert('RGBA'); qbox('subject', 380, 300, 760, 1290)
    return im

def s5(t):
    """Beach: a war elephant walks down the landing ramp, low angle; trunk rises on 'elephants'."""
    sc = W25.Scene((150, 184, 214), (236, 226, 200))
    sc.ridge(30000, 1400, (160, 170, 184)); sc.ridge(12000, 200, SEA)
    sc.ground((212, 194, 150), (200, 182, 138)); sc.tufts(60, -2000, 2000, 600, 6000, (150, 140, 96), seed=4)
    t0 = SHOTS[4][0]; ph = (t - t0) * 0.55
    X = lerp(520, 200, sm((t - t0) / 1.7)); tr = sm((t - on('elephants') + 0.15) / 0.3)
    nz = EM.pop_env(t, on('elephants'), hold=0.9)
    def el(pn, sx, sy, k): war_elephant(pn, sx, sy, k, -1, ph=ph, walk=1.0, trunk=tr, t=t, ear=0.3 * tr, noise=nz)
    sc.card(X, 1900, el)
    def ship(pn, sx, sy, k):        # the transport's hull and ramp behind
        pn.poly([(sx + 200 * k, sy - 260 * k), (sx + 1500 * k, sy - 300 * k), (sx + 1500 * k, sy - 40 * k), (sx + 300 * k, sy - 60 * k)], fill=(122, 88, 56), outline=INK, width=3 * k)
        pn.poly([(sx + 260 * k, sy - 230 * k), (sx - 120 * k, sy), (sx - 40 * k, sy), (sx + 320 * k, sy - 210 * k)], fill=(160, 120, 76), outline=INK, width=3 * k)
    sc.card(500, 2600, ship)
    cam = frame_cam(120, 1900, -660, 40, 330, 1250, hy=1180)
    im = sc.render(cam).convert('RGBA'); qbox('subject', 200, 300, 900, 1250)
    return im

def heraclea(t, cam, horses=(), elephants=(), extra=None):
    sc = W25.Scene((150, 178, 206), (238, 224, 190)); plain(sc, 'summer', seed=2)
    for (X, Z, f, u, kw) in horses:
        sc.card(X, Z, lambda pn, sx, sy, k, f=f, u=u, kw=kw: cav_horse(pn, sx, sy, k, f, u=u, t=t, **kw))
    for (X, Z, f, kw) in elephants:
        sc.card(X, Z, lambda pn, sx, sy, k, f=f, kw=kw: war_elephant(pn, sx, sy, k, f, t=t, **kw))
    if extra: extra(sc)
    return sc.render(cam).convert('RGBA')

def s6(t):
    """Roman cavalry (left, facing right) as the elephants come in from the right."""
    t0 = SHOTS[5][0]
    EX = lerp(640, 440, sm((t - t0) / 1.4))
    im = heraclea(t, frame_cam(80, 2200, -600, 40, 380, 1260, hy=980),
                  horses=[(-430, 2200, 1, 0.0, dict(ph=0.0)), (-170, 2450, 1, 0.0, dict(ph=0.3, col=(96, 70, 50), out='rcav26'))],
                  elephants=[(EX, 2200, -1, dict(ph=t * 0.5, walk=1.0, trunk=0.3))])
    qbox('subject', 100, 520, 1000, 1260)
    return im

def s7(t):
    """ECU on the horse's eye (ECU 1 of 2), drawn from horse anatomy: a large dark brown eye that is nearly all iris,
    a horizontal oval pupil with the corpora nigra (dark granules) on its upper edge, the white of the eye showing at
    the rear corner only in fear, long lashes on the upper lid, a bony orbital ridge above, tactile whiskers round the
    eye, short coat with the hair running back, a lock of forelock in the corner. The elephant is mirrored in the
    glossy cornea."""
    t0 = SHOTS[6][0]; u = sm((t - t0) / 0.3)
    COAT = (128, 86, 54); COAT_D = (102, 66, 40); COAT_L = (156, 110, 72)
    im = bg(COAT); lay = new_layer(); pn = Pen(lay, cam=False)
    sc = 1.0 + 0.05 * sm((t - t0) / 0.8)
    pn.push(540, 760, sc)
    for i in range(60):           # short coat, hair lying back (toward screen left: the horse faces right)
        rnd = random.Random(i); x = rnd.uniform(-620, 620); y = rnd.uniform(-760, 760)
        pn.line([(x, y), (x - 34, y + 6)], COAT_D, 3)
    # cheek and face contours: the head runs down toward the muzzle at lower right
    pn.poly(PR.smooth([(-700, 420), (-200, 330), (300, 420), (700, 640), (700, 900), (-700, 900)]), fill=COAT_D)
    pn.line(PR.smooth([(-700, 420), (-200, 330), (300, 420), (700, 640)], closed=False), INK, 6)
    # bony orbital ridge above the eye, lit from screen right
    pn.poly(PR.smooth([(-360, -150), (-120, -320), (200, -330), (420, -170), (360, -150), (180, -250), (-110, -240), (-320, -120)]), fill=COAT_L)
    pn.line(PR.smooth([(-360, -150), (-120, -320), (200, -330), (420, -170)], closed=False), shade(COAT, .3), 4)
    # forelock in the top left corner
    for i in range(7): pn.line(PR.smooth([(-520 + i * 30, -800), (-480 + i * 26, -560), (-430 + i * 30, -380)], closed=False), (48, 34, 26), 16)
    # lids and the eye
    lid = 40 * (1 - u)           # the upper lid lifts in fear
    eye = PR.smooth([(-330, 20), (-160, -150 + lid), (120, -175 + lid), (330, -40), (190, 110), (-120, 120)])
    pn.poly([(x, y + 10) for x, y in eye], fill=shade(COAT_D, .25))      # lid rim
    pn.poly(eye, fill=(40, 24, 16), outline=INK, width=8)
    if u > 0.05:                  # sclera shows only at the rear corner when the horse is afraid
        pn.poly(PR.smooth([(-330, 20), (-250, -70 + lid * .5), (-190, -40), (-200, 60), (-260, 80)]), fill=lerpc((40, 24, 16), (238, 230, 214), u))
    pn.poly(PR.smooth([(-180, 0), (-90, -120 + lid), (130, -140 + lid), (300, -40), (180, 90), (-110, 100)]), fill=(70, 40, 22))   # iris
    pw = lerp(150, 105, u); ph_ = lerp(52, 30, u)
    pn.ell(40, -20, pw, ph_, fill=(10, 6, 6))                                      # horizontal pupil
    for i in range(5): pn.circ(-40 + i * 30, -20 - ph_ + 4, 13, fill=(30, 18, 12))   # corpora nigra
    # the elephant mirrored in the cornea, and the window glint
    pn.push(80, 40, 0.24); war_elephant(pn, 0, 200, 1.0, -1, trunk=0.7, ear=0.6, tower=True, mahout=False, crew_out=()); pn.pop()
    pn.ell(-60, -90, 50, 26, fill=(250, 248, 240, 220)); pn.circ(150, 40, 10, fill=(250, 248, 240, 200))
    # upper lashes (horses have long upper lashes), whiskers round the eye
    for i in range(9):
        x0 = lerp(-250, 260, i / 8); y0 = lerp(-120, -150, math.sin(math.pi * i / 8)) + lid - 30 * math.sin(math.pi * i / 8)
        pn.line([(x0, y0), (x0 - 30, y0 - 70)], (30, 20, 14), 6)
    for (x0, y0, x1, y1) in ((-380, 60, -520, 120), (-360, 120, -470, 230), (380, 30, 520, -40), (260, 180, 360, 300)):
        pn.line([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 - 20), (x1, y1)], (40, 30, 24), 3)
    pn.pop(); flatten(im, lay); qbox('subject', 140, 480, 960, 1000)
    return im

def s8(t):
    """FS: the horse rears about its hind hooves, then bolts (rear_and_bolt recipe), Dutch angle."""
    t0 = SHOTS[7][0]; u = clamp((t - t0) / 0.9)
    im = heraclea(t, frame_cam(-60, 1500, -560, 40, 360, 1270, hy=1050),
                  horses=[(-40, 1500, 1, u, dict(ph=t * 1.8, noise=EM.pop_env(t, on('they') - 0.05, hold=0.7)))],
                  elephants=[(1100, 3300, -1, dict(trunk=1.0, ear=1.0, eye='wild'))])
    qbox('subject', 180, 420, 900, 1270)
    return im

def s9(t):
    """POV from the war tower on the elephant's back: past its head and raised trunk, down onto the Roman line
    breaking, men running to both sides, shields dropped (high angle, foreground frame)."""
    t0 = SHOTS[8][0]; u = sm((t - t0) / 1.4); br = sm((t - on('broke') + 0.2) / 0.6)
    sc = W25.Scene((150, 178, 206), (238, 224, 190)); plain(sc, 'summer', seed=2)
    rnd = random.Random(9)
    for i in range(14):
        X0 = rnd.uniform(-900, 900); Z = rnd.uniform(2600, 5200); side = 1 if X0 > 0 else -1
        run = br * (0.4 + 0.6 * rnd.random())
        X = X0 + side * 700 * run * (t - on('broke') + 0.2 if t > on('broke') - 0.2 else 0) * 0.6
        def man(pn, sx, sy, k, i=i, side=side, run=run):
            if run < 0.05:
                soldier(pn, sx, sy, k, 'rome', 1, i, expr='terrified')
            else:
                ph = math.sin(t * 13 + i)
                pp = R.pose('idle', thF=26 * ph, shF=-24 * max(0, ph), thB=-26 * ph, shB=-24 * max(0, -ph), uaF=50 * ph, faF=70, uaB=-50 * ph, faB=-60, torso=8 * side)
                fig(pn, sx, sy, k, side, pp, ROME_OUT[i % 3], 'terrified', t=t, weight=None)
        sc.card(X, Z, man)
        if br > 0.3 and i % 2 == 0:
            sc.card(X0 - 40, Z + 30, lambda pn, sx, sy, k: M.draw_mesh(pn, FLAT, M.get('scutum'), (sx, sy - 6 * k, 0), M.rot(0.4, 1.3, 0.3), scale=k * 0.62))
    cam = W25.Cam3(0, -560 + 30 * u, -300 + 200 * u, 0, 3600, 110)
    im = sc.render(cam).convert('RGBA')
    lay = new_layer(); pn = Pen(lay, cam=False)
    # foreground: the elephant's head from behind and above, ears out, trunk up, the mahout's back as a dark silhouette
    sw = 6 * math.sin(t * 1.3)
    HY = 1560          # the head sits low in frame, below the action
    pn.poly(PR.smooth([(140, H), (190, HY + 120), (340, HY), (540, HY - 30), (740, HY), (890, HY + 120), (940, H)]), fill=(118, 114, 112), outline=INK, width=6)
    for sx_ in (-1, 1):            # ears out to the sides, flapping
        pn.poly(PR.smooth([(540 + sx_ * 330, HY + 40), (540 + sx_ * 520, HY - 30 + sw), (540 + sx_ * 560, HY + 180), (540 + sx_ * 420, HY + 330), (540 + sx_ * 300, HY + 220)]),
                fill=(98, 94, 94), outline=INK, width=6)
    pn.poly(PR.smooth([(410, HY - 10), (475, HY - 55), (540, HY - 45), (605, HY - 55), (670, HY - 10), (540, HY + 10)]), fill=(140, 136, 132))   # the twin domes
    # trunk raised in an S toward the fleeing men, wrinkle rings across it
    tr = PR.smooth([(560, HY - 30), (610, HY - 200), (600, HY - 380), (660, HY - 520), (720, HY - 560)], closed=False, n=4)
    PR._taper(pn, tr, 74, 24, (118, 114, 112), 6)
    for i in range(2, len(tr) - 2, 2):
        a, b = tr[i - 1], tr[i + 1]; tx, ty = b[0] - a[0], b[1] - a[1]; n = math.hypot(tx, ty) or 1; nx, ny = -ty / n, tx / n
        w = lerp(34, 12, i / len(tr)); pn.line([(tr[i][0] - nx * w, tr[i][1] - ny * w), (tr[i][0] + nx * w, tr[i][1] + ny * w)], (90, 86, 86), 3)
    pn.poly(PR.smooth([(190, HY + 120), (210, HY + 10), (300, HY - 20), (390, HY + 10), (410, HY + 120)]), fill=(52, 38, 30))       # mahout from behind: shoulders,
    pn.circ(300, HY - 60, 50, fill=(62, 44, 34)); pn.ell(300, HY - 96, 60, 34, fill=(206, 196, 168), outline=INK, width=4)        # head and head cloth
    for x0 in (0, 1080):
        pn.rect(x0 - 40, HY - 40, x0 + 40, H, fill=(150, 108, 66), outline=INK, width=5)       # the tower's corner posts
    flatten(im, lay)
    if t > on('heraclea'):
        l2 = new_layer(); p2 = Pen(l2, cam=False)
        PR.tag(p2, 540, 300, 'SOUTHERN ITALY', 46, t=clamp((t - on('heraclea')) / 0.25)); flatten(im, l2)
    qbox('subject', 60, 300, 1020, 1260)
    return im

SMOKE = None
def s10(t):
    """MCU: Pyrrhus has won, and his face disagrees (H rule 3)."""
    t0 = SHOTS[9][0]
    sc = W25.Scene((170, 150, 140), (226, 206, 176)); plain(sc, 'summer', seed=5)
    Fig(sc, 0, 1200, 'pyrrhus26', -1, p=R.pose('idle', torso=-2, head=-4), expr='proud' if t > on('won') - 0.1 else 'determined', look=(-0.2, -0.3))
    cam = frame_cam(0, 1200, -430, -120, 60, 1250, hy=700)
    im = sc.render(cam).convert('RGBA'); qbox('subject', 200, 200, 880, 1240)
    return im

def s11(t):
    """High angle at dusk: Pyrrhus small among his fallen officers (no gore)."""
    sc = W25.Scene((120, 96, 120), (232, 170, 124)); plain(sc, 'summer', seed=6)
    for i, (X, Z, o) in enumerate(((-250, 2250, 'epi26b'), (250, 2550, 'epi26a'), (-230, 2900, 'epi26b'))):
        def dead(pn, sx, sy, k, o=o, i=i):        # lying flat on the back, limbs slack, X eyes (cartoon dead), no wounds
            sd = 1 if i % 2 else -1
            A.draw_rotated(pn, sx, sy - 24 * k, 90 * sd, lambda pn_: fig(pn_, sx, sy - 24 * k, k, 1, R.pose('idle', uaF=34, faF=40, uaB=-30, faB=-36, thF=8, thB=-12),
                                                                     o, 'dead', shadow=False, weight=None))
        sc.card(X, Z, dead)
    def helm(pn, sx, sy, k): pn.ell(sx, sy - 20 * k, 50 * k, 30 * k, fill=(196, 150, 72), outline=INK, width=3 * k)
    sc.card(330, 2300, helm)
    rnd = random.Random(21)
    for i in range(22):
        X = rnd.uniform(-1500, 1500); Z = rnd.uniform(3400, 9000); o = rnd.choice(('epi26a', 'epi26b', 'rleg26a', 'rleg26b', 'rleg26c'))
        sd = rnd.choice((-1, 1))
        def far_dead(pn, sx, sy, k, o=o, sd=sd):
            A.draw_rotated(pn, sx, sy - 24 * k, 90 * sd, lambda pn_: fig(pn_, sx, sy - 24 * k, k, 1, R.pose('idle', uaF=34, faF=40, uaB=-30, faB=-36), o, 'dead', shadow=False, weight=None))
        sc.card(X, Z, far_dead)
        if i % 3 == 0:
            sc.card(X + 120, Z + 40, lambda pn, sx, sy, k, i=i: M.draw_mesh(pn, FLAT, M.get('scutum' if i % 2 else 'pelta'), (sx, sy - 6 * k, 0), M.rot(0.5, 1.25, 0.2), scale=k * 0.6))
        if i % 4 == 1:
            sc.card(X - 90, Z + 20, lambda pn, sx, sy, k: (pn.line([(sx, sy), (sx + 40 * k, sy - 300 * k)], INK, max(2, 6 * k)), pn.line([(sx, sy), (sx + 40 * k, sy - 300 * k)], (178, 140, 92), max(1, 3.5 * k))))
    Fig(sc, 140, 3150, 'pyrrhus26', -1, p=R.pose('idle', torso=4, head=14), expr='crying', look=(0, 0.8))
    u = sm((t - SHOTS[10][0]) / 2.0)
    cam = W25.Cam3(40, -820 - 60 * u, -250 - 150 * u, 0, 3600, 80)
    im = sc.render(cam).convert('RGBA'); qbox('subject', 260, 500, 860, 1260)
    return im

def s12(t):
    """Home set: the empty deck at the quay, sail furled; the camera pans to the empty sea toward home."""
    t0 = SHOTS[11][0]; u = sm((t - t0) / (SHOTS[12][0] - t0))
    sc = sea_scene(0.35); deck_group(sc, 0.35, 'torn', rope=True, damaged=True)
    cam = frame_cam(0, 2400, -1450, 40, 110, 1260, hy=640)
    cam.x += lerp(-120, 220, u)
    im = sc.render(cam).convert('RGBA'); qbox('subject', 260, 300, 820, 1260)
    lay = new_layer(); pn = Pen(lay, cam=False)          # a gull crossing toward home: the only thing that moves out there
    gx = lerp(-60, 1140, (t - t0) / 2.2); gy = 520 + 30 * math.sin(t * 3); fl = math.sin(t * 11) * 14
    pn.line([(gx - 26, gy + fl), (gx, gy), (gx + 26, gy + fl)], INK, 5)
    flatten(im, lay)
    return im

CURIA = (214, 200, 176); CURIA_D = (178, 162, 136)
def curia_bg(pn, doors=0.0, inside=False):
    pn.rect(0, 0, W, H, fill=CURIA)
    for x in (120, 960):
        pn.rect(x - 50, 120, x + 50, 1300, fill=light(CURIA, .08), outline=INK, width=3)
        pn.rect(x - 64, 100, x + 64, 140, fill=CURIA_D, outline=INK, width=3)
    pn.rect(0, 1300, W, H, fill=(150, 128, 100)); pn.line([(0, 1300), (W, 1300)], INK, 3)
    for i in range(1, 8): pn.line([(i * 140, 1300), (i * 140 - 200, H)], (130, 110, 86), 2)
    if inside:
        for row in range(2):
            y = 980 + row * 140
            pn.rect(170, y, 910, y + 26, fill=(140, 100, 62), outline=INK, width=2.4)
            for i in range(9):
                x = 220 + i * 80 + row * 30
                pn.circ(x, y - 46, 24, fill=(214, 182, 148), outline=INK, width=2.4)
                pn.poly([(x - 30, y), (x - 26, y - 26), (x + 26, y - 26), (x + 30, y)], fill=(238, 232, 216), outline=INK, width=2.4)

def s13(t):
    """The senate's door shuts on Pyrrhus's envoy, Cineas (Plutarch 18). MS."""
    t0 = SHOTS[12][0]; dc = sm((t - on('rome', 2)) / 0.45)
    im = bg(CURIA); lay = new_layer(); pn = Pen(lay, cam=False)
    curia_bg(pn)
    pn.rect(250, 300, 830, 1300, fill=(50, 36, 30), outline=INK, width=4)        # doorway, dark hall behind
    for sd in (-1, 1):
        w = 290 * dc
        x0 = 250 if sd < 0 else 830 - w
        pn.rect(x0, 300, x0 + w, 1300, fill=(120, 82, 50), outline=INK, width=3)
        for j in range(3): pn.rect(x0 + 20, 340 + j * 310, x0 + w - 20, 600 + j * 310, outline=shade((120, 82, 50), .3), width=2)
        if w > 40: pn.circ(x0 + (w - 30 if sd < 0 else 30), 820, 10, fill=(196, 150, 72), outline=INK, width=2)
    def scroll(pn_, J): pass
    fig(pn, 540, 1300, 2.3, 1, R.pose('idle', torso=-3 - 6 * dc, head=-6 - 6 * dc), 'envoy26', 'angry' if dc > 0.4 else 'determined', t=t, look=(0, -0.3))
    if dc > 0.95 and t < on('rome', 2) + 0.75:
        for yy in (500, 700, 900): pn.line([(560, yy), (520, yy + 40)], INK, 5)
    flatten(im, lay); qbox('subject', 300, 400, 780, 1300)
    return im

def s14(t):
    """Appius carried in by his sons (FS, tracking)."""
    t0 = SHOTS[13][0]; u = (t - t0)
    im = bg(CURIA); lay = new_layer(); pn = Pen(lay, cam=False)
    curia_bg(pn, inside=True)
    x = lerp(620, 540, sm(u / 2.4))
    appius_in_litter(pn, x, 1290, 1.7, t=t, speak=0.0, expr='angry', step=u * 0.9, span=430)
    flatten(im, lay); qbox('subject', x - 460, 500, x + 460, 1290)
    return im

def s15(t):
    """CU Appius: blind, determined, the right hand rising on 'no' (punch)."""
    sp = sm((t - on('no', 2) + 0.15) / 0.3)
    im = bg(CURIA); lay = new_layer(); pn = Pen(lay, cam=False)
    curia_bg(pn, inside=True)
    appius_in_litter(pn, 540, 2050, 4.6, t=t, speak=sp, expr='angry', bearers=False)
    flatten(im, lay); qbox('subject', 260, 240, 820, 1260)
    return im

def asculum(t, cam, extra=None, dusk=0.0):
    sc = W25.Scene(lerpc((150, 180, 210), (120, 96, 120), dusk), lerpc((236, 232, 214), (232, 170, 124), dusk)); plain(sc, 'spring', seed=8)
    if extra: extra(sc)
    return sc.render(cam).convert('RGBA')

def s16(t):
    """EWS Asculum a year later: green spring, snow on the far ridges, two armies drawn up, an elephant tower."""
    u = sm((t - SHOTS[15][0]) / 1.8)
    def extra(sc):
        for j, Z in enumerate((3600, 3900)): rank(sc, 'rome', -950, -300, Z, 5, 'up', f=1, seed=40 + j)
        for j, Z in enumerate((3600, 3900)): rank(sc, 'epi', 300, 950, Z, 5, 'up', f=-1, seed=50 + j)
        sc.card(700, 4500, lambda pn, sx, sy, k: war_elephant(pn, sx, sy, k, -1, t=t))
    cam = W25.Cam3(0, -500, -1500 + 500 * u, 0, 3600, 700)
    im = asculum(t, cam, extra); qbox('subject', 100, 600, 980, 1100)
    return im

# ---- the one graphic sequence: losses as tokens (1 token = 500 men), Plutarch's figures ----
def token(pn, x, y, s, side):
    if side == 'rome':
        pn.circ(x, y, 22 * s, fill=(176, 62, 46), outline=INK, width=2.6)
        pn.poly([(x - 14 * s, y - 2 * s), (x - 12 * s, y - 14 * s), (x, y - 20 * s), (x + 12 * s, y - 14 * s), (x + 14 * s, y - 2 * s)], fill=(196, 150, 72), outline=INK, width=1.6)
    else:
        pn.circ(x, y, 22 * s, fill=(196, 150, 72), outline=INK, width=2.6)
        pn.poly([(x - 12 * s, y), (x - 10 * s, y - 12 * s), (x + 10 * s, y - 12 * s), (x + 12 * s, y)], fill=(150, 40, 36), outline=INK, width=1.6)
        for sd in (-1, 1): pn.line([(x + sd * 10 * s, y - 10 * s), (x + sd * 16 * s, y - 24 * s)], (206, 194, 166), 3 * s)

def bars(t, phase):
    im = bg(PARCH); lay = new_layer(); pn = Pen(lay, cam=False)
    for i in range(0, H, 6): pass
    if phase != 'term': pn.text(300, 440, 'ROME', 56, INK, 'Black'); pn.text(780, 440, 'PYRRHUS', 56, INK, 'Black')
    # Rome helmet icon and Pyrrhus helmet icon
    if phase != 'term': M.draw_mesh(pn, FLAT, M.get('pyr_helmet'), (780, 330, 0), M.rot(0.5, 0.15, 0), scale=1.2)
    if phase != 'term': pn.poly([(250, 340), (256, 280), (300, 256), (344, 280), (350, 340)], fill=(196, 150, 72), outline=INK, width=3)
    for dx in (-10, 0, 10):
        if phase != 'term': pn.line([(300 + dx, 256), (300 + dx * 1.8, 210)], (60, 40, 70), 6)
    if phase != 'term': pn.line([(100, 1030), (980, 1030)], INK, 4)
    ta = on('6000'); tb = on('3500'); tc = on('raised'); td = on('could', 2)
    # fallen: Rome 12 tokens (about 6,000), Pyrrhus 7 tokens (about 3,500)
    def pile(cx, n, t0, side):
        for i in range(n):
            ti = t0 + i * 0.06
            if t < ti: continue
            p = clamp((t - ti) / 0.25)
            col, row = i % 4, i // 4
            x = cx - 117 + col * 78; y_end = 980 - row * 72
            y = lerp(520, y_end, p * p)
            token(pn, x, y, 1.6, side)
    if phase == 'term':
        u = sm((t - on('we')) / 0.5)
        M.draw_mesh(pn, FLAT, M.get('pyr_helmet'), (lerp(780, 540, u), lerp(330, 640, u), 0), M.rot(0.5 + 0.6 * u, 0.15, 0), scale=1.2 + 1.6 * u)
        if t > on('his', 2): PR.tag(pn, 540, 980, 'PYRRHIC (PIRR-IK)', 58, t=clamp((t - on('his', 2)) / 0.25), rot_=-3)
        flatten(im, lay); qbox('subject', 300, 300, 780, 1030)
        z = 1.0 + 0.012 * (t - on('we')); a = 1 / z
        return im.transform((W, H), Image.AFFINE, (a, 0, 540 - 540 * a, 0, a, 760 - 760 * a), Image.BILINEAR)
    pile(300, 12, ta, 'rome'); pile(780, 7, tb, 'epi')
    if t > ta + 0.4: PR.tag(pn, 300, 1100, 'ABOUT 6,000', 40, t=clamp((t - ta - 0.4) / 0.25), rot_=-2)
    if t > tb + 0.4: PR.tag(pn, 780, 1100, 'ABOUT 3,500', 40, t=clamp((t - tb - 0.4) / 0.25), rot_=2)
    if t > ta + 0.9 and phase == 'loss': PR.tag(pn, 540, 760, "PLUTARCH'S FIGURES", 40, t=clamp((t - ta - 0.9) / 0.25), rot_=-3)
    if t > ta + 0.9: pn.text(540, 1190, '1 token = 500 men', 44, INK, 'Bold')
    # Rome raises new legions: a fresh column marches in on the left
    if t > tc:
        for i in range(12):
            p = clamp((t - tc - i * 0.05) / 0.5)
            col, row = i % 4, i // 4
            x = lerp(-80, 183 + col * 78, sm(p)); y = 700 - row * 72
            token(pn, x, y, 1.6, 'rome')
        if t > tc + 0.7: EM.glow(pn, [(170, 660), (420, 660), (420, 790), (170, 790)], glow_env(t, tc + 0.7)) if hasattr(EM, 'glow') and False else None
    if t > td:      # Pyrrhus could not: the empty place, a red dashed ring
        e = clamp((t - td) / 0.25)
        for a in range(0, 360, 20):
            a0, a1 = math.radians(a), math.radians(a + 11)
            pn.line([(780 + 160 * math.cos(a0), 620 + 90 * math.sin(a0)), (780 + 160 * math.cos(a1), 620 + 90 * math.sin(a1))], (214, 52, 44), 7 * e)
    if phase == 'term':
        u = sm((t - on('name')) / 0.4)
        M.draw_mesh(pn, FLAT, M.get('pyr_helmet'), (780, 330, 0), M.rot(0.5 + 0.5 * u, 0.15, 0), scale=1.2 + 0.2 * u)
        if t > on('his', 2): PR.tag(pn, 540, 780, 'PYRRHIC (PIRR-IK)', 46, t=clamp((t - on('his', 2)) / 0.25), rot_=-3)
    flatten(im, lay); qbox('subject', 140, 230, 940, 1030)
    z = 1.0 + 0.012 * (t - SHOTS[16][0])
    a = 1 / z
    return im.transform((W, H), Image.AFFINE, (a, 0, 540 - 540 * a, 0, a, 760 - 760 * a), Image.BILINEAR)

def s17(t): return bars(t, 'loss')

def s20(t):
    """MS two shot at dusk on the Asculum field: the friend claps Pyrrhus's shoulder; Pyrrhus does not smile."""
    t0 = SHOTS[17][0]
    clap = sm((t - on('congratulated')) / 0.25)
    def extra(sc):
        Fig(sc, -40, 1200, 'friend26', 1, p=R.pose('idle', torso=6), expr='happy', look=(0.8, 0),
            hands_in={'F': (lerp(40, 98, clap), lerp(-110, -150, clap))})
        Fig(sc, 110, 1200, 'pyrrhus26', -1, p=R.pose('idle', torso=-2, head=4), expr='worried' if t > on('answered') else 'neutral', look=(-0.3, 0.4))
    cam = frame_cam(0, 1220, -470, -60, 300, 1250, hy=760)
    im = asculum(t, cam, extra, dusk=0.8); qbox('subject', 150, 300, 930, 1250)
    return im

def s21(t, ecu=False):
    """CU Pyrrhus, slow push in; on 'destroy' the ECU on his eyes (ECU 2 of 2, the emotional peak)."""
    t0 = SHOTS[18][0]
    def extra(sc):
        Fig(sc, 0, 1200, 'pyrrhus26', -1, p=R.pose('idle', head=2), expr='worried' if not ecu else 'fear', look=(-0.1, 0.2))
    if not ecu:
        u = sm((t - t0) / 2.2)
        cam = frame_cam(0, 1200, -470 + 30 * u, -200 - 10 * u, 160, 1240, hy=640)
    else:
        cam = frame_cam(0, 1200, -240, -204, 520, 1040, hy=640)
    im = asculum(t, cam, extra, dusk=0.8)
    lay = new_layer(); pn = Pen(lay, cam=False)
    if t > on('answered') and not ecu: PR.tag(pn, 790, 250, 'LATER ACCOUNT', 40, t=clamp((t - on('answered')) / 0.25), rot_=3)
    flatten(im, lay); qbox('subject', 160, 160, 920, 1240)
    return im
def s21b(t): return s21(t, ecu=True)

def s22(t): return bars(t, 'term')

def s23(t):
    """The one stamp: PROVEN, on 'Pyrrhic' (the term comes from him), ritual screen, camera punch."""
    im = bg((48, 30, 30)); lay = new_layer(); pn = Pen(lay, cam=False)
    for r in range(900, 0, -60): pn.circ(540, 820, r, fill=lerpc((48, 30, 30), (110, 46, 40), 1 - r / 900))
    M.draw_mesh(pn, FLAT, M.get('pyr_helmet'), (540, 900, 0), M.rot(0.6, 0.15, 0), scale=3.0)
    if t >= on('pyrrhic'):        # the helmet cracks: a win that breaks the winner
        g = clamp((t - on('pyrrhic')) / 0.35)
        path = [(520, 700), (560, 770), (500, 840), (575, 910), (520, 990), (560, 1060)]
        n = 1 + int(g * (len(path) - 1)); seg = path[:n + 1]
        pn.line(seg, (24, 14, 10), 26); pn.line(seg, (80, 52, 26), 9)
        for (a, b) in (((560, 770), (640, 800)), ((500, 840), (430, 870)), ((575, 910), (660, 940)), ((520, 990), (450, 1030))):
            if g > 0.5: pn.line([a, (lerp(a[0], b[0], (g - .5) * 2), lerp(a[1], b[1], (g - .5) * 2))], (24, 14, 10), 14)
        if g >= 1.0:        # chips falling away
            for i, (fx, fy) in enumerate(((640, 800), (430, 870), (660, 940))):
                d = min(1.0, t - on('pyrrhic') - 0.35)
                pn.poly([(fx, fy + 260 * d * d), (fx + 22, fy + 10 + 260 * d * d), (fx + 6, fy + 26 + 260 * d * d)], fill=(196, 150, 72), outline=INK, width=2.4)
    flatten(im, lay); qbox('subject', 300, 400, 780, 1100)
    return im

def s24(t):
    """Home set, dusk: Pyrrhus with the helmet under his left arm, looking back at Italy shrinking (MCU)."""
    u = sm((t - SHOTS[22][0]) / 1.6)
    sc = sea_scene(1.0); italy_coast(sc, Z=9000, col=(70, 64, 84), show=lerp(2.6, 1.0, u))
    deck_group(sc, 1.0, 'full', rope=True)
    Fig(sc, 0, 1300, 'pyrrhus26_bare', -1, p=R.pose('idle', torso=1, head=6), expr='exhausted', held_helmet='both', look=(0.7, -0.1), wind=1.0)
    cam = frame_cam(0, 1300, -330, -40, 230, 1250, hy=700, sx=470)
    im = sc.render(cam).convert('RGBA'); qbox('subject', 160, 230, 900, 1250)
    return im

def s25(t):
    """Wide deck at dusk, mirror of shot 2: Pyrrhus slumped, the helmet on the planks."""
    cam = frame_cam(0, 1360, -330, 40, 330, 1290, hy=700)
    u = sm((t - SHOTS[23][0]) / 1.6); cam.z += 120 * u
    im = deck_wide(t, cam); qbox('subject', 240, 620, 820, 1290)
    return im

def s26(t):
    """Push in to the helmet, framed as in shot 1 (loop)."""
    t0 = SHOTS[24][0]; u = 0.85 * sm((t - t0) / 1.7) + 0.15 * clamp((t - t0 - 1.7) / max(0.1, END - 0.35 - t0 - 1.7))
    far = frame_cam(0, 1360, -330, 40, 330, 1290, hy=700)
    near = deck_cam_open(1.0); near.x -= 110
    cam = W25.Cam3(lerp(far.x, near.x, u), lerp(far.y, near.y, u), lerp(far.z, near.z, u), 0, 3600, lerp(far.hy, near.hy, u))
    im = deck_wide(t, cam, expr='exhausted'); qbox('subject', 300, 500, 780, 1100)
    return im

SCENES = {n: globals()[n] for _, n in SHOTS}

SPEC = {
 's1': (lambda: 0.3, 'figure', 'Pyrrhus in the horned helmet over two Roman shields', 'he beat Rome twice'),
 's2': (lambda: on('ruined'), 'figure', 'Pyrrhus slumped beside his helmet on an empty deck', 'winning is what ruined him'),
 's3': (lambda: on('epirus'), 'graphic', 'route from Epirus to Tarentum', 'in 280 BC, Pyrrhus of Epirus'),
 's4': (lambda: on('25000'), 'figure', 'Pyrrhus at the bow, rows of sarissas behind', 'landed in Italy with 25,000 men'),
 's5': (lambda: on('elephants'), 'figure', 'the elephant on the beach, trunk up', 'and 20 war elephants'),
 's6': (lambda: on('horses'), 'figure', 'Roman riders and the elephant coming in', 'Roman horses had never seen'),
 's7': (lambda: on('elephant'), 'graphic', 'the horse eye widening, the elephant in it', 'an elephant'),
 's8': (lambda: on('bolted') + 0.2, 'figure', 'the horse rearing and turning', 'they bolted'),
 's9': (lambda: on('broke'), 'figure', 'Roman rows breaking back', 'the Roman line broke at Heraclea'),
 's10': (lambda: on('won'), 'figure', 'Pyrrhus worried, not celebrating', 'Pyrrhus won'),
 's11': (lambda: on('officers'), 'figure', 'fallen officers around Pyrrhus', 'his best officers lay in the field'),
 's12': (lambda: on('ship'), 'graphic', 'the empty deck and empty sea', 'no ship could bring new ones from home'),
 's13': (lambda: on('refused'), 'figure', 'the door shutting on the envoy', 'Rome refused to talk'),
 's14': (lambda: on('blind'), 'figure', 'blind Appius carried in his litter', 'a blind old senator had himself carried'),
 's15': (lambda: on('no', 2), 'figure', 'Appius, hand raised', 'to say no peace'),
 's16': (lambda: on('asculum'), 'graphic', 'green hills with snow, two armies', 'a year later at Asculum'),
 's17': (lambda: on('6000'), 'graphic', 'tokens falling: 12 for Rome, 7 for Pyrrhus, new Roman column, red empty ring', 'Rome lost about 6,000 ... Pyrrhus could not'),
 's20': (lambda: on('congratulated'), 'figure', 'the friend clapping Pyrrhus, Pyrrhus unsmiling', 'when a friend congratulated him'),
 's21': (lambda: on('victory'), 'figure', 'Pyrrhus face, worried', 'he answered that one more victory'),
 's21b': (lambda: on('destroy'), 'figure', 'his eyes in fear', 'would destroy him'),
 's22': (lambda: on('name'), 'graphic', 'the helmet icon and PYRRHIC tag', 'we still use his name for it'),
 's23': (lambda: on('pyrrhic'), 'graphic', 'the helmet cracking', 'a Pyrrhic victory: the win that breaks the winner'),
 's24': (lambda: on('afford'), 'figure', 'Pyrrhus holding his helmet, Italy shrinking', "a win you can't afford to repeat"),
 's25': (lambda: on('twice', 2), 'figure', 'Pyrrhus slumped on the deck', 'he beat Rome twice'),
 's26': (lambda: on('nothing'), 'graphic', 'the helmet on the empty planks', 'and sailed home with almost nothing'),
}

# ---------------- captions ----------------
CAPS = [("He beat Rome twice,", "twice"), ("and winning is what ruined him.", "ruined"), ("In 280 BC,", "280"), ("Pyrrhus of Epirus", "Pyrrhus"),
        ("landed in Italy", "Italy"), ("with around 25,000 men", "25,000"), ("and 20 war elephants.", "elephants"),
        ("Roman horses had never", "never"), ("seen an elephant.", "elephant"), ("They bolted,", "bolted"),
        ("and the Roman line broke", "broke"), ("at Heraclea.", "Heraclea"), ("Pyrrhus won.", "won"), ("But his best officers", "officers"),
        ("lay in the field,", "field"), ("and no ship could bring", "ship"), ("new ones from home.", "home"), ("Rome refused to talk.", "refused"),
        ("A blind old senator", "blind"), ("had himself carried", "carried"), ("into the senate", "senate"), ("to say no peace.", "peace"),
        ("A year later at Asculum,", "Asculum"), ("Rome lost around 6,000 men.", "6,000"), ("Pyrrhus lost about 3,500.", "3,500"),
        ("Rome simply raised", "raised"), ("new legions.", "legions"), ("Pyrrhus could not.", "not"), ("When a friend", "friend"),
        ("congratulated him,", "congratulated"), ("he answered that", "answered"), ("one more victory like that", "victory"),
        ("would destroy him.", "destroy"), ("We still use his name for it:", "name"), ("a Pyrrhic victory.", "Pyrrhic"),
        ("A win you can't", "win"), ("afford to repeat.", "afford"), ("He beat Rome twice,", "twice"), ("and sailed home", "home"),
        ("with almost nothing.", "nothing")]
CHUNKS = []; _i = 0
for text, key in CAPS:
    toks = text.split(); ws = WD[_i:_i + len(toks)]; _i += len(toks)
    assert [w['w'] for w in ws] == toks, (toks, [w['w'] for w in ws])
    CHUNKS.append(dict(words=[(tk, a['t']) for tk, a in zip(toks, ws)], key=key))
assert _i == len(WD), (_i, len(WD))
for j, c in enumerate(CHUNKS):
    nxt = CHUNKS[j + 1]['words'][0][1] if j + 1 < len(CHUNKS) else END - 0.4
    c['end'] = min(nxt, c['words'][-1][1] + 1.1)
CHUNKS[0]['frame0'] = True

def pop(t, t0, d): return eoback(clamp((t - t0) / d)) if 'eoback' in globals() else clamp((t - t0) / d)

def captions(im, t):
    c = next((c for c in CHUNKS if c['words'][0][1] - (0.001 if not c.get('frame0') else 9) <= t < c['end']), None)
    if not c: return
    lay = Image.new('RGBA', im.size); d = ImageDraw.Draw(lay)
    font = F('Black', 76, disp=True); fkey = F('Black', 84, disp=True)
    keyc = re.sub(r'[^\w]', '', c['key']).lower()
    words = [wd for wd, _ in c['words']]
    widths = [d.textlength(wd, font=fkey if re.sub(r'[^\w]', '', wd).lower() == keyc else font) for wd in words]
    space = d.textlength(' ', font=font) * 1.15
    lines = [[]]; lw = 0
    for i, ww in enumerate(widths):
        if lines[-1] and lw + space + ww > 960: lines.append([]); lw = 0
        lines[-1].append(i); lw += (space if len(lines[-1]) > 1 else 0) + ww
    y0 = 1440 - (len(lines) - 1) * 48
    for li, ln in enumerate(lines):
        tw = sum(widths[i] for i in ln) + space * (len(ln) - 1); x = 540 - tw / 2
        for i in ln:
            wd, wt_ = c['words'][i]
            is_key = re.sub(r'[^\w]', '', wd).lower() == keyc
            if t >= wt_ or c.get('frame0'):
                p = pop(t, wt_, 0.18) if t >= wt_ else 1.0
                if c.get('frame0') and not is_key: p = 1.0
                fsz = max(8, int((84 if is_key else 76) * (0.7 + 0.3 * p)))
                d.text((x + widths[i] / 2, y0 + li * 96), wd, font=F('Black', fsz, disp=True), fill=WHITE if is_key else (222, 216, 204),
                       anchor='mm', stroke_width=9, stroke_fill=(20, 14, 10))
            x += widths[i] + space
    im.alpha_composite(lay)

# ---------------- frame composer ----------------
def shot_at(t):
    idx = 0
    for i, (st, _) in enumerate(SHOTS):
        if t >= st: idx = i
    return idx
def render_shot(i, t): return SCENES[SHOTS[i][1]](t).convert('RGBA')

def punch_zoom(im, t):
    s = 1.0
    for t0, amt in PUNCH:
        if t >= t0:
            p = t - t0; s += amt * eoexpo(clamp(p / 0.1)) * math.exp(-max(0.0, p - 0.1) * 2.2)
    ox = oy = 0.0
    if s <= 1.0005 and not ox: return im
    a = 1 / s
    return im.transform((W, H), Image.AFFINE, (a, 0, 540 - 540 * a - ox, 0, a, 860 - 860 * a - oy), Image.BILINEAR)

def frame(t):
    CUR['t'] = t; CUR['qc'] = []
    i = shot_at(t); st = SHOTS[i][0]
    im = render_shot(i, t)
    if st in SLIDES and t < st + 0.35 and i > 0:
        u = eio((t - st) / 0.35)
        keep = CUR['qc']; old = render_shot(i - 1, st - 0.001); CUR['qc'] = keep
        canvas = Image.new('RGBA', (W, H)); canvas.paste(old, (int(-W * u), 0)); canvas.paste(im, (int(W * (1 - u)), 0)); im = canvas
    elif st in DISSOLVES and t < st + 0.3:
        keep = CUR['qc']; old = render_shot(i - 1, st - 0.001); CUR['qc'] = keep
        im = Image.blend(old, im, (t - st) / 0.3)
    im = punch_zoom(im, t)
    if t > END - 0.3:
        keep = CUR['qc']; CUR['t'] = 0.0; first = render_shot(0, 0.0); CUR['t'] = t; CUR['qc'] = keep
        im = Image.blend(im, first, clamp((t - (END - 0.3)) / 0.3))
    captions(im, t)          # no shadow band behind captions (user rule from E025)
    return im.convert('RGB')

def preview(a, b, out='/tmp/e26p'):
    os.makedirs(out, exist_ok=True); recs = {}
    for n in range(a, b):
        im = frame(n / FPS)
        im.resize((540, 960), Image.BILINEAR).save(f'{out}/f{n:05d}.png')
        recs[str(n)] = CUR['qc']
        if n % 120 == 0: print('preview', n, flush=True)
    json.dump(recs, open(f'{out}/recs_{a}.json', 'w'))

def write_qc(out='/tmp/e26p'):
    recs = {}
    for fn in os.listdir(out):
        if fn.startswith('recs_'): recs.update(json.load(open(os.path.join(out, fn))))
    shots = []
    for i, (st, name) in enumerate(SHOTS):
        en = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END
        cue, kind, must, proves = SPEC[name]
        shots.append(dict(name=name, start=st, end=en, cue=cue(), kind=kind, must_see=must, proves=proves))
    json.dump(dict(fps=FPS, W=W, H=H, shots=shots, frames=recs), open(f'{out}/qc.json', 'w'))

if __name__ == '__main__':
    if sys.argv[1] == 'preview': preview(int(sys.argv[2]), int(sys.argv[3]))
    elif sys.argv[1] == 'qcjson': write_qc()
    elif sys.argv[1] == 'still':
        for a in sys.argv[2:]:
            frame(float(a)).save(f'/tmp/e26s_{float(a):05.2f}.png'); print('still', a, flush=True)
    elif sys.argv[1] == 'strip':
        ims = []
        for i, (st, n) in enumerate(SHOTS):
            en = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END
            cue = SPEC[n][0](); tt = min(max(cue + 0.25, st + 0.4), en - 0.05)
            ims.append(frame(tt).resize((360, 640), Image.BILINEAR)); print('strip', n, flush=True)
        cols = 7; rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 360, rows * 640), (30, 30, 30))
        for i, x in enumerate(ims): sheet.paste(x, ((i % cols) * 360, (i // cols) * 640))
        sheet.save('/tmp/e26_strip.png'); print('ok')
    elif sys.argv[1] == 'frames':
        os.makedirs('/tmp/e26f', exist_ok=True)
        for n in range(int(sys.argv[2]), int(sys.argv[3])):
            frame(n / FPS).save(f'/tmp/e26f/f{n:05d}.png')
            if n % 60 == 0: print('frame', n, flush=True)
