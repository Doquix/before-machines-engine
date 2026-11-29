"""E025 kit: Ming repeating crossbow (zhuge nu), its bolts, a 19th c. lever action rifle, a thread bound manual,
Ming household outfits as cutout rig v2 parts, and the figure that works the lever.

Period library: BM-P071 to BM-P080 (claude/Before Machines Period Library.md).
Mechanism (Payne-Gallwey, The Crossbow, figs 173 to 175; Horniman NN1035): the magazine sits on the stock and is
pinned to a lever hinged low on the stock. Lever forward: the magazine slides forward and a notch under its front end
drops over the string. Lever back: the magazine drags the string back while the next bolt drops from the stack into
the groove; at the end of the pull a peg pressed against the stock lifts the string out of the notch and it fires.
No separate trigger.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
if ROOT not in sys.path: sys.path.insert(0, ROOT)
from lib import *
import rig as R
import faces as F2
import rig_cutout as C
import mesh3d as M
from detail import shade, light

U = 154.0 / 100.0          # rig units per centimetre (1 m = 154)

# ---------------- materials ----------------
M.MAT.update({
    'zwood': dict(col=(150, 104, 62), two=True), 'zwood_d': dict(col=(116, 78, 44), two=True),
    'zwood_l': dict(col=(184, 142, 92), two=True), 'horn': dict(col=(92, 64, 40), two=True),
    'bamboo': dict(col=(206, 178, 116), two=True), 'ziron': dict(col=(104, 108, 116), two=True),
    'walnut': dict(col=(112, 70, 40), two=True), 'blued': dict(col=(70, 74, 84), two=True),
    'brass': dict(col=(206, 164, 76), two=True), 'paper': dict(col=(238, 228, 200), two=True),
    'indigo': dict(col=(60, 74, 104), two=True), 'clay': dict(col=(150, 96, 62), two=True),
    'glaze': dict(col=(92, 70, 48), two=True), 'poison': dict(col=(74, 40, 92), two=True), 'peg': dict(col=(132, 92, 54), two=True), 'cord': dict(col=(196, 168, 112), two=True),
})
STRING = (232, 222, 196); CORD = (196, 168, 112); POISON = (60, 74, 52)

# ---------------- mesh helpers ----------------
def extrude(m, prof, z0, z1, mat, crease=True):
    """Side view profile (x, y) extruded between z0 and z1 (two sided material, so winding does not matter)."""
    A = [m.v(x, y, z0) for x, y in prof]; B = [m.v(x, y, z1) for x, y in prof]
    n = len(prof)
    m.face(A[::-1], mat, [(A[i], A[(i + 1) % n]) for i in range(n)] if crease else ())
    m.face(B, mat, [(B[i], B[(i + 1) % n]) for i in range(n)] if crease else ())
    for i in range(n):
        j = (i + 1) % n
        m.face([A[i], A[j], B[j], B[i]], mat)
    return A, B

def box(m, x0, y0, z0, x1, y1, z1, mat, Rm=None, o=(0, 0, 0)):
    """Axis box, optionally rotated by a 2D angle in the XY plane (Rm = angle radians) about o."""
    P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    if Rm:
        c, s = math.cos(Rm), math.sin(Rm)
        P = [(o[0] + (x - o[0]) * c - (y - o[1]) * s, o[1] + (x - o[0]) * s + (y - o[1]) * c, z) for x, y, z in P]
    I = [m.v(*p) for p in P]
    for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        m.face([I[k] for k in q], mat, [(I[q[k]], I[q[(k + 1) % 4]]) for k in range(4)])
    return I

def rod(m, a, b, r, mat, n=6):
    """Straight round rod between 3D points a and b."""
    a = np.array(a, float); b = np.array(b, float); d = b - a; L = np.linalg.norm(d) or 1.0; d /= L
    up = np.array([0, 0, 1.0]) if abs(d[2]) < .9 else np.array([0, 1.0, 0])
    u = np.cross(d, up); u /= np.linalg.norm(u); v = np.cross(d, u)
    ring = lambda c: [tuple(c + r * (math.cos(2 * math.pi * i / n) * u + math.sin(2 * math.pi * i / n) * v)) for i in range(n)]
    M._loft(m, [ring(a), ring(b)], mat)

def bolt_into(m, x0, y, z, L=40.0, r=0.8, poison=False):
    """Repeating crossbow bolt (BM-P072): plain bamboo shaft, small iron point, no fletching. Nock at x0, point at +x."""
    n = 5
    ring = lambda x, rr: [(x, y + rr * math.sin(2 * math.pi * i / n), z + rr * math.cos(2 * math.pi * i / n)) for i in range(n)]
    M._loft(m, [ring(x0, r), ring(x0 + L - 5, r)], 'bamboo')
    M._loft(m, [ring(x0 + L - 5, r * 1.25), ring(x0 + L - 2.5, r * 1.1), ring(x0 + L, 0.12)], 'ziron')
    if poison:
        M._loft(m, [ring(x0 + L - 6.5, r * 1.45), ring(x0 + L - 1.5, r * 1.3)], 'poison')

# ---------------- the repeating crossbow ----------------
# Lever hinged on the stock under the middle of the magazine's travel, pinned to the magazine's rear. The string notch
# is at the REAR of the magazine's bottom guide, so the bolt that drops from the stack lies in the guide AHEAD of the
# string; pushed forward, the magazine overhangs the bow (Payne-Gallwey figs 173 to 175; Selby, ATARN).
PIV = (6.0, 6.0); MAG_L = 46.0; MAG_PIN = (4.0, -12.0); REST_X = 20.0
_PA, _PB = (22.0, -12.0), (-10.0, -12.0)
RLEV = math.hypot(_PA[0] - PIV[0], _PA[1] - PIV[1])
A_PUSH = math.atan2(_PA[1] - PIV[1], _PA[0] - PIV[0]); A_PULL = math.atan2(_PB[1] - PIV[1], _PB[0] - PIV[0])

def lever_state(u):
    """u = 0 lever pulled fully back, 1 pushed fully forward. The magazine rides on the stock: its bottom stays on
    the stock top, its rear follows the pin (rising a little mid stroke, so the box rocks)."""
    a = lerp(A_PULL, A_PUSH, u)
    pin = (PIV[0] + RLEV * math.cos(a), PIV[1] + RLEV * math.sin(a))
    # magazine angle: rear corner lifted by (pin.y - nominal), front bottom stays on the stock
    lift = -12.0 - pin[1]
    ph = math.asin(clamp(lift / MAG_L, -0.5, 0.5))
    rx = pin[0] - (MAG_PIN[0] * math.cos(ph) - MAG_PIN[1] * math.sin(ph))
    ry = -lift
    notch = rx + 2.0
    return dict(pin=pin, ang=a, rear=(rx, ry), ph=ph, notch=notch)

def zhugenu_mesh(u=1.0, caught=True, groove=False, nmag=9, cut=False, poison=False, bolt_fly=None, stack_dy=0.0):
    """Ming repeating crossbow (BM-P071), about 60 cm long (Mandarin Mansion example 60.5 cm, bow 44 cm).
    Object space: +X toward the target, Y down, Z across. Origin on the top of the stock.
    caught: string held in the notch at the magazine's rear (follows the lever); otherwise it rests on the braced bow.
    groove: a bolt lying in the magazine's bottom guide ahead of the string. nmag: bolts in the stack above it.
    stack_dy: extra offset of the stack (negative = higher), to animate the next bolt dropping. cut: leave off the
    near wall. bolt_fly: nock x of a bolt that has left. Hooks in m.hooks."""
    m = M.Mesh(); st = lever_state(u)
    sx = st['notch'] if caught else REST_X
    sx = min(sx, REST_X)
    d = clamp((REST_X - sx) / 32.0)
    # stock: straight bar, curved butt grip at the rear (Horniman NN1035: "arched handle")
    # stock: deep under the magazine, then a long slim tail held in the hand, ending in a fork
    # (Payne-Gallwey, The Crossbow, fig. 173 A and B)
    prof = [(34, 0), (-16, 0), (-22, 1.6), (-60, 2.2), (-66, 0.6), (-68, 1.4), (-66, 3.4), (-68, 6.2), (-66, 7.0),
            (-60, 5.8), (-22, 6.0), (-16, 8.6), (34, 8.6)]
    extrude(m, prof, -3.0, 3.0, 'zwood')
    m.line([(-14, -0.06, 0), (34, -0.06, 0)], shade((150, 104, 62), .45), 1.0, normal=(0, -1, 0), ink=False)      # string trough
    for xg in (-40, -22):
        m.line([(xg, 3.2, -3.05), (xg + 30, 2.6, -3.05)], shade((150, 104, 62), .25), 0.5, normal=(0, 0, -1), ink=False)
    # bow (prod) through a mortise in the stock front, lashed with cord; it passes UNDER the magazine
    secs = []
    for i in range(17):
        zz = -1 + 2 * i / 16; az = abs(zz)
        bx = 28 - (8 + 6 * d) * az ** 1.6 + (2.2 * max(0, az - 0.86) / 0.14 if az > 0.86 else 0)
        z = zz * (34 - 3 * d); th = 5.0 - 2.4 * az; hh = 6.0 - 2.6 * az
        secs.append([(bx - th / 2, 1.0, z), (bx + th / 2, 1.0, z), (bx + th / 2, 1.0 + hh, z), (bx - th / 2, 1.0 + hh, z)])
    M._loft(m, secs, 'horn')
    tl = (secs[0][0][0], 3.0, secs[0][0][2]); tr = (secs[-1][0][0], 3.0, secs[-1][0][2])
    for xb in (23.0, 31.8):
        box(m, xb, 0.4, -3.4, xb + 1.3, 7.9, 3.4, 'cord')
    rx, ry = st['rear']; ph = st['ph']
    def mg(x, y): return (rx + x * math.cos(ph) - y * math.sin(ph), ry + x * math.sin(ph) + y * math.cos(ph))
    def mbox(x0, y0, x1, y1, z0, z1, mat):
        extrude(m, [mg(x0, y0), mg(x1, y0), mg(x1, y1), mg(x0, y1)], z0, z1, mat)
    mbox(0, -24, MAG_L, -0.4, 2.0, 3.6, 'zwood_l')
    if not cut: mbox(0, -24, MAG_L, -0.4, -3.6, -2.0, 'zwood_l')
    mbox(MAG_L - 1.6, -24, MAG_L, -5.5, -2.0, 2.0, 'zwood_l')          # front plate (the guide mouth stays open)
    mbox(0, -24, 1.8, -3.0, -2.0, 2.0, 'zwood_l')                       # rear plate (string passes under it)
    for xx in (8, MAG_L - 7):
        extrude(m, [mg(xx, -24.3), mg(xx + 2.2, -24.3), mg(xx + 2.2, -0.2), mg(xx, -0.2)], -3.9, 3.9, 'ziron')
    for i in range(nmag):        # the stack, points forward, above the guide
        yb = -3.4 - i * 2.0 + stack_dy
        p0 = mg(4, yb)
        if cut or i == nmag - 1:
            bolt_into(m, p0[0], p0[1], 0.0, L=40.5, poison=poison)
        else:
            hd = mg(MAG_L + 0.4, yb)
            m.dot((hd[0], hd[1], 0.0), 0.9, 'ziron', (1, 0, 0))
    if groove:                   # bolt in the guide, nock against the string
        g0 = mg(0, -1.3)
        bolt_into(m, sx + 1.0, g0[1], 0.0, L=40.5, poison=poison)
    if bolt_fly is not None:
        bolt_into(m, bolt_fly, -1.3, 0.0, L=40.5, poison=poison)
    a = st['ang']; L1 = 56.0
    hx, hy = PIV[0] + L1 * math.cos(a), PIV[1] + L1 * math.sin(a)
    for zs in (-4.6, 4.6):
        nx, ny = -math.sin(a) * 1.4, math.cos(a) * 1.4
        P = [(PIV[0] + nx, PIV[1] + ny), (hx + nx, hy + ny), (hx - nx, hy - ny), (PIV[0] - nx, PIV[1] - ny)]
        extrude(m, P, zs - 0.7, zs + 0.7, 'zwood_d')
        m.dot((PIV[0], PIV[1], zs * 1.17), 1.1, 'ziron', (0, 0, math.copysign(1, zs)))
        m.dot((st['pin'][0], st['pin'][1], zs * 1.17), 1.1, 'ziron', (0, 0, math.copysign(1, zs)))
    rod(m, (hx, hy, -6.2), (hx, hy, 6.2), 1.5, 'zwood_d')
    mid = (sx, -0.6, 0.0)
    m.line([tl, mid, tr], STRING, 1.3)
    m.done()
    m.hooks = dict(grip=(-56.0, 4.0, 0.0), handle=(hx, hy, 0.0), butt=(-40.0, 4.0, 0.0), string=mid, notch=st['notch'],
                   muzzle=mg(MAG_L, -1.3) + (0.0,), mag_top=mg(MAG_L / 2, -24) + (0.0,), mag_front=mg(MAG_L, -12) + (0.0,), stock_under=(10.0, 7.4, 0.0))
    return m

def xbow_cycle(t, t0, push=0.32, hold=0.10, pull=0.42):
    """One lever cycle from the pulled back (just fired) state: push forward (catch the string), short hold, pull back
    (draw, drop a bolt, fire at the end). Returns dict(u, caught, groove, fired_at)."""
    if t < t0: return dict(u=0.0, caught=False, groove=False)
    p = t - t0
    if p < push: return dict(u=eio(p / push), caught=False, groove=False)
    p -= push
    if p < hold: return dict(u=1.0, caught=True, groove=True)
    p -= hold
    if p < pull:
        uu = 1.0 - eio(p / pull)
        return dict(u=uu, caught=uu > 0.03, groove=uu > 0.03)
    return dict(u=0.0, caught=False, groove=False)

# ---------------- lever action rifle (hook) ----------------
def rifle_mesh():
    """Generic mid 19th c. lever action rifle (BM-P077): octagon barrel, tube magazine under it, brass frame,
    lever loop, walnut stock. No maker's marks. About 1.1 m (Henry type, 1860s). Object: +X muzzle, Y down,
    origin at the wrist of the stock (where a hand closes)."""
    m = M.Mesh(); n = 8
    oct_ = lambda x, r, y=0.0: [(x, y + r * math.sin(2 * math.pi * (i + .5) / n), r * math.cos(2 * math.pi * (i + .5) / n)) for i in range(n)]
    M._loft(m, [oct_(32, 2.3), oct_(150, 2.0)], 'blued')
    M._loft(m, [oct_(30, 1.6, 4.2), oct_(146, 1.6, 4.2)], 'blued')        # tube magazine
    rod(m, (146, 4.2, 0), (150, 2.4, 0), 0.9, 'brass')
    # brass frame (receiver)
    extrude(m, [(8, -3.5), (33, -3.5), (33, 6.4), (24, 7.6), (8, 7.6), (4, 3)], -2.8, 2.8, 'brass')
    m.dot((19, 1.5, -2.9), 0.8, 'ziron', (0, 0, -1)); m.dot((13, 4.5, -2.9), 0.8, 'ziron', (0, 0, -1))
    # hammer and trigger
    extrude(m, [(5, -3), (7, -8), (9, -8.5), (8.5, -3)], -0.8, 0.8, 'blued')
    # lever loop under the frame
    loop = [(23, 7.6, 0), (24, 12, 0), (20, 16, 0), (8, 17, 0), (0, 15, 0), (-6, 10.5, 0), (-2, 9, 0), (4, 12.5, 0), (14, 12, 0), (16, 7.6, 0)]
    m.line(loop, (74, 78, 88), 1.6)
    # walnut stock: wrist, comb, butt with a crescent plate
    extrude(m, [(5, -3.5), (-10, -2.6), (-60, 2.2), (-64, 1.8), (-66, 15), (-62, 19), (-10, 9.6), (5, 7.6)], -2.4, 2.4, 'walnut')
    m.line([(-66, 1.6, 0), (-67, 9, 0), (-62, 19.2, 0)], (186, 150, 70), 1.4)
    for xg in (-48, -30):
        m.line([(xg, 4, -2.45), (xg + 22, 3, -2.45)], shade((112, 70, 40), .3), 0.5, normal=(0, 0, -1), ink=False)
    rod(m, (148, -2.6, 0), (148, -4.2, 0), 0.5, 'brass')    # front sight
    m.done(); m.hooks = dict(wrist=(-4.0, 3.0, 0.0), fore=(60.0, 5.0, 0.0))
    return m

# ---------------- thread bound manual (Wubei Zhi page with the crossbow drawing) ----------------
def book_mesh(open_=1.0):
    """Thread bound Chinese book (BM-P078) lying open: paper pages, indigo paper cover, stitched spine.
    About 27 x 18 cm per page (VERIFY). Object: lies in the XZ plane, Y up out of the page = -Y, spine along Z."""
    m = M.Mesh(); w, h = 28.0 * 1.0, 42.0
    for side in (-1, 1):
        cols = 6; P = []
        for i in range(cols + 1):
            u = i / cols; x = side * w * u
            y = -4.0 * math.sin(math.pi * min(1, u * 1.15)) * open_ - 0.6
            P.append((x, y))
        for i in range(cols):
            (x0, y0), (x1, y1) = P[i], P[i + 1]
            m.face([m.v(x0, y0, -h / 2), m.v(x1, y1, -h / 2), m.v(x1, y1, h / 2), m.v(x0, y0, h / 2)], 'paper')
        box(m, min(0, side * (w + 1.2)), 0, -h / 2 - 1, max(0, side * (w + 1.2)), 0.8, h / 2 + 1, 'indigo')
        if side == 1:     # text columns on the right page, read top to bottom
            for k in range(6):
                x = 3.5 + k * 4.0; yy = -4.0 * math.sin(math.pi * min(1, x / w * 1.15)) - 0.7
                m.line([(x, yy, -h / 2 + 4), (x, yy, h / 2 - 4)], (60, 46, 34), 0.9, normal=(0, -1, 0), ink=False)
        else:             # the woodblock drawing of the repeating crossbow, simplified strokes
            def pg(x, z): u = abs(x) / w; return (x, -4.0 * math.sin(math.pi * min(1, u * 1.15)) - 0.7, z)
            ink = (50, 40, 30)
            m.line([pg(-24, -6), pg(-4, -6)], ink, 1.0, (0, -1, 0), False)                 # stock
            m.line([pg(-20, -6), pg(-20, -13), pg(-8, -13), pg(-8, -6)], ink, 0.9, (0, -1, 0), False)   # magazine
            m.line([pg(-6, -14), pg(-5, -6), pg(-6, 2)], ink, 0.9, (0, -1, 0), False)      # bow
            m.line([pg(-24, -6), pg(-16, -18)], ink, 0.9, (0, -1, 0), False)               # lever
            for k in range(4):
                m.line([pg(-25 + k * 6, 8), pg(-22 + k * 6, 8)], ink, 0.8, (0, -1, 0), False)
            for k in range(3):
                m.line([pg(-26 + k * 4, 12), pg(-26 + k * 4, 19)], ink, 0.8, (0, -1, 0), False)
    for zz in (-h / 2 + 4, -h / 6, h / 6, h / 2 - 4):
        m.line([(0, -0.7, zz), (0, 1.0, zz)], (220, 210, 190), 0.7)
    m.done(); return m

def jar_mesh():
    """Small glazed jar of aconite paste (BM-P079); the Pitt Rivers bottle 1914.27.1 is the later model."""
    m = M.Mesh()
    prof = [(0.01, 0), (5.5, 0), (7.4, -3), (7.6, -7.5), (6.2, -10.5), (3.6, -12), (3.8, -13.6), (2.2, -13.6), (2.0, -12.4)]
    rings = M.lathe(m, [(r, z) for r, z in prof], 'glaze', 20, crease_rings=(len(prof) - 3,))
    m.done()
    m.V = [(x, z, y) for x, y, z in m.V]; m.done()
    return m

_C = {}
def mesh(name):
    if name not in _C:
        _C[name] = {'rifle': rifle_mesh, 'book': book_mesh, 'jar': jar_mesh}[name]()
    return _C[name]

# ---------------- outfits: new cutout parts (added to parts/body_v2.svg, never rebuilt from defaults) ----------------
def _cap(Ln, w0, w1, n=10): return C._capsule(Ln, w0, w1, n)

def new_parts():
    S = lambda cls, pts, closed=True, w=C.OUTLINE: dict(cls=cls, pts=pts, closed=closed, w=w)
    P = {}
    # Ming commoner's short jacket (duanda / duanhe, BM-P073): cross collar closing to the wearer's right ("y" seen
    # from the front), hem at mid thigh, cloth sash. Drawn unmirrored (the collar never flips).
    P['duanda'] = [
        S('cloth', [(-12, 2), (-31, 11), (-31, 30), (-26, 64), (-29, 88), (-33, 116), (0, 119), (33, 116), (29, 88), (26, 64),
                    (31, 30), (31, 11), (12, 2), (0, 8)]),
        S('cloth_sh', [(-31, 11), (-31, 30), (-26, 64), (-29, 88), (-33, 116), (-22, 118), (-18, 88), (-17, 64), (-22, 26)], w=0),
        S('cloth2', [(14, 2), (5, 2), (-24, 60), (-26, 64), (-20, 66)], w=2.0),                  # inner panel showing
        S('trim', [(12, 1), (19, 3), (-17, 63), (-25, 62)], w=2.0),                              # collar band, long stroke
        S('trim', [(-12, 1), (-19, 3), (-2, 22), (2, 15)], w=2.0),                               # short stroke
        S('trim', [(-33, 111), (0, 114), (33, 111), (33, 116), (0, 119), (-33, 116)], w=0),
        S('fold', [(-12, 92), (-15, 113)], False, 1.8), S('fold', [(8, 92), (10, 114)], False, 1.8),
        S('fold', [(-6, 71), (-4, 84)], False, 1.6),
        S('sash', [(-27, 60), (27, 60), (27, 70), (-27, 70)], w=2.2),
        S('sash', [(12, 66), (17, 66), (19, 92), (13, 93)], w=2.0), S('sash', [(17, 66), (22, 66), (26, 88), (21, 90)], w=2.0)]
    # Ming robe (daopao) for the scholar, BM-P074: cross collar with a white inner collar, wide cut. House rule: it stops
    # above the knee (the real robe reached the ankle); he is only framed waist up.
    P['daopao'] = [
        S('cloth', [(-12, 2), (-33, 11), (-34, 34), (-30, 66), (-33, 92), (-37, 120), (0, 123), (37, 120), (33, 92), (30, 66),
                    (34, 34), (33, 11), (12, 2), (0, 8)]),
        S('cloth_sh', [(-33, 11), (-34, 34), (-30, 66), (-33, 92), (-37, 120), (-25, 122), (-20, 90), (-19, 64), (-24, 26)], w=0),
        S('trim', [(14, 1), (22, 3), (-20, 66), (-28, 64)], w=2.0),
        S('linen', [(13, 0), (16, 1), (-6, 30), (-9, 28)], w=1.4),
        S('trim', [(-12, 1), (-20, 3), (-3, 24), (2, 16)], w=2.0),
        S('fold', [(-14, 94), (-18, 118)], False, 1.8), S('fold', [(10, 94), (13, 118)], False, 1.8),
        S('sash', [(-30, 62), (30, 62), (30, 67), (-30, 67)], w=2.0)]
    # woman's jacket (ao) over a pleated skirt (BM-P075); skirt stops at the knee by house rule (real: ankle); framed
    # waist up only
    P['ao_f'] = [
        S('skirt', [(-26, 60), (26, 60), (34, 120), (-34, 120)]),
        S('skirt_sh', [(-26, 60), (-14, 60), (-18, 120), (-34, 120)], w=0),
        S('fold', [(-6, 78), (-8, 118)], False, 1.6), S('fold', [(6, 78), (8, 118)], False, 1.6), S('fold', [(18, 80), (23, 118)], False, 1.6),
        S('cloth', [(-11, 2), (-30, 11), (-30, 30), (-27, 60), (-30, 84), (0, 87), (30, 84), (27, 60), (30, 30), (30, 11), (11, 2), (0, 7)]),
        S('cloth_sh', [(-30, 11), (-30, 30), (-27, 60), (-30, 84), (-20, 86), (-17, 60), (-21, 26)], w=0),
        S('linen', [(12, 1), (19, 3), (-16, 56), (-23, 54)], w=2.0),
        S('linen', [(-11, 1), (-18, 3), (-2, 22), (2, 15)], w=2.0),
        S('trim', [(-30, 80), (0, 83), (30, 80), (30, 84), (0, 87), (-30, 84)], w=0)]
    # long sleeves: upper arm and forearm pieces (narrow cuff, or wide hanging cuff for the robe)
    P['sleeve_ua'] = [S('cloth', [(-11, -5), (11, -5), (11.5, 41), (-11.5, 41)]), S('cloth_sh', [(-11, -5), (-4, -5), (-4.5, 41), (-11.5, 41)], w=0)]
    P['sleeve_fa'] = [S('cloth', [(-10.5, -4), (10.5, -4), (9.5, 31), (-9.5, 31)]), S('cloth_sh', [(-10.5, -4), (-4, -4), (-3.5, 31), (-9.5, 31)], w=0),
                      S('trim', [(-9.6, 27), (9.6, 27), (9.5, 31), (-9.5, 31)], w=0)]
    P['sleeve_fa_w'] = [S('cloth', [(-11, -4), (11, -4), (17, 26), (13, 34), (-13, 34), (-17, 26)]),
                        S('cloth_sh', [(-11, -4), (-4, -4), (-5, 34), (-13, 34), (-17, 26)], w=0),
                        S('linen', [(-14, 30), (14, 30), (13, 34), (-13, 34)], w=1.4)]
    # loose trousers to the ankle and black cloth shoes
    P['trouser_th'] = [S('pants', _cap(37, 24, 21)), S('pants_sh', C._strip(37, 24, 21), w=0)]
    P['trouser_sh'] = [S('pants', [(-11, -4), (11, -4), (9.5, 30), (8.5, 34), (-8.5, 34), (-9.5, 30)]),
                       S('pants_sh', [(-11, -4), (-4, -4), (-3.5, 34), (-8.5, 34), (-9.5, 30)], w=0),
                       S('wrap', [(-9.8, 22), (9.8, 22), (9.2, 32), (-9.2, 32)], w=1.6)]
    P['cloth_shoe'] = [S('shoe', C._ell(4.5, 5, 12.5, 6, 24)), S('trim', [(-7, 2), (14, 2), (14, 3.4), (-7, 3.4)], w=0)]
    # wangjin: black horsehair net round the head, hair gathered in a topknot (BM-P076). Pivot at the head centre.
    hb = [(-47, -12), (-45, -30), (-34, -45), (-14, -53), (14, -53), (34, -45), (45, -30), (47, -12), (43, -16), (39, -30),
          (22, -38), (-22, -38), (-39, -30), (-43, -16)]
    P['wangjin'] = [S('hair', hb), S('hat', C._ell(0, -60, 13, 11, 20), w=2.6),
                    S('hat', [(-47, -18), (-43, -31), (-20, -38), (20, -38), (43, -31), (47, -18), (41, -22), (20, -29), (-20, -29), (-41, -22)], w=2.4)] + \
                   [S('netline', [(x, -36), (x + 6, -53)], False, 1.0) for x in (-30, -18, -6, 6, 18)] + \
                   [S('netline', [(-10, -66), (10, -55)], False, 1.0), S('netline', [(-10, -55), (10, -66)], False, 1.0)]
    # scholar's square cap (sifang pingding jin), black gauze, flat top wider than the base
    P['scholar_cap'] = [S('hat', [(-40, -26), (-36, -38), (-44, -98), (44, -98), (36, -38), (40, -26)]),
                        S('hat_sh', [(-40, -26), (-36, -38), (-44, -98), (-30, -98), (-24, -38), (-26, -26)], w=0),
                        S('netline', [(-38, -64), (38, -64)], False, 1.2)]
    # woman's hair: smooth over the crown, high bun with a pin (BM-P075)
    P['bun_f'] = [S('hair', [(-48, -6), (-46, -30), (-34, -47), (-14, -53), (14, -53), (34, -47), (46, -30), (48, -6), (42, -12),
                             (36, -30), (16, -38), (0, -34), (-16, -38), (-36, -30), (-42, -12)]),
                  S('hair', C._ell(0, -66, 20, 15, 24), w=2.8), S('hair_sh', C._ell(-6, -64, 12, 11, 16), w=0),
                  S('metal', [(-30, -72), (28, -64), (28.5, -61), (-30, -69)], w=1.6), S('metal', C._ell(30, -63, 3.2, 3.2, 10), w=1.4)]
    # working woman's head cloth: dark cotton wrapped over the hair, knot at the back of the crown (BM-P075)
    P['kerchief_f'] = [S('wrapc', [(-48, -4), (-47, -30), (-36, -48), (-14, -56), (14, -56), (36, -48), (47, -30), (48, -4), (42, -10),
                                   (38, -28), (16, -36), (-16, -36), (-38, -28), (-42, -10)]),
                       S('wrapc_sh', [(-48, -4), (-47, -30), (-36, -48), (-22, -53), (-30, -30), (-42, -10)], w=0),
                       S('wrapc', [(22, -54), (36, -66), (44, -60), (34, -48)], w=2.4),
                       S('fold', [(-30, -44), (10, -50)], False, 1.6), S('fold', [(-34, -36), (20, -44)], False, 1.6)]
    return P

def install_parts():
    """Append missing E025 parts to parts/body_v2.svg (keeps any Inkscape edits to existing parts)."""
    have = C.parts()
    P = {k: v for k, v in new_parts().items() if k not in have}
    if not P: return []
    src = open(C.PARTS_SVG).read().rstrip()
    assert src.endswith('</svg>')
    out = []; base_y = 2600
    for i, (name, subs) in enumerate(P.items()):
        gx = 85 + (i % 4) * 170; gy = base_y + (i // 4) * 230 + (150 if name in ('wangjin', 'scholar_cap', 'bun_f', 'kerchief_f') else 60)
        out.append(f'<g id="{name}" transform="translate({gx:.1f},{gy:.1f})">')
        for s in subs:
            d = 'M ' + ' L '.join(f'{x:.2f},{y:.2f}' for x, y in s['pts']) + (' Z' if s['closed'] else '')
            base = s['cls'].replace('_sh', '')
            col = PART_COL.get(base, (120, 120, 120))
            if s['cls'].endswith('_sh'): col = shade(col, 0.16)
            if s['cls'] in ('line', 'fold', 'netline'):
                stc = INK if s['cls'] == 'line' else ((40, 40, 44) if s['cls'] == 'netline' else shade(PART_COL['cloth'], .35))
                st = f'fill="none" stroke="{C._hex(stc)}" stroke-width="{s["w"]}"'
            else:
                st = f'fill="{C._hex(col)}"' + (f' stroke="{C._hex(INK)}" stroke-width="{s["w"]}"' if s['w'] else '')
            out.append(f'  <path class="{s["cls"]}" d="{d}" {st} stroke-linejoin="round"/>')
        out.append('  <circle class="pivot" cx="0" cy="0" r="2.5" fill="#d02020"/>')
        out.append(f'  <text class="label" x="0" y="{-30 if name not in ("wangjin", "scholar_cap", "bun_f") else 30}" font-size="11" text-anchor="middle" fill="#786955">{name}</text>')
        out.append('</g>')
    # grow the canvas so the new groups are visible in Inkscape
    import re as _re
    src = _re.sub(r'height="(\d+)"', lambda mm: f'height="{max(int(mm.group(1)), base_y + 3 * 230)}"', src, count=1)
    src = _re.sub(r'viewBox="0 0 (\d+) (\d+)"', lambda mm: f'viewBox="0 0 {mm.group(1)} {max(int(mm.group(2)), base_y + 3 * 230)}"', src, count=1)
    open(C.PARTS_SVG, 'w').write(src[:-6] + '\n'.join(out) + '\n</svg>\n')
    return list(P)

PART_COL = dict(C.DEFAULT_COL, wrapc=(58, 70, 92), cloth2=(200, 190, 168), sash=(120, 64, 44), pants=(214, 204, 182), wrap=(150, 138, 116),
                shoe=(40, 36, 34), hat=(30, 30, 34), skirt=(130, 48, 52), netline=(40, 40, 44))

# draw_part treats 'netline' as a filled shape unless it is open; open subpaths with no fill draw as strokes in their
# stroke colour, which is what the reader gives them.

OUT2 = {
    # E025, Ming China (16th to early 17th c.). Every figure a different look.
    'zn_keeper': dict(skin=SKIN, cloth=(70, 86, 112), cloth2=(206, 198, 176), trim=(232, 226, 210), sash=(132, 70, 46),
                      pants=(218, 208, 186), wrap=(150, 140, 118), shoe=(40, 36, 34), hair=(30, 26, 24), hat=(26, 26, 30),
                      top='duanda', sleeves='narrow', head='wangjin', mark='curl', beard=None),
    'zn_scholar': dict(skin=(236, 214, 182), cloth=(188, 198, 204), trim=(40, 44, 54), linen=(246, 244, 236), sash=(60, 64, 80),
                       pants=(206, 200, 186), shoe=(36, 32, 30), hair=(26, 24, 24), hat=(24, 24, 28), top='daopao', sleeves='wide',
                       head='scholar_cap', beard=(34, 30, 28), beard_style='goatee'),
    'zn_palace': dict(skin=(244, 224, 200), cloth=(120, 150, 128), linen=(246, 242, 232), trim=(84, 104, 88), skirt=(128, 52, 60),
                      pants=(214, 204, 186), shoe=(120, 40, 44), hair=(24, 20, 20), metal=(214, 176, 80), top='ao_f', sleeves='narrow',
                      head='bun_f', beard=None),
    'zn_wife': dict(skin=(214, 176, 138), cloth=(150, 104, 70), linen=(232, 222, 198), trim=(104, 70, 46), skirt=(76, 86, 98),
                    pants=(200, 188, 166), shoe=(44, 40, 36), hair=(36, 30, 26), wrapc=(58, 70, 92), top='ao_f', sleeves='narrow',
                    head='kerchief_f', beard=None),
}
C.OUT2.update(OUT2)

def _arm(pn, J, side, O, f, hand='hand'):
    sh_, el_, ha_ = J['sh' + side], J['el' + side], J['ha' + side]
    C.draw_part(pn, 'upper_arm', sh_, el_, f, O)
    C.draw_part(pn, 'forearm', el_, ha_, f, O)
    C.draw_part(pn, 'sleeve_ua', sh_, el_, f, O)
    C.draw_part(pn, 'sleeve_fa_w' if O.get('sleeves') == 'wide' else 'sleeve_fa', el_, ha_, f, O)
    if hand: C.draw_part(pn, hand, ha_, (ha_[0] + (ha_[0] - el_[0]), ha_[1] + (ha_[1] - el_[1])), f, O)

def _leg(pn, J, side, O, f):
    hip = (J['pelvis'][0] + (f if side == 'F' else -f) * R.HIP, J['pelvis'][1])
    C.draw_part(pn, 'thigh', hip, J['knee' + side], f, O)
    C.draw_part(pn, 'shin', J['knee' + side], J['foot' + side], f, O)
    C.draw_part(pn, 'trouser_th', hip, J['knee' + side], f, O)
    C.draw_part(pn, 'trouser_sh', J['knee' + side], J['foot' + side], f, O)
    C.draw_part(pn, 'cloth_shoe', J['foot' + side], None, f, O)

def ming(pn, x, y, k, f=1, p='idle', out='zn_keeper', expr='neutral', look=(0.7, 0), blink=0.0, t=0.0, shadow=True,
         xbow=None, hands_in=None, held_fn=None, head_extra=None):
    """Ming figure on the cutout rig v2. xbow: dict(u, caught, groove, nmag, cut, poison, fly, draw) carried at the
    waist pointing toward f (use f = 1: fires screen right, butt at the anatomical RIGHT hip). The back arm (anatomical
    right) holds the curved butt grip, the front arm (anatomical left) pumps the lever (CARRY line BM-P071). xbow['draw'](pn, m, origin_local, yaw) paints the mesh (FLAT or world camera)."""
    O = C.OUT2[out]
    if isinstance(p, str): p = R.POSES[p]
    p = dict(p); p['torso'] = p.get('torso', 0) + 1.0 * math.sin(t * 2.3 + x * 0.011)
    sW = 'F' if True else 'B'          # front arm (toward f) = screen side of f
    sL = 'B'
    J0 = R.joints(p, f)
    hands = {}; xm = None
    if xbow is not None:
        xm = zhugenu_mesh(xbow.get('u', 1.0), xbow.get('caught', True), xbow.get('groove', False), xbow.get('nmag', 9),
                          xbow.get('cut', False), xbow.get('poison', False), xbow.get('fly'), xbow.get('stack_dy', 0.0))
        yaw = xbow.get('yaw', YAW); s_ = xbow.get('scale', 1.0)
        R3 = xrot(f, yaw, xbow.get('pitch', PITCH), xbow.get('tilt', 0.0))
        pr = lambda P3: R3 @ np.array(P3, float) * s_
        # object origin placed so the butt sits at the back hip, at belly height
        b = pr(xm.hooks['butt'])
        ox = -f * 16 - b[0]; oy = J0['pelvis'][1] - 12 + xbow.get('dy', 0) - b[1]
        to_loc = lambda P3: (ox + pr(P3)[0], oy + pr(P3)[1])
        g = to_loc(xm.hooks['grip']); hd = to_loc(xm.hooks['handle'])
        hands['B'] = (g[0], g[1])          # back arm (butt side) on the curved butt grip
        hands['F'] = (hd[0], hd[1])        # front arm pumps the lever
        xbow['_origin'] = (ox, oy); xbow['_R'] = R3; xbow['_mesh'] = xm; xbow['_loc'] = to_loc
    if hands_in: hands.update(hands_in)
    J = R.joints(p, f, hands=hands or None)
    pn.push(x, y, k)
    if shadow: pn.ell(f * 6, 3, 48, 9, fill=(20, 14, 10, 70))
    _leg(pn, J, 'B', O, f); _leg(pn, J, 'F', O, f)
    nk, pe = J['neck'], J['pelvis']
    C.draw_part(pn, 'torso', nk, pe, f, O)
    C.draw_part(pn, O['top'], nk, pe, 1, O)       # unmirrored: the collar always closes to the wearer's right
    if xbow is not None or held_fn is not None:
        for sd in ('B', 'F'): _arm(pn, J, sd, O, f, hand=None)
        if xbow is not None: xbow['draw'](pn, xm, xbow['_origin'], xbow['_R'], xbow.get('scale', 1.0))
        if held_fn is not None: held_fn(pn, J)
        for sd in ('B', 'F'):
            el, ha = J['el' + sd], J['ha' + sd]
            C.draw_part(pn, 'fist', ha, (ha[0] + (ha[0] - el[0]) * .5, ha[1] + (ha[1] - el[1]) * .5 + 6), f, O)
    else:
        for sd in ('B', 'F'): _arm(pn, J, sd, O, f, hand='hand')
    hx, hy = J['head']; r = L_HEAD
    pn.circ(hx, hy, r, fill=O['skin'], outline=INK, width=3.4)
    pn.push(hx, hy, r / 36)
    R.FACE_SKIN = O.get('skin')
    F2.face2(pn, f, expr, look, blink, 36, O.get('beard'), O.get('beard_style'), t, None, O.get('hair'))
    pn.pop()
    tilt = math.radians(p.get('torso', 0) + p.get('head', 0)) * f
    C.draw_part(pn, O['head'], (hx, hy), None, 1, O, ang=-tilt)
    if O.get('mark') == 'curl':        # wangjin is open faced: the curl shows over the band
        pn.push(hx, hy, r / 36); F2.forehead_curl(pn, f, O.get('hair') or (30, 26, 24)); pn.pop()
    if head_extra: head_extra(pn, hx, hy, r)
    pn.pop()
    W_ = lambda pt: (x + pt[0] * k, y + pt[1] * k)
    return dict(J=J, W=W_, xbow=xbow)

L_HEAD = R.L['head']

# ---------------- mesh painting helpers ----------------
YAW = 0.62; PITCH = -0.42
def xrot(f, yaw=YAW, pitch=PITCH, tilt=0.0):
    """Crossbow orientation in a front on figure: points toward f, turned yaw toward the camera, rolled so the
    magazine top and the bow read from slightly above."""
    return M.rot((math.pi + yaw) if f == -1 else -yaw, pitch, -tilt)

def flat_draw(x, y, k, cam):
    """xbow['draw'] for parchment or sheet scenes: figure local (lx, ly) -> world (x + lx k, y + ly k, z)."""
    def draw(pn, m, origin, R3, s_):
        ox, oy = origin
        M.draw_mesh(pn, cam, m, (x + ox * k, y + oy * k, -10 * k), R3, scale=k * s_)
    return draw
