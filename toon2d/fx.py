"""Screen-space horror effects applied to the finished frame (before captions).

Scene "fx": [{"kind": "lightning", "w": 23, "off": 0.0}, {"kind": "flicker", "w": 5, "dur": 1.2}, ...]
Kinds: lightning flicker blackout shake redpulse tunnel mist
"""
import math

import skia

from .paint import argb, rad_grad, lin_grad


def _rnd(i):
    return abs(math.sin(i * 127.1 + 311.7) * 43758.5453) % 1.0


def apply(surf, fxs, t):
    act = [f for f in fxs if f['T0'] - 0.01 <= t <= f['T1'] + 0.02]
    if not act:
        return surf
    W, H = surf.width(), surf.height()
    cv = surf.getCanvas()
    for f in act:
        if f['kind'] == 'shake':
            age = t - f['T0']
            env = math.exp(-age * f.get('decay', 3.0)) if f.get('decay', 3.0) > 0 else 1.0
            amp = f.get('amp', 18) * env
            dx, dy = amp * math.sin(t * 61), amp * math.cos(t * 47) * 0.8
            img = surf.makeImageSnapshot()
            cv.clear(0xff000000)
            cv.save()
            cv.translate(W / 2 + dx, H / 2 + dy); cv.scale(1.035, 1.035); cv.translate(-W / 2, -H / 2)
            cv.drawImage(img, 0, 0)
            cv.restore()
    for f in act:
        k, age = f['kind'], t - f['T0']
        if k == 'lightning':
            a = 0.0
            if age >= 0:
                a = max(math.exp(-age * 13), 0.85 * math.exp(-(age - 0.2) * 9) if age > 0.2 else 0.0)
            if a > 0.02:
                p = skia.Paint(); p.setColor4f(skia.Color4f(0.86, 0.9, 1.0, min(1.0, a) * f.get('strength', 0.85)))
                p.setBlendMode(skia.BlendMode.kScreen)
                cv.drawRect(skia.Rect.MakeWH(W, H), p)
        elif k == 'flicker':
            on = _rnd(int(t * 22)) < f.get('dark', 0.5)
            if on:
                p = skia.Paint(); p.setColor4f(skia.Color4f(0.0, 0.0, 0.02, f.get('strength', 0.82)))
                cv.drawRect(skia.Rect.MakeWH(W, H), p)
        elif k == 'blackout':
            u = (t - f['T0']) / max(1e-3, f['T1'] - f['T0'])
            a = min(1.0, u / f.get('fade', 0.15), (1 - u) / f.get('fade_out', 0.25)) * f.get('strength', 1.0)
            p = skia.Paint(); p.setColor4f(skia.Color4f(0, 0, 0, max(0.0, a)))
            cv.drawRect(skia.Rect.MakeWH(W, H), p)
        elif k == 'redpulse':
            beat = max(0.0, math.sin(t * 2 * math.pi * f.get('hz', 1.3))) ** 3
            p = skia.Paint()
            p.setShader(rad_grad((W / 2, H / 2), H * 0.75, [argb((120, 0, 10), 0.0), argb((160, 0, 16), 0.15 + 0.4 * beat * f.get('strength', 1.0)), argb((60, 0, 6), 0.55)], [0.3, 0.8, 1]))
            cv.drawRect(skia.Rect.MakeWH(W, H), p)
        elif k == 'tunnel':
            p = skia.Paint()
            p.setShader(rad_grad((W / 2, H / 2), H * 0.7, [argb((0, 0, 0), 0.0), argb((0, 0, 8), 0.7 * f.get('strength', 1.0))], [0.35, 1]))
            cv.drawRect(skia.Rect.MakeWH(W, H), p)
        elif k == 'mist':
            for j in range(6):
                bx = (j * 260 + t * (30 + j * 7)) % (W + 700) - 350
                by = H * (0.62 + 0.07 * j) + math.sin(t * 0.6 + j) * 30
                p = skia.Paint(AntiAlias=True)
                p.setShader(rad_grad((bx, by), 420, [argb((120, 140, 205), 0.11 * f.get('strength', 1.0)), argb((120, 140, 205), 0)], [0.0, 1]))
                cv.drawOval(skia.Rect.MakeLTRB(bx - 520, by - 160, bx + 520, by + 160), p)
    return surf
