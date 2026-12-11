import os
PROJ = os.environ.get('PROJ', '.')
import json, numpy as np, soundfile as sf
SR = 24000
T = json.load(open(os.path.join(PROJ, 'timeline.json'))); lens = T['len']; lead = T['lead']
tot = sum(lens) + 1.0; n = int(tot * SR); t = np.arange(n) / SR
voice = np.zeros(n, np.float32); starts = np.cumsum([0] + lens[:-1])
for i, st in enumerate(starts):
    w, sr = sf.read(os.path.join(PROJ, 'vo', f'l{i}.wav')); w = w.astype(np.float32)
    if w.ndim > 1: w = w.mean(1)
    a = int((st + lead) * SR); voice[a:a + len(w)] += w[:n - a]
voice /= max(1e-3, np.abs(voice).max()); voice *= .9
# organ-like pad, D dorian, slow chord changes
chords = [(146.83, 220.0, 293.66, 349.23), (130.81, 196.0, 261.63, 329.63), (146.83, 220.0, 293.66, 369.99), (110.0, 164.81, 220.0, 293.66)]
pad = np.zeros(n, np.float32)
seg = 9.0
for k in range(int(tot / seg) + 2):
    c = chords[k % 4]; a, b = int(k * seg * SR), min(n, int((k + 1) * seg * SR + 2 * SR))
    if a >= n: break
    tt = t[a:b] - k * seg
    env = np.clip(tt / 2.5, 0, 1) * np.clip((seg + 2 - tt) / 2.5, 0, 1)
    s = np.zeros(b - a, np.float32)
    for f in c:
        for h, g in ((1, 1), (2, .4), (3, .18), (4, .08)): s += g * np.sin(2 * np.pi * f * h * tt + h) / (1 + 0 * h)
    pad[a:b] += (s * env * (1 + .08 * np.sin(2 * np.pi * 5.2 * tt))).astype(np.float32)
pad /= np.abs(pad).max(); pad *= .16
# bells when each shot begins (gold lights)
bells = np.zeros(n, np.float32)
for st in starts:
    for j, f in enumerate((880, 1318.5)):
        a = int((st + .55 + j * .12) * SR); L = int(3.0 * SR); tt = np.arange(L) / SR
        b = (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.76 * tt) + .2 * np.sin(2 * np.pi * f * 5.4 * tt)) * np.exp(-tt * 2.2)
        e = min(n, a + L); bells[a:e] += (b[:e - a] * .07).astype(np.float32)
# duck pad under the voice
env = np.convolve(np.abs(voice), np.ones(int(SR * .3)) / (SR * .3), 'same'); duck = 1 - .5 * np.clip(env * 6, 0, 1)
mix = voice + pad * duck + bells
# fade out the very end
fo = int(2.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.clip(mix / max(1, np.abs(mix).max()) * .95, -1, 1)
sf.write(os.path.join(PROJ, 'audio.wav'), mix, SR); print('audio', tot)
