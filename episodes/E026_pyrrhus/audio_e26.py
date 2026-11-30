"""E026 sound: voice, SFX on the measured words, light ambience (sea, wind). No music (user rule from E025). Writes mix_raw.wav."""
import json, math, os, sys, re
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
vo, sr = sf.read(os.path.join(HERE, 'audio', 'vo.wav')); assert sr == SR
WD = json.load(open(os.path.join(HERE, 'words.json')))
END = WD[-1]['e'] + 1.0; N = int(END * SR)
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
def on(word, n=1):
    c = 0
    for x in WD:
        if re.sub(r"[^a-z0-9']", '', x['w'].lower()) == word:
            c += 1
            if c == n: return x['t']
    raise KeyError(word)
rng = np.random.default_rng(26)
sfx = np.zeros(N); amb = np.zeros(N)
def add(buf, t, x, g=1.0):
    i = int(t * SR); j = min(N, i + len(x))
    if 0 <= i < N: buf[i:j] += g * x[:j - i]
def env(n, a=0.005, d=0.3): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def noise(d): return rng.standard_normal(int(d * SR))
def tone(f, d, dk=8):
    t = np.arange(int(d * SR)) / SR; return np.sin(2 * math.pi * f * t) * np.exp(-t * dk)
def whoosh(d=0.45):
    x = noise(d); n = len(x); t = np.arange(n) / n; return lp(x, 14) * np.sin(math.pi * t) ** 2
def creak(d=0.6):
    t = np.arange(int(d * SR)) / SR; f = 150 + 50 * np.sin(2 * math.pi * 2.5 * t)
    return np.sign(np.sin(2 * math.pi * np.cumsum(f) / SR)) * 0.12 * np.sin(math.pi * t / d) * (0.6 + 0.4 * rng.random(len(t)))
def mixa(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n)
    for x in xs: o[:len(x)] += x
    return o
def bronze(): return mixa(tone(620, 1.2, 3) * .5, tone(1480, 1.0, 5) * .3, tone(2350, .6, 8) * .15)
def thud(f=90): return mixa(tone(f, .35, 14) * 1.2, lp(noise(.15), 10) * env(int(.15 * SR), .001, .03))
def trumpet(d=1.1):
    t = np.arange(int(d * SR)) / SR; f = 420 + 160 * np.sin(math.pi * t / d) + 18 * np.sin(2 * math.pi * 7 * t)
    ph = 2 * math.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.25 + np.sin(2 * ph) * 0.2 + lp(noise(d), 4)[:len(t)] * 0.08 if len(noise(d)) >= len(t) else np.sign(np.sin(ph)) * 0.25
    return lp(x, 3) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.25)
def whinny(d=0.9):
    t = np.arange(int(d * SR)) / SR; f = 900 - 300 * t / d + 140 * np.sin(2 * math.pi * 11 * t)
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * 0.4 * np.sin(math.pi * t / d) * (0.7 + 0.3 * np.sin(2 * math.pi * 23 * t))
def hoof(): return thud(140) * 0.5
def roar(d=1.4): x = lp(noise(d), 9); t = np.arange(len(x)) / len(x); return x * np.sin(math.pi * t) * 0.8
def click(f=1800): a = tone(f, 0.06, 70) * 0.6; return a
def step(): return lp(noise(.08), 6) * env(int(.08 * SR), .001, .02)
def heart(): return tone(55, .25, 16) * 1.2
def stamp(): return thud(70) * 1.4 + lp(noise(.2), 3)[:int(.35 * SR)].__array__()[:int(.35*SR)].copy() * 0 if False else thud(70) * 1.4
# ambience: sea under the deck scenes, wind on the plains
t = np.arange(N) / SR
sea = lp(rng.standard_normal(N), 60) * (0.6 + 0.4 * np.sin(2 * math.pi * t / 5.5) ** 2) * 0.35
wind = lp(rng.standard_normal(N), 140) * 0.5
def span(buf, src, a, b, g):
    i, j = int(a * SR), int(min(b, END) * SR); fade = int(0.15 * SR)
    w = np.ones(j - i); w[:fade] = np.linspace(0, 1, fade); w[-fade:] = np.linspace(1, 0, fade)
    buf[i:j] += src[i:j] * w * g
span(amb, sea, 1.0, on('in'), 0.5); span(amb, sea, on('landed'), on('and', 2), 0.5); span(amb, sea, on('and', 4), on('rome', 2), 0.45)
span(amb, sea, on('a', 5), END, 0.5)
span(amb, wind, on('and', 2), on('and', 4), 0.4); span(amb, wind, on('a', 2), on('rome', 3), 0.4); span(amb, wind, on('when'), on('we'), 0.35)
# events
add(sfx, 0.02, bronze(), 0.5); add(sfx, 1.3, creak(0.8), 0.5)
for tt in (on('in'), on('roman'), on('rome', 2), on('a', 2), on('we')): add(sfx, tt - 0.12, whoosh(), 0.5)
add(sfx, on('landed'), creak(1.0), 0.5)
for i in range(4): add(sfx, on('20') + i * 0.42, thud(60), 0.5)
add(sfx, on('elephants'), trumpet(), 0.7)
add(sfx, on('seen') + 0.1, trumpet(0.8), 0.4)
add(sfx, on('they') - 0.05, whinny(), 0.7)
for i in range(6): add(sfx, on('bolted') + i * 0.11, hoof(), 0.6)
add(sfx, on('and', 3), roar(), 0.55); add(sfx, on('broke'), thud(80), 0.6)
add(sfx, on('officers'), lp(noise(1.2), 200) * 0.6, 0.4)
add(sfx, on('ship') - 0.1, creak(0.9), 0.4)
add(sfx, on('refused') + 0.45, thud(70), 0.9)                   # the door slams
for i in range(8): add(sfx, on('a') + 0.1 + i * 0.36, step(), 0.4)
add(sfx, on('no', 2), thud(110), 0.5)
ta, tb, tc, td = on('6000'), on('3500'), on('raised'), on('could', 2)
for i in range(12): add(sfx, ta + i * 0.06 + 0.25, click(1500 + 40 * i), 0.3)
for i in range(7): add(sfx, tb + i * 0.06 + 0.25, click(1300 + 40 * i), 0.3)
for i in range(12): add(sfx, tc + i * 0.05 + 0.2, step(), 0.45)
add(sfx, td, thud(60), 0.5)
add(sfx, on('congratulated'), mixa(tone(900, .15, 30) * .4, tone(1300, .15, 40) * .2), 0.6)
for i in range(3): add(sfx, on('destroy') - 0.6 + i * 0.6, heart(), 0.7)
add(sfx, on('pyrrhic'), thud(65), 1.0)
add(sfx, on('a', 5) + 0.2, creak(1.2), 0.4)
add(sfx, on('nothing'), bronze(), 0.35)
mix = vo + sfx * 0.55 + amb * 0.18          # no background music (user rule from E025)
sf.write(os.path.join(HERE, 'audio', 'mix_raw.wav'), (mix / np.abs(mix).max() * 0.8).astype(np.float32), SR); print('ok', END)
