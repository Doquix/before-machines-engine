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
import rig as R, rig_cutout as C, faces as F2, mesh3d as M, world25 as W25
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

def mesh_here(pn, m, lx, ly, Rm, s=1.0, dz=0.0):
    """Draw a 3D mesh at the pen's local point (lx, ly): works on flat scenes and inside world25 cards."""
    a, b, c = pn.T
    M.draw_mesh(pn, FLAT, m, (b + lx * a, c + ly * a, dz * a), Rm, scale=a * s)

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
        S('linen', [(-31, 10), (-12, 2), (12, 2), (32, 8), (36, 40), (34, 96), (44, 120), (42, 176), (-42, 176), (-44, 120), (-34, 96), (-33, 40)]),
        S('linen_sh', [(-31, 10), (-33, 40), (-34, 96), (-44, 120), (-42, 176), (-26, 176), (-24, 122), (-22, 96), (-22, 40)], w=0),
        S('linen2', [(-33, 44), (32, 4), (37, 16), (-26, 62)], w=2.2),
        S('fold', [(-20, 58), (28, 20)], False, 1.8), S('fold', [(-10, 120), (-14, 172)], False, 1.8), S('fold', [(8, 122), (10, 172)], False, 1.8),
        S('fold', [(26, 120), (30, 172)], False, 1.8), S('fold', [(-34, 100), (34, 102)], False, 1.6)]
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

# ---------------- figure ----------------
def _arm(pn, J, side, O, f, hand='hand'):
    sh_, el_, ha_ = J['sh' + side], J['el' + side], J['ha' + side]
    C.draw_part(pn, 'upper_arm', sh_, el_, f, O)
    C.draw_part(pn, 'forearm', el_, ha_, f, O)
    if O.get('cloth') and not O.get('bare_chest'): C.draw_part(pn, 'sleeve', sh_, el_, f, O)
    if hand: C.draw_part(pn, hand, ha_, (ha_[0] + (ha_[0] - el_[0]), ha_[1] + (ha_[1] - el_[1])), f, O)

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

def fig(pn, x, y, k, f=1, p='idle', out='pyrrhus26', expr='neutral', look=(0.7, 0), blink=0.0, t=0.0, shadow=True,
        shield=None, spear=None, spear_ang=None, spear_hand=(36, -150), spear_back=None, held_helmet=False, hands_in=None, wind=0.0, legs_off=False):
    """One E026 figure on the cutout rig v2, front on. shield: 'scutum' (anatomical left forearm, grip behind the boss) or
    'pelta' (neck strap, covering the left shoulder; the left hand comes out past the rim on the sarissa). spear:
    'hasta' or 'sarissa' in the anatomical right hand (screen left arm when f = 1), drawn before the fist so it wraps the
    shaft. held_helmet: Pyrrhus carries the horned helmet under the LEFT arm at the hip (BM-P071 CARRY line)."""
    O = C.OUT2[out]
    if isinstance(p, str): p = R.POSES[p]
    p = dict(p); p['torso'] = p.get('torso', 0) + 1.0 * math.sin(t * 2.3 + x * 0.011)
    sS = 'F' if f == 1 else 'B'; sW = 'B' if sS == 'F' else 'F'          # shield side (anatomical left) is screen right
    J0 = R.joints(p, f); hands = {}
    if spear is not None:
        hands[sW] = (J0['sh' + sW][0] - f * spear_hand[0] * 0.2, spear_hand[1])
    if shield == 'scutum':
        hands[sS] = (J0['sh' + sS][0] + 12, J0['sh' + sS][1] + 44)
    if shield == 'pelta' and spear == 'sarissa':
        hands[sS] = (J0['sh' + sS][0] - 4, J0['sh' + sS][1] + 52)
    if held_helmet:
        hands[sS] = (J0['sh' + sS][0] + 16, J0['pelvis'][1] - 30)
    if hands_in: hands.update(hands_in)
    J = R.joints(p, f, hands=hands or None)
    pn.push(x, y, k)
    if shadow: pn.ell(f * 6, 3, 50, 9, fill=(20, 14, 10, 70))
    nk, pe = J['neck'], J['pelvis']
    if O.get('cloak_on'):
        sway = wind * 6 * math.sin(t * 3.1 + x * 0.01)
        C.draw_part(pn, 'cloak_b', nk, (pe[0] + sway, pe[1]), 1, O)
    # spear first when it runs behind the body (sarissa held low at the right side)
    gS = None
    if spear is not None:
        g = J['ha' + sW]; ang = spear_ang if spear_ang is not None else -math.pi / 2
        back = spear_back if spear_back is not None else max(40.0, -g[1] + 6)
        mesh_here(pn, spear_for(spear, back), g[0], g[1], M.rot(0, 0, ang), 1.0, dz=-4)
    if not legs_off:
        _leg(pn, J, 'B', O, f); _leg(pn, J, 'F', O, f)
    # shield arm behind the scutum is hidden by it
    if shield == 'scutum': _arm(pn, J, sS, O, f, hand=None)
    C.draw_part(pn, 'torso', nk, pe, f, O)
    if O.get('toga'):
        C.draw_part(pn, 'toga_seat', nk, pe, 1, O)
    else:
        if O.get('cloth') and not O.get('bare_chest'): C.draw_part(pn, 'chiton', nk, pe, f, O)
        if O.get('bare_chest'):       # hip wrap only
            hip = [(-30, 66), (30, 66), (33, 112), (-33, 112)]
            pn.poly([(nk[0] + a_, nk[1] + b_) for a_, b_ in hip], fill=O['cloth'], outline=INK, width=2.6)
            pn.poly([(nk[0] + a_, nk[1] + b_) for a_, b_ in [(-30, 66), (-18, 66), (-20, 112), (-33, 112)]], fill=shade(O['cloth'], .16))
            pn.line([(nk[0] - 30, nk[1] + 70), (nk[0] + 30, nk[1] + 70)], O['belt'], 4)
        if O.get('armour'): C.draw_part(pn, O['armour'], nk, pe, f, O)
    if O.get('cloak_on'): C.draw_part(pn, 'cloak_f', nk, pe, 1, O)
    # weapon arm and fist over the shaft
    if spear is not None:
        _arm(pn, J, sW, O, f, hand=None)
        el, ha = J['el' + sW], J['ha' + sW]
        C.draw_part(pn, 'fist', ha, (ha[0] + (ha[0] - el[0]) * .3, ha[1] + 12), f, O)
    elif shield != 'scutum' and not held_helmet and not (hands_in and sW in hands_in and hands_in.get('fist' + sW)):
        _arm(pn, J, sW, O, f, hand='hand')
    elif hands_in and hands_in.get('fist' + sW):
        _arm(pn, J, sW, O, f, hand='fist')
    # shield side
    if shield == 'scutum':
        el, ha = J['el' + sS], J['ha' + sS]
        mesh_here(pn, M.get('scutum'), lerp(el[0], ha[0], .55) + 6, lerp(el[1], ha[1], .55) + 4, M.rot(-0.25, 0, 0), 0.62, dz=-30)
    elif shield == 'pelta':
        _arm(pn, J, sS, O, f, hand='fist' if spear == 'sarissa' else 'hand')
        s_ = J['sh' + sS]
        pn.line([(nk[0] - 16, nk[1] + 2), (s_[0] + 4, s_[1] + 10)], (96, 64, 38), 3.0)      # neck strap (telamon)
        mesh_here(pn, M.get('pelta'), s_[0] + 4, s_[1] + 22, M.rot(-0.3, 0, 0), 0.62, dz=-30)
        if spear == 'sarissa':       # the left hand comes out past the rim onto the shaft
            el, ha = J['el' + sS], J['ha' + sS]
            C.draw_part(pn, 'fist', ha, (ha[0] + (ha[0] - el[0]) * .3, ha[1] + 12), f, O)
    elif held_helmet:
        _arm(pn, J, sS, O, f, hand=None)
        ha = J['ha' + sS]
        mesh_here(pn, M.get('pyr_helmet'), ha[0] + 8, ha[1] - 18, M.rot(2.4, 0.25, 0.5), 0.55, dz=-20)
        el = J['el' + sS]
        C.draw_part(pn, 'hand', ha, (ha[0] + (ha[0] - el[0]), ha[1] + (ha[1] - el[1])), f, O)
    else:
        _arm(pn, J, sS, O, f, hand='hand')
    if O.get('cloak_on'):          # the drape falls over the left upper arm
        s_ = J['sh' + sS]
        pn.poly([(s_[0] - 9, s_[1] - 4), (s_[0] + 11, s_[1] - 2), (s_[0] + 13, s_[1] + 30), (s_[0] - 6, s_[1] + 34)],
                fill=O['cloak'], outline=INK, width=2.6)
        pn.poly([(s_[0] - 9, s_[1] - 4), (s_[0] - 2, s_[1] - 3), (s_[0] - 1, s_[1] + 33), (s_[0] - 6, s_[1] + 34)], fill=shade(O['cloak'], .16))
    head(pn, J, O, f, p, expr, look, blink, t)
    pn.pop()
    W_ = lambda pt: (x + pt[0] * k, y + pt[1] * k)
    return dict(J=J, W=W_)

SEAT = dict(torso=0, head=0, uaF=12, faF=40, uaB=-12, faB=-40, thF=86, shF=-4, thB=-86, shB=4)   # seated, thighs toward camera

def appius_in_litter(pn, x, y, k, t=0.0, speak=0.0, expr='determined', bearers=True, step=0.0):
    """Appius seated in the litter, carried by his two sons (BM-P075). The litter is shown sideways with front on
    bearers (simplification, as BM-P023). speak 0..1 raises his right hand. y is the ground line."""
    pn.push(x, y, k)
    lift = 2.5 * math.sin(step * math.pi * 2)
    if bearers:
        for i, (bx, o) in enumerate(((-200, 'son26a'), (200, 'son26b'))):
            ph = step + i * 0.5
            pp = R.pose('idle', torso=2, thF=8 * math.sin(ph * 2 * math.pi), thB=-8 * math.sin(ph * 2 * math.pi), shF=4, shB=-4)
            fig(pn, bx, 0, 1.0, 1, pp, o, 'determined', t=t,
                hands_in={'F': (34, -150), 'B': (-34, -150), 'fistF': True, 'fistB': True})
    # litter on the poles at the bearers' hand height
    mesh_here(pn, M.get('litter'), 0, -168 + lift, M.rot(0.0, 0.12, 0), 1.0, dz=-10)
    # Appius seated in the chair (front on), feet on the seat box edge
    J = R.joints(R.pose('idle', torso=-2, uaF=14 + 120 * speak, faF=6 + 40 * speak, thF=0, thB=0), 1)
    pn.push(0, -168 + lift - 44, 1.0)
    O = C.OUT2['appius26']; nk, pe = (0, -100), (0, 0)
    C.draw_part(pn, 'torso', nk, pe, 1, O)
    C.draw_part(pn, 'toga_seat', nk, pe, 1, O)
    Jh = {'neck': nk, 'shF': (28, -100 + R.SHO_Y), 'shB': (-28, -100 + R.SHO_Y)}
    a1 = math.radians(14 + 120 * speak); a2 = math.radians(20 + 70 * speak)
    sB = Jh['shB']; el = (sB[0] - math.sin(a1) * 38.5, sB[1] + math.cos(a1) * 38.5); ha = (el[0] - math.sin(a2) * 37, el[1] + math.cos(a2) * 37)
    C.draw_part(pn, 'upper_arm', sB, el, 1, O); C.draw_part(pn, 'forearm', el, ha, 1, O)
    C.draw_part(pn, 'hand', ha, (ha[0] + (ha[0] - el[0]), ha[1] + (ha[1] - el[1])), 1, O)
    sF = Jh['shF']; elF = (sF[0] + 6, sF[1] + 36); haF = (sF[0] - 2, sF[1] + 70)
    C.draw_part(pn, 'hand', haF, (haF[0], haF[1] + 12), 1, O)
    hd = {'head': (0, -100 - 46)}
    head(pn, hd, O, 1, dict(torso=0, head=0), expr, (0, 0), 1.0, t)
    pn.pop(); pn.pop()

# ---------------- war elephant (BM-P072), detailed 2D animal ----------------
EL = (128, 124, 122); EL_D = (104, 100, 100); EL_L = (150, 146, 142); IVORY = (236, 226, 200); NAIL = (214, 204, 186)
CLOTH = (150, 40, 36); CLOTH_T = (212, 170, 80)
from props import smooth, _taper

def war_elephant(pn, x, y, k, f=1, ph=0.0, walk=0.0, trunk=0.0, ear=0.0, tower=True, mahout=True, t=0.0, eye='calm',
                 crew_out=('epi26a', 'epi26b'), mahout_expr='determined'):
    """Asian war elephant with saddle cloth, small wooden tower and mahout (Capena plate, Villa Giulia 23949).
    Side view facing f. ph: walk phase 0..1, walk: 0 stands, 1 walks. trunk: 0 hangs, 1 raised (trumpeting).
    ear: 0..1 flare. eye: 'calm' or 'wild'. y is the ground line. About 2.7 m at the shoulder (416 units)."""
    pn.push(x, y, k)
    w2 = 2 * math.pi
    bob = -5 * walk * math.sin(w2 * ph * 2)
    X = lambda px: px * f
    def P(pts): return [(X(a), b + bob) for a, b in pts]
    def leg(hx, o, far, hind):
        u = w2 * (ph + o); sw = walk * math.sin(u); lift_ = walk * max(0.0, math.cos(u)) * 16
        col = EL_D if far else EL
        top = (hx, -300 + bob); foot = (hx + sw * 30, -lift_)
        knee = (lerp(top[0], foot[0], .5) + (6 if hind else -4) + sw * 6, -150 - lift_ * .5)
        _taper(pn, [(X(a), b) for a, b in (top, knee, foot)], 96 if hind else 88, 78, col, 3.0)
        fx = X(foot[0])
        pn.ell(fx, foot[1] - 5, 42, 8, fill=shade(col, .12), outline=INK, width=2.6)
        for i in range(3 if far else 4):
            pn.ell(fx + f * (-15 + i * 11), foot[1] - 9, 5.0, 6.2, fill=NAIL, outline=INK, width=1.5)
        for j in range(5):
            v = 0.2 + 0.15 * j; yy = lerp(top[1], foot[1], v) + 10; xx = X(lerp(top[0], foot[0], v))
            pn.line([(xx - 28, yy), (xx - 10, yy + 3), (xx + 10, yy + 2), (xx + 26, yy - 2)], shade(col, .22), 1.2, caps=True)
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
        elR = (sR[0] + f * 4, sR[1] + 36); haR = (sR[0] + f * 30, sR[1] + 42)
        pn.line([(haR[0] - f * 6, haR[1] + 12), (haR[0] + f * 54, haR[1] - 30)], INK, 6)
        pn.line([(haR[0] - f * 6, haR[1] + 12), (haR[0] + f * 54, haR[1] - 30)], (150, 108, 66), 3.4)
        gx, gy = haR[0] + f * 54, haR[1] - 30
        pn.line([(gx, gy), (gx + f * 9, gy - 5), (gx + f * 5, gy + 7)], (112, 116, 124), 3.0)     # ankus point and hook
        C.draw_part(pn, 'upper_arm', sR, elR, 1, O); C.draw_part(pn, 'forearm', elR, haR, 1, O)
        C.draw_part(pn, 'fist', haR, (haR[0] + f * 10, haR[1] + 8), 1, O)
        elL = (sL[0] + f * 4, sL[1] + 34); haL = (sL[0] + f * 10, sL[1] + 64)
        C.draw_part(pn, 'upper_arm', sL, elL, 1, O); C.draw_part(pn, 'forearm', elL, haL, 1, O)
        C.draw_part(pn, 'fist', haL, (haL[0], haL[1] + 12), 1, O)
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

def cav_horse(pn, x, y, k, f=1, u=0.0, ph=0.0, t=0.0, expr=None):
    """Roman cavalryman on his horse (BM-P074): saddle cloth, no stirrups, reins and light shield in the left hand,
    spear upright in the right. u: rear_and_bolt progress (0 = calm)."""
    deg, turn = rear_and_bolt(u) if u > 0 else (0.0, 0.0)
    ff = f if turn < 0.5 else -f
    def draw(pn_):
        def rider(pn2):
            pn2.push(8 * ff, -212, 0.8)
            pp = R.pose('hold', torso=-8 if deg > 10 else 2, thF=70, shF=-30, thB=64, shB=-34)
            fig(pn2, 0, 72, 1.0, ff, pp, 'rcav26', expr or ('terrified' if deg > 10 else 'neutral'), t=t, shadow=False,
                spear='hasta', spear_ang=-math.pi / 2 - 0.15 * ff, spear_back=120, spear_hand=(20, -96),
                hands_in={('F' if ff == 1 else 'B'): (ff * 26, -96)})
            pn2.pop()
        # saddle cloth only, no stirrups (Polybius 6.25)
        PR.horse(pn_, 0, 0, 0.62, ff, ph, 1.0 if turn > 0 else 0.0, saddle=False, stirrup=False, rider_near=None, col=(120, 84, 56),
                 head_a=-18 if deg > 10 else 0)
        pn_.push(0, 0, 0.62)
        pn_.poly([(ff * -46, -214), (ff * 50, -216), (ff * 54, -168), (ff * -50, -166)], fill=(150, 52, 40), outline=INK, width=2.4)
        pn_.line([(ff * -46, -176), (ff * 52, -178)], (212, 170, 80), 3)
        rider(pn_)
        pn_.pop()
    pn.push(x, y, k)
    A.draw_rotated(pn, -ff * 93, 0, ff * deg, draw)
    pn.pop()
