"""E025 sound: SFX on the measured words, a pentatonic plucked bed, ducked under the voice. Writes mix_raw.wav."""
import json, math, os, sys, re
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SR = 48000
vo, sr = sf.read(os.path.join(HERE, 'vo_orig.wav')); assert sr == SR
WD = json.load(open(os.path.join(HERE, 'words_raw.json')))
END = WD[-1]['e'] + 1.0; N = int(END * SR)
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
def on(word, n=1):
    c = 0
    for x in WD:
        if re.sub(r"[^a-z']", '', x['w'].lower()) == word:
            c += 1
            if c == n: return x['t']
rng = np.random.default_rng(25)
sfx = np.zeros(N); mus = np.zeros(N)
def add(buf, t, x, g=1.0):
    i = int(t * SR); j = min(N, i + len(x))
    if 0 <= i < N: buf[i:j] += g * x[:j - i]
def env(n, a=0.005, d=0.3): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def noise(d): return rng.standard_normal(int(d * SR))
def tone(f, d, dk=8):
    t = np.arange(int(d * SR)) / SR; return np.sin(2 * math.pi * f * t) * np.exp(-t * dk)
def click(f=2200):
    a = tone(f, 0.08, 60) * 0.6; b = lp(noise(0.08), 2) * env(int(.08 * SR), .001, .01) * 0.5; n = min(len(a), len(b)); return a[:n] + b[:n]
def woodknock(): return tone(380, 0.2, 25) + tone(760, 0.2, 40) * .4 + lp(noise(.2), 6)[:int(.2*SR)] * env(int(.2 * SR), .001, .02)
def creak(d=0.4):
    t = np.arange(int(d * SR)) / SR; f = 180 + 60 * np.sin(2 * math.pi * 3 * t)
    return np.sign(np.sin(2 * math.pi * np.cumsum(f) / SR)) * 0.15 * np.sin(math.pi * t / d) * (0.6 + 0.4 * rng.random(len(t)))
def twang():
    t = np.arange(int(.5 * SR)) / SR; a = np.sin(2 * math.pi * (140 + 60 * np.exp(-t * 20)) * t) * np.exp(-t * 9); b = 0.3 * tone(560, .3, 18); a[:len(b)] += b; return a
def zip_(d=0.25):
    x = noise(d); x = x - lp(x, 3); t = np.arange(len(x)) / len(x); return x * np.sin(math.pi * t) ** 2 * 0.5
def thunk():
    a = tone(110, .35, 18) * 1.2; b = lp(noise(.15), 8) * env(int(.15 * SR), .001, .03); a[:len(b)] += b; return a
def whoosh(d=0.45):
    x = noise(d); n = len(x); t = np.arange(n) / n; return lp(x, 14) * np.sin(math.pi * t) ** 2
def metal(): return tone(1300, .3, 14) * .5 + tone(2100, .3, 20) * .3
# hook: farmhouse
add(sfx, 0.05, woodknock(), 0.35)
add(sfx, on('grab'), metal(), 0.6); add(sfx, on('grab') + 0.05, woodknock(), 0.4)
for t in (on('ming'), on('push'), on('same', 2) - 0.08): add(sfx, t - 0.12, whoosh(), 0.5)
# magazine filling: one tick per bolt
t0 = on('a', 2)
for i in range(10): add(sfx, t0 + 0.05 + (on('ten') + 0.25 - t0) * (i + 1) / 10, click(1500 + 80 * i), 0.35)
add(sfx, on('lever', 2), woodknock(), 0.5)
add(sfx, on('push') + 0.1, creak(0.9), 0.6); add(sfx, on('caught') - 0.05, click(), 0.9)
add(sfx, on('pull') + 0.05, creak(1.6), 0.6)
add(sfx, on('dropped'), woodknock(), 0.7)
add(sfx, on('at') + 0.05, creak(1.0), 0.5)
add(sfx, on('slipped') - 0.08, twang(), 0.9); add(sfx, on('slipped'), zip_(0.6), 0.6); add(sfx, on('fired'), thunk(), 0.9)
add(sfx, on('trigger') - 0.1, click(900), 0.4)
tc = on('by', 2) - 0.2
for c in range(3):
    b = tc + c * 1.75
    add(sfx, b, creak(0.4), 0.4); add(sfx, b + 0.5, click(), 0.6); add(sfx, b + 1.22, twang(), 0.6); add(sfx, b + 1.4, thunk(), 0.5)
add(sfx, on('with') + 0.1, twang(), 0.5); add(sfx, on('with') + 0.15, zip_(1.6), 0.4); add(sfx, on('meters'), thunk(), 0.4)
add(sfx, on('poisoning'), lp(noise(.3), 30) * env(int(.3 * SR), .01, .1), 0.6)
add(sfx, on('or') + 0.15, creak(1.0), 0.4); add(sfx, on('defend'), tone(220, 1.0, 3) * 0.3, 0.6)
# night crickets under the ending
t = np.arange(N) / SR
crick = np.sin(2 * math.pi * 4400 * t) * (np.sin(2 * math.pi * 28 * t) > 0.6) * (np.sin(2 * math.pi * 0.7 * t) > 0)
i0 = int(on('it', 4) * SR); sfx[i0:] += crick[i0:] * 0.03
# music: pentatonic plucks over a soft drone (D gong mode)
drone = 0.5 * np.sin(2 * math.pi * 73.42 * t) + 0.3 * np.sin(2 * math.pi * 110.0 * t)
mus += drone * 0.12 * (0.6 + 0.4 * np.sin(2 * math.pi * t / 7) ** 2)
def pluck(f, d=1.4):
    n = int(d * SR); L = int(SR / f); buf = rng.uniform(-1, 1, L); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % L]; buf[i % L] = 0.995 * 0.5 * (buf[i % L] + buf[(i + 1) % L])
    return out
NOTES = [293.66, 329.63, 369.99, 440.0, 493.88, 587.33]
seq = [0, 2, 3, 5, 4, 3, 2, 0, 1, 3, 4, 3]
tt = on('ming'); i = 0
while tt < END - 1.2:
    add(mus, tt, pluck(NOTES[seq[i % len(seq)]]), 0.25); tt += 0.9; i += 1
ve = np.sqrt(lp(vo ** 2, int(0.05 * SR))); ve /= ve.max()
duck = lp(1 - 0.6 * np.clip(ve * 4, 0, 1), int(0.08 * SR))
mix = vo + sfx * 0.55          # no background music (user rule from E025)
sf.write(os.path.join(HERE, 'mix_raw.wav'), (mix / np.abs(mix).max() * 0.8).astype(np.float32), SR); print('ok', END)
