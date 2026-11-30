"""E026 Pyrrhus and his war elephants: cast, outfits, new cutout parts and figure drawing (rig v2).

New parts go into parts/body_v2.svg through install_parts() (appended, never rebuilt, so Inkscape edits survive).
Signature items (H story arc rules): Pyrrhus = horned crested helmet + purple cloak (BM-P071); Rome's face = blind
Appius Claudius in a white toga, eyes closed (BM-P075).
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
if ROOT not in sys.path: sys.path.insert(0, ROOT)
from lib import *
import numpy as np
import rig as R, rig_cutout as C, faces as F2, mesh3d as M, world25 as W25, anatomy as AN
from detail import shade, light

FLAT = W25.Cam3(0, 0, -3600, 0, F=3600, horizon=0, cx=0)
_SP = {}
def spear_for(kind, back):
    """Spear mesh with its grip `back` units from the butt (cached): sarissa about 6 m, hasta about 2 m."""
    key = (kind, int(round(back / 4)) * 4)
    if key not in _SP:
        _SP[key] = M.spear_mesh(900, key[1], 60, 7.5, 40) if kind == 'sarissa' else M.spear_mesh(310, key[1], 44, 7.0, 26, 2.2)
    return _SP[key]
L_HEAD = R.L['head']
S = lambda cls, pts, closed=True, w=C.OUTLINE: dict(cls=cls, pts=pts, closed=closed, w=w)
E = C._ell

def mesh_here(pn, m, lx, ly, Rm, s=1.0, dz=0.0, overrides=None):
    """Draw a 3D mesh at the pen's local point (lx, ly): works on flat scenes and inside world25 cards."""
    a, b, c = pn.T
    M.draw_mesh(pn, FLAT, m, (b + lx * a, c + ly * a, dz * a), Rm, scale=a * s, overrides=overrides)

_LC = []
def _litter_chair():
    if not _LC: _LC.append(M.litter_mesh(poles=False))
    return _LC[0]

# ---------------- new cutout parts ----------------
def _horn(sx):
    pts_c = [(sx * 38, -40), (sx * 50, -64), (sx * 60, -92), (sx * 60, -112), (sx * 52, -126)]
    w = [17, 14, 10, 6.5, 2.5]
    left, right = [], []
    for i, (x, y) in enumerate(pts_c):
        a = pts_c[max(0, i - 1)]; b_ = pts_c[min(len(pts_c) - 1, i + 1)]
        tx, ty = b_[0] - a[0], b_[1] - a[1]; n = math.hypot(tx, ty) or 1; nx, ny = -ty / n, tx / n
        left.append((x + nx * w[i] / 2, y + ny * w[i] / 2)); right.append((x - nx * w[i] / 2, y - ny * w[i] / 2))
    return left + right[::-1], pts_c

def new_parts():
    P = {}
    # Pyrrhus's helmet worn (BM-P071), front on, matching pyrrhus_helmet_mesh: bowl with brim and rivets, brow peak,
    # open cheek pieces, tall crest on a holder, goat's horns. Pivot at the head centre (head r 46).
    hl, hc = _horn(-1); hr, hcr = _horn(1)
    P['pyr_helm'] = [
        S('horn', hl, w=2.6), S('horn', hr, w=2.6)] + [
        S('line', [(x - 5, y + 2), (x + 5, y - 2)], False, 1.2) for x, y in hcr[1:4]] + [
        S('line', [(x - 5, y - 2), (x + 5, y + 2)], False, 1.2) for x, y in hc[1:4]] + [
        S('crest', [(-7, -74), (-13, -118), (-11, -150), (0, -162), (11, -150), (13, -118), (7, -74)]),
        S('crest_sh', [(-7, -74), (-13, -118), (-11, -150), (-4, -158), (-4, -74)], w=0),
        S('line', [(-6, -84), (-8, -140)], False, 1.0), S('line', [(2, -84), (2, -150)], False, 1.0), S('line', [(7, -86), (8, -138)], False, 1.0),
        S('metal', [(-6, -64), (6, -64), (6, -76), (-6, -76)], w=2.0),
        S('metal', [(-46, 26), (-54, 22), (-55, -8), (-49, -12), (-44, -10)], w=2.2),
        S('metal', [(46, 26), (54, 22), (55, -8), (49, -12), (44, -10)], w=2.2),
        S('metal', E(0, -14, 50, 52, 30, 180, 360) + [(50, -12), (-50, -12)]),
        S('metal_sh', E(0, -14, 49, 51, 10, 180, 236) + [(-26, -40), (-34, -14), (-49, -12)], w=0),
        S('metal', [(-56, -14), (-50, -18), (50, -18), (56, -14), (50, -8), (-50, -8)], w=2.4)] + [
        S('rivet', E(x, -13, 1.8, 1.8, 8), w=1.0) for x in (-40, -27, -13, 0, 13, 27, 40)]
    # Phrygian (Thracian) helmet, front on (BM-P003): bowl, forward curling apex seen as a rounded knob, brow peak,
    # small open cheek pieces
    P['phrygian'] = [
        S('metal', [(-20, -52), (-26, -78), (-14, -96), (8, -100), (24, -88), (22, -60)]),
        S('metal_sh', [(-20, -52), (-26, -78), (-14, -96), (-6, -96), (-12, -60)], w=0),
        S('metal', [(-44, 24), (-52, 18), (-52, -8), (-44, -10)], w=2.2), S('metal', [(44, 24), (52, 18), (52, -8), (44, -10)], w=2.2),
        S('metal', E(0, -14, 50, 50, 30, 180, 360) + [(50, -12), (-50, -12)]),
        S('metal_sh', E(0, -14, 49, 49, 10, 180, 236) + [(-26, -38), (-34, -14), (-49, -12)], w=0),
        S('metal', [(-52, -14), (52, -14), (58, -7), (-58, -7)], w=2.2),
        S('line', [(-48, -24), (48, -24)], False, 1.2)]
    # Montefortino helmet, front on (BM-P037): ogival bowl, top knob, cheek pieces; three upright feathers
    # (Polybius 6.23, VERIFY for 280 BC)
    P['montefortino'] = [
        S('crest', [(-3, -82), (-14, -138), (-9, -140), (0, -84)], w=1.8), S('crest', [(-2, -82), (0, -150), (5, -150), (3, -82)], w=1.8),
        S('crest', [(1, -84), (12, -140), (16, -138), (4, -82)], w=1.8),
        S('metal', [(-6, -72), (-9, -80), (0, -86), (9, -80), (6, -72)], w=2.0),
        S('metal', [(-42, 30), (-52, 20), (-52, -10), (-40, -10), (-34, 6)], w=2.2), S('metal', [(42, 30), (52, 20), (52, -10), (40, -10), (34, 6)], w=2.2),
        S('metal', [(-50, -12), (-48, -40), (-34, -62), (-12, -74), (12, -74), (34, -62), (48, -40), (50, -12)]),
        S('metal_sh', [(-50, -12), (-48, -40), (-34, -62), (-18, -72), (-28, -40), (-30, -12)], w=0),
        S('metal', [(-52, -16), (52, -16), (52, -9), (-52, -9)], w=2.2), S('line', [(-50, -22), (50, -22)], False, 1.2)]
    # bronze pectoral plate about a span square (Polybius 6.23, BM-P073), on straps; local neck (0,0) to pelvis (0,100)
    P['pectoral'] = [
        S('belt', [(-23, 6), (-17, 6), (-14, 24), (-20, 24)], w=1.8), S('belt', [(23, 6), (17, 6), (14, 24), (20, 24)], w=1.8),
        S('belt', [(-28, 44), (-17, 42), (-17, 48), (-28, 50)], w=1.8), S('belt', [(28, 44), (17, 42), (17, 48), (28, 50)], w=1.8),
        S('metal', [(-18, 22), (18, 22), (18, 56), (-18, 56)], w=2.4),
        S('metal_sh', [(-18, 22), (-8, 22), (-8, 56), (-18, 56)], w=0),
        S('line', [(-13, 27), (13, 27), (13, 51), (-13, 51), (-13, 27)], False, 1.3)] + [
        S('rivet', E(x, y, 1.9, 1.9, 8), w=1.0) for x, y in ((-15, 25), (15, 25), (-15, 53), (15, 53))] + [
        S('rivet', E(0, 39, 4.5, 4.5, 12), w=1.4)]
    # purple cloak (BM-P071): pinned at the anatomical RIGHT shoulder (screen left), draped over the left arm side,
    # hem above the knee. Drawn unmirrored. cloak_b hangs behind the body.
    P['cloak_b'] = [S('cloak', [(-30, 4), (30, 4), (40, 60), (44, 120), (0, 124), (-44, 120), (-40, 60)]),
                    S('cloak_sh', [(-30, 4), (-12, 4), (-20, 60), (-24, 122), (-44, 120), (-40, 60)], w=0)]
    P['cloak_f'] = [S('cloak', [(-25, 3), (-14, 1), (2, 7), (18, 2), (30, 9), (34, 32), (37, 72), (39, 112), (31, 122), (18, 120),
                                (10, 92), (3, 62), (-8, 36), (-21, 18)]),
                    S('cloak_sh', [(-25, 3), (-14, 1), (-6, 12), (-2, 36), (8, 64), (14, 92), (18, 120), (10, 92), (3, 62), (-8, 36), (-21, 18)], w=0),
                    S('trim', [(18, 116), (31, 118), (39, 108), (39, 112), (31, 122), (18, 120)], w=0),
                    S('fold', [(24, 40), (28, 100)], False, 1.8), S('fold', [(16, 58), (22, 112)], False, 1.8),
                    S('metal', E(-22, 8, 6, 6, 14), w=2.0), S('line', [(-25, 8), (-19, 8)], False, 1.2)]
    # toga for the seated Appius (BM-P075): white wool, the sinus across the chest from the right armpit to the left
    # shoulder, falling over the lap to the ankles (he is seated in the litter and never walks). Neck (0,0) to pelvis (0,100).
    P['toga_seat'] = [
        S('linen', [(-31, 10), (-12, 2), (12, 2), (32, 8), (36, 40), (34, 96), (46, 112), (40, 156), (-40, 156), (-46, 112), (-34, 96), (-33, 40)]),
        S('linen_sh', [(-31, 10), (-33, 40), (-34, 96), (-46, 112), (-40, 156), (-26, 156), (-24, 116), (-22, 96), (-22, 40)], w=0),
        S('linen2', [(-33, 44), (32, 4), (37, 16), (-26, 62)], w=2.2),
        S('fold', [(-20, 58), (28, 20)], False, 1.8), S('fold', [(-10, 120), (-12, 152)], False, 1.8), S('fold', [(8, 122), (9, 152)], False, 1.8),
        S('fold', [(26, 120), (28, 152)], False, 1.8), S('fold', [(-44, 112), (44, 112)], False, 2.0)]
    # mahout's head cloth (BM-P072; Pyrrhus's mahouts were Indians, VERIFY dress)
    P['turban'] = [S('wrapc', [(-48, -6), (-48, -30), (-38, -50), (-14, -60), (14, -60), (38, -50), (48, -30), (48, -6), (42, -12), (38, -28), (16, -36),
                               (-16, -36), (-38, -28), (-42, -12)]),
                   S('wrapc_sh', [(-48, -6), (-48, -30), (-38, -50), (-24, -56), (-30, -30), (-42, -12)], w=0),
                   S('fold', [(-36, -40), (30, -52)], False, 1.6), S('fold', [(-40, -30), (36, -42)], False, 1.6), S('fold', [(-30, -50), (8, -58)], False, 1.6)]
    return P

PART_COL = dict(C.DEFAULT_COL, horn=(206, 194, 166), crest=(150, 40, 36), cloak=(96, 46, 92), rivet=(226, 190, 112),
                wrapc=(206, 196, 168), linen2=(214, 204, 178))
HEAD_PARTS = ('pyr_helm', 'phrygian', 'montefortino', 'turban')

def install_parts(force=()):
    """Append missing E026 parts to parts/body_v2.svg (keeps any Inkscape edits to existing parts). force: E026 part
    names to rebuild from this module (only parts nobody has edited by hand)."""
    if force:
        import re as _re
        src = open(C.PARTS_SVG).read()
        for nm in force:
            src = _re.sub(r'<g id="%s" .*?</g>\n?' % nm, '', src, flags=_re.S)
        open(C.PARTS_SVG, 'w').write(src)
    have = C.parts()
    P = {k: v for k, v in new_parts().items() if k not in have}
    if not P: return []
    src = open(C.PARTS_SVG).read().rstrip(); assert src.endswith('</svg>')
    out = []; base_y = 3400
    for i, (name, subs) in enumerate(P.items()):
        gx = 85 + (i % 4) * 170; gy = base_y + (i // 4) * 260 + (180 if name in HEAD_PARTS else 60)
        out.append(f'<g id="{name}" transform="translate({gx:.1f},{gy:.1f})">')
        for s in subs:
            d = 'M ' + ' L '.join(f'{x:.2f},{y:.2f}' for x, y in s['pts']) + (' Z' if s['closed'] else '')
            base = s['cls'].replace('_sh', '')
            col = PART_COL.get(base, (120, 120, 120))
            if s['cls'].endswith('_sh'): col = shade(col, 0.16)
            if s['cls'] in ('line', 'fold'):
                stc = INK if s['cls'] == 'line' else shade(PART_COL['cloth'], .35)
                st = f'fill="none" stroke="{C._hex(stc)}" stroke-width="{s["w"]}"'
            else:
                st = f'fill="{C._hex(col)}"' + (f' stroke="{C._hex(INK)}" stroke-width="{s["w"]}"' if s['w'] else '')
            out.append(f'  <path class="{s["cls"]}" d="{d}" {st} stroke-linejoin="round"/>')
        out.append('  <circle class="pivot" cx="0" cy="0" r="2.5" fill="#d02020"/>')
        out.append(f'  <text class="label" x="0" y="{40 if name in HEAD_PARTS else -30}" font-size="11" text-anchor="middle" fill="#786955">{name}</text>')
        out.append('</g>')
    import re as _re
    src = _re.sub(r'height="(\d+)"', lambda mm: f'height="{max(int(mm.group(1)), base_y + 3 * 260)}"', src, count=1)
    src = _re.sub(r'viewBox="0 0 (\d+) (\d+)"', lambda mm: f'viewBox="0 0 {mm.group(1)} {max(int(mm.group(2)), base_y + 3 * 260)}"', src, count=1)
    open(C.PARTS_SVG, 'w').write(src[:-6] + '\n'.join(out) + '\n</svg>\n')
    return list(P)

# ---------------- cast (every look different; signatures locked) ----------------
OUT2 = {
    # Pyrrhus: clean shaven (Hellenistic king), purple cloak, linothorax, red tunic; the horned crested helmet
    'pyrrhus26': dict(skin=(226, 190, 152), cloth=(150, 46, 40), trim=(212, 170, 80), linen=(238, 230, 208), linen2=(218, 208, 182),
                      metal=(204, 158, 76), crest=(150, 40, 36), horn=(206, 194, 166), cloak=(96, 46, 92), belt=(96, 64, 38),
                      rivet=(230, 196, 120), helmet='pyr_helm', armour='linothorax', greaves=True, cloak_on=True, beard=None, hair=(70, 50, 36)),
    'pyrrhus26_bare': dict(skin=(226, 190, 152), cloth=(150, 46, 40), trim=(212, 170, 80), linen=(238, 230, 208), linen2=(218, 208, 182),
                           metal=(204, 158, 76), cloak=(96, 46, 92), belt=(96, 64, 38), helmet=None, armour='linothorax', greaves=True,
                           cloak_on=True, beard=None, hair=(70, 50, 36)),
    # the friend (an Epirote officer): plumed Phrygian helmet, blue tunic, short beard, cloak off
    'friend26': dict(skin=(206, 166, 128), cloth=(62, 86, 126), trim=(36, 48, 70), linen=(232, 224, 200), linen2=(210, 200, 174),
                     metal=(190, 146, 70), belt=(80, 54, 32), helmet='phrygian', armour='linothorax', greaves=True,
                     beard=(70, 50, 34), beard_style='short', hair=(70, 50, 34)),
    # Epirote phalangites (formations; two looks)
    'epi26a': dict(skin=(220, 184, 146), cloth=(150, 60, 44), trim=(80, 34, 26), linen=(234, 226, 204), linen2=(212, 202, 176),
                   metal=(196, 150, 72), belt=(96, 64, 38), helmet='phrygian', armour='linothorax', greaves=False, beard=(60, 44, 32), beard_style='short'),
    'epi26b': dict(skin=(200, 160, 120), cloth=(120, 104, 70), trim=(70, 56, 36), linen=(228, 220, 196), linen2=(206, 196, 170),
                   metal=(186, 140, 66), belt=(80, 54, 32), helmet='phrygian', armour='linothorax', greaves=False, beard=None),
    # Roman legionaries, 280 BC (BM-P073): Montefortino with feathers, bronze pectoral, wool tunic, one greave
    'rleg26a': dict(skin=(222, 186, 150), cloth=(208, 196, 166), trim=(120, 100, 70), metal=(190, 146, 70), crest=(60, 40, 70), belt=(96, 64, 38),
                    helmet='montefortino', armour='pectoral', greaves=False, greave_one=True, beard=(80, 58, 40), beard_style='short'),
    'rleg26b': dict(skin=(204, 164, 126), cloth=(156, 70, 52), trim=(90, 40, 30), metal=(198, 152, 74), crest=(30, 26, 24), belt=(80, 54, 32),
                    helmet='montefortino', armour='pectoral', greaves=False, greave_one=True, beard=None),
    'rleg26c': dict(skin=(232, 200, 166), cloth=(178, 166, 140), trim=(100, 86, 60), metal=(186, 142, 68), crest=(60, 40, 70), belt=(80, 54, 32),
                    helmet='montefortino', armour='pectoral', greaves=False, greave_one=True, beard=(52, 40, 30), beard_style='full'),
    # Roman cavalryman (BM-P074): no body armour, Montefortino, tunic
    'rcav26': dict(skin=(214, 176, 140), cloth=(170, 60, 46), trim=(90, 34, 26), metal=(196, 150, 72), crest=(30, 26, 24), belt=(80, 54, 32),
                   helmet='montefortino', armour=None, greaves=False, beard=(64, 46, 32), beard_style='short'),
    # Appius Claudius Caecus (BM-P075): old, blind (eyes closed), short white beard, white toga, seated
    'appius26': dict(skin=(226, 196, 166), linen=(240, 236, 224), linen2=(214, 208, 192), cloth=(222, 214, 196), hair=(222, 220, 214),
                     beard=(226, 224, 218), beard_style='short', helmet=None, armour=None, greaves=False, toga=True, blind=True),
    # his sons, the bearers: plain tunics, different looks
    'son26a': dict(skin=(214, 176, 140), cloth=(196, 184, 156), trim=(110, 94, 66), belt=(96, 64, 38), hair=(54, 40, 30), helmet=None, armour=None,
                   greaves=False, beard=(54, 40, 30), beard_style='short'),
    'son26b': dict(skin=(230, 198, 164), cloth=(132, 118, 92), trim=(80, 68, 50), belt=(80, 54, 32), hair=(90, 66, 44), helmet=None, armour=None,
                   greaves=False, beard=None),
    # Cineas, Pyrrhus's envoy (Plutarch 18): Greek civilian, pale chiton, no armour, scroll
    'envoy26': dict(skin=(222, 188, 154), cloth=(214, 200, 160), trim=(120, 96, 60), belt=(110, 80, 50), hair=(150, 140, 128), helmet=None,
                    armour=None, greaves=False, beard=(160, 150, 138), beard_style='full'),
    # mahout (BM-P072): Indian, head cloth, bare chested, wrap at the hips (VERIFY dress)
    'mahout26': dict(skin=(150, 104, 70), cloth=(222, 210, 180), trim=(140, 120, 84), wrapc=(206, 196, 168), belt=(120, 84, 50), helmet='turban',
                     armour=None, greaves=False, beard=(30, 24, 20), beard_style='short', bare_chest=True),
}
C.OUT2.update(OUT2)

def _leg(pn, J, side, O, f):
    hip = (J['pelvis'][0] + (f if side == 'F' else -f) * R.HIP, J['pelvis'][1])
    C.draw_part(pn, 'thigh', hip, J['knee' + side], f, O)
    C.draw_part(pn, 'shin', J['knee' + side], J['foot' + side], f, O)
    if O.get('greaves') or (O.get('greave_one') and side == 'F'): C.draw_part(pn, 'greave', J['knee' + side], J['foot' + side], f, O)
    C.draw_part(pn, 'foot', J['foot' + side], None, f, O)

def head(pn, J, O, f, p, expr, look, blink, t):
    hx, hy = J['head']; r = L_HEAD
    if O.get('hair') and not O.get('helmet'):
        pn.circ(hx - f * 3, hy - 3, r + 3, fill=O['hair'], outline=INK, width=3)
    pn.circ(hx, hy, r, fill=O['skin'], outline=INK, width=3.4)
    if O.get('hair') and not O.get('helmet'): F2.fringe(pn, hx, hy, r, O['hair'])
    pn.push(hx, hy, r / 36); R.FACE_SKIN = O.get('skin')
    F2.face2(pn, f, expr, look, 1.0 if O.get('blind') else blink, 36, O.get('beard'), O.get('beard_style'), t, O.get('mark'),
             O.get('hair') or (60, 44, 32))
    pn.pop()
    if O.get('helmet'):
        tilt = math.radians(p.get('torso', 0) + p.get('head', 0)) * f
        C.draw_part(pn, O['helmet'], (hx, hy), None, 1, O, ang=-tilt)

# ---------------- figure: joints, hands and grips (held objects rules, docs/HELD_OBJECTS.md) ----------------
def _cap(pn, pt, r, col):
    """Round joint cap: drawn between two segments so a rotated segment never shows a gap at the joint."""
    pn.circ(pt[0], pt[1], r, fill=col, outline=INK, width=2.6)

def _arm(pn, J, side, O, f, hand='hand', upper_only=False, fore_only=False):
    """Kinematic chain shoulder -> elbow -> wrist with caps at the shoulder and the elbow. Segment lengths come from
    the IK in rig.joints, so they stay constant in every pose."""
    sh_, el_, ha_ = J['sh' + side], J['el' + side], J['ha' + side]
    sleeve = O.get('cloth') and not O.get('bare_chest')
    if not fore_only:
        _cap(pn, sh_, 8.0, O['skin'])
        C.draw_part(pn, 'upper_arm', sh_, el_, f, O)
        if sleeve: C.draw_part(pn, 'sleeve', sh_, el_, f, O)
    if upper_only: return
    _cap(pn, el_, 6.6, O['skin'])
    C.draw_part(pn, 'forearm', el_, ha_, f, O)
    if hand == 'hand': C.draw_part(pn, 'hand', ha_, (ha_[0] + (ha_[0] - el_[0]), ha_[1] + (ha_[1] - el_[1])), f, O)

def wrap_grip(pn, wrist, axis, f, O):
    """Fist closed round a shaft: the fist's finger lines lie across the shaft and its centre sits on the shaft's
    centreline. wrist = grip - axis * 8 (as returned by grip_wrist). Drawn after the shaft so the fingers wrap it."""
    C.draw_part(pn, 'fist', wrist, (wrist[0] + axis[0], wrist[1] + axis[1]), f, O)

def grip_wrist(grip, axis): return (grip[0] - axis[0] * 8, grip[1] - axis[1] * 8)

def cradle(pn, wrist, toward, f, O):
    """Open hand cupping a rim or underside: fingers point along `toward` (unit vector)."""
    C.draw_part(pn, 'hand', wrist, (wrist[0] + toward[0], wrist[1] + toward[1]), f, O)

def _unit(dx, dy): n = math.hypot(dx, dy) or 1.0; return dx / n, dy / n

def _body(pn, J, O, f, wind, t, x):
    nk, pe = J['neck'], J['pelvis']
    C.draw_part(pn, 'torso', nk, pe, f, O)
    if O.get('toga'):
        C.draw_part(pn, 'toga_seat', nk, pe, 1, O); return
    if O.get('cloth') and not O.get('bare_chest'): C.draw_part(pn, 'chiton', nk, pe, f, O)
    if O.get('bare_chest'):
        hip = [(-30, 66), (30, 66), (33, 112), (-33, 112)]
        pn.poly([(nk[0] + a_, nk[1] + b_) for a_, b_ in hip], fill=O['cloth'], outline=INK, width=2.6)
        pn.line([(nk[0] - 30, nk[1] + 70), (nk[0] + 30, nk[1] + 70)], O['belt'], 4)
    if O.get('armour'): C.draw_part(pn, O['armour'], nk, pe, f, O)
    if O.get('cloak_on'): C.draw_part(pn, 'cloak_f', nk, pe, 1, O)

def _cloak_drape(pn, J, side, O):
    s_ = J['sh' + side]
    pn.poly([(s_[0] - 9, s_[1] - 4), (s_[0] + 11, s_[1] - 2), (s_[0] + 13, s_[1] + 30), (s_[0] - 6, s_[1] + 34)], fill=O['cloak'], outline=INK, width=2.6)
    pn.poly([(s_[0] - 9, s_[1] - 4), (s_[0] - 2, s_[1] - 3), (s_[0] - 1, s_[1] + 33), (s_[0] - 6, s_[1] + 34)], fill=shade(O['cloak'], .16))

def fig(pn, x, y, k, f=1, p='idle', out='pyrrhus26', expr='neutral', look=(0.7, 0), blink=0.0, t=0.0, shadow=True,
        shield=None, spear=None, spear_ang=None, spear_hand=(36, -108), spear_back=None, held_helmet=False, hands_in=None,
        wind=0.0, legs_off=False, sarissa_tilt=6.0, sarissa_cut=None, grips=None, rein_to=None, weight='auto', load=False, sit=False):
    """One E026 figure on the cutout rig v2, front on, with every held object driven from its grip point.
    spear 'hasta': one hand grip (anatomical right = screen left when f = 1), shaft through the fist, butt on the ground.
    spear 'sarissa' with shield 'pelta': two hand grip on one line, rear hand low at the hip, forward hand higher, shaft
      tilted sarissa_tilt degrees out from vertical; the pelta hangs on the neck strap over the left forearm, the forearm
      visible behind the rim and the left fist past the rim on the shaft (BM-P001, BM-P002). sarissa_cut: draw only this
      many units of shaft above the forward hand, then a break mark and the head (sheets only).
    shield 'scutum': grip bar behind the boss; the fist and forearm are hidden behind the board (as really held, E015),
      the upper arm visibly enters behind its edge.
    held_helmet: Pyrrhus cradles the horned helmet on the left forearm, elbow at about 90 degrees, hand cupping the rim.
    grips: {'F' or 'B': (x, y, axis)} extra one hand grips on a shaft (litter pole, rein) drawn with wrap_grip.
    rein_to: (x, y) in figure local units, a rein line from the left fist (riders)."""
    O = C.OUT2[out]
    if isinstance(p, str): p = R.POSES[p]
    p = dict(p); p['torso'] = p.get('torso', 0) + 1.0 * math.sin(t * 2.3 + x * 0.011)
    sS = 'F' if f == 1 else 'B'; sW = 'B' if sS == 'F' else 'F'      # shield side (anatomical left) is screen right
    if load: p = AN.bear_load(p)
    if weight == 'auto': weight = None if (legs_off or load or sit) else ('F' if int(abs(x)) // 7 % 2 else 'B')
    if weight: p = AN.contrapposto(p, weight)
    p = AN.limit_pose(p)
    J0 = R.joints(p, f); hands = {}; plan = {}
    shW, shS, pel = J0['sh' + sW], J0['sh' + sS], J0['pelvis']
    if spear == 'sarissa':
        a = math.radians(sarissa_tilt); axis = (-f * math.sin(a), -math.cos(a))      # up the shaft, top leaning out
        rear = (shW[0] - f * 2, pel[1] - 10)
        front = (rear[0] + axis[0] * 78, rear[1] + axis[1] * 78)
        hands[sW] = grip_wrist(rear, axis); hands[sS] = grip_wrist(front, axis)
        plan['sar'] = (rear, front, axis)
    elif spear == 'hasta':
        ang = spear_ang if spear_ang is not None else -math.pi / 2
        axis = (math.cos(ang), math.sin(ang))
        g = (shW[0] - f * 6, spear_hand[1] if spear_hand else -108)
        hands[sW] = grip_wrist(g, axis); plan['hasta'] = (g, axis)
        hands['el' + sW] = (shW[0] - f * 4, shW[1] + 37)          # upper arm at the side, forearm toward the camera
    if shield == 'scutum':
        hands[sS] = (shS[0] + f * 10, shS[1] + 44)
    if shield == 'parma':
        hands[sS] = (shS[0] + f * 22, shS[1] + 50)
    if held_helmet == 'both':      # in front of the belly in both hands, fingers on the rim, forearms toward the camera
        for sd, shp in ((sS, shS), (sW, shW)):
            o = 1 if shp[0] > 0 else -1
            hands[sd] = (o * 30, pel[1] - 36); hands['el' + sd] = (shp[0] + o * 3, shp[1] + 38)
    elif held_helmet:
        hands[sS] = (shS[0] - f * 32, shS[1] + 40)          # about 52 from the shoulder: elbow near 90 degrees
    for sd, gr in (grips or {}).items():
        hands[sd] = grip_wrist((gr[0], gr[1]), gr[2]); plan['g' + sd] = gr
    if hands_in: hands.update({kk: v for kk, v in hands_in.items() if kk in ('F', 'B', 'elF', 'elB')})
    J = AN.joints(p, f, hands=hands or None)
    if sit:
        pe0 = J['pelvis']
        for sd in ('F', 'B'):
            o = (1 if sd == 'F' else -1) * f
            J['knee' + sd] = (pe0[0] + o * (R.HIP + 6), pe0[1] + 13)
            J['foot' + sd] = (J['knee' + sd][0] + o * 3, J['knee' + sd][1] + R.L['sh'])
        dy = -J['footF'][1]
        J = {kk: (v[0], v[1] + dy) for kk, v in J.items()}
    pn.push(x, y, k)
    if shadow: pn.ell(f * 6, 3, 50, 9, fill=(20, 14, 10, 70))
    nk, pe = J['neck'], J['pelvis']
    if O.get('cloak_on'):
        sway = wind * 6 * math.sin(t * 3.1 + x * 0.01)
        C.draw_part(pn, 'cloak_b', nk, (pe[0] + sway, pe[1]), 1, O)
    if not legs_off:
        _leg(pn, J, 'B', O, f); _leg(pn, J, 'F', O, f)
    if shield == 'scutum': _arm(pn, J, sS, O, f, hand=None)       # hidden behind the board, as really held
    _body(pn, J, O, f, wind, t, x)
    # ---- props from their grip points, then the hands on top ----
    if 'sar' in plan:
        rear, front, axis = plan['sar']
        ang = math.atan2(axis[1], axis[0])
        back = (-rear[1]) / max(0.2, -axis[1])                     # butt rests on the ground
        L = back + (sarissa_cut + 78 if sarissa_cut else 900 - back)
        if sarissa_cut:
            mesh_here(pn, M.spear_mesh(L, back, 0, 0, 40, 2.4, with_head=False), rear[0], rear[1], M.rot(0, 0, ang), 1.0)
            top = (rear[0] + axis[0] * (L - back), rear[1] + axis[1] * (L - back))
            for o in (0, 9):          # break mark
                c = (top[0] + axis[0] * (6 + o), top[1] + axis[1] * (6 + o)); nx, ny = -axis[1], axis[0]
                pn.line([(c[0] - nx * 9, c[1] - ny * 9 + 3), (c[0] - nx * 3, c[1] - ny * 3 - 3), (c[0] + nx * 3, c[1] + ny * 3 + 3), (c[0] + nx * 9, c[1] + ny * 9 - 3)], INK, 2.0)
            hb = (top[0] + axis[0] * 26, top[1] + axis[1] * 26)
            mesh_here(pn, M.spear_mesh(84, 0, 60, 7.5, 0, 2.4, with_butt=False), hb[0], hb[1], M.rot(0, 0, ang), 1.0)
        else:
            mesh_here(pn, M.spear_mesh(900, back, 60, 7.5, 40), rear[0], rear[1], M.rot(0, 0, ang), 1.0)
        _arm(pn, J, sW, O, f, hand=None); wrap_grip(pn, J['ha' + sW], axis, f, O)
        # left arm behind the pelta, pelta on the neck strap and the armband, left fist past the rim on the shaft
        _arm(pn, J, sS, O, f, hand=None)
        el, ha = J['el' + sS], J['ha' + sS]
        s_ = J['sh' + sS]
        # armband round the forearm just below the elbow, telamon over the neck: centred between shoulder and elbow,
        # covering the left shoulder and upper arm (BM-P002), the forearm leaving from behind its rim to the shaft
        pc = (lerp(s_[0], el[0], 0.62) + f * 3, lerp(s_[1], el[1], 0.62))
        pn.line([(nk[0] - f * 14, nk[1] + 4), (pc[0] - f * 14, pc[1] - 26)], (96, 64, 38), 3.4)          # telamon
        mesh_here(pn, M.get('pelta'), pc[0], pc[1], M.rot(-0.3 * f, 0, 0), 0.62, dz=-30)
        wrap_grip(pn, ha, axis, f, O)
    elif 'hasta' in plan:
        g, axis = plan['hasta']; ang = math.atan2(axis[1], axis[0])
        back = spear_back if spear_back is not None else max(40.0, (-g[1]) / max(0.2, -axis[1]))
        mesh_here(pn, spear_for('hasta', back), g[0], g[1], M.rot(0, 0, ang), 1.0)
        _arm(pn, J, sW, O, f, hand=None); wrap_grip(pn, J['ha' + sW], axis, f, O)
    elif 'g' + sW in plan:
        gx, gy, axis = plan['g' + sW]
        _arm(pn, J, sW, O, f, hand=None); wrap_grip(pn, J['ha' + sW], axis, f, O)
    elif held_helmet == 'both':
        _arm(pn, J, sW, O, f, hand=None, upper_only=True); _arm(pn, J, sS, O, f, hand=None, upper_only=True)
        if O.get('cloak_on'): _cloak_drape(pn, J, sS, O)
        mesh_here(pn, M.get('pyr_helmet'), 0, pel[1] - 4, M.rot(2.6 * f, 0.35, 0), 0.62, dz=-20)
        for sd in (sW, sS):
            _arm(pn, J, sd, O, f, hand=None, fore_only=True); cradle(pn, J['ha' + sd], (0.0, -1.0), f, O)
    else:
        _arm(pn, J, sW, O, f, hand='hand')
    # shield side
    if 'sar' in plan:
        pass
    elif shield == 'scutum':
        el, ha = J['el' + sS], J['ha' + sS]
        s_ = J['sh' + sS]       # the board hangs close against the left side, the upper arm going in behind its top edge
        mesh_here(pn, M.get('scutum'), s_[0] + f * 16, s_[1] + 58, M.rot(-0.25 * f, 0, 0), 0.62, dz=-30)
    elif shield == 'parma':
        _arm(pn, J, sS, O, f, hand=None)
        el, ha = J['el' + sS], J['ha' + sS]
        if rein_to is not None: pn.line([(ha[0] + f * 4, ha[1] + 4), rein_to], (60, 34, 26), 2.4)
        mesh_here(pn, M.get('pelta'), lerp(el[0], ha[0], .45), lerp(el[1], ha[1], .45) - 4, M.rot(-0.35 * f, 0, 0), 0.46, dz=-30,
                  overrides={'bronze': 'hide', 'wood': 'hide_back'})
        wrap_grip(pn, grip_wrist((ha[0] + 0, ha[1] + 8), (0.0, 1.0)), (0.0, 1.0), f, O)
        rein_to = None
    elif held_helmet == 'both':
        pass
    elif held_helmet:
        # upper arm, helmet between the forearm and the ribs, forearm across the helmet's lower edge, hand cupping the rim
        _arm(pn, J, sS, O, f, hand=None, upper_only=True)
        if O.get('cloak_on'): _cloak_drape(pn, J, sS, O)
        el, ha = J['el' + sS], J['ha' + sS]
        hc = (lerp(el[0], ha[0], 0.45), lerp(el[1], ha[1], 0.45) - 22)
        mesh_here(pn, M.get('pyr_helmet'), hc[0] + f * 2, hc[1] + 10, M.rot(0.6 * f, 0.18, 0.32 * f), 0.6, dz=-14)
        _arm(pn, J, sS, O, f, hand=None, fore_only=True)
        cradle(pn, ha, _unit(-f * 0.5, -1.0), f, O)
    elif 'g' + sS in plan:
        gx, gy, axis = plan['g' + sS]
        _arm(pn, J, sS, O, f, hand=None); wrap_grip(pn, J['ha' + sS], axis, f, O)
    else:
        _arm(pn, J, sS, O, f, hand='hand')
    if rein_to is not None:     # the rein runs from the fist; drawn after so it reads as held
        ha = J['ha' + sS]
        pn.line([ha, rein_to], (60, 34, 26), 2.4)
    if O.get('cloak_on') and not held_helmet: _cloak_drape(pn, J, sS, O)
    head(pn, J, O, f, p, expr, look, blink, t)
    pn.pop()
    W_ = lambda pt: (x + pt[0] * k, y + pt[1] * k)
    return dict(J=J, W=W_)

SEAT = dict(torso=0, head=0, uaF=12, faF=40, uaB=-12, faB=-40, thF=86, shF=-4, thB=-86, shB=4)   # seated, thighs toward camera

def appius_in_litter(pn, x, y, k, t=0.0, speak=0.0, expr='determined', bearers=True, step=0.0, span=400.0, sag=4.0):
    """Appius seated in the litter, carried by his two sons (BM-P075). Shown sideways with front on bearers
    (simplification, as BM-P023). The poles run between the bearers' inner hands only (they end at the bearers, never
    through them), fists wrapped over them, thumbs on top, and bow a little under the weight. speak 0..1 raises his
    right hand. y is the ground line."""
    pn.push(x, y, k)
    lift = 2.5 * math.sin(step * math.pi * 2)
    hy = -150 + lift
    xs = (-span / 2, span / 2)
    pts_near = [(lerp(xs[0] + 34, xs[1] - 34, i / 12), hy + sag * math.sin(math.pi * i / 12)) for i in range(13)]
    pts_far = [(px, py - 9) for px, py in pts_near]
    # far pole, litter chair, Appius, near pole: the chair sits on the poles
    pn.line(pts_far, INK, 9); pn.line(pts_far, (112, 78, 46), 6)
    mesh_here(pn, _litter_chair(), 0, hy - 30 + sag, M.rot(0.0, 0.12, 0), 1.0, dz=-10)
    O = C.OUT2['appius26']
    pn.push(0, hy - 30 + sag, 1.0)          # pelvis on the seat; the toga falls over his knees in front of the seat box
    nk, pe = (0, -100), (0, 0)
    C.draw_part(pn, 'torso', nk, pe, 1, O)
    C.draw_part(pn, 'toga_seat', nk, pe, 1, O)
    # right arm (screen left): rises when he speaks; left hand rests on the toga at the lap
    sB = (-28, -100 + R.SHO_Y)
    a1 = math.radians(14 + 46 * speak); a2 = math.radians(20 + 158 * speak)
    el = (sB[0] - math.sin(a1) * 38.5, sB[1] + math.cos(a1) * 38.5); ha = (el[0] - math.sin(a2) * 37, el[1] + math.cos(a2) * 37)
    Jx = {'shB': sB, 'elB': el, 'haB': ha}
    _arm(pn, Jx, 'B', O, 1, hand='hand')
    sF = (28, -100 + R.SHO_Y); elF = (36, -66); haF = (14, -40)
    for fx in (-14, 14): C.draw_part(pn, 'foot', (fx, 62), None, 1 if fx > 0 else -1, O)
    elF = (40, -64); haF = (44, -32)
    _arm(pn, {'shF': sF, 'elF': elF, 'haF': haF}, 'F', O, 1, hand=None); cradle(pn, haF, (0.15, 1.0), 1, O)
    head(pn, {'head': (0, -146)}, O, 1, dict(torso=0, head=0), expr, (0, 0), 1.0, t)
    pn.pop()
    pn.line(pts_near, INK, 10); pn.line(pts_near, (150, 108, 66), 7)
    for px, py in pts_near[2::3]: pn.line([(px - 4, py - 1), (px + 6, py - 1)], (112, 78, 46), 1.2)   # grain
    if bearers:
        for i, (bx, o) in enumerate(((xs[0], 'son26a'), (xs[1], 'son26b'))):
            ph = step + i * 0.5
            pp = R.pose('idle', torso=2, thF=8 * math.sin(ph * 2 * math.pi), thB=-8 * math.sin(ph * 2 * math.pi), shF=4, shB=-4)
            inner = 'F' if i == 0 else 'B'                 # the hand nearer the litter grips the pole end
            gx = (pts_near[0][0] if i == 0 else pts_near[-1][0]) - bx
            fig(pn, bx, 0, 1.0, 1, pp, o, 'determined', t=t, load=True, grips={inner: (gx, hy, (1.0, 0.0) if i == 0 else (-1.0, 0.0))})
    pn.pop()

# ---------------- war elephant (BM-P072), detailed 2D animal ----------------
EL = (128, 124, 122); EL_D = (104, 100, 100); EL_L = (150, 146, 142); IVORY = (236, 226, 200); NAIL = (214, 204, 186)
CLOTH = (150, 40, 36); CLOTH_T = (212, 170, 80)
from props import smooth, _taper

def war_elephant(pn, x, y, k, f=1, ph=0.0, walk=0.0, trunk=0.0, ear=0.0, tower=True, mahout=True, t=0.0, eye='calm',
                 crew_out=('epi26a', 'epi26b'), mahout_expr='determined', noise=0.0):
    """Asian war elephant with saddle cloth, small wooden tower and mahout (Capena plate, Villa Giulia 23949).
    Side view facing f. ph: walk phase 0..1, walk: 0 stands, 1 walks. trunk: 0 hangs, 1 raised (trumpeting).
    ear: 0..1 flare. eye: 'calm' or 'wild'. y is the ground line. About 2.7 m at the shoulder (416 units)."""
    pn.push(x, y, k)
    w2 = 2 * math.pi
    bob = -5 * walk * math.sin(w2 * ph * 2)
    X = lambda px: px * f
    def P(pts): return [(X(a), b + bob) for a, b in pts]
    def leg(hx, o, far, hind):
        """Elephant leg built on its real joints (side view, facing +x before mirroring). Front: shoulder, elbow
        tucked against the chest, a straight column down to the wrist (the 'knee'), short pastern, round foot. Hind:
        wide thigh, the stifle (true knee) low and forward, a straight shin to the heel, round foot. Walking, the
        front leg folds at the wrist (foot trails back) and the hind leg at the stifle (knee comes forward)."""
        u = w2 * (ph + o); sw = walk * math.sin(u); lift = walk * max(0.0, math.cos(u))
        col = EL_D if far else EL
        dx = sw * 30
        if hind:
            top = (hx, -330 + bob); knee = (hx + 16 + 10 * lift + dx * 0.4, -176 - 20 * lift)
            ank = (knee[0] - 10 + dx * 0.6 - 8 * lift, -54 - 22 * lift); foot = (ank[0] + 2, -lift * 14)
            W_ = (132, 94, 76, 92)
        else:
            top = (hx, -316 + bob); knee = (hx + dx * 0.5, -150 - 8 * lift)
            ank = (knee[0] - 26 * lift + dx * 0.5, -50 - 26 * lift); foot = (ank[0] - 10 * lift, -lift * 16)
            W_ = (118, 88, 74, 92)
        pts = [top, knee, ank, foot]
        # outline from the joint centres and the width profile
        L_, Rr = [], []
        for i, (px, py) in enumerate(pts):
            a_ = pts[max(0, i - 1)]; b_ = pts[min(3, i + 1)]
            tx, ty = b_[0] - a_[0], b_[1] - a_[1]; n = math.hypot(tx, ty) or 1; nx, ny = -ty / n, tx / n
            w = W_[i] / 2
            L_.append((px + nx * w, py + ny * w)); Rr.append((px - nx * w, py - ny * w))
        # the foot is a broad round pad: flatten the bottom
        fx, fy = foot
        outline = [L_[0], L_[1], L_[2], (fx + W_[3] / 2 * (1 if L_[3][0] > fx else -1), fy - 18), (fx + 46, fy - 2), (fx - 46, fy - 2),
                   (fx - W_[3] / 2 * (1 if L_[3][0] > fx else -1), fy - 18), Rr[2], Rr[1], Rr[0]]
        outline = sorted([outline[0]], key=lambda q: 0) + outline[1:]
        poly = [(X(a_), b_) for a_, b_ in smooth(outline, closed=True, n=3)]
        pn.poly(poly, fill=col, outline=INK, width=3.0)
        if not far:        # the leg grows out of the body: no seam across its top (cover the top edge with body skin)
            tl, tr_ = (top[0] - W_[0] / 2 + 4, top[1] - 6), (top[0] + W_[0] / 2 - 4, top[1] - 6)
            pn.poly([(X(tl[0]), tl[1]), (X(tr_[0]), tr_[1]), (X(tr_[0] - 3), tr_[1] + 46), (X(tl[0] + 3), tl[1] + 46)], fill=col)
        # shadow strip on the back edge (away from the light) and the joint creases
        back = [(X(q[0]), q[1]) for q in ([pts[0][0] - W_[0] * .5 * f * 0 - 0, pts[0][1]],)]
        sh = smooth([(pts[0][0] - W_[0] * .42, pts[0][1] + 20), (pts[1][0] - W_[1] * .46, pts[1][1]), (pts[2][0] - W_[2] * .46, pts[2][1]),
                     (pts[2][0] - W_[2] * .30, pts[2][1]), (pts[1][0] - W_[1] * .26, pts[1][1]), (pts[0][0] - W_[0] * .24, pts[0][1] + 20)], closed=True, n=2)
        pn.poly([(X(a_), b_) for a_, b_ in sh], fill=shade(col, .14))
        for j, (q, w) in enumerate(((pts[1], W_[1]), (pts[2], W_[2]))):         # crease rings at the knee and the wrist or heel
            for k_ in (-8, 0, 8):
                pn.line([(X(q[0] - w * .42), q[1] + k_), (X(q[0]), q[1] + k_ + 4), (X(q[0] + w * .42), q[1] + k_)], shade(col, .28), 1.4)
        for yy in (0.35, 0.6):                                                  # loose skin folds on the column
            q = (lerp(pts[1][0], pts[2][0], yy), lerp(pts[1][1], pts[2][1], yy))
            pn.line([(X(q[0] - 30), q[1]), (X(q[0] + 30), q[1] + 3)], shade(col, .2), 1.1)
        # toenails on the front edge of the pad, sole line
        pn.line([(X(fx - 44), fy - 3), (X(fx + 44), fy - 3)], shade(col, .35), 2.2)
        for i in range(3 if far else 4):
            pn.ell(X(fx + 14 + i * 10), fy - 10, 5.4, 7.0, fill=NAIL, outline=INK, width=1.5)
    leg(-196, 0.5, True, True); leg(132, 0.0, True, False)
    tsw = 6 * math.sin(t * 2.0)
    tail = [(X(-300), -360 + bob), (X(-318 - tsw), -270 + bob), (X(-314 - tsw), -190 + bob)]
    pn.line(tail, INK, 8); pn.line(tail, EL_D, 5)
    pn.poly([(X(-306 - tsw), -196 + bob), (X(-324 - tsw), -196 + bob), (X(-320 - tsw), -164 + bob), (X(-308 - tsw), -164 + bob)], fill=(52, 44, 40), outline=INK, width=1.8)
    # body: arched back with its high point mid back (Asian elephant), sloping rump, deep belly
    body = P([(-306, -330), (-286, -392), (-200, -436), (-70, -452), (60, -440), (170, -418), (236, -404), (262, -330),
              (250, -262), (186, -222), (40, -200), (-120, -204), (-246, -230), (-300, -272)])
    pn.poly(smooth(body), fill=EL, outline=INK, width=3.4)
    pn.poly(smooth(P([(-210, -420), (-70, -446), (60, -434), (170, -412), (140, -404), (40, -420), (-70, -430), (-200, -406)])), fill=EL_L)
    pn.poly(smooth(P([(-240, -238), (-120, -212), (40, -208), (186, -228), (164, -244), (40, -228), (-120, -232), (-230, -256)])), fill=EL_D)
    for a_, b_ in (((-40, -330), (-24, -250)), ((60, -340), (76, -260)), ((-160, -340), (-150, -262)), ((-240, -360), (-252, -290))):
        pn.line(P([a_, ((a_[0] + b_[0]) / 2 + 8, (a_[1] + b_[1]) / 2), b_]), shade(EL, .2), 1.4)
    if tower:      # saddle cloth with a gold border and fringe, girth, breast strap, crupper
        cloth = P([(-140, -430), (-60, -446), (60, -436), (110, -428), (118, -332), (-136, -332)])
        pn.poly(smooth(cloth, n=3), fill=CLOTH, outline=INK, width=2.8)
        pn.poly(P([(-138, -348), (118, -348), (118, -332), (-136, -332)]), fill=CLOTH_T, outline=INK, width=2.0)
        for i in range(14):
            fx = -128 + i * 18; pn.line(P([(fx, -332), (fx, -318)]), CLOTH_T, 2.4)
        pn.line(P([(-20, -332), (-20, -204)]), (90, 60, 38), 9); pn.line(P([(-20, -332), (-20, -204)]), INK, 1.4)
        pn.line(P([(108, -400), (220, -330), (246, -280)]), (90, 60, 38), 8)
        pn.line(P([(-136, -400), (-236, -390), (-298, -352)]), (90, 60, 38), 6)
    # head: big, held a little low, twin domes on top, broad forehead; ear behind the eye
    headp = P([(196, -430), (232, -474), (282, -494), (318, -482), (336, -498), (372, -486), (392, -446), (396, -380),
               (390, -330), (372, -292), (328, -266), (270, -268), (226, -300), (206, -356)])
    pn.poly(smooth(headp), fill=EL, outline=INK, width=3.4)
    pn.poly(smooth(P([(330, -486), (372, -480), (388, -440), (376, -446), (352, -470)])), fill=EL_L)
    pn.line(smooth(P([(318, -482), (322, -470), (330, -466)]), closed=False, n=3), shade(EL, .28), 1.6)       # cleft between domes
    for yy in (-420, -404):
        pn.line(smooth(P([(352, yy), (372, yy - 4), (388, yy - 2)]), closed=False, n=3), shade(EL, .24), 1.2)
    # ear (Asian: smaller than African, top edge folded forward); flares when alarmed
    ep = P([(226, -448), (262 - 26 * ear, -460 - 8 * ear), (284 - 34 * ear, -424), (282 - 40 * ear, -372 - 6 * ear), (262 - 28 * ear, -326),
            (238, -322), (222, -370)])
    pn.poly(smooth(ep, n=4), fill=EL_D, outline=INK, width=3.0)
    pn.line(smooth(P([(234, -440), (262 - 26 * ear, -448), (276 - 30 * ear, -420)]), closed=False, n=3), shade(EL_D, .28), 2.0)
    pn.line(smooth(P([(246, -412), (256 - 20 * ear, -380), (250 - 24 * ear, -340)]), closed=False, n=3), shade(EL_D, .22), 1.4)
    # mouth and short tusks under the trunk base
    pn.poly(P([(344, -300), (378, -306), (372, -276), (346, -272)]), fill=(176, 116, 116), outline=INK, width=2.2)
    _taper(pn, P([(366, -298), (394, -272), (414, -238)]), 15, 4, IVORY, 2.4)
    # trunk: hangs (0) to raised and curled up (1)
    tr0 = [(384, -352), (398, -280), (396, -190), (388, -110), (392, -50), (410, -28)]
    tr1 = [(384, -352), (434, -372), (474, -424), (494, -486), (484, -536), (460, -546)]
    tp = [(lerp(a[0], b[0], trunk), lerp(a[1], b[1], trunk) + bob) for a, b in zip(tr0, tr1)]
    _taper(pn, [(X(a), b) for a, b in tp], 66, 22, EL, 3.2)
    sp = smooth([(X(a), b) for a, b in tp], closed=False, n=4)
    for i in range(2, len(sp) - 2, 2):
        a = sp[i - 1]; b_ = sp[i + 1]; tx, ty = b_[0] - a[0], b_[1] - a[1]; n = math.hypot(tx, ty) or 1
        nx, ny = -ty / n, tx / n; w = lerp(28, 9, i / len(sp))
        pn.line([(sp[i][0] - nx * w, sp[i][1] - ny * w), (sp[i][0] + nx * w, sp[i][1] + ny * w)], shade(EL, .22), 1.2)
    e_ = tp[-1]; pn.ell(X(e_[0]), e_[1], 11, 8, fill=EL_D, outline=INK, width=2.2)
    if noise > 0.01:          # trumpeting: sound lines open from the trunk tip
        import emphasis as EM_
        dvx, dvy = X(tp[-1][0]) - X(tp[-2][0]), tp[-1][1] - tp[-2][1]
        EM_.sound_lines(pn, X(e_[0]), e_[1], math.degrees(math.atan2(dvy, dvx)), 1.0, noise, t)
    pn.line([(X(e_[0]) + f * 8, e_[1] - 4), (X(e_[0]) + f * 16, e_[1] - 8)], INK, 2.4)        # the one finger at the tip
    # eye: almond with iris, pupil and highlight (detailed animal rule); 'wild' shows the white
    ex, ey = X(338), -408 + bob
    if eye == 'wild':
        pn.poly([(ex - f * 22, ey + 1), (ex - f * 5, ey - 13), (ex + f * 20, ey - 2), (ex + f * 5, ey + 12)], fill=(244, 238, 226), outline=INK, width=2.2)
        pn.circ(ex + f * 3, ey - 1, 7.0, fill=(96, 62, 34), outline=INK, width=1.2); pn.circ(ex + f * 3, ey - 1, 3.2, fill=INK)
    else:
        pn.poly([(ex - f * 20, ey + 1), (ex - f * 5, ey - 11), (ex + f * 18, ey - 2), (ex + f * 5, ey + 9)], fill=(120, 84, 56), outline=INK, width=2.2)
        pn.circ(ex + f * 2, ey - 0.5, 7.0, fill=(84, 52, 28), outline=INK, width=1.2); pn.circ(ex + f * 2, ey - 0.5, 3.6, fill=INK)
    pn.circ(ex + f * 4.6, ey - 3.0, 1.8, fill=(250, 248, 240))
    pn.line([(ex - f * 20, ey - 15), (ex + f * 14, ey - 18)], shade(EL, .3), 1.8)
    leg(-226, 0.0, False, True); leg(164, 0.5, False, False)
    if tower:      # tower: plank box with railing on the back, two crewmen with spears (Capena plate)
        tx0, tx1, ty0, ty1 = -100, 60, -560, -444
        if crew_out:
            for i, o in enumerate(crew_out[:2]):
                cx_ = X(-60 + i * 80)
                pn.push(cx_, ty0 + 24 + bob, 0.62)
                mesh_here(pn, M.get('hasta'), 16 * (1 if i else -1), -30, M.rot(0, 0, -math.pi / 2 + 0.08 * (1 if i else -1)), 1.0)
                Oc = C.OUT2[o]
                C.draw_part(pn, 'torso', (0, 6), (0, 106), 1, Oc)
                C.draw_part(pn, 'linothorax', (0, 6), (0, 106), 1, Oc)
                head(pn, {'head': (0, -40)}, Oc, f, dict(torso=0, head=0), 'determined', (0.7 * f, 0), 0.0, t)
                pn.pop()
        pn.poly(P([(tx0, ty0 + 40), (tx1, ty0 + 40), (tx1 + 4, ty1), (tx0 - 4, ty1)]), fill=(150, 108, 66), outline=INK, width=3.0)
        for i in range(1, 5):
            xx = lerp(tx0, tx1, i / 5); pn.line(P([(xx, ty0 + 42), (xx, ty1 - 2)]), (112, 78, 46), 1.6)
        pn.poly(P([(tx0 - 8, ty0 + 34), (tx1 + 8, ty0 + 34), (tx1 + 8, ty0 + 46), (tx0 - 8, ty0 + 46)]), fill=(176, 136, 90), outline=INK, width=2.4)
        for xx in (tx0 + 6, (tx0 + tx1) / 2, tx1 - 6):
            pn.circ(X(xx), ty0 + 40 + bob, 2.6, fill=(112, 116, 124), outline=INK, width=1.0)
        pn.line(P([(tx0, ty1), (-20, -340), (tx1, ty1)]), (90, 60, 38), 3.0)
    if mahout:     # mahout on the neck behind the head, near leg down behind the ear, goad in the right hand
        mx, my = X(226), -460 + bob
        pn.push(mx, my, 0.8)
        O = C.OUT2['mahout26']
        C.draw_part(pn, 'thigh', (f * 4, -6), (f * 26, 22), 1, O); C.draw_part(pn, 'shin', (f * 26, 22), (f * 22, 62), 1, O)
        C.draw_part(pn, 'foot', (f * 22, 62), None, f, O)
        nk, pe = (0, -100), (0, 0)
        C.draw_part(pn, 'torso', nk, pe, 1, O)
        pn.poly([(-30, -34), (30, -34), (33, 4), (-33, 4)], fill=O['cloth'], outline=INK, width=2.6)
        pn.line([(-30, -30), (30, -30)], O['belt'], 4)
        sR = (-f * 28, -100 + R.SHO_Y); sL = (f * 28, -100 + R.SHO_Y)
        # goad (ankus) gripped by the right fist: the stick's centreline runs through the grip point
        ax = _unit(f * 54, -42); grip = (sR[0] + f * 34, sR[1] + 40)
        J2 = R.joints(R.pose('idle'), 1, hands={'B' if f == 1 else 'F': grip_wrist(grip, ax)})
        # rebuild the right arm from the shoulder with two bone IK so the segment lengths stay fixed
        e1, h1 = R.ik(sR[0], sR[1], *grip_wrist(grip, ax), R.L['ua'], R.L['fa'], -f)
        a0 = (grip[0] - ax[0] * 18, grip[1] - ax[1] * 18); a1_ = (grip[0] + ax[0] * 58, grip[1] + ax[1] * 58)
        pn.line([a0, a1_], INK, 6); pn.line([a0, a1_], (150, 108, 66), 3.4)
        pn.line([a1_, (a1_[0] + f * 9, a1_[1] - 5), (a1_[0] + f * 5, a1_[1] + 7)], (112, 116, 124), 3.0)     # point and hook
        _arm(pn, {'shB': sR, 'elB': e1, 'haB': h1}, 'B', O, 1, hand=None); wrap_grip(pn, h1, ax, 1, O)
        # left hand on the neck rope, the rope visible from the fist down round the neck
        gl = (sL[0] + f * 10, sL[1] + 70)
        e2, h2 = R.ik(sL[0], sL[1], *grip_wrist(gl, (0.0, 1.0)), R.L['ua'], R.L['fa'], f)
        pn.line([(gl[0] - f * 20, gl[1] - 6), gl, (gl[0] + f * 26, gl[1] + 40)], (176, 150, 100), 2.6)
        _arm(pn, {'shF': sL, 'elF': e2, 'haF': h2}, 'F', O, 1, hand=None); wrap_grip(pn, h2, (0.0, 1.0), 1, O)
        head(pn, {'head': (0, -146)}, O, f, dict(torso=0, head=0), mahout_expr, (0.7 * f, 0), 0.0, t)
        pn.pop()
    pn.pop()

# ---------------- horse panic (rear and bolt recipe) ----------------
import actions as A
import props as PR

def rear_and_bolt(u):
    """Recipe for a horse shying at an elephant (BM-P074). u 0..1 over the action. Returns (rear angle deg, turn 0..1).
    Anticipation: weight shifts back (small dip forward, 0 to 0.15); rear about the hind hooves to about 38 degrees with
    ease out (0.15 to 0.45); hold (0.45 to 0.6); come down and turn away (0.6 to 1.0)."""
    if u < 0.15: return -4 * ease_io(u / 0.15), 0.0
    if u < 0.45: return lerp(-4, 38, 1 - (1 - (u - 0.15) / 0.3) ** 3), 0.0
    if u < 0.6: return 38 + 2 * math.sin((u - 0.45) / 0.15 * math.pi), 0.0
    v = (u - 0.6) / 0.4
    return lerp(38, 6, ease_io(v)), ease_io(v)

def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)

HS = 1.0
def cav_horse(pn, x, y, k, f=1, u=0.0, ph=0.0, t=0.0, expr=None, gallop=None, col=(120, 84, 56), out='rcav26', noise=0.0):
    """Roman cavalryman on his horse (BM-P074): saddle cloth, no stirrups, reins and light shield in the left hand,
    spear upright in the right. u: rear_and_bolt progress (0 = calm)."""
    deg, turn = rear_and_bolt(u) if u > 0 else (0.0, 0.0)
    ff = f if turn < 0.5 else -f
    def draw(pn_):
        def rider(pn2):
            pn2.push(8 * ff, -196, 1.0)   # true scale: horse about 1.4 m at the withers (210 units), man 1.72 m (265)
            pp = R.pose('hold', torso=16 if deg > 10 else 2, thF=70, shF=-30, thB=64, shB=-34)
            mouth = ((196 * ff - 8 * ff) / 0.8, (-212 + 212) / 0.8 - 72 + (-30 if deg > 10 else 0))
            fig(pn2, 0, 72, 1.0, ff, pp, out, expr or ('terrified' if deg > 10 else 'neutral'), t=t, shadow=False,
                spear='hasta', spear_ang=-math.pi / 2 - 0.15 * ff, spear_back=120, spear_hand=(20, -120), shield='parma', rein_to=mouth)
            pn2.pop()
        # saddle cloth only, no stirrups (Polybius 6.25)
        PR.horse(pn_, 0, 0, HS, ff, ph, gallop if gallop is not None else (1.0 if turn > 0 else 0.0), saddle=False, stirrup=False,
                 rider_near=None, col=col, head_a=-18 if deg > 10 else 0)
        pn_.push(0, 0, HS)
        pn_.poly([(ff * -46, -214), (ff * 50, -216), (ff * 54, -168), (ff * -50, -166)], fill=(150, 52, 40), outline=INK, width=2.4)
        pn_.line([(ff * -46, -176), (ff * 52, -178)], (212, 170, 80), 3)
        rider(pn_)
        if noise > 0.01:      # whinny: sound lines from the open mouth, travelling up and forward
            import emphasis as EM_
            EM_.sound_lines(pn_, ff * 238, -248, -35 if ff > 0 else -145, 0.9, noise, t)
        pn_.pop()
    pn.push(x, y, k)
    A.draw_rotated(pn, -ff * 150 * HS, 0, ff * deg, draw)
    pn.pop()
