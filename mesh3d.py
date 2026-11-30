"""3D props for the 2.5D world: small polygon meshes drawn in the house style (flat tones, ink outlines).

A Mesh holds vertices (object space, rig units, Y down), faces (vertex index lists, each with a material) and
optional 3D polylines (cords, strings). draw_mesh projects it through a world25.Cam3 and paints it into a Pen:
faces sorted far to near, back faces culled unless the material is two sided, three tone toon shading with the
light from screen right, ink lines on silhouette, boundary and marked crease edges only (so the outline is the
same weight as the cutout rig's and never draws through nearer faces).

Every detail is geometry, so it is visible from any angle and at any distance: nothing switches on with size.
"""
import math
import numpy as np
from lib import *
from detail import shade, light

LIGHT = np.array([0.55, -0.55, -0.62]); LIGHT = LIGHT / np.linalg.norm(LIGHT)   # toward the light, camera space

MAT = {
    'bronze': dict(col=(196, 150, 72)), 'bronze_d': dict(col=(160, 116, 52)),
    'wood': dict(col=(150, 108, 66)), 'wood_l': dict(col=(186, 146, 96)), 'leather': dict(col=(112, 76, 46), two=True),
    'iron': dict(col=(112, 116, 124)), 'shaft': dict(col=(178, 140, 92)), 'stone': dict(col=(150, 146, 136)),
    'bronze2': dict(col=(196, 150, 72), two=True),
}

class Mesh:
    def __init__(s):
        s.V = []; s.F = []; s.L = []; s.creases = set(); s.dots = []
    def v(s, x, y, z): s.V.append((x, y, z)); return len(s.V) - 1
    def face(s, idx, mat, crease=()):
        s.F.append((tuple(idx), mat))
        for a, b in crease: s.creases.add((min(a, b), max(a, b)))
    def line(s, pts, col, w, normal=None, ink=True):
        """A cord or string (ink=True gives it an ink outline; False for surface marks such as fibres or text).
        With normal, it is drawn only when that side faces the camera."""
        s.L.append((np.array(pts, float), col, w, None if normal is None else np.array(normal, float), ink))
    def dot(s, p, r, mat, normal): s.dots.append((np.array(p, float), r, mat, np.array(normal, float)))
    def done(s):
        s.Vn = np.array(s.V, float)
        # edge -> faces map for silhouettes
        s.E = {}
        for fi, (idx, _) in enumerate(s.F):
            for i in range(len(idx)):
                a, b = idx[i], idx[(i + 1) % len(idx)]
                s.E.setdefault((min(a, b), max(a, b)), []).append(fi)
        return s

def rot(yaw=0.0, pitch=0.0, roll=0.0):
    """Object to world rotation: roll about Z, then pitch about X, then yaw about Y (radians)."""
    cz, sz = math.cos(roll), math.sin(roll); cx, sx = math.cos(pitch), math.sin(pitch); cy, sy = math.cos(yaw), math.sin(yaw)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    return Ry @ Rx @ Rz

def _to_cam(cam, P):
    dx = P[:, 0] - cam.x; dz = P[:, 2] - cam.z; co, si = math.cos(cam.yaw), math.sin(cam.yaw)
    return np.stack([dx * co + dz * si, P[:, 1] - cam.y, -dx * si + dz * co], 1)

def _tone(col, d):
    """Soft two sided toon ramp: lit edge toward the light, base in the middle, one shadow tone away from it."""
    d = max(-1.0, min(1.0, d))
    return light(col, 0.24 * (d - 0.35) / 0.65) if d > 0.35 else shade(col, 0.24 * (0.35 - d) / 1.35)

def draw_mesh(pn, cam, m, pos, R=None, scale=1.0, outline=3.0, overrides=None):
    """Draw mesh m at world position pos with rotation R into pen pn (screen design units, camera ignored)."""
    R = np.eye(3) if R is None else R
    Pw = (m.Vn * scale) @ R.T + np.asarray(pos, float)
    Pc = _to_cam(cam, Pw)
    if (Pc[:, 2] < 5).any(): return
    k = cam.F / Pc[:, 2]
    S = np.stack([cam.cx + Pc[:, 0] * k, cam.hy + Pc[:, 1] * k], 1)
    old = pn.T; pn.T = (1.0, 0.0, 0.0)
    # face normals and visibility in camera space
    info = []
    for fi, (idx, mat) in enumerate(m.F):
        p = Pc[list(idx)]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        if len(idx) > 3: n = n + np.cross(p[2] - p[0], p[3] - p[0])
        nn = np.linalg.norm(n)
        n = n / nn if nn > 1e-9 else n
        front = float(np.dot(n, -p.mean(0))) > 0
        info.append((n, front, float(p[:, 2].mean())))
    vis = [fi for fi, (idx, mat) in enumerate(m.F) if info[fi][1] or MAT[(overrides or {}).get(mat, mat)].get('two')]
    vis.sort(key=lambda fi: -info[fi][2])
    ow = outline * float(k.mean())
    for fi in vis:
        idx, mat = m.F[fi]; mat = (overrides or {}).get(mat, mat)
        n, front, _ = info[fi]
        if not front: n = -n
        col = _tone(MAT[mat]['col'], float(np.dot(n, LIGHT)))
        pts = [tuple(S[i]) for i in idx]
        pn.poly(pts, fill=col)
        for i in range(len(idx)):
            a, b = idx[i], idx[(i + 1) % len(idx)]; key = (min(a, b), max(a, b))
            fs = m.E[key]
            draw = len(fs) == 1 or key in m.creases or any(info[o][1] != info[fi][1] for o in fs if o != fi)
            if draw:
                pn.line([tuple(S[a]), tuple(S[b])], INK, max(0.8, ow * 0.85), caps=True)
    for p, r, mat, nrm in m.dots:     # rivets and studs: drawn when their face points at the camera
        pw = (p * scale) @ R.T + pos; nw = nrm @ R.T
        pc = _to_cam(cam, pw[None])[0]; nc = _to_cam(cam, (pw + nw)[None])[0] - pc
        if np.dot(nc, -pc) <= 0 or pc[2] < 5: continue
        kk = cam.F / pc[2]
        pn.circ(cam.cx + pc[0] * kk, cam.hy + pc[1] * kk, max(0.8, r * kk * scale), fill=light(MAT[mat]['col'], 0.3), outline=INK, width=max(0.4, 0.5 * kk))
    for pts, col, w, nrm, ink in m.L:     # cords and strings
        pw = (pts * scale) @ R.T + pos; pc = _to_cam(cam, pw)
        if nrm is not None:
            c0 = pc.mean(0); nc = _to_cam(cam, (pw.mean(0) + nrm @ R.T)[None])[0] - c0
            if np.dot(nc, -c0) <= 0: continue
        if (pc[:, 2] < 5).any(): continue
        kk = cam.F / pc[:, 2]
        sp = [(cam.cx + x * q, cam.hy + y * q) for (x, y, _), q in zip(pc, kk)]
        if ink: pn.line(sp, INK, (w + 1.6) * float(kk.mean()) * scale)
        pn.line(sp, col, w * float(kk.mean()) * scale)
    pn.T = old

# ---------------- builders ----------------
def lathe(m, prof, mat, seg=40, flip=False, crease_rings=()):
    """Revolve a profile of (r, z) points about the Z axis. Returns the ring index lists."""
    rings = []
    for (r, z) in prof:
        if r < 1e-6: rings.append([m.v(0, 0, z)] * seg); continue
        rings.append([m.v(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)])
    for j in range(len(rings) - 1):
        A, B = rings[j], rings[j + 1]
        for i in range(seg):
            i2 = (i + 1) % seg
            q = [A[i], A[i2], B[i2], B[i]] if not flip else [A[i], B[i], B[i2], A[i2]]
            q2 = []
            for x in q:
                if x not in q2: q2.append(x)
            if len(q2) >= 3:
                cr = []
                if j in crease_rings: cr.append((A[i], A[i2]))
                if j + 1 in crease_rings: cr.append((B[i], B[i2]))
                m.face(q2, mat, cr)
    return rings

def aspis_mesh(r=64.0, depth=17.0, rim=8.0, seg=44, only_porpax=False):
    """Hoplite aspis (BM-P005): bronze faced dished bowl, flat offset rim (antyx), wooden interior, bronze porpax band
    at the centre and an antilabe cord near the rim. Object space: front faces -Z, centre at the origin,
    +X toward the antilabe side. About 0.85 m across at r 64."""
    m = Mesh(); rb = r - rim
    if only_porpax:     # just the band, to redraw over a forearm passing through it
        zc = -depth + 3; w = 6.0; n = 9; top = []; bot = []
        for i in range(n + 1):
            u = i / n; y = -15 + 30 * u; z = zc + 1 + 9 * math.sin(math.pi * u)
            top.append(m.v(-w, y, z)); bot.append(m.v(w, y, z))
        for i in range(n): m.face([top[i], top[i + 1], bot[i + 1], bot[i]], 'bronze2')
        return m.done()
    front = [(0, -depth), (rb * .3, -depth * .93), (rb * .6, -depth * .7), (rb * .85, -depth * .35), (rb, -1.0), (rb + .01, 0.0), (r, 0.0)]
    lathe(m, front, 'bronze', seg, crease_rings=(4,))
    # rim edge and back of the rim
    lathe(m, [(r, 0.0), (r, 2.2), (rb, 2.2)], 'bronze_d', seg, crease_rings=(0,))
    # interior (wood), facing +Z
    inner = [(rb, 2.2), (rb * .85, -depth * .35 + 2.6), (rb * .6, -depth * .7 + 2.8), (rb * .3, -depth * .93 + 3), (0, -depth + 3)]
    lathe(m, inner, 'wood', seg, crease_rings=(0,))
    # rivets round the rim front
    for i in range(18):
        a = 2 * math.pi * i / 18
        m.dot((math.cos(a) * (r - rim / 2), math.sin(a) * (r - rim / 2), -0.3), 1.3, 'bronze', (0, 0, -1))
    # porpax: bronze band at the centre, spanning across the forearm (along Y) so the arm passes under it along +X
    # toward the antilabe
    zc = -depth + 3; w = 6.0; n = 9
    top = []; bot = []
    for i in range(n + 1):
        u = i / n; y = -15 + 30 * u; z = zc + 1 + 9 * math.sin(math.pi * u)
        top.append(m.v(-w, y, z)); bot.append(m.v(w, y, z))
    for i in range(n): m.face([top[i], top[i + 1], bot[i + 1], bot[i]], 'bronze2')
    for y in (-15, 15): m.dot((0, y, zc + 1.2), 1.6, 'bronze', (0, 0, 1))
    # antilabe: cord grip near the rim, fixed at two rings
    xa = rb * .86; za = -depth * .3 + 3
    m.line([(xa, -13, za), (xa + 1, -9, za + 4.5), (xa + 1.5, 0, za + 6), (xa + 1, 9, za + 4.5), (xa, 13, za)], (196, 168, 112), 2.4, normal=(0, 0, 1))
    for y in (-13, 13): m.dot((xa, y, za), 1.8, 'bronze', (0, 0, 1))
    return m.done()

def _loft(m, sections, mat, close_ends=True, crease_ends=True):
    """Join cross sections (lists of 3D points, same count) into a closed tube."""
    rings = [[m.v(*p) for p in sec] for sec in sections]
    n = len(sections[0])
    for j in range(len(rings) - 1):
        for i in range(n):
            i2 = (i + 1) % n
            m.face([rings[j][i], rings[j][i2], rings[j + 1][i2], rings[j + 1][i]], mat)
    if close_ends:
        m.face(rings[0][::-1], mat); m.face(rings[-1], mat)
    return rings

def dory_mesh(L=370.0, grip=110.0):
    """Dory (BM-P006): ash shaft, iron leaf head with socket, bronze sauroter. Object space along +X, origin at the
    grip, tip at +X (L - grip), butt at -grip. About 2.4 m long at L 370."""
    m = Mesh(); r = 2.0; n = 8
    x0, x1 = -grip + 34, L - grip - 46        # shaft between the sauroter and the head socket
    def ring(x, rr, sx=1.0, sy=1.0):
        return [(x, rr * sy * math.sin(2 * math.pi * i / n), rr * sx * math.cos(2 * math.pi * i / n)) for i in range(n)]
    _loft(m, [ring(x0, r), ring(x1, r)], 'shaft')
    # socket and leaf blade (lozenge section: wide in Y, thin in Z), iron
    hs = x1
    secs = [ring(hs, r + .6), ring(hs + 12, r + .3)]
    for t, w in ((0.0, 2.6), (0.25, 6.5), (0.55, 6.0), (0.85, 2.6), (1.0, 0.25)):
        x = hs + 12 + 34 * t; th = max(0.25, 1.6 * (1 - t) + .3)
        secs.append([(x, w * math.sin(2 * math.pi * i / n), th * math.cos(2 * math.pi * i / n)) for i in range(n)])
    _loft(m, secs, 'iron')
    # sauroter: four sided bronze spike at the butt
    b0 = x0; secs = []
    for t, w in ((0.0, 2.8), (0.2, 3.2), (0.3, 2.6), (1.0, 0.3)):
        x = b0 - 34 * t
        secs.append([(x, w, 0), (x, 0, w), (x, -w, 0), (x, 0, -w)])
    rings = [[m.v(*p) for p in sec] for sec in secs]
    for j in range(len(rings) - 1):
        for i in range(4):
            i2 = (i + 1) % 4
            m.face([rings[j][i2], rings[j][i], rings[j + 1][i], rings[j + 1][i2]], 'bronze')
    m.face(rings[0], 'bronze'); m.face(rings[-1][::-1], 'bronze')
    return m.done()

_CACHE = {}
def get(name):
    if name not in _CACHE:
        _CACHE[name] = {'aspis': aspis_mesh, 'dory': dory_mesh, 'porpax': lambda: aspis_mesh(only_porpax=True)}[name]()
    return _CACHE[name]

def dory_for(back):
    """Dory mesh with its grip `back` units from the butt end (cached per grip)."""
    key = ('dory', int(round(back)))
    if key not in _CACHE: _CACHE[key] = dory_mesh(grip=float(back))
    return _CACHE[key]

def pilos_mesh(r=48.0, h=66.0, seg=36):
    """Bronze pilos helmet (BM-P006): conical skull with a brim rib, open underneath. Object space: apex up (-Y),
    rim at Y 0, centred on the axis. Lathe about Y, built by revolving in XZ."""
    m = Mesh()
    prof = [(r + 3, 0.0), (r + 3, -5.0), (r, -6.0), (r * .82, -h * .42), (r * .5, -h * .78), (r * .18, -h * .97), (0.0, -h)]
    rings = []
    for (rr, y) in prof:
        rings.append([m.v(rr * math.cos(2 * math.pi * i / seg), y, rr * math.sin(2 * math.pi * i / seg)) for i in range(seg)] if rr > 0
                     else [m.v(0, y, 0)] * seg)
    for j in range(len(rings) - 1):
        A, B = rings[j], rings[j + 1]
        for i in range(seg):
            i2 = (i + 1) % seg
            q = [A[i], A[i2], B[i2], B[i]]; q2 = []
            for x in q:
                if x not in q2: q2.append(x)
            m.face(q2, 'bronze', [(A[i], A[i2])] if j in (1, 2) else [])
    # inside of the bowl (dark), two sided, slightly smaller
    inner = [m.v((r - 2) * math.cos(2 * math.pi * i / seg), 0.0, (r - 2) * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    top = m.v(0, -h + 6, 0)
    for i in range(seg):
        m.face([inner[(i + 1) % seg], inner[i], top], 'liner')
    m.dot((0, -h - 1, 0), 2.2, 'bronze', (0, -1, 0))
    return m.done()

def papyrus_mesh(w=70.0, h=52.0, r=6.0, seg=14):
    """Greek papyrus book roll held open (BM-P070): two rolled ends joined by the open sheet, text in columns.
    Object space: sheet faces -Z, rolls vertical at X = -w/2 and +w/2, centre at the origin."""
    m = Mesh()
    for sx in (-1, 1):
        cx = sx * w / 2
        top = [m.v(cx + r * math.cos(2 * math.pi * i / seg), -h / 2, r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
        bot = [m.v(cx + r * math.cos(2 * math.pi * i / seg), h / 2, r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
        for i in range(seg):
            i2 = (i + 1) % seg
            m.face([top[i], top[i2], bot[i2], bot[i]], 'papyrus')
        m.face(top[::-1], 'papyrus_d'); m.face(bot, 'papyrus_d')
    # open sheet, gently curved toward the reader
    n = 10; T = []; B = []
    for i in range(n + 1):
        u = i / n; x = -w / 2 + w * u; z = -r * 0.9 - 4 * math.sin(math.pi * u)
        T.append(m.v(x, -h / 2 + 3, z)); B.append(m.v(x, h / 2 - 3, z))
    for i in range(n):
        m.face([T[i], T[i + 1], B[i + 1], B[i]], 'papyrus2')
    for c in range(3):                        # three narrow text columns (strokes, not a transcription)
        x0 = -w / 2 + 12 + c * (w - 24) / 3
        for ln in range(9):
            y = -h / 2 + 9 + ln * 4.2
            u = (x0 + w / 2) / w
            z = -r * 0.9 - 4 * math.sin(math.pi * u) - 0.4
            m.line([(x0, y, z), (x0 + (w - 30) / 3 - 2 - (ln % 3) * 2, y, z)], (70, 56, 40), 0.9, normal=(0, 0, -1), ink=False)
    # outside (verso) seen by the viewer: plain papyrus with horizontal fibres and the sheet joins (kolleseis)
    def zs(xx): u = (xx + w / 2) / w; return -r * 0.9 - 4 * math.sin(math.pi * u) + 0.4
    for ln in range(7):
        y = -h / 2 + 7 + ln * 6.2
        xs = [-w / 2 + 4 + i * (w - 8) / 8 for i in range(9)]
        m.line([(xx, y + 0.6 * math.sin(xx * .3 + ln), zs(xx)) for xx in xs], (196, 176, 128), 0.7, normal=(0, 0, 1), ink=False)
    for xj in (-w / 6, w / 6):
        m.line([(xj, -h / 2 + 4, zs(xj)), (xj, h / 2 - 4, zs(xj))], (176, 154, 108), 1.1, normal=(0, 0, 1), ink=False)
    return m.done()

MAT.update({'liner': dict(col=(96, 66, 40)), 'papyrus': dict(col=(214, 196, 150)), 'papyrus_d': dict(col=(176, 156, 110)), 'papyrus2': dict(col=(228, 214, 172), two=True)})
_BUILD = {'pilos': pilos_mesh, 'papyrus': papyrus_mesh}
_get_old = get
def get(name):
    if name in _BUILD and name not in _CACHE: _CACHE[name] = _BUILD[name]()
    return _CACHE[name] if name in _CACHE else _get_old(name)

# ---------------- E026 Pyrrhic War meshes (BM-P071, P073, P075, P078; reused P001, P065) ----------------
MAT.update({'crest': dict(col=(150, 40, 36), two=True), 'horn': dict(col=(206, 194, 166)), 'horn_d': dict(col=(150, 136, 110)),
            'hide': dict(col=(150, 70, 46)), 'hide_back': dict(col=(132, 96, 62), two=True), 'wood_d': dict(col=(112, 78, 46))})

def _tube(m, path, r0, r1, mat, n=8, rings=0, ring_col=(120, 106, 84)):
    """Tapered round tube along a 3D polyline (horns, poles). rings: ridge lines drawn across it."""
    P = [np.array(p, float) for p in path]; secs = []
    for i, p in enumerate(P):
        a = P[max(0, i - 1)]; b = P[min(len(P) - 1, i + 1)]; t = b - a; t = t / (np.linalg.norm(t) or 1)
        u = np.cross(t, [0, 0, 1.0]);
        if np.linalg.norm(u) < 1e-3: u = np.cross(t, [1.0, 0, 0])
        u = u / np.linalg.norm(u); v = np.cross(t, u)
        r = lerp(r0, r1, i / (len(P) - 1))
        secs.append([tuple(p + r * (math.cos(2 * math.pi * j / n) * u + math.sin(2 * math.pi * j / n) * v)) for j in range(n)])
    _loft(m, secs, mat)
    for i in range(1, len(P) - 1, max(1, (len(P) - 2) // max(1, rings)) if rings else 999):
        m.line(secs[i] + [secs[i][0]], ring_col, 0.8, ink=False)
    return secs

def pyrrhus_helmet_mesh(seg=36, horns=True, crest=True):
    """Pyrrhus's helmet (BM-P071): rounded bronze bowl with a brow peak, open cheek pieces, a tall crest on a holder
    and a pair of goat's horns sweeping back (Plutarch, Pyrrhus 11). Reconstruction. Object space as pilos_mesh:
    rim at Y 0, crown up (-Y), front toward -Z; fits a head of radius 46."""
    m = Mesh()
    prof = [(50.5, 0.0), (50.5, -4.0), (49.0, -6.0), (47.5, -22.0), (42.0, -40.0), (31.0, -54.0), (16.0, -62.0), (0.0, -65.0)]
    rings = []
    for (rr, y) in prof:
        rings.append([m.v(rr * math.cos(2 * math.pi * i / seg), y, rr * math.sin(2 * math.pi * i / seg)) for i in range(seg)] if rr > 0
                     else [m.v(0, y, 0)] * seg)
    for j in range(len(rings) - 1):
        A, B = rings[j], rings[j + 1]
        for i in range(seg):
            i2 = (i + 1) % seg; q = [A[i], A[i2], B[i2], B[i]]; q2 = []
            for x in q:
                if x not in q2: q2.append(x)
            m.face(q2, 'bronze', [(A[i], A[i2])] if j in (1, 2) else [])
    inner = [m.v(48 * math.cos(2 * math.pi * i / seg), 0.0, 48 * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    top = m.v(0, -58, 0)
    for i in range(seg): m.face([inner[(i + 1) % seg], inner[i], top], 'liner')
    # brow peak: a short flange round the front (toward -Z)
    pk = []
    for i in range(11):
        a = math.radians(-150 + 12 * i)           # around -Z (angle -90 is straight front)
        c, s = math.cos(a), math.sin(a)
        pk.append((m.v(50.5 * c, -1.0, 50.5 * s), m.v(60 * c, 2.5, 60 * s)))
    for i in range(10): m.face([pk[i][0], pk[i + 1][0], pk[i + 1][1], pk[i][1]], 'bronze2', [(pk[i][1], pk[i + 1][1])])
    # brow band rivets
    for i in range(9):
        a = math.radians(-138 + 12 * i); m.dot((50.8 * math.cos(a), -9, 50.8 * math.sin(a)), 1.5, 'bronze', (math.cos(a), 0, math.sin(a)))
    # cheek pieces, hinged at the sides, hanging open beside the face
    for sx in (-1, 1):
        cp = [[(sx * 50.0, 0, -18), (sx * 50.5, 0, 6)], [(sx * 51.5, 18, -22), (sx * 51.0, 18, 8)], [(sx * 48.0, 36, -16), (sx * 47.0, 34, 2)]]
        ids = [[m.v(*p) for p in row] for row in cp]
        for j in range(2):
            q = [ids[j][0], ids[j][1], ids[j + 1][1], ids[j + 1][0]]
            m.face(q if sx > 0 else q[::-1], 'bronze2')
        m.dot((sx * 50.6, 3, -6), 1.6, 'bronze', (sx, 0, 0))
    if crest:
        # crest holder on the crown, then a tall horsehair crest running front to back
        for (a0, a1) in (((-5, -64, -8), (5, -74, 8)),):
            box_ = [m.v(a0[0], a0[1], a0[2]), m.v(a1[0], a0[1], a0[2]), m.v(a1[0], a1[1], a0[2]), m.v(a0[0], a1[1], a0[2]),
                    m.v(a0[0], a0[1], a1[2]), m.v(a1[0], a0[1], a1[2]), m.v(a1[0], a1[1], a1[2]), m.v(a0[0], a1[1], a1[2])]
            for q in ((0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7)):
                m.face([box_[i] for i in q], 'bronze_d')
        prof2 = [(-26, -70), (-22, -110), (-8, -138), (14, -150), (38, -140), (58, -112), (70, -78), (72, -40), (62, -44), (50, -72), (28, -74)]
        for sx in (-1, 1):
            ids = [m.v(sx * (5.5 if -y > 90 else 4.0), y, z) for z, y in prof2]
            m.face(ids if sx < 0 else ids[::-1], 'crest')
        n = len(prof2); L_ = [m.v(-5, y, z) for z, y in prof2]; R_ = [m.v(5, y, z) for z, y in prof2]
        for i in range(n):
            i2 = (i + 1) % n; m.face([L_[i], R_[i], R_[i2], L_[i2]], 'crest')
        for k_ in range(7):            # horsehair strands on both sides
            u = (k_ + 1) / 8
            z0 = lerp(-20, 60, u); y0 = -76; y1 = -112 - 36 * math.sin(math.pi * u)
            for sx in (-1, 1):
                m.line([(sx * 6, y0, z0 - 4), (sx * 6, (y0 + y1) / 2, z0), (sx * 6, y1 + 6, z0 + 6)], (110, 26, 24), 1.0, normal=(sx, 0, 0), ink=False)
    if horns:
        for sx in (-1, 1):
            path = [(sx * 40, -38, -4), (sx * 50, -58, 0), (sx * 58, -84, 10), (sx * 60, -106, 30), (sx * 55, -118, 52), (sx * 47, -120, 68)]
            _tube(m, path, 9.5, 2.0, 'horn', n=8, rings=4)
    return m.done()

def scutum_mesh(w=115.0, h=185.0, bulge=20.0, nu=12, nv=14):
    """Oval scutum (BM-P065): curved oval board covered in hide, wooden spine with a spindle boss and an iron boss
    plate, iron edging top and bottom. Object space: front faces -Z, centre at the origin, height along Y."""
    m = Mesh(); rx, ry = w / 2, h / 2
    def P(u, v):          # u, v in -1..1 inside the ellipse
        x = u * rx * math.sqrt(max(0.0, 1 - v * v)); y = v * ry
        z = -bulge * (1 - (x / rx) ** 2) * 0.9
        return x, y, z
    G = [[m.v(*P(-1 + 2 * i / nu, -1 + 2 * j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    B = [[m.v(*(lambda p: (p[0], p[1], p[2] + 3.0))(P(-1 + 2 * i / nu, -1 + 2 * j / nv))) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            q = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]; q2 = []
            for x in q:
                if x not in q2: q2.append(x)
            if len(q2) >= 3: m.face(q2[::-1], 'hide')
            q = [B[j][i], B[j][i + 1], B[j + 1][i + 1], B[j + 1][i]]; q2 = []
            for x in q:
                if x not in q2: q2.append(x)
            if len(q2) >= 3: m.face(q2, 'hide_back')
    # rim band between front and back
    for j in range(nv):
        for col in (0, nu):
            m.face([G[j][col], G[j + 1][col], B[j + 1][col], B[j][col]] if col == 0 else [G[j + 1][col], G[j][col], B[j][col], B[j + 1][col]], 'wood_d')
    # spine (vertical rib) and spindle boss
    sp = [(0, -ry * 0.92, -bulge * 0.9 - 2), (0, -ry * 0.3, -bulge * 0.9 - 3), (0, 0, -bulge * 0.9 - 9), (0, ry * 0.3, -bulge * 0.9 - 3), (0, ry * 0.92, -bulge * 0.9 - 2)]
    m.line(sp, (176, 132, 84), 5.0, normal=(0, 0, -1))
    bx = [(-16, -24), (16, -24), (16, 24), (-16, 24)]
    ids = [m.v(x, y, -bulge * 0.9 - 6) for x, y in bx]; m.face(ids[::-1], 'iron', [(ids[i], ids[(i + 1) % 4]) for i in range(4)])
    for x, y in bx: m.dot((x * 0.8, y * 0.85, -bulge * 0.9 - 6.5), 1.5, 'iron', (0, 0, -1))
    m.dot((0, 0, -bulge * 0.9 - 12), 7.0, 'iron', (0, 0, -1))
    # iron edging at top and bottom
    for sgn in (-1, 1):
        pts = []
        for i in range(9):
            u = -0.55 + 1.1 * i / 8; v = sgn * math.sqrt(max(0.0, 1 - u * u)) * 0.995
            pts.append(P(u * 0.99, v))
        m.line(pts, (112, 116, 124), 3.2, normal=(0, 0, -1))
    return m.done()

def pelta_mesh(r=50.0, depth=7.0, seg=36):
    """Macedonian style phalanx shield (BM-P002, BM-P078): shallow rimless bronze faced bowl, painted semicircles and an
    eight rayed star (simplified). Object space: front faces -Z, centre at the origin."""
    m = Mesh()
    lathe(m, [(0, -depth), (r * .4, -depth * .8), (r * .8, -depth * .35), (r, 0.0)], 'bronze', seg, crease_rings=(3,))
    lathe(m, [(r, 0.0), (r * .6, 2.0), (0, 2.0)], 'wood', seg)
    for k_ in range(7):
        a0 = 2 * math.pi * k_ / 7; cx_, cy_ = r * .74 * math.cos(a0), r * .74 * math.sin(a0)
        pts = [(cx_ + 9 * math.cos(a0 + math.pi / 2 + math.pi * i / 8), cy_ + 9 * math.sin(a0 + math.pi / 2 + math.pi * i / 8), -depth * .45) for i in range(9)]
        m.line(pts, (120, 84, 36), 1.4, normal=(0, 0, -1), ink=False)
    for k_ in range(8):
        a0 = 2 * math.pi * k_ / 8
        m.line([(0, 0, -depth - .3), (r * .36 * math.cos(a0), r * .36 * math.sin(a0), -depth * .9)], (120, 84, 36), 2.0, normal=(0, 0, -1), ink=False)
    m.dot((0, 0, -depth - .4), 3.0, 'bronze', (0, 0, -1))
    return m.done()

def spear_mesh(L=900.0, grip=280.0, head=56.0, hw=7.0, butt=34.0, r=2.4, with_head=True, with_butt=True):
    """Generic spear along +X, origin at the grip: sarissa (BM-P001, about 6 m at L 900, grip about 4 cubits from the
    butt, Polybius 18.29) or the Roman thrusting spear (BM-P073, about 2 m at L 310). Iron leaf head with socket,
    bronze butt spike."""
    m = Mesh(); n = 8
    x0, x1 = -grip + butt, L - grip - head - 12
    def ring(x, rr): return [(x, rr * math.sin(2 * math.pi * i / n), rr * math.cos(2 * math.pi * i / n)) for i in range(n)]
    if not with_head: x1 = L - grip
    if not with_butt: x0 = -grip
    _loft(m, [ring(x0, r), ring(x1, r * 0.9)], 'shaft')
    if not with_head and not with_butt: return m.done()
    secs = [ring(x1, r + .6), ring(x1 + 12, r + .3)]
    for t, w in ((0.0, 2.6), (0.22, hw), (0.55, hw * .9), (0.85, 2.6), (1.0, 0.25)):
        x = x1 + 12 + head * t; th = max(0.25, 1.6 * (1 - t) + .3)
        secs.append([(x, w * math.sin(2 * math.pi * i / n), th * math.cos(2 * math.pi * i / n)) for i in range(n)])
    if with_head: _loft(m, secs, 'iron')
    if not with_butt: return m.done()
    secs = []
    for t, w in ((0.0, 3.0), (0.2, 3.4), (0.3, 2.8), (1.0, 0.3)):
        x = x0 - butt * t; secs.append([(x, w, 0), (x, 0, w), (x, -w, 0), (x, 0, -w)])
    rr = [[m.v(*p) for p in s] for s in secs]
    for j in range(len(rr) - 1):
        for i in range(4):
            i2 = (i + 1) % 4; m.face([rr[j][i2], rr[j][i], rr[j + 1][i], rr[j + 1][i2]], 'bronze')
    m.face(rr[0], 'bronze'); m.face(rr[-1][::-1], 'bronze')
    return m.done()

def litter_mesh(w=78.0, d=70.0, pole=440.0, poles=True):
    """Open litter chair (BM-P075): seat box with a back and arm rails on two long carrying poles along X.
    Object space: seat top at Y 0, poles at Y 8, centre at the origin, back toward +Z."""
    m = Mesh()
    def box(x0, y0, z0, x1, y1, z1, mat):
        v = [m.v(x0, y0, z0), m.v(x1, y0, z0), m.v(x1, y1, z0), m.v(x0, y1, z0), m.v(x0, y0, z1), m.v(x1, y0, z1), m.v(x1, y1, z1), m.v(x0, y1, z1)]
        for q in ((0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (4, 5, 1, 0), (3, 2, 6, 7)):
            m.face([v[i] for i in q], mat, [(v[q[i]], v[q[(i + 1) % 4]]) for i in range(4)])
    box(-w / 2, 0, -d / 2, w / 2, 40, d / 2, 'wood')                 # seat box
    box(-w / 2, -86, d / 2 - 8, w / 2, 0, d / 2, 'wood_l')            # back
    for sx in (-1, 1):
        box(sx * w / 2 - (6 if sx > 0 else 0), -34, -d / 2, sx * w / 2 + (0 if sx > 0 else 6), 0, d / 2, 'wood_l')   # arm rails
        if poles: box(-pole / 2, 14, sx * (d / 2 + 4) - 4, pole / 2, 22, sx * (d / 2 + 4) + 4, 'wood_d')                       # poles
    return m.done()

_BUILD.update({'pyr_helmet': pyrrhus_helmet_mesh, 'scutum': scutum_mesh, 'pelta': pelta_mesh,
               'sarissa': lambda: spear_mesh(900, 280, 60, 7.5, 40), 'hasta': lambda: spear_mesh(310, 120, 44, 7.0, 26, 2.2),
               'litter': litter_mesh})
