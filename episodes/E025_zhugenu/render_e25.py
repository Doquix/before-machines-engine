"""E025 Ming repeating crossbow: full render. Rig v2 cutout figures, world25 courtyards, mesh3d props.
Usage: python3 render_e25.py preview a b | still t1 t2 ... | frames a b | qcjson
Crossbows fire screen RIGHT for the whole video (f = 1); the rifle's muzzle points the same way."""
import math, os, sys, json, random, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [ROOT, HERE]
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from lib import *
from detail import shade, light
import lib
import rig as R, rig_cutout as C, world25 as W25, mesh3d as M, props as PR, emphasis as EM, fx as FX
import zn
PREVIEW = len(sys.argv) > 1 and sys.argv[1] == 'preview'
if PREVIEW: lib.SS = 1
CAM.drift = 0; CAM.set(0)
CUR = {'t': 0.0, 'qc': []}
def qc(kind, **kw): CUR['qc'].append(dict(t=kind, **kw))
def qbox(kind, x0, y0, x1, y1): qc(kind, box=[float(min(x0, x1)), float(min(y0, y1)), float(max(x0, x1)), float(max(y0, y1))])
_tag = PR.tag
def _tag_w(pn, x, y, text, sz=46, *a, **k): qc('text', px=sz * pn.T[0]); return _tag(pn, x, y, text, sz, *a, **k)
PR.tag = _tag_w

WD = json.load(open(os.path.join(HERE, 'words_raw.json')))
def on(word, n=1):
    c = 0
    for x in WD:
        if re.sub(r"[^a-z']", '', x['w'].lower()) == word:
            c += 1
            if c == n: return x['t']
    raise KeyError(word)
END = WD[-1]['e'] + 1.0
FLAT = W25.Cam3(0, 0, -3600, 0, F=3600, horizon=0, cx=0)

def ke(t, keys, ease=eio):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t < t1:
            u = ease((t - t0) / (t1 - t0))
            return tuple(lerp(a, b, u) for a, b in zip(v0, v1)) if isinstance(v0, tuple) else lerp(v0, v1, u)
    return keys[-1][1]

def frame_cam(X, Z, Yt, Yb, st, sb, hy=900.0, F=3600.0, sx=540.0):
    k = (sb - st) / (Yb - Yt); zr = F / k
    cy = Yb - (sb - hy) / k
    return W25.Cam3(X - (sx - 540) / k, cy, Z - zr, 0.0, F, hy)

# ---------------- shot table (starts are measured word onsets) ----------------
SHOTS = [(0.0, 's1'), (on('hanging'), 's2'), (on('ready'), 's3'), (on('ming'), 's4'), (on('crossbow'), 's5'),
         (on('a', 2), 's6'), (on('and', 1), 's7'), (on('push'), 's8'), (on('pull'), 's9'), (on('while'), 's10'),
         (on('at'), 's11'), (on('slipped') - 0.08, 's12'), (on('so'), 's13'), (on('by', 2), 's14'), (on('bow') - 0.09, 's15'),
         (on('with'), 's16'), (on('so', 2), 's17'), (on('same', 2) - 0.08, 's18'), (on('scholar') - 0.04, 's19'),
         (on('or'), 's20'), (on('could', 2), 's21'), (on('it', 4), 's22'), (on('the', 16), 's23')]
SLIDES = {on('ming'), on('push'), on('same', 2) - 0.08}
DISSOLVES = {on('it', 4)}
PUNCH = [(on('lever', 2), 0.06), (on('caught'), 0.06), (on('fired'), 0.07), (on('trigger'), 0.05), (on('seventy'), 0.05), (on('poisoning'), 0.05)]
SHAKE = []

# ---------------- people ----------------
def MING(pn, *a, **kw):
    kw.setdefault('t', CUR['t']); kw.setdefault('blink', R.blink_at(CUR['t'], a[0] * 0.0031))
    return zn.ming(pn, *a, **kw)

class Person:
    """A Ming figure placed in a world25 scene; its crossbow is a 3D mesh drawn through the same camera."""
    def __init__(s, sc, X, Z, out, f=1, **kw):
        s.X, s.Z, s.out, s.f, s.kw = X, Z, out, f, kw
        s.store = {}; s.vis = True; s.sc = sc; sc.card(X, Z, s.draw)
    def draw(s, pn, sx, sy, k):
        if not s.vis: return
        cam = s.sc.cam; kw = dict(s.kw)
        if kw.get('xbow') is not None:
            xb = dict(kw['xbow'])
            def dr(pn_, m, origin, R3, s_, X=s.X, Z=s.Z):
                M.draw_mesh(pn_, cam, m, (X + origin[0], origin[1], Z - 14), R3, scale=s_)
                s.store['xb_box'] = None
            xb['draw'] = dr; kw['xbow'] = xb
        s.store['fig'] = (sx - 60 * k, sy - 290 * k, sx + 60 * k, sy)
        r = MING(pn, sx, sy, k, s.f, out=s.out, **kw)
        if kw.get('xbow') is not None:
            loc = kw['xbow']['_loc']; m = kw['xbow']['_mesh']
            pts = [loc(m.hooks[h]) for h in ('butt', 'handle', 'muzzle', 'mag_top')]
            s.store['xbow'] = (sx + min(p[0] for p in pts) * k, sy + min(p[1] for p in pts) * k,
                               sx + max(p[0] for p in pts) * k, sy + max(p[1] for p in pts) * k)
            s.store['handle'] = (sx + loc(m.hooks['handle'])[0] * k, sy + loc(m.hooks['handle'])[1] * k)
        hx, hy = r['J']['head']; s.store['head'] = (sx + hx * k, sy + hy * k, 46 * k)

# ---------------- set pieces (vector cutouts) ----------------
TILE = (92, 96, 104); TILE_D = (64, 68, 76); LIME = (232, 226, 212); TIMBER = (120, 70, 44); RED_W = (150, 58, 46)
def ming_house(w=700, h=330, wall=LIME, seed=0):
    """Whitewashed house with a grey tiled roof and upturned eaves (southern Ming style). Card: ground contact at sx, sy."""
    rnd = random.Random(seed)
    def draw(pn, sx, sy, k):
        x0, x1 = sx - w / 2 * k, sx + w / 2 * k; yt = sy - h * k
        pn.rect(x0, yt, x1, sy, fill=wall, outline=INK, width=2.2 * k)
        pn.rect(x0, sy - 24 * k, x1, sy, fill=shade(wall, .18))
        for i in range(2):     # lattice windows
            cx = sx + (-1 if i == 0 else 1) * w * 0.26 * k
            pn.rect(cx - 50 * k, yt + 90 * k, cx + 50 * k, yt + 190 * k, fill=(84, 58, 40), outline=INK, width=2 * k)
            for j in range(1, 4):
                pn.line([(cx - 50 * k + 25 * j * k, yt + 90 * k), (cx - 50 * k + 25 * j * k, yt + 190 * k)], (150, 112, 70), 2.2 * k)
                pn.line([(cx - 50 * k, yt + 90 * k + 25 * j * k), (cx + 50 * k, yt + 90 * k + 25 * j * k)], (150, 112, 70), 2.2 * k)
        rh = h * 0.55 * k; ov = 70 * k
        pts = [(x0 - ov, yt + 6 * k), (x0 - ov * 1.2, yt - 22 * k), (x0 + w * 0.12 * k, yt - rh), (x1 - w * 0.12 * k, yt - rh),
               (x1 + ov * 1.2, yt - 22 * k), (x1 + ov, yt + 6 * k)]
        pn.poly(pts, fill=TILE, outline=INK, width=2.4 * k)
        pn.poly([(x0 - ov, yt + 6 * k), (x0 - ov * 1.2, yt - 22 * k), (x0 + w * 0.12 * k, yt - rh), (x0 + w * 0.3 * k, yt - rh), (x0 + w * 0.05 * k, yt + 6 * k)], fill=TILE_D)
        n = int(w / 26)
        for i in range(1, n):
            xx = x0 + (x1 - x0) * i / n
            pn.line([(xx, yt + 4 * k), (lerp(x0 + w * 0.12 * k, x1 - w * 0.12 * k, i / n), yt - rh + 4 * k)], TILE_D, 2.0 * k)
        pn.rect(x0 + w * 0.1 * k, yt - rh - 12 * k, x1 - w * 0.1 * k, yt - rh + 2 * k, fill=TILE_D, outline=INK, width=2 * k)
    return draw

def gate_wall(w=1400, h=360, night=0.0, door_open=0.0):
    """Courtyard wall with a tiled coping and a double timber gate with iron rings."""
    def draw(pn, sx, sy, k):
        wall = lerpc(LIME, (86, 96, 120), night)
        x0, x1 = sx - w / 2 * k, sx + w / 2 * k; yt = sy - h * k
        pn.rect(x0, yt, x1, sy, fill=wall, outline=INK, width=2.4 * k)
        pn.rect(x0, sy - 30 * k, x1, sy, fill=shade(wall, .2))
        pn.poly([(x0 - 30 * k, yt + 8 * k), (x0 - 40 * k, yt - 18 * k), (x1 + 40 * k, yt - 18 * k), (x1 + 30 * k, yt + 8 * k)],
                fill=lerpc(TILE, (50, 56, 70), night), outline=INK, width=2.4 * k)
        gw, gh = 230, 300
        pn.rect(sx - gw / 2 * k - 22 * k, sy - gh * k - 60 * k, sx + gw / 2 * k + 22 * k, sy, fill=lerpc(TIMBER, (60, 44, 40), night), outline=INK, width=2.6 * k)
        pn.poly([(sx - gw / 2 * k - 70 * k, sy - gh * k - 50 * k), (sx - gw / 2 * k - 90 * k, sy - gh * k - 84 * k), (sx, sy - gh * k - 130 * k),
                 (sx + gw / 2 * k + 90 * k, sy - gh * k - 84 * k), (sx + gw / 2 * k + 70 * k, sy - gh * k - 50 * k)],
                fill=lerpc(TILE, (50, 56, 70), night), outline=INK, width=2.4 * k)
        for side in (-1, 1):
            dx0 = sx + side * 4 * k; dx1 = sx + side * (gw / 2) * k * (1 - 0.8 * door_open)
            col = lerpc((132, 64, 44), (70, 40, 38), night)
            pn.rect(min(dx0, dx1), sy - gh * k, max(dx0, dx1), sy - 4 * k, fill=col, outline=INK, width=2.2 * k)
            for j in range(1, 4):
                yy = sy - gh * k + gh * k * j / 4
                pn.line([(min(dx0, dx1), yy), (max(dx0, dx1), yy)], shade(col, .25), 2 * k)
            rx = sx + side * 26 * k
            pn.circ(rx, sy - gh * k * 0.55, 11 * k, outline=(60, 60, 66), width=3 * k)
    return draw

def target_post(hits=0):
    """Straw target on a post, ring painted; hits = bolts stuck in it."""
    def draw(pn, sx, sy, k, hits_=None):
        nh = hits if hits_ is None else hits_
        pn.rect(sx - 7 * k, sy - 150 * k, sx + 7 * k, sy, fill=(110, 76, 46), outline=INK, width=2 * k)
        pn.circ(sx, sy - 190 * k, 62 * k, fill=(210, 182, 116), outline=INK, width=2.6 * k)
        for r_, c in ((44, (196, 64, 50)), (28, (226, 206, 150)), (13, (196, 64, 50))):
            pn.circ(sx, sy - 190 * k, r_ * k, fill=c, outline=shade(c, .3), width=1.4 * k)
        rnd = random.Random(3)
        for i in range(nh):
            ax, ay = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
            pn.line([(sx + ax * k, sy - (190 + ay) * k), (sx + (ax - 26) * k, sy - (190 + ay - 6) * k)], (206, 178, 116), 3 * k)
    return draw

def lantern(pn, sx, sy, k, glow=1.0):
    pn.circ(sx, sy, 80 * k, fill=(255, 190, 110, int(40 * glow)))
    pn.line([(sx, sy - 60 * k), (sx, sy - 30 * k)], INK, 2 * k)
    pn.ell(sx, sy, 22 * k, 28 * k, fill=(236, 120, 70), outline=INK, width=2 * k)
    pn.line([(sx - 16 * k, sy - 10 * k), (sx + 16 * k, sy - 10 * k)], (200, 80, 50), 1.6 * k)

def courtyard(night=0.0, seed=2, palace=False):
    if night > 0.5: sc = W25.Scene(sky_top=(18, 24, 48), sky_bot=(58, 64, 96))
    else: sc = W25.Scene(sky_top=(96, 110, 150), sky_bot=(236, 186, 140))
    sc.ridge(30000, 3800, (92, 104, 128) if night < .5 else (34, 40, 66), seed=4)
    sc.ridge(14000, 1500, (116, 128, 132) if night < .5 else (44, 52, 74), seed=6)
    gc = (176, 164, 140) if night < .5 else (70, 72, 92)
    sc.ground(gc, shade(gc, .06))
    wall = RED_W if palace else LIME
    sc.card(0, 2200, gate_wall(night=night) if not palace else ming_house(1500, 380, RED_W, 9))
    sc.card(-1100, 1500, ming_house(800, 330, wall, 1)); sc.card(1150, 1600, ming_house(760, 320, wall, 2))
    return sc

# ---------------- environments for the hook (painted farmhouse, drawn in set units) ----------------
PLANK = (148, 104, 66); PLANK_D = (118, 80, 50)
def farm_set(pn, ox, oy, s, rifle=True, lamp=1.0, hand=None, wide=False, white=0.0):
    """Farmhouse wall: origin at the middle of the rifle. Door below the rifle, two J hooks carry it: one under the
    tube magazine near the muzzle, one under the stock. white (0..1) fades the room to a white backdrop."""
    pn.push(ox, oy, s)
    pn.rect(-1400, -1500, 1400, 1300, fill=PLANK)
    for i in range(-24, 25):
        x = i * 58
        pn.line([(x, -1500), (x, 1300)], PLANK_D, 3)
        rnd = random.Random(i)
        for j in range(3):
            y0 = rnd.uniform(-1400, 1100)
            pn.line([(x + 14 + rnd.uniform(0, 20), y0), (x + 18 + rnd.uniform(0, 20), y0 + 220)], shade(PLANK, .12), 1.6)
    pn.rect(-190, 120, 190, 1300, fill=(104, 70, 44), outline=INK, width=4)
    pn.rect(-160, 150, 160, 1300, fill=(132, 92, 58), outline=INK, width=3)
    for x in (-80, 0, 80): pn.line([(x, 150), (x, 1300)], shade((132, 92, 58), .2), 3)
    for y in (300, 900): pn.rect(-160, y, 160, y + 30, fill=(116, 80, 50), outline=INK, width=2.4)
    pn.circ(120, 640, 10, fill=(70, 70, 76), outline=INK, width=2)
    if wide:
        pn.rect(-1400, 1060, 1400, 1300, fill=(112, 82, 54)); pn.line([(-1400, 1060), (1400, 1060)], INK, 4)
    dy = (hand or {}).get('dy', 0)
    HOOKS = ((-80, 5.8), (80, 14.7))
    for px, py in HOOKS:            # hook stems and back plates (behind the rifle)
        pn.rect(px - 12, py - 22, px + 12, py + 22, fill=(120, 86, 54), outline=INK, width=2.5)
        pn.rect(px - 5, py, px + 5, py + 6, fill=(96, 98, 104), outline=INK, width=2)
    if white > 0: pn.rect(-3000, -3000, 3000, 3000, fill=(250, 248, 244, int(255 * white)))
    pn.pop()
    if rifle:
        M.draw_mesh(pn, FLAT, zn.mesh('rifle'), (ox + (42 + (hand or {}).get('dx', 0)) * s, oy + dy * s, -10 * s), M.rot(math.pi, 0, 0), scale=s)
    pn.push(ox, oy, s)
    a_ = int(255 * (1 - white))
    if a_ > 4 and dy > -4:
        for px, py in HOOKS:        # the hook's lip curls up in front of the rifle: it hangs, it does not float
            pn.line([(px, py + 5), (px + 4, py + 7), (px + 9, py + 3), (px + 9, py - 5)], INK + (a_,), 5.5)
            pn.line([(px, py + 5), (px + 4, py + 7), (px + 9, py + 3), (px + 9, py - 5)], (110, 112, 120, a_), 3)
    pn.pop()

def forearm_in(pn, wx, wy, k, ang, O, grip=0.0):
    """A forearm entering frame with a calico sleeve, hand at (wx, wy). grip 0 open, 1 closed on the stock wrist."""
    ex, ey = wx + math.sin(ang) * 37 * k, wy + math.cos(ang) * 37 * k
    pn.push(0, 0, 1)
    C.draw_part(pn, 'forearm', (ex, ey), (wx, wy), 1, O, scale=k)
    C.draw_part(pn, 'sleeve_fa', (ex + (ex - wx) * 0.1, ey + (ey - wy) * 0.1), (wx, wy), 1, O, scale=k)
    C.draw_part(pn, 'fist' if grip > 0.5 else 'hand', (wx, wy), (wx + (wx - ex), wy + (wy - ey)), 1, O, scale=k)
    pn.pop()
FARM_ARM = dict(skin=(240, 214, 186), cloth=(170, 76, 70), trim=(130, 50, 46))

# ---------------- scenes ----------------
def bg(col):
    return Image.new('RGBA', (W, H), col + (255,))

def white_fade(t):
    """1 = rifle on white, 0 = farmhouse. A true cross dissolve from 1.0 s (inside shot 1) to "ready"."""
    return ke(t, [(1.0, 1.0), (on('ready') - 0.05, 0.0)], ease=lambda x: x * x * (3 - 2 * x))

def rifle_open(t, ox, oy, sc):
    """Shots 1 and 2: the farmhouse picture and the white backdrop picture, blended (Image.blend), so it is a
    real fade. Drawing a translucent white rect on the layer would REPLACE pixels, not blend (the E025 bug)."""
    wf = white_fade(t)
    room = bg(PLANK); lay = new_layer(); pn = Pen(lay, cam=False)
    farm_set(pn, ox, oy, sc, wide=True)
    flatten(room, lay); lamp_glow(room, 0.6)
    if wf <= 0.001: return room
    white = bg((250, 248, 244)); lw = new_layer(); pw = Pen(lw, cam=False)
    pw.ell(ox, oy + 60 * sc / 4.0, 470 * sc / 4.0, 26, fill=(0, 0, 0, 22))
    farm_set(pw, ox, oy, sc, white=1.0)
    flatten(white, lw)
    return Image.blend(room, white, wf)

def s1(t):
    sc = ke(t, [(0.0, 3.8), (on('hanging'), 4.0)])
    im = rifle_open(t, 540, 760, sc)
    qbox('subject', 540 - 110 * sc, 740 - 10 * sc, 540 + 110 * sc, 760 + 22 * sc); qbox('key', 540 - 20 * sc, 760, 540 + 30 * sc, 760 + 18 * sc)
    return im

LAMP = None
def lamp_glow(im, a):
    global LAMP
    if LAMP is None:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt((xx - 200) ** 2 + (yy - 500) ** 2) / 1300
        LAMP = Image.fromarray((np.clip(1 - d, 0, 1) ** 1.6 * 70).astype(np.uint8))
    ov = Image.new('RGBA', (W, H), (255, 190, 110, 0)); ov.putalpha(LAMP.point(lambda v: int(v * a)))
    im.alpha_composite(ov)
    vig = Image.new('RGBA', (W, H), (20, 12, 8, 0))
    im.alpha_composite(vig)

def s2(t):
    t0, t1 = on('hanging'), on('farmhouse') + 0.4
    u = ke(t, [(t0, 0.0), (t1, 1.0)])
    sc = lerp(4.0, 2.7, u); oy = lerp(760, 620, u)
    im = rifle_open(t, 540, oy, sc)
    qbox('subject', 540 - 110 * sc, oy - 30, 540 + 110 * sc, 1300); qbox('key', 540 - 110 * sc, oy - 20, 540 + 110 * sc, oy + 30 * sc)
    return im

def s3(t):
    s = 5.2; wx0, wy0 = 540 + (42 - 4) * 0.0, 0
    tg = on('grab')
    reach = ke(t, [(on('ready'), 0.0), (tg - 0.35, 1.0)], ease=eio)
    grip = 1.0 if t >= tg else 0.0
    lift = ke(t, [(tg + 0.05, 0.0), (tg + 0.45, 1.0)], ease=eio) if t >= tg else 0.0
    im = bg(PLANK); lay = new_layer(); pn = Pen(lay, cam=False)
    ox, oy = 180, 760
    farm_set(pn, ox, oy, s, hand=dict(dx=0, dy=-14 * lift))
    # wrist of the stock (object x -4, mirrored) is at set x +46
    wx, wy = ox + 46 * s, oy + (4 - 14 * lift) * s
    hx = lerp(wx + 260, wx, reach); hy = lerp(wy + 380, wy + 8, reach)
    forearm_in(pn, hx, hy, s * 1.25, math.radians(-28), FARM_ARM, grip)
    flatten(im, lay); lamp_glow(im, 0.7)
    fg = new_layer(); pf = Pen(fg, cam=False)                    # door jamb in the foreground, soft
    pf.rect(-20, -20, 120, H + 20, fill=(70, 46, 30)); pf.line([(120, -20), (120, H + 20)], INK, 6)
    fgs = fg.resize((W, H), Image.BOX); im.alpha_composite(fgs)
    qbox('subject', hx - 200, hy - 140, hx + 200, hy + 260); qbox('key', hx - 140, hy - 100, hx + 140, hy + 200)
    return im

# shot 4: EWS Ming village at dusk
S4 = W25.Scene(sky_top=(86, 98, 140), sky_bot=(240, 186, 136))
S4.ridge(42000, 7000, (104, 110, 146), seed=3); S4.ridge(22000, 3200, (122, 120, 140), seed=5); S4.ridge(11000, 900, (140, 126, 118), seed=8)
S4.ground((150, 150, 108), (136, 140, 100))
_r4 = random.Random(5)
for i in range(26):
    S4.card(_r4.uniform(-5200, 5200), _r4.uniform(3600, 9000), ming_house(_r4.uniform(600, 900), _r4.uniform(280, 360), LIME, i))
for i in range(14):
    S4.card(_r4.uniform(-4000, 4000), _r4.uniform(2600, 8000), W25.oak(S4, seed=i, size=_r4.uniform(1.0, 1.5)))
S4.tufts(500, -4000, 4000, 900, 6000, (110, 116, 80), seed=4)
def s4(t):
    cam = W25.Cam3(0, -1500, ke(t, [(on('ming'), -2600), (on('crossbow'), -2300)]), 0, F=2600, horizon=700)
    im = S4.render(cam).convert('RGBA')
    lay = new_layer(); pn = Pen(lay, cam=False)
    PR.tag(pn, 540, 330, '16TH TO 17TH C.', 64, t=P(t, on('ming') + 0.45, 0.3), rot_=-3)
    flatten(im, lay)
    qbox('subject', 0, 560, W, 1000); qbox('key', 200, 600, 880, 900)
    return im

# courtyard dusk scenes with the Keeper
S5 = courtyard(0.0, 2)
K5 = Person(S5, 0, 900, 'zn_keeper', 1, expr='neutral', xbow=dict(u=1.0, caught=True, groove=True))
def gatepost(im, side=1, blur=8):
    fg = new_layer(); pf = Pen(fg, cam=False)
    x0 = W - 150 if side == 1 else 0
    pf.rect(x0 - 10, -20, x0 + 170, H + 20, fill=(96, 54, 36)); pf.line([(x0 + (0 if side == 1 else 160), -20), (x0 + (0 if side == 1 else 160), H + 20)], INK, 6)
    im.alpha_composite(fg.resize((W, H), Image.BOX))

def s5(t):
    u = ke(t, [(on('crossbow') + 0.15, 0.0), (on('same') + 0.2, 1.0)])
    # AS (knees up) pushing in to MS (waist up), subject on the left third, lead room toward the muzzle (screen right)
    cam = frame_cam(0, 900, lerp(-290, -282, u), lerp(-37, -60, u), lerp(380, 340, u), lerp(1300, 1220, u), hy=820, sx=lerp(400, 360, u))
    K5.kw['expr'] = 'proud' if t >= on('same') else 'neutral'
    im = S5.render(cam).convert('RGBA')
    gatepost(im, 1)
    qbox('subject', *K5.store['fig']); qbox('key', *K5.store['xbow'])
    return im

def parch_bg():
    im = Image.new('RGBA', (W, H), PARCH + (255,))
    return im

def xb_insert(pn, cx, cy, sc, yaw=0.2, pitch=-0.2, **st):
    m = zn.zhugenu_mesh(st.get('u', 1.0), st.get('caught', True), st.get('groove', False), st.get('nmag', 9), st.get('cut', False),
                        st.get('poison', False), st.get('fly'), st.get('stack_dy', 0.0))
    R3 = M.rot(-yaw, pitch, 0)
    M.draw_mesh(pn, FLAT, m, (cx, cy, 0), R3, scale=sc)
    to = lambda P3: (cx + (R3 @ np.array(P3, float))[0] * sc, cy + (R3 @ np.array(P3, float))[1] * sc)
    return m, to

def table_floor(pn, y):
    pn.rect(-20, y, W + 20, H + 20, fill=(150, 112, 74)); pn.line([(-20, y), (W + 20, y)], INK, 4)
    for i in range(12): pn.line([(i * 100 - 30, y + 6), (i * 100 + 40, H)], shade((150, 112, 74), .1), 2)

def s6(t):
    t0 = on('a', 2)
    n = int(clamp((t - (t0 + 0.05)) / (on('ten') + 0.25 - t0)) * 10 + 0.0001)
    im = parch_bg(); lay = new_layer(); pn = Pen(lay, cam=False)
    table_floor(pn, 1160)
    m, to = xb_insert(pn, 470, 980, 9.0, yaw=0.12, pitch=-0.12, u=0.0, caught=False, groove=False, nmag=n, cut=True)
    a = to(m.hooks['mag_top']); b = to(m.hooks['mag_front'])
    s_ = EM.pop_env(t, on('box') - 0.05, hold=1.1)
    EM.look(pn, a[0] - 230, a[1] - 30, b[0] + 40, b[1] + 120, s_)
    flatten(im, lay)
    qbox('subject', a[0] - 230, a[1] - 30, b[0] + 40, b[1] + 120); qbox('key', a[0] - 230, a[1] - 30, b[0] + 40, b[1] + 120)
    return im

S7 = courtyard(0.0, 3)
K7 = Person(S7, 0, 900, 'zn_keeper', 1, expr='determined', xbow=dict(u=1.0, caught=True, groove=True))
def s7(t):
    cam = frame_cam(30, 900, -175, -40, 420, 1180, hy=820, sx=540)
    jig = 0.12 * math.sin(clamp((t - on('worked')) / 0.6) * math.pi)
    K7.kw['xbow'] = dict(u=1.0 - jig, caught=True, groove=True)
    im = S7.render(cam).convert('RGBA')
    lay = new_layer(); pn = Pen(lay, cam=False)
    hx, hy = K7.store['handle']; s_ = EM.pop_env(t, on('lever', 2) - 0.05, hold=1.0)
    EM.look(pn, hx - 70, hy - 70, hx + 70, hy + 70, s_)
    flatten(im, lay)
    qbox('subject', *K7.store['xbow']); qbox('key', hx - 70, hy - 70, hx + 70, hy + 70)
    return im

def s8(t):
    u = ke(t, [(on('push') + 0.1, 0.0), (on('caught') - 0.05, 1.0)])
    caught = t >= on('caught') - 0.05
    im = parch_bg(); lay = new_layer(); pn = Pen(lay, cam=False)
    table_floor(pn, 1150)
    m, to = xb_insert(pn, 470, 960, 11.0, yaw=0.08, pitch=-0.1, u=u, caught=caught, groove=caught, nmag=8)
    st = zn.lever_state(u); nx = to((st['notch'], -0.6, 0))
    PR.tag(pn, nx[0] - 40, nx[1] - 300, 'NOTCH', 46, t=P(t, on('caught'), 0.3), rot_=-4)
    if t >= on('caught'): pn.line([(nx[0] - 40, nx[1] - 260), (nx[0], nx[1] - 30)], INK, 6)
    flatten(im, lay)
    qbox('subject', nx[0] - 200, nx[1] - 300, nx[0] + 300, nx[1] + 60); qbox('key', nx[0] - 60, nx[1] - 60, nx[0] + 60, nx[1] + 40)
    return im

S9 = courtyard(0.0, 4)
K9 = Person(S9, 0, 900, 'zn_keeper', 1, expr='determined', xbow=dict(u=1.0, caught=True, groove=True))
def s9(t):
    u = ke(t, [(on('pull') + 0.05, 1.0), (on('stretched') + 0.5, 0.3)])
    K9.kw['xbow'] = dict(u=u, caught=True, groove=True)
    K9.kw['p'] = R.pose('idle', torso=lerp(-2, 4, 1 - u), thF=10, thB=-8)
    cam = frame_cam(30, 900, -175, -40, 420, 1180, hy=820, sx=540)
    im = S9.render(cam).convert('RGBA')
    qbox('subject', *K9.store['xbow']); qbox('key', *K9.store['xbow'])
    return im

def s10(t):
    td = on('dropped')
    dy = ke(t, [(td - 0.02, -2.0), (td + 0.16, 0.0)], ease=ei2)
    u = ke(t, [(on('while'), 0.3), (td + 1.2, 0.15)])
    im = parch_bg(); lay = new_layer(); pn = Pen(lay, cam=False)
    # ECU on the bottom of the magazine and the guide
    st = zn.lever_state(u); rx = st['rear'][0]
    cxo = -(rx + 22) * 16
    m, to = xb_insert(pn, 540 + cxo, 900, 16.0, yaw=0.05, pitch=-0.06, u=u, caught=True, groove=t >= td + 0.16, nmag=9 if t < td + 0.16 else 8,
                      cut=True, stack_dy=dy if t < td + 0.16 else 0.0)
    if td - 0.05 <= t < td + 0.25:
        for i in range(4): pn.line([(300 + i * 140, 700), (300 + i * 140, 840)], (255, 252, 244, 200), 6)
    EM.look(pn, 150, 780, 930, 960, EM.pop_env(t, td + 0.15, hold=0.9))
    flatten(im, lay)
    qbox('subject', 140, 520, 940, 1000); qbox('key', 200, 760, 880, 960)
    return im

def FX_dust(pn, x, y, p):
    for i in range(10):
        a = math.pi * (i / 9); r = 20 + 120 * p
        pn.circ(x + math.cos(a) * r * 2, y - math.sin(a) * r * 0.4, 6 * (1 - p), fill=(170, 140, 100, int(160 * (1 - p))))

# POV and the bolt in flight: the courtyard seen past the crossbow, target at the gate
S11 = courtyard(0.0, 5)
TGT = target_post()
S11.card(0, 1700, TGT)
def s11(t):
    u = ke(t, [(on('at') + 0.05, 1.0), (on('pull', 2) + 0.3, 0.02)])
    hx = 6 * math.sin(t * 2.1) + 3 * math.sin(t * 5.3); hy = 4 * math.sin(t * 1.7 + 1)
    cam = W25.Cam3(hx * 2, -175 + hy, -400, 0.0, 2600, 860)
    im = S11.render(cam).convert('RGBA')
    lay = new_layer(); pn = Pen(lay, cam=False)
    m, to = xb_insert(pn, 540 + hx, 1100 + hy, 10.0, yaw=1.45, pitch=0.0, u=u, caught=True, groove=True, nmag=8)
    # the hands: lever hand on the handle, other on the butt grip (inserts of the same arms)
    O = C.OUT2['zn_keeper']; h = to(m.hooks['handle'])
    forearm_in(pn, h[0], h[1], 5.0, math.radians(-200), O, 1.0)
    flatten(im, lay)
    qbox('subject', 300, 700, 800, 1250); qbox('key', h[0] - 80, h[1] - 80, h[0] + 80, h[1] + 80)
    return im

def s12(t):
    t0 = on('slipped') - 0.08; tf = on('fired')
    # tracking beside the bolt: camera X follows it; impact at "fired"
    p = clamp((t - t0) / (tf - t0))
    X = lerp(-1400, 0, ei2(p) * 0.4 + p * 0.6)
    cam = W25.Cam3(X - 120, -190, 1100, 0.0, 2600, 860)
    hit = t >= tf
    TGT2 = S11
    im = S11.render(W25.Cam3(X * 0.1, -190, 200 + 400 * min(p, 1.0), 0.0, 2600, 860)).convert('RGBA')
    lay = new_layer(); pn = Pen(lay, cam=False)
    if not hit:
        mb = M.Mesh(); zn.bolt_into(mb, -20, 0, 0); mb.done()
        bx = lerp(160, 520, p); by = 880 - 60 * p
        M.draw_mesh(pn, FLAT, mb, (bx, by, 0), M.rot(0, 0, -0.06), scale=7.0)
        for i in range(6):
            yy = by - 40 + i * 16
            pn.line([(bx - 420 - 60 * i, yy), (bx - 200 - 30 * i, yy)], (255, 252, 244, 150), 3)
    else:
        q = clamp((t - tf) / 0.5)
        for i in range(16):
            a = 2 * math.pi * i / 16; r = 30 + 220 * q
            pn.line([(540 + math.cos(a) * r, 700 + math.sin(a) * r), (540 + math.cos(a) * (r + 30), 700 + math.sin(a) * (r + 30))],
                    (210, 182, 116, int(255 * (1 - q))), 5)
    flatten(im, lay)
    qbox('subject', 200, 600, 880, 1000); qbox('key', 300, 700, 780, 960)
    return im
S11.card(0, 1700, lambda pn, sx, sy, k: None)

def s13(t):
    im = parch_bg(); lay = new_layer(); pn = Pen(lay, cam=False)
    table_floor(pn, 1180)
    m, to = xb_insert(pn, 600, 820, 8.2, yaw=0.25, pitch=0.75, u=1.0, caught=True, groove=True, nmag=8)
    p = to(m.hooks['stock_under'])
    s_ = EM.pop_env(t, on('trigger') - 0.1, hold=1.2)
    EM.missing(pn, p[0], p[1] + 30, 120, s_, t=t, width=10.0)
    flatten(im, lay)
    qbox('subject', 120, 520, 1000, 1100); qbox('key', p[0] - 90, p[1] - 60, p[0] + 90, p[1] + 120)
    return im

# FS high angle: the Keeper shooting at the target, real cadence; push in to MS over the shot
S14 = courtyard(0.0, 6)
K14 = Person(S14, 0, 900, 'zn_keeper', 1, expr='determined', xbow=dict(u=0.0, caught=False, groove=False))
HITS14 = {'n': 0}
TGT14 = target_post()
S14.card(1200, 2000, lambda pn, sx, sy, k: TGT14(pn, sx, sy, k, HITS14['n']))
CYC = 1.75
def s14(t):
    t0 = on('by', 2) - 0.2
    c = int((t - t0) // CYC); ph = t0 + c * CYC
    st = zn.xbow_cycle(t, ph, 0.42, 0.18, 0.62)
    fired_n = int((t - t0 - 1.22) // CYC) + 1 if t - t0 >= 1.22 else 0
    HITS14['n'] = max(0, fired_n)
    fly = None
    dtf = (t - t0 - 1.22) % CYC if fired_n > 0 else 99
    if dtf < 0.25: fly = 40 + dtf * 900
    K14.kw['xbow'] = dict(u=st['u'], caught=st['caught'], groove=st['groove'], nmag=9 - min(8, fired_n), fly=fly, tilt=0.14)
    K14.kw['p'] = R.pose('brace', torso=lerp(4, 10, 1 - st['u']), head=-6, thF=40, shF=-8, thB=-32, shB=-12)
    u = ke(t, [(t0 + 0.2, 0.0), (on('seconds') + 0.3, 1.0)])
    cam = frame_cam(0, 900, lerp(-300, -282, u), lerp(10, -72, u), lerp(470, 400, u), 1300, hy=lerp(160, 520, u), sx=lerp(430, 470, u))
    im = S14.render(cam).convert('RGBA')
    lay = new_layer(); pn = Pen(lay, cam=False)
    ax0, ax1, ay = 120, 960, 250
    pn.rect(ax0 - 30, ay - 120, ax1 + 30, ay + 90, fill=(255, 252, 244, 230), outline=INK, width=4, r=16)
    pn.line([(ax0, ay), (ax1, ay)], INK, 6)
    for sec in (0, 5, 10, 15, 20):
        x = ax0 + (ax1 - ax0) * sec / 20; pn.line([(x, ay - 12), (x, ay + 12)], INK, 4); pn.text(x, ay + 48, f'{sec} S', 40, INK, 'Black')
    nb = int(10 * clamp((t - t0 - 0.2) / (on('seconds') - t0 - 0.2)) + 1e-6)
    for i in range(nb):
        x = ax0 + (ax1 - ax0) * (i + 1) * 1.75 / 20
        pn.line([(x - 30, ay - 70), (x + 6, ay - 30)], (206, 178, 116), 8); pn.circ(x + 6, ay - 30, 7, fill=INK)
    flatten(im, lay)
    qbox('subject', *K14.store['fig'] if u < 0.5 else K14.store['xbow']); qbox('key', *K14.store['xbow'])
    return im

def s15(t):
    im = parch_bg(); lay = new_layer(); pn = Pen(lay, cam=False)
    table_floor(pn, 1170)
    d = ke(t, [(on('bow') + 0.1, 1.0), (on('weak') + 0.1, 0.0)])
    m, to = xb_insert(pn, 470, 860, 9.0, yaw=1.15, pitch=-0.5, u=d, caught=True, groove=True, nmag=8)
    # unnumbered power bar: short fill, no figures on it
    bx, by = 160, 330; L_ = 760
    pn.rect(bx, by, bx + L_, by + 44, fill=(255, 252, 244), outline=INK, width=4, r=10)
    fill = L_ * 0.28 * eo3(clamp((t - on('weak')) / 0.4))
    if fill > 4: pn.rect(bx + 4, by + 4, bx + 4 + fill, by + 40, fill=EM.RED, r=8)
    pn.text(bx, by - 34, 'POWER', 44, INK, 'Black', anchor='lm')
    flatten(im, lay)
    qbox('subject', 120, 520, 900, 1120); qbox('key', bx, by - 60, bx + L_, by + 50)
    return im

# EWS side view of open ground: bolt arcs and drops near the 70 m mark; camera pans with it
S16 = W25.Scene(sky_top=(120, 150, 196), sky_bot=(236, 220, 186))
S16.ridge(40000, 4800, (120, 132, 160), seed=2); S16.ridge(20000, 1800, (132, 144, 132), seed=7)
S16.ground((170, 168, 118), (156, 156, 108))
_r16 = random.Random(16)
for i in range(30): S16.card(_r16.uniform(-3000, 14000), _r16.uniform(3500, 9000), W25.oak(S16, seed=i, size=_r16.uniform(.9, 1.4)))
S16.tufts(700, -2000, 14000, 600, 5000, (120, 120, 70), seed=6)
K16 = Person(S16, 0, 1500, 'zn_keeper', 1, expr='determined', xbow=dict(u=0.0, caught=False, groove=False))
M70 = 70 * 154.0
def mark_card(dist):
    def draw(pn, sx, sy, k):
        pn.rect(sx - 4 * k, sy - 120 * k, sx + 4 * k, sy, fill=(250, 246, 236), outline=INK, width=2 * k)
    return draw
for dm in (10, 20, 30, 40, 50, 60): S16.card(dm * 154.0, 1500, mark_card(dm))
def flag70(pn, sx, sy, k):
    pn.rect(sx - 8 * k, sy - 420 * k, sx + 8 * k, sy, fill=(250, 246, 236), outline=INK, width=3 * k)
    pn.rect(sx, sy - 420 * k, sx + 260 * k, sy - 280 * k, fill=EM.RED, outline=INK, width=3 * k)
    pn.text(sx + 130 * k, sy - 350 * k, '70 M', 110 * k, WHITE, 'Black')
S16.card(M70, 1500, flag70)
def s16(t):
    t0 = on('with'); tl = on('meters')
    p = clamp((t - t0 - 0.1) / (tl - t0 - 0.1))
    bxw = M70 * p; byw = -150 - 900 * math.sin(math.pi * p) * 0.55 + 150 * p
    camx = lerp(2500, 8200, eio(clamp((t - t0) / (tl - t0 + 0.3))))
    cam = W25.Cam3(camx, -1100, -9000, 0.0, 1500, 700)
    im = S16.render(cam).convert('RGBA')
    lay = new_layer(); pn = Pen(lay, cam=False)
    pb = cam.proj(bxw, min(byw, -4), 1500)
    if pb and p < 1.0:
        pn.line([(pb[0] - 160, pb[1] + 8), (pb[0], pb[1])], INK, 11); pn.line([(pb[0] - 160, pb[1] + 8), (pb[0], pb[1])], (250, 246, 236), 6); pn.circ(pb[0], pb[1], 9, fill=INK)
        for i in range(4): pn.line([(pb[0] - 420 - 40 * i, pb[1] + 10 + i * 12), (pb[0] - 220 - 30 * i, pb[1] + 6 + i * 12)], (255, 252, 244, 170), 4)
    elif pb:
        pn.line([(pb[0] - 60, pb[1] - 26), (pb[0], pb[1])], INK, 11); pn.line([(pb[0] - 60, pb[1] - 26), (pb[0], pb[1])], (250, 246, 236), 6)
    # live scale bar on the ground: 0 at the Keeper to 70 m
    g0 = cam.proj(0, 0, 1500); g1 = cam.proj(M70 * min(1.0, p + 0.02), 0, 1500)
    if g0 and g1:
        y = g0[1] + 70
        pn.line([(g0[0], y), (g1[0], y)], INK, 9); pn.line([(g0[0], y), (g1[0], y)], (255, 252, 244), 5)
        pn.text(g1[0], y + 46, f'{int(round(70 * min(1.0, p + 0.02)))} M', 46, INK, 'Black')
    flatten(im, lay)
    if pb: qbox('subject', pb[0] - 300, pb[1] - 200, pb[0] + 200, pb[1] + 300); qbox('key', pb[0] - 100, pb[1] - 100, pb[0] + 100, pb[1] + 200)
    else: qbox('subject', 0, 500, W, 1200)
    return im

def s17(t):
    tp = on('poisoning')
    im = Image.new('RGBA', (W, H), (150, 112, 74, 255)); lay = new_layer(); pn = Pen(lay, cam=False)
    for i in range(10): pn.line([(i * 120 - 40, 0), (i * 120 - 40, H)], shade((150, 112, 74), .14), 3)
    M.draw_mesh(pn, FLAT, zn.mesh('book'), (300, 330, 0), M.rot(0, math.pi / 2, 0.06), scale=9.0)
    M.draw_mesh(pn, FLAT, zn.mesh('jar'), (540, 860, 0), M.rot(0, math.pi / 2, 0), scale=26.0)
    monkshood(pn, 700, 1180, 1.6)                                                       # aconite, the source of the poison
    pn.circ(540, 860, 62, fill=(46, 28, 56), outline=INK, width=4)                     # dark aconite paste, purple cast
    pn.ell(526, 846, 24, 12, fill=(120, 70, 150, 150))
    dip = ke(t, [(on('so', 2) + 0.2, 0.0), (tp, 1.0), (tp + 0.5, 0.75)])
    mb = M.Mesh(); zn.bolt_into(mb, -40.5, 0, 0, poison=t >= tp + 0.1); mb.done()
    bx, by = lerp(1000, 560, dip), lerp(560, 850, dip)
    M.draw_mesh(pn, FLAT, mb, (bx, by, 0), M.rot(0, 0, math.radians(146)), scale=13.0)
    EM.danger(pn, 600, 820, 2.2, math.radians(-40), EM.pop_env(t, tp + 0.05, hold=0.9), t=t)   # RED = danger
    flatten(im, lay)
    qbox('subject', 300, 500, 1000, 1150); qbox('key', 420, 740, 760, 980)
    return im

def monkshood(pn, x, y, k):
    """A cut sprig of aconite (monkshood): stem, lobed leaves, hooded purple flowers (BM-P079)."""
    pn.line([(x, y), (x + 260 * k, y - 180 * k)], (70, 110, 60), 9 * k)
    for i, (u, sd) in enumerate(((0.15, 1), (0.3, -1), (0.45, 1))):
        cx, cy = x + 260 * k * u, y - 180 * k * u
        pts = [(cx + math.cos(a) * (40 + 18 * math.sin(a * 5)) * k, cy + sd * 30 * k + math.sin(a) * (30 + 12 * math.sin(a * 5)) * k)
               for a in [j * 2 * math.pi / 20 for j in range(20)]]
        pn.poly(pts, fill=(84, 126, 70), outline=INK, width=3 * k)
    for i in range(5):
        u = 0.62 + i * 0.09; cx, cy = x + 260 * k * u, y - 180 * k * u
        for sd in (-1, 1):
            fx, fy = cx + sd * 26 * k, cy - 6 * k
            pn.poly([(fx - 16 * k, fy + 14 * k), (fx - 18 * k, fy - 8 * k), (fx - 6 * k, fy - 26 * k), (fx + 12 * k, fy - 20 * k),
                     (fx + 16 * k, fy + 2 * k), (fx + 6 * k, fy + 14 * k)], fill=(104, 62, 150), outline=INK, width=3 * k)
            pn.poly([(fx - 12 * k, fy - 6 * k), (fx - 4 * k, fy - 22 * k), (fx + 8 * k, fy - 16 * k)], fill=(138, 96, 186))

def s18(t):
    tm = on('manual', 2)
    u = ke(t, [(on('same', 2), 0.0), (tm + 0.1, 1.0)])
    zoom = ke(t, [(on('same', 2) - 0.08, 1.0), (on('scholar'), 1.25)])
    back = Image.new('RGBA', (W, H), (150, 112, 74, 255)); bl = new_layer(); pb = Pen(bl, cam=False)
    M.draw_mesh(pb, FLAT, zn.mesh('book'), (700, 760, 0), M.rot(0, math.pi / 2, 0.06), scale=14.0 * zoom)
    flatten(back, bl)
    fl = new_layer(); pf = Pen(fl, cam=False)
    M.draw_mesh(pf, FLAT, zn.mesh('jar'), (160, 1180, 0), M.rot(0, math.pi / 2, 0), scale=18.0)
    pf.circ(160, 1180, 40, fill=zn.POISON)
    fls = fl.resize((W, H), Image.BOX)        # no focus blur in close ups (user rule from E025)
    back.alpha_composite(fls)
    qbox('subject', 200, 300, 1000, 1200); qbox('key', 250, 400, 700, 1000)
    return back

S19 = courtyard(0.0, 7)
K19 = Person(S19, 0, 900, 'zn_scholar', 1, expr='worried', xbow=dict(u=1.0, caught=True, groove=True))
def s19(t):
    K19.kw['expr'] = 'worried' if t < on('scholar') + 0.5 else 'surprised'
    cam = frame_cam(0, 900, -300, -37, 300, 1300, hy=820, sx=420)
    im = S19.render(cam).convert('RGBA')
    qbox('subject', *K19.store['fig']); qbox('key', *K19.store['xbow'])
    return im

S20 = courtyard(0.0, 8, palace=True)
K20 = Person(S20, 0, 900, 'zn_palace', 1, expr='determined', xbow=dict(u=1.0, caught=True, groove=True))
def s20(t):
    u = ke(t, [(on('or') + 0.15, 1.0), (on('woman') + 0.3, 0.35)])
    K20.kw['xbow'] = dict(u=u, caught=True, groove=True)
    cam = frame_cam(0, 900, -275, -55, 300, 1240, hy=820, sx=600)
    im = S20.render(cam).convert('RGBA')
    qbox('subject', *K20.store['fig']); qbox('key', *K20.store['xbow'])
    return im

S21 = courtyard(0.0, 8, palace=True)
K21 = Person(S21, 0, 900, 'zn_palace', 1, expr='fear', xbow=dict(u=1.0, caught=True, groove=True))
def s21(t):
    K21.kw['expr'] = 'fear' if t < on('defend') else 'determined'
    K21.kw['look'] = (0.8, 0.0)
    # CU, low angle: head about 80 percent of the frame width, sky and eaves behind
    k = 9.0; zr = 3600 / k
    cam = W25.Cam3(0, -172 - (760 - 1500) / k, 900 - zr, 0.0, 3600, 1500)
    cam.y = -172 - (760 - cam.hy) / k
    im = S21.render(cam).convert('RGBA')
    h = K21.store.get('head', (540, 760, 400))
    qbox('subject', h[0] - h[2], h[1] - h[2], h[0] + h[2], h[1] + h[2]); qbox('key', h[0] - h[2] * .7, h[1] - h[2] * .6, h[0] + h[2] * .7, h[1] + h[2] * .3)
    return im

# night courtyard: the household woman alone with the crossbow; the signature pull out
S22 = courtyard(1.0, 9)
K22 = Person(S22, -120, 1300, 'zn_wife', 1, expr='determined', xbow=dict(u=1.0, caught=True, groove=True))
S22.card(400, 1900, lambda pn, sx, sy, k: lantern(pn, sx, sy - 330 * k, k, 1.0))
def s22(t):
    t0 = on('it', 4)
    u = ke(t, [(t0 + 0.05, 0.0), (on('home') + 0.15, 1.0)])
    # MS on her hands and the crossbow -> WS, high angle, alone under the gate
    st = (lerp(400, 1020, u)); sb = 1300
    cam = frame_cam(-120 + 60 * u, 1300, lerp(-282, -300, u), lerp(-70, 10, u), lerp(400, 600, u), sb, hy=lerp(820, 300, u), sx=lerp(540, 380, u))
    im = S22.render(cam).convert('RGBA')
    qbox('subject', *K22.store['fig']); qbox('key', *K22.store['xbow'])
    return im

PLANK_M = (126, 98, 76)
def s23(t):
    s = ke(t, [(on('the', 16), 3.3), (END, 3.8)])
    im = bg(PLANK_M); lay = new_layer(); pn = Pen(lay, cam=False)
    pn.push(470, 700, s)
    pn.rect(-900, -1500, 900, 1300, fill=(214, 206, 188))                          # limewashed wall
    for i in range(-10, 11): pn.line([(i * 80, -1500), (i * 80 + 30, 1300)], (204, 196, 178), 2)
    pn.rect(-190, 120, 190, 1300, fill=(110, 62, 42), outline=INK, width=4)        # the Ming door below
    pn.rect(-160, 150, 160, 1300, fill=(132, 64, 44), outline=INK, width=3)
    for y in (300, 900): pn.rect(-160, y, 160, y + 30, fill=(110, 52, 36), outline=INK, width=2.4)
    pn.pop()
    m = zn.zhugenu_mesh(1.0, True, False, 9)
    M.draw_mesh(pn, FLAT, m, (470 + 30 * s, 700, -10 * s), M.rot(0, -0.08, 0), scale=s * 1.9)
    pn.push(470, 700, s)
    for px, py in ((-40, 18), (80, 18)):
        pn.rect(px - 7, py, px + 7, py + 16, fill=(120, 86, 54), outline=INK, width=2.5)
        pn.ell(px, py + 16, 9, 5, fill=(150, 112, 72), outline=INK, width=2.5)
    pn.pop()
    flatten(im, lay)
    qbox('subject', 540 - 100 * s, 650 - 40 * s, 540 + 60 * s, 700 + 20 * s); qbox('key', 540 - 100 * s, 650 - 40 * s, 540 + 60 * s, 700 + 20 * s)
    return im

SCENES = {n: globals()[n] for _, n in SHOTS}

SPEC = {
 's1': (lambda: 0.3, 'graphic', 'the rifle with its lever loop on two pegs', 'the lever action rifle'),
 's2': (lambda: on('farmhouse'), 'graphic', 'the door with the rifle hanging above it', 'hanging by the farmhouse door'),
 's3': (lambda: on('grab'), 'graphic', 'a hand closing on the rifle and lifting it', 'ready for anyone to grab'),
 's4': (lambda: on('ming') + 0.45, 'graphic', 'tiled Ming houses, date tag', 'Ming China'),
 's5': (lambda: on('same'), 'figure', 'the crossbow at the Keeper\'s hip', 'built a crossbow on the same idea'),
 's6': (lambda: on('ten'), 'graphic', 'the stack of bolts filling the box', 'a box on top held about ten bolts'),
 's7': (lambda: on('lever', 2), 'figure', 'the lever handle bracketed', 'one lever worked everything'),
 's8': (lambda: on('caught'), 'graphic', 'the notch dropping over the string, NOTCH tag', 'push it forward and a notch caught the string'),
 's9': (lambda: on('stretched'), 'figure', 'lever going back, string stretching', 'pull it back and the string stretched'),
 's10': (lambda: on('dropped'), 'graphic', 'the stack dropping one bolt into the guide', 'the next bolt dropped into the groove'),
 's11': (lambda: on('pull', 2), 'graphic', 'POV: the lever reaching the end of its pull', 'at the end of the pull'),
 's12': (lambda: on('fired'), 'graphic', 'the bolt in flight, then the hit', 'the string slipped free and fired'),
 's13': (lambda: on('trigger'), 'graphic', 'a red ring where a trigger would be', 'no trigger at all'),
 's14': (lambda: on('fly'), 'figure', 'bolts flying and landing at real speed', 'ten bolts could fly in 15 to 20 seconds'),
 's15': (lambda: on('weak'), 'graphic', 'a short red power bar', 'the bow was weak'),
 's16': (lambda: on('seventy'), 'graphic', 'the bolt dropping by the 70 M mark', 'useful range of about seventy meters'),
 's17': (lambda: on('poisoning'), 'graphic', 'the bolt tip going into the dark paste', 'advised poisoning the tips'),
 's18': (lambda: on('manual', 2), 'graphic', 'focus moving from the jar to the page', 'the same manual said'),
 's19': (lambda: on('scholar'), 'figure', 'the scholar holding the crossbow', 'even a scholar'),
 's20': (lambda: on('palace'), 'figure', 'her hands working the lever', 'or a palace woman'),
 's21': (lambda: on('defend'), 'figure', 'her face from fear to determined', 'could use it to defend themselves'),
 's22': (lambda: on('home'), 'figure', 'a woman alone in the night courtyard with the crossbow', 'whoever was left at home'),
 's23': (lambda: on('door', 2), 'graphic', 'the crossbow on pegs over the door, framed like shot 1', 'to guard the door'),
}

# ---------------- captions ----------------
CAPS = [("Picture the lever action", "lever"), ("rifle hanging by the", "rifle"), ("farmhouse door,", "door"), ("ready for anyone", "anyone"),
        ("in the house to", "house"), ("grab.", "grab"), ("Ming China built", "Ming"), ("a crossbow", "crossbow"),
        ("on the same idea.", "same"), ("A box on top", "box"), ("held about ten bolts", "ten"), ("and one lever", "lever"),
        ("worked everything.", "everything"), ("Push it forward", "Push"), ("and a notch", "notch"), ("caught the string.", "caught"),
        ("Pull it back", "Pull"), ("and the string stretched", "stretched"), ("while the next bolt", "next"), ("dropped into the groove.", "dropped"),
        ("At the end", "end"), ("of the pull,", "pull"), ("the string slipped free", "free"), ("and fired,", "fired"),
        ("so the crossbow", "crossbow"), ("needed no trigger", "trigger"), ("at all.", "all"), ("By most accounts,", "accounts"),
        ("ten bolts could fly", "ten"), ("in fifteen to twenty", "fifteen"), ("seconds.", "seconds"), ("The bow was weak,", "weak"),
        ("with a useful range", "range"), ("of about seventy meters,", "seventy"), ("so a Ming manual", "manual"),
        ("advised poisoning the tips.", "poisoning"), ("The same manual said", "same"), ("even a scholar", "scholar"),
        ("or a palace woman", "palace"), ("could use it", "use"), ("to defend themselves.", "defend"), ("It was built", "built"),
        ("for whoever was left", "whoever"), ("at home", "home"), ("to guard the door.", "guard")]
CHUNKS = []; _i = 0
for text, key in CAPS:
    toks = text.split(); ws = WD[_i:_i + len(toks)]; _i += len(toks)
    CHUNKS.append(dict(words=[(tk, a['t']) for tk, a in zip(toks, ws)], key=key))
assert _i == len(WD), (_i, len(WD))
for j, c in enumerate(CHUNKS):
    nxt = CHUNKS[j + 1]['words'][0][1] if j + 1 < len(CHUNKS) else END - 0.4
    c['end'] = min(nxt, c['words'][-1][1] + 1.1)

def captions(im, t):
    c = next((c for c in CHUNKS if c['words'][0][1] <= t < c['end']), None)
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
            if t >= wt_:
                p = pop(t, wt_, 0.18)
                is_key = re.sub(r'[^\w]', '', wd).lower() == keyc
                fsz = max(8, int((84 if is_key else 76) * (0.7 + 0.3 * p)))
                d.text((x + widths[i] / 2, y0 + li * 96), wd, font=F('Black', fsz, disp=True), fill=WHITE if is_key else (222, 216, 204),
                       anchor='mm', stroke_width=9, stroke_fill=(20, 14, 10))
            x += widths[i] + space
    im.alpha_composite(lay)

CAPDARK = None
def cap_dark(im):
    global CAPDARK
    if CAPDARK is None:
        yy = np.arange(H)
        prof = np.clip((yy - 1260) / 140, 0, 1) * np.clip((1700 - yy) / 120, 0, 1) * 110
        a = np.repeat(prof[:, None], W, 1).astype(np.uint8)
        CAPDARK = Image.merge('RGBA', [Image.new('L', (W, H), 10)] * 3 + [Image.fromarray(a)])
    im.alpha_composite(CAPDARK)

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
    tf = on('fired')
    if tf <= t < tf + 0.3:
        kq = (1 - (t - tf) / 0.3) ** 2; ox = 14 * kq * math.sin(2 * math.pi * 23 * (t - tf)); oy = 10 * kq * math.cos(2 * math.pi * 19 * (t - tf))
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

def preview(a, b, out='/tmp/e25p'):
    os.makedirs(out, exist_ok=True); recs = {}
    for n in range(a, b):
        im = frame(n / FPS)
        im.resize((540, 960), Image.BILINEAR).save(f'{out}/f{n:05d}.png')
        recs[str(n)] = CUR['qc']
        if n % 120 == 0: print('preview', n, flush=True)
    json.dump(recs, open(f'{out}/recs_{a}.json', 'w'))

def write_qc(out='/tmp/e25p'):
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
            frame(float(a)).save(f'/tmp/e25s_{float(a):05.2f}.png'); print('still', a, flush=True)
    elif sys.argv[1] == 'strip':
        ims = []
        for i, (st, n) in enumerate(SHOTS):
            en = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END
            cue = SPEC[n][0](); tt = min(max(cue + 0.25, st + 0.4), en - 0.05)
            ims.append(frame(tt).resize((360, 640), Image.BILINEAR)); print('strip', n, flush=True)
        cols = 6; rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 360, rows * 640), (30, 30, 30))
        for i, x in enumerate(ims): sheet.paste(x, ((i % cols) * 360, (i // cols) * 640))
        sheet.save('/tmp/e25_strip.png'); print('ok')
    elif sys.argv[1] == 'frames':
        os.makedirs('/tmp/e25f', exist_ok=True)
        for n in range(int(sys.argv[2]), int(sys.argv[3])):
            frame(n / FPS).save(f'/tmp/e25f/f{n:05d}.png')
            if n % 60 == 0: print('frame', n, flush=True)
