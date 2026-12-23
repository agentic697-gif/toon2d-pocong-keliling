"""Synthesised sound effects (numpy only, original, nothing downloaded) timed to word onsets.

`sfx.json` in the project folder is a list of cues:
  {"type": "knocks", "w": 48, "off": 0.5, "gain": -3, "pan": 0.0, ...}
  "w" = word index (cue starts at that word's onset + off seconds); or "t" = absolute seconds.
  beds (wind, crickets, fire, birds, hum, heartbeat, steps) also take "w2" / "t2" (end) or "dur".
build_sfx(project, duration) -> path of a stereo 48 kHz wav (the mixer ducks it under the voice).
Types: boom hit knocks scratch whoosh slap gun creak eerie ha choir bell glass swell riser zap
       wind crickets fire birds hum heartbeat steps
"""
import json
import os
import wave

import numpy as np

SR = 48000
_rs = np.random.RandomState(7)


def _t(n):
    return np.arange(int(n * SR)) / SR


def _env(n, a=0.005, d=0.2, curve=4.0):
    t = _t(n)
    e = np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t * curve / max(d, 1e-3))
    return e


def _noise(n):
    return _rs.uniform(-1, 1, int(n * SR))


def _lp(x, fc):
    """2nd-order-ish low-pass via FFT."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


def _hp(x, fc):
    return x - _lp(x, fc)


def _bp(x, f0, q=2.0):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    H = 1.0 / np.sqrt(1 + (q * (f / f0 - f0 / np.maximum(f, 1e-3))) ** 2)
    return np.fft.irfft(X * H, len(x))


def _reverb(x, t60=1.6, mix=0.3):
    n = int(t60 * SR)
    ir = _rs.uniform(-1, 1, n) * np.exp(-np.arange(n) / SR * 6.9 / t60)
    ir[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)
    y /= (np.max(np.abs(y)) + 1e-9) / (np.max(np.abs(x)) + 1e-9)
    out = np.zeros(L)
    out[:len(x)] += x * (1 - mix)
    out += y * mix
    return out


def _fade(x, a=0.05, b=0.05):
    n = len(x)
    na, nb = min(n, int(a * SR)), min(n, int(b * SR))
    if na:
        x[:na] *= np.linspace(0, 1, na)
    if nb:
        x[-nb:] *= np.linspace(1, 0, nb)
    return x


# ----------------------------------------------------------------------------- one-shots
def boom(c):
    d = c.get('dur', 1.8)
    t = _t(d)
    f = 62 * np.exp(-t * 1.2) + 34
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(d, 0.004, 0.9, 5)
    x += _lp(_noise(d), 260) * _env(d, 0.002, 0.25, 6) * 0.8
    return _reverb(x, 1.8, 0.35)


def hit(c):
    d = c.get('dur', 0.9)
    t = _t(d)
    x = np.sin(2 * np.pi * 88 * t) * _env(d, 0.003, 0.35, 5) + 0.5 * np.sin(2 * np.pi * 131 * t) * _env(d, 0.003, 0.25, 5)
    x += _lp(_noise(d), 900) * _env(d, 0.001, 0.08, 6) * 0.6
    return _reverb(x, 1.2, 0.3)


def knocks(c):
    n = c.get('n', 3)
    gap = c.get('gap', 0.42)
    out = np.zeros(int((gap * n + 0.6) * SR))
    for i in range(n):
        d = 0.35
        t = _t(d)
        k = np.sin(2 * np.pi * (170 - 40 * t * 3) * t) * _env(d, 0.001, 0.07, 5)
        k += _bp(_noise(d), 700, 3) * _env(d, 0.0005, 0.03, 7) * 1.4
        k += np.sin(2 * np.pi * 95 * t) * _env(d, 0.002, 0.12, 5) * 0.8
        s = int(i * gap * SR)
        out[s:s + len(k)] += k * (1.0 if i < n - 1 else 0.7)
    return _reverb(out, 0.7, 0.18)


def scratch(c):
    d = c.get('dur', 1.3)
    x = _hp(_noise(d), 1800)
    t = _t(d)
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (14 + 4 * np.sin(t * 5)) * t))
    am = _lp(am, 40)
    x = _bp(x, 3200, 0.8) * am * (0.4 + 0.6 * _env(d, 0.05, d, 1.0))
    return _fade(x, 0.03, 0.25)


def whoosh(c):
    d = c.get('dur', 0.8)
    n = _noise(d)
    t = _t(d)
    out = np.zeros_like(t)
    for f0 in (500, 900, 1600):
        out += _bp(n, f0, 1.2) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return out * 0.7


def slap(c):
    d = 0.5
    t = _t(d)
    x = _hp(_noise(d), 1500) * _env(d, 0.0005, 0.03, 7) * 1.2
    x += _bp(_noise(d), 600, 1.5) * _env(d, 0.001, 0.05, 6)
    x += np.sin(2 * np.pi * 140 * t) * _env(d, 0.001, 0.08, 6) * 0.6
    return _reverb(x, 0.6, 0.18)


def gun(c):
    d = 2.2
    x = _noise(d) * _env(d, 0.0005, 0.5, 6)
    x = _lp(x, 3500)
    x += np.sin(2 * np.pi * 48 * _t(d)) * _env(d, 0.001, 0.4, 6) * 0.7
    return _reverb(x, 2.2, 0.5)


def creak(c):
    d = c.get('dur', 1.4)
    t = _t(d)
    f = 120 + 90 * np.sin(np.pi * t / d) + 18 * np.sin(2 * np.pi * 7 * t)
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1.0) - 1
    x = _bp(saw, 520, 4) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * t) ** 2) * np.sin(np.pi * t / d) ** 0.6
    return x * 1.2


def eerie(c):
    """breathy whispering voice: drifting formants on noise + a thin wavering tone."""
    d = c.get('dur', 2.2)
    t = _t(d)
    n = _noise(d)
    out = np.zeros_like(t)
    for f0, g in ((420, 1.0), (900, 0.7), (2300, 0.4)):
        a = 0.5 + 0.5 * np.sin(2 * np.pi * (0.6 + f0 / 3000) * t)      # drifting formant = crossfade of two bands
        out += (_bp(n, f0 * 0.8, 5) * a + _bp(n, f0 * 1.25, 5) * (1 - a)) * g
    syl = 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * 3.1 * t + 1.5), 0, 1)
    tone = np.sin(2 * np.pi * np.cumsum(330 + 6 * np.sin(2 * np.pi * 5 * t) + 40 * np.sin(2 * np.pi * 0.4 * t)) / SR) * 0.10
    x = (out * 1.4 + tone) * syl * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.2
    return _reverb(x, 2.5, 0.45)


def ha(c):
    """spooky cackle: a run of 'ha' bursts, pitch rising, formant /a/."""
    n = c.get('n', 6)
    gap = 0.2
    out = np.zeros(int((n * gap + 1.0) * SR))
    for i in range(n):
        d = 0.17
        t = _t(d)
        f = (210 + 14 * i) * (1.0 + 0.2 * np.exp(-t * 30))
        ph = np.cumsum(f) / SR
        src = 2 * (ph % 1.0) - 1
        v = _bp(src, 800, 4) + 0.7 * _bp(src, 1250, 5) + 0.3 * _bp(src, 2600, 5)
        v += _hp(_noise(d), 3000) * 0.15
        v *= np.sin(np.pi * t / d) ** 0.7 * (1.0 - 0.07 * i)
        s = int(i * gap * SR)
        out[s:s + len(v)] += v
    return _reverb(out * 1.6, 2.0, 0.4)


def choir(c):
    """slow eerie hymn: detuned voices in a minor phrase with a shared wobble."""
    d = c.get('dur', 3.0)
    t = _t(d)
    notes = [220.0, 261.63, 246.94, 220.0, 196.0, 220.0]
    out = np.zeros_like(t)
    seg = d / len(notes)
    for k in range(3):
        det = 1 + (k - 1) * 0.006
        f = np.zeros_like(t)
        for i, nf in enumerate(notes):
            a, b = int(i * seg * SR), int((i + 1) * seg * SR) if i < len(notes) - 1 else len(t)
            f[a:b] = nf * (2 if k == 2 else 1) * det
        f = _lp(f, 6)                                    # glide between notes
        vib = 1 + 0.012 * np.sin(2 * np.pi * 5.2 * t + k)
        ph = np.cumsum(f * vib) / SR
        out += sum(np.sin(2 * np.pi * ph * h) / h for h in (1, 2, 3, 4)) * 0.2
    out *= np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.8
    out = _bp(out, 900, 0.5) * 1.2
    return _reverb(out, 3.0, 0.5)


def bell(c):
    d = c.get('dur', 5.0)
    t = _t(d)
    base = c.get('f', 196.0)
    x = np.zeros_like(t)
    for r, g, dec in ((0.5, 0.6, 3.0), (1.0, 1.0, 2.2), (1.19, 0.7, 2.6), (1.5, 0.5, 3.4), (2.0, 0.6, 3.6), (2.5, 0.3, 4.2), (3.0, 0.2, 5.0)):
        x += g * np.sin(2 * np.pi * base * r * t + 0.3 * np.sin(2 * np.pi * 2 * t)) * np.exp(-t * dec / 2.2)
    x *= np.minimum(1, t / 0.003)
    return _reverb(x * 0.5, 2.8, 0.35)


def glass(c):
    d = 1.6
    t = _t(d)
    x = sum(np.sin(2 * np.pi * f * t) * g * np.exp(-t * dc) for f, g, dc in ((2093, 1, 5), (2637, 0.6, 7), (3136, 0.5, 9), (4186, 0.3, 12)))
    x *= np.minimum(1, t / 0.001)
    return _reverb(x * 0.5, 1.8, 0.35)


def swell(c):
    d = c.get('dur', 1.4)
    t = _t(d)
    n = _bp(_noise(d), 700, 0.7)
    return n * (t / d) ** 2.2 * 1.2


def riser(c):
    d = c.get('dur', 2.0)
    t = _t(d)
    f = 140 * (1 + 6 * (t / d) ** 2)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    nz = _noise(d)
    u = t / d
    x += (_bp(nz, 800, 0.8) * (1 - u) + _bp(nz, 3800, 0.8) * u) * 0.6
    return x * (t / d) ** 1.8


def zap(c):
    d = c.get('dur', 0.9)
    t = _t(d)
    f = 300 + 2600 * (t / d) ** 2
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.5
    return _reverb(x, 2.0, 0.45)


# ----------------------------------------------------------------------------- beds (need a duration)
def wind(c, d):
    t = _t(d)
    n = _noise(d)
    g = 0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t + 1) * np.sin(2 * np.pi * 0.047 * t + 2)
    fc = 420 + 260 * np.sin(2 * np.pi * 0.07 * t)
    x = _bp(n, 500, 0.7) * g + _bp(n, 1100, 1.4) * g * 0.4
    return x


def crickets(c, d):
    t = _t(d)
    x = np.zeros_like(t)
    for k, f0 in enumerate((4300, 4700, 5100)):
        rate = 3.1 + 0.37 * k
        gate = (np.sin(2 * np.pi * rate * t + k) > 0.35) * (np.sin(2 * np.pi * (0.5 + 0.1 * k) * t + k * 2) > -0.2)
        gate = _lp(gate.astype(float), 80)
        x += np.sin(2 * np.pi * f0 * t) * gate * 0.12
    return x


def fire(c, d):
    t = _t(d)
    x = _lp(_noise(d), 400) * 0.25
    n = int(d * 28)
    for _ in range(n):
        s = int(_rs.uniform(0, max(1, d - 0.1)) * SR)
        L = int(_rs.uniform(0.003, 0.02) * SR)
        if s + L < len(x):
            x[s:s + L] += _rs.uniform(-1, 1, L) * np.linspace(1, 0, L) * _rs.uniform(0.2, 0.9)
    return x * 0.8


def birds(c, d):
    t = _t(d)
    x = np.zeros_like(t)
    n = int(d * 1.4)
    for _ in range(n):
        s = _rs.uniform(0, max(0.1, d - 0.6))
        base = _rs.uniform(2600, 4200)
        for j in range(_rs.randint(2, 5)):
            L = 0.09
            tt = _t(L)
            f = base * (1 + 0.25 * np.sin(2 * np.pi * 14 * tt) + 0.2 * j)
            ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L) * 0.12
            a = int((s + j * 0.12) * SR)
            if a + len(ch) < len(x):
                x[a:a + len(ch)] += ch
    return _reverb(x, 1.0, 0.2)


def hum(c, d):
    t = _t(d)
    f = c.get('f', 58.0)
    rise = 1 + 0.25 * (t / d) ** 2
    x = np.sin(2 * np.pi * np.cumsum(f * rise) / SR) + 0.7 * np.sin(2 * np.pi * np.cumsum(f * rise * 1.007) / SR)
    x += 0.2 * np.sin(2 * np.pi * np.cumsum(f * 4 * rise) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * t))
    return x * 0.5 * np.minimum(1, t / 1.5)


def heartbeat(c, d):
    out = np.zeros(int(d * SR))
    t0 = 0.0
    bpm0, bpm1 = c.get('bpm0', 58), c.get('bpm1', 84)
    while t0 < d - 0.3:
        bpm = bpm0 + (bpm1 - bpm0) * (t0 / d)
        for off, g in ((0.0, 1.0), (0.17, 0.7)):
            L = 0.22
            tt = _t(L)
            th = np.sin(2 * np.pi * 52 * tt) * _env(L, 0.004, 0.09, 5) * g
            s = int((t0 + off) * SR)
            if s + len(th) < len(out):
                out[s:s + len(th)] += th
        t0 += 60.0 / bpm
    return out * 1.1


def steps(c, d):
    out = np.zeros(int(d * SR))
    t0 = 0.0
    side = 1
    while t0 < d - 0.2:
        L = 0.16
        s = int(t0 * SR)
        x = _lp(_noise(L), 1800) * _env(L, 0.003, 0.05, 6) + _hp(_noise(L), 3500) * _env(L, 0.001, 0.025, 7) * 0.5
        x += np.sin(2 * np.pi * 80 * _t(L)) * _env(L, 0.002, 0.05, 6) * 0.7
        if s + len(x) < len(out):
            out[s:s + len(x)] += x * (0.85 if side else 1.0)
        side ^= 1
        t0 += c.get('gap', 0.56) * _rs.uniform(0.93, 1.07)
    return out


ONE = dict(boom=boom, hit=hit, knocks=knocks, scratch=scratch, whoosh=whoosh, slap=slap, gun=gun, creak=creak,
           eerie=eerie, ha=ha, choir=choir, bell=bell, glass=glass, swell=swell, riser=riser, zap=zap)
BED = dict(wind=wind, crickets=crickets, fire=fire, birds=birds, hum=hum, heartbeat=heartbeat, steps=steps)


def _place(buf, x, start, gain_db, pan):
    s = int(start * SR)
    if s >= buf.shape[0]:
        return
    x = x * (10 ** (gain_db / 20))
    if s < 0:
        x = x[-s:]
        s = 0
    L = min(len(x), buf.shape[0] - s)
    ang = (pan + 1) * np.pi / 4
    buf[s:s + L, 0] += x[:L] * np.cos(ang)
    buf[s:s + L, 1] += x[:L] * np.sin(ang)


def build_sfx(project, duration, out_path=None):
    cues = json.load(open(os.path.join(project, 'sfx.json'), encoding='utf-8'))
    wj = os.path.join(project, 'words.json')
    words = json.load(open(wj, encoding='utf-8')) if os.path.exists(wj) else []
    words = words['words'] if isinstance(words, dict) else words

    def when(c, kw='w', kt='t', off='off'):
        if kw in c:
            return words[c[kw]]['s'] + c.get(off, 0.0)
        return c.get(kt, 0.0) + c.get(off, 0.0)

    buf = np.zeros((int((duration + 3.0) * SR), 2))
    for c in cues:
        typ = c['type']
        t0 = when(c)
        gain, pan = c.get('gain', -6.0), c.get('pan', 0.0)
        if typ in ONE:
            x = ONE[typ](c)
            if c.get('rev'):
                x = x[::-1]
        else:
            if 'w2' in c:
                t1 = words[c['w2']]['s'] + c.get('off2', 0.0)
            elif 't2' in c:
                t1 = c['t2']
            else:
                t1 = t0 + c.get('dur', 5.0)
            d = max(0.5, t1 - t0)
            x = BED[typ](c, d)
            x = _fade(x, c.get('fade_in', 1.2), c.get('fade_out', 1.5))
        pk = np.max(np.abs(x)) + 1e-9
        x = x / pk * 0.7                                  # every cue normalised, "gain" sets its level
        _place(buf, x, t0, gain, pan)
    buf = buf[:int(duration * SR)]
    peak = np.max(np.abs(buf)) + 1e-9
    if peak > 0.95:
        buf *= 0.95 / peak
    out_path = out_path or os.path.join(project, '.cache', 'sfx.wav')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    pcm = (np.clip(buf, -1, 1) * 32767).astype('<i2')
    with wave.open(out_path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out_path
