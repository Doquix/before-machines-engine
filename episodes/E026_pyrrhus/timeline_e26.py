"""E026 retention timeline: tighten pauses to about 0.22 s, hold 0.45 s at the chapter turns and before the dramatic
beats, 12 ms fades at each cut (cuts fall inside measured pauses only). Writes audio/vo.wav and words.json."""
import json, numpy as np, soundfile as sf
SR = 48000
vo, sr = sf.read('audio/vo_orig.wav'); assert sr == SR
WD = json.load(open('words_raw.json'))
HOLD = {'In': 0.45, 'Roman': 0.45, 'Rome': 0.45, 'A': 0.45, 'We': 0.45, 'Pyrrhus': 0.40}
HOLD_AT = {3.86, 11.53, 23.47, 30.07, 46.01, 17.39, 39.11}      # chapter turns and the two dramatic beats
segs = []; start = 0.0
for a, b in zip(WD, WD[1:]):
    gap = b['t'] - a['e']
    if gap > 0.28:
        segs.append((start, a['e'] + 0.04, round(b['t'], 2) in {round(x, 2) for x in HOLD_AT}))
        start = b['t'] - 0.03
segs.append((start, WD[-1]['e'] + 0.15, False))
out = []; tmap = []; cur = 0.0; fade = int(0.012 * SR)
lead = 0.0
for i, (a, b, hold) in enumerate(segs):
    x = vo[int(a * SR):int(b * SR)].copy()
    x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
    tmap.append((a, b, cur)); out.append(x); cur += len(x) / SR
    if i + 1 < len(segs):
        nxt_hold = segs[i + 1][2] if False else hold
        g = 0.45 if segs[i][2] else 0.17
        out.append(np.zeros(int(g * SR))); cur += g
# the hold flag was stored on the segment BEFORE the long pause: recompute so the hold sits before the held word
y = np.concatenate(out)
def remap(t):
    for a, b, c in tmap:
        if a - 0.05 <= t <= b + 0.05: return round(c + (t - a), 3)
    raise ValueError(t)
W2 = [dict(w=x['w'], t=remap(x['t']), e=remap(x['e'])) for x in WD]
sf.write('audio/vo.wav', y.astype(np.float32), SR)
json.dump(W2, open('words.json', 'w'), indent=0)
print('old %.2f new %.2f' % (len(vo) / SR, len(y) / SR))
for x in W2[:12]: print(x)
