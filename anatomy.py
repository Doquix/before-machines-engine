"""Human body mechanics for the front on rig (user rule from E026: "apply how the body works").

The rig stays front on and simple; these rules keep every pose one a real body can hold. Full notes: docs/ANATOMY.md.

    J = anatomy.joints(p, f, hands, weight='F')     # instead of rig.joints: limits, elbow choice, balance

1. Hinges bend one way, within range. Elbow 0 to 145 degrees, knee 0 to 140, never hyperextended. A target out of
   reach straightens the limb (the hand stops short); it never stretches a segment.
2. Elbows point down and out. Of the two IK solutions, keep the one whose elbow is below the shoulder to hand line and
   on the outside of the body (away from the midline). An elbow rises above the shoulder only when the hand does.
3. A hand crosses the midline only as far as the opposite flank (about 40 units past it); farther, the shoulder
   would have to come forward, which a front on cutout cannot show, so the reach is clamped there.
4. Weight sits over a foot. Standing figures take contrapposto: the weight leg straight under the pelvis, the free leg
   relaxed with a slight knee bend and the foot out, the torso leaning a few degrees over the weight foot and the head
   tilting back the other way (no twinning).
5. Loads pull. A heavy load in one hand tilts the torso away from it and keeps that arm straight (the shoulder takes
   it); a load carried at the hands (litter poles) bends both knees a little and sets the torso upright.
6. Seated: thighs level toward the camera, knees about 90 degrees, feet flat, spine upright or slightly back.
7. Riding without stirrups: legs hang round the barrel, knees bent about 60 degrees, heels below the hips.
"""
import math
import rig as R
from lib import clamp

ELBOW = (0.0, 145.0); KNEE = (0.0, 140.0)
MIDLINE_REACH = 40.0

def limit_pose(p):
    """Clamp elbows and knees to their real range. Angles in the rig are directions (degrees from straight down,
    forward positive); flexion is the difference between the two segments of a limb."""
    p = dict(p)
    for side in ('F', 'B'):
        ua, fa = p['ua' + side], p['fa' + side]
        flex = clamp(fa - ua, *ELBOW) if fa >= ua else ELBOW[0]
        p['fa' + side] = ua + flex
        th, sh = p['th' + side], p['sh' + side]
        kf = clamp(th - sh, *KNEE) if th >= sh else KNEE[0]
        p['sh' + side] = th - kf
    return p

def contrapposto(p, weight='F', amt=1.0):
    """Weight on one leg: that leg straight under the pelvis, the free leg relaxed (knee bent, foot out), torso over
    the weight foot, head tilted back the other way."""
    p = dict(p); free = 'B' if weight == 'F' else 'F'
    sgn = 1 if weight == 'F' else -1
    p['th' + weight] = p.get('th' + weight, 0) * (1 - amt) + 2 * sgn * amt
    p['sh' + weight] = p.get('sh' + weight, 0) * (1 - amt)
    p['th' + free] = p.get('th' + free, 0) * (1 - amt) - 9 * sgn * amt
    p['sh' + free] = p['th' + free] - 10 * amt                  # relaxed knee: the shin swings back from the thigh
    p['torso'] = p.get('torso', 0) + 3 * sgn * amt
    p['head'] = p.get('head', 0) - 5 * sgn * amt
    return p

def bear_load(p, knees=8.0):
    """Load held at the hands (litter poles, a basket): knees soften, torso upright."""
    p = dict(p)
    for side in ('F', 'B'):
        p['sh' + side] = p.get('th' + side, 0) - knees
    p['torso'] = p.get('torso', 0) * 0.3
    return p

def _ik(sh, target, side, f, mid_x):
    l1, l2 = R.L['ua'], R.L['fa']
    tx, ty = target
    # rule 3: no reach past the opposite side of the chest
    out_sign = (1 if side == 'F' else -1) * f            # +1 means this arm's outside is screen right
    lim = mid_x - out_sign * MIDLINE_REACH
    if out_sign > 0: tx = max(tx, lim)
    else: tx = min(tx, lim)
    best = None
    for s in (1, -1):
        e, h = R.ik(sh[0], sh[1], tx, ty, l1, l2, s)
        # rule 2: elbow below the shoulder to hand line, and on the outside of the arm
        dx, dy = h[0] - sh[0], h[1] - sh[1]
        cross = dx * (e[1] - sh[1]) - dy * (e[0] - sh[0])
        below = (e[1] - (sh[1] + dy * ((e[0] - sh[0]) / dx if abs(dx) > 1e-3 else 0.5))) if abs(dx) > 1e-3 else 0.0
        outside = (e[0] - sh[0]) * out_sign
        score = (e[1] - min(sh[1], h[1])) * 1.0 + outside * 0.35     # down first, then out
        if h[1] < sh[1] - 10: score = -e[1]            # hand above the shoulder: the elbow may rise
        if best is None or score > best[0]: best = (score, e, h)
    return best[1], best[2]

def joints(p, f=1, hands=None, weight=None, legs=1.0):
    """rig.joints with the anatomy rules: limits, contrapposto (weight 'F' or 'B'), elbow choice and midline reach."""
    if isinstance(p, str): p = R.POSES[p]
    if weight: p = contrapposto(p, weight)
    p = limit_pose(p)
    J = R.joints(p, f, legs=legs)
    if hands:
        mid_x = J['neck'][0]
        for side in ('F', 'B'):
            if hands.get(side) is not None:
                J['el' + side], J['ha' + side] = _ik(J['sh' + side], hands[side], side, f, mid_x)
            if hands.get('el' + side) is not None:
                # forearm pointing toward the camera: upper arm hangs at the side, the forearm is drawn foreshortened
                J['el' + side] = hands['el' + side]; J['ha' + side] = hands[side]
    return J
