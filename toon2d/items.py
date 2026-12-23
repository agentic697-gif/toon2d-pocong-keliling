"""World-space story props and events, drawn live in a scene's actor layer (vector, always crisp).

A scene lists them as  "items": [{"kind": "animal", "w": 38, "off": 0.0, "w2": 44, "x0": 300, "x1": 700, "y": 1800, ...}]
Timing: "t" or "w"(+"off") = start; "t2"/"w2"(+"off2")/"dur" = end (default: scene end). Resolved by the director to T0/T1.
Kinds: card map animal flash rings claws blanket slap bubble notes coffin orbs car dizzy vial eyes hand calendar skull
"""
import math

import skia

from .paint import (C, fill, stroke, ink, shade, mix, path_poly, path_smooth, rrect, ellipse, rad_grad, argb, rng, INK,
                    blurred)
from .text import draw_text, font, CAP_FONT_PATH

PALE = '#e6e9f6'


def _ease_out(u):
    u = max(0.0, min(1.0, u))
    return 1 - (1 - u) ** 3


def _pop(u):
    """ease-out-back: 0 -> overshoot -> 1."""
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2


def _glow(cv, x, y, r, col, a=0.8):
    p = skia.Paint(AntiAlias=True)
    p.setShader(rad_grad((x, y), r, [argb(col, a), argb(col, a * 0.3), argb(col, 0)], [0.0, 0.45, 1]))
    cv.drawCircle(x, y, r, p)


def _fadeio(t, T0, T1, fi=0.12, fo=0.25):
    return max(0.0, min(1.0, (t - T0) / fi, (T1 - t) / fo))


# ----------------------------------------------------------------------------- cards / signs
def card(cv, it, t, md):
    u = (t - it['T0'])
    a = _fadeio(t, it['T0'], it['T1'])
    if a <= 0:
        return
    x, y, s = it.get('x', 540), it.get('y', 1000), it.get('scale', 1.0)
    rot = it.get('rot', -3)
    k = _pop(u / 0.35)
    style = it.get('style', 'paper')
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot + math.sin(t * 1.3) * 0.6)
    cv.scale(s * k, s * k)
    txt, sub = it.get('text', ''), it.get('sub')
    if style == 'stone':
        w, h = 360, 470
        sl = skia.Path()
        sl.moveTo(-w / 2, h / 2); sl.lineTo(-w / 2, -h / 2 + 150)
        sl.quadTo(-w / 2, -h / 2, 0, -h / 2); sl.quadTo(w / 2, -h / 2, w / 2, -h / 2 + 150)
        sl.lineTo(w / 2, h / 2); sl.close()
        cv.drawPath(sl, fill('#8d8fa6', a)); cv.drawPath(sl, ink(8, a))
        cv.drawPath(path_smooth([(-w / 2 + 20, h / 2 - 10), (-w / 2 + 20, -h / 2 + 150), (-w / 2 + 40, -h / 2 + 60)], close=False), stroke('#c8cadc', 8, 0.4 * a))
        cv.drawLine(0, -h / 2 + 50, 0, -h / 2 + 130, stroke('#5a5c72', 10, a)); cv.drawLine(-30, -h / 2 + 80, 30, -h / 2 + 80, stroke('#5a5c72', 10, a))
        col = '#2c2c40'
        draw_text(cv, txt, 0, -h / 2 + 230, it.get('size', 58), col, align='center')
        if sub:
            draw_text(cv, sub, 0, -h / 2 + 310, it.get('size2', 70), '#2c2c40', align='center')
        cv.drawPath(ellipse(0, h / 2 + 4, w * 0.62, 24), fill('#1a1424', 0.5 * a))
    elif style == 'date':
        w, h = 520, 190
        cv.drawPath(rrect(-w / 2, -h / 2, w, h, 18), fill('#d8c7a0', a)); cv.drawPath(rrect(-w / 2, -h / 2, w, h, 18), ink(7, a))
        cv.drawPath(rrect(-w / 2 + 14, -h / 2 + 14, w - 28, h - 28, 10), stroke('#8a6e48', 4, a))
        draw_text(cv, txt, 0, 38, it.get('size', 130), '#3a2a1e', align='center')
    else:   # paper
        w, h = it.get('w', 520), it.get('h', 300)
        pg = path_smooth([(-w / 2, -h / 2 + 6), (-w / 6, -h / 2 - 8), (w / 3, -h / 2 + 4), (w / 2, -h / 2 - 4), (w / 2 + 6, 0),
                          (w / 2, h / 2), (w / 5, h / 2 + 8), (-w / 3, h / 2 - 6), (-w / 2, h / 2 + 4), (-w / 2 - 6, 0)], tension=0.2)
        cv.drawPath(pg, fill('#e6d8b4', a)); cv.drawPath(pg, ink(6, a))
        for j in range(5):
            cv.drawCircle(-w / 2 + 40 + j * 95, h / 2 - 28 - (j % 2) * 18, 26 + j * 3, fill('#b89a64', 0.25 * a))
        draw_text(cv, txt, 0, 18 if not sub else -6, it.get('size', 120), '#2a1e16', align='center')
        if sub:
            draw_text(cv, sub, 0, 96, it.get('size2', 52), '#5a3e2a', align='center')
    cv.restore()


def map_tn(cv, it, t, md):
    a = _fadeio(t, it['T0'], it['T1'])
    if a <= 0:
        return
    x, y, s = it.get('x', 540), it.get('y', 1000), it.get('scale', 1.0)
    k = _pop((t - it['T0']) / 0.4)
    cv.save(); cv.translate(x, y); cv.scale(s * k, s * k); cv.rotate(-2)
    cv.drawPath(rrect(-300, -170, 600, 340, 16), fill('#d9c9a0', a)); cv.drawPath(rrect(-300, -170, 600, 340, 16), ink(7, a))
    tn = path_poly([(-260, -20), (-120, -34), (20, -40), (120, -52), (230, -86), (262, -70), (230, -34), (120, 14), (20, 28), (-120, 38), (-262, 48), (-268, 14)])
    cv.drawPath(tn, fill('#9a7a4a', a)); cv.drawPath(tn, ink(5, a))
    draw_text(cv, 'TENNESSEE', -10, 120, 52, '#3a2a1e', align='center')
    # pin dropping on the map, ripple
    u = max(0.0, (t - it['T0'] - 0.35) / 0.45)
    py = -130 * (1 - _ease_out(u)) * 1.0
    px, pyy = -40, -4
    if u > 0:
        rr = ((t - it['T0'] - 0.8) % 1.2) * 90 if t - it['T0'] > 0.8 else 0
        if rr:
            cv.drawCircle(px, pyy, rr, stroke('#c8343c', 5, max(0, 0.8 - rr / 110) * a))
        cv.drawLine(px, pyy - 2 + py, px, pyy - 60 + py, stroke('#3a2a1e', 6, a))
        cv.drawCircle(px, pyy - 70 + py, 20, fill('#d8343c', a)); cv.drawCircle(px, pyy - 70 + py, 20, ink(5, a))
    cv.restore()


# ----------------------------------------------------------------------------- creatures / events
def animal(cv, it, t, md):
    """The strange animal: dog body, long rabbit ears, glowing eyes. Vanishes in smoke at T1."""
    if t < it['T0']:
        return
    x0, x1, y, s = it.get('x0', 300), it.get('x1', 600), it.get('y', 1800), it.get('scale', 1.0)
    u = max(0.0, min(1.0, (t - it['T0']) / max(0.1, it['T1'] - it['T0'])))
    d = 1 if x1 >= x0 else -1
    x = x0 + (x1 - x0) * u
    if t > it['T1']:
        if not it.get('puff', True):
            return
        age = t - it['T1']
        if age < 0.9:
            r = 40 + age * 300
            for k in range(7):
                a_ = k / 7 * 6.28
                cv.drawCircle(x + math.cos(a_) * r * 0.55, y - 120 * s + math.sin(a_) * r * 0.4, r * 0.4,
                              fill('#cfd3e8', 0.5 * (1 - age / 0.9)))
            _glow(cv, x, y - 120 * s, 160 * (1 - age / 0.9), (180, 200, 255), 0.7 * (1 - age / 0.9))
        return
    wob = math.sin(t * 7)
    cv.save(); cv.translate(x, y); cv.scale(d * s, s)
    col = '#2a2238'
    for lx, ph in ((-70, 0), (-40, 3), (50, 1.5), (80, 4.5)):                 # long wrong legs
        sw = math.sin(t * 6 + ph) * 18
        cv.drawLine(lx, -110, lx + sw, 0, stroke(col, 14))
        cv.drawLine(lx, -110, lx + sw, 0, stroke('#4a4066', 5))
    body = path_smooth([(-100, -150), (-40, -190), (50, -186), (110, -150), (96, -110), (0, -100), (-90, -110)])
    cv.drawPath(body, fill(col)); cv.drawPath(body, ink(6))
    neck = path_smooth([(80, -170), (140, -240), (170, -236), (150, -170)])
    cv.drawPath(neck, fill(col)); cv.drawPath(neck, ink(6))
    cv.save(); cv.translate(170, -250); cv.rotate(wob * 4)
    head = ellipse(0, 0, 44, 36)
    cv.drawPath(head, fill(col)); cv.drawPath(head, ink(6))
    for ex, ang in ((-10, -12), (14, 10)):                                       # rabbit ears
        cv.save(); cv.translate(ex, -28); cv.rotate(ang + wob * 3)
        e = path_smooth([(-12, 0), (-16, -90), (0, -140), (16, -90), (12, 0)])
        cv.drawPath(e, fill(col)); cv.drawPath(e, ink(5)); cv.drawPath(path_smooth([(-5, -4), (-6, -80), (0, -110), (6, -80), (5, -4)]), fill('#5a3a66', 0.7))
        cv.restore()
    for ex in (12, 34):
        _glow(cv, ex, -4, 44, (255, 240, 120), 0.9)
        cv.drawCircle(ex, -4, 7, fill('#fff6a0'))
    cv.drawPath(path_smooth([(-4, 16), (14, 26), (36, 20)], close=False), stroke('#e8e0f0', 4))
    cv.restore()
    tail = path_smooth([(-100, -150), (-150, -200), (-170, -170), (-110, -130)])
    cv.drawPath(tail, fill(col)); cv.drawPath(tail, ink(5))
    cv.restore()


def flash(cv, it, t, md):
    age = t - it['T0']
    if age < 0 or age > 1.6:
        return
    x, y, d, s = it.get('x', 540), it.get('y', 1500), it.get('dir', 1), it.get('scale', 1.0)
    if age < 0.14:
        k = 1 - age / 0.14
        _glow(cv, x, y, 420 * s * (0.6 + 0.4 * k), (255, 230, 150), 0.95 * k)
        star = []
        for j in range(16):
            r_ = (240 if j % 2 == 0 else 80) * s * (0.6 + 0.6 * (1 - k))
            a_ = j / 16 * 6.283
            star.append((x + math.cos(a_) * r_, y + math.sin(a_) * r_))
        cv.drawPath(path_poly(star), fill('#fff4c0', k)); cv.drawPath(path_poly(star), stroke('#ffb040', 5, k))
    sm = (age / 1.6)
    for j in range(9):
        a_ = j * 0.7
        r_ = (50 + j * 9) * s * (0.5 + sm * 2.2)
        cv.drawCircle(x + d * (80 + sm * 260) * s + math.cos(a_) * r_ * 0.5, y - sm * 260 * s - j * 8 + math.sin(a_) * r_ * 0.3, r_,
                      fill('#d8d4e4', 0.5 * (1 - sm)))


def rings(cv, it, t, md):
    x, y, s = it.get('x', 540), it.get('y', 700), it.get('scale', 1.0)
    for off in it.get('hits', [0.0]):
        age = t - it['T0'] - off
        if 0 <= age < 0.9:
            u = age / 0.9
            for j in range(3):
                uu = max(0.0, u - j * 0.12)
                if uu <= 0:
                    continue
                cv.drawCircle(x, y, (30 + uu * 340) * s, stroke('#ffe9b8', 9 * (1 - uu), 0.8 * (1 - uu)))
            if age < 0.12:
                cv.drawCircle(x, y, 60 * s * (1 + age * 6), fill('#ffffff', 0.9 * (1 - age / 0.12)))
            for j in range(8):
                a_ = j / 8 * 6.283 + off
                cv.drawLine(x + math.cos(a_) * 70 * s * (1 + u), y + math.sin(a_) * 70 * s * (1 + u),
                            x + math.cos(a_) * (130 + 80 * u) * s, y + math.sin(a_) * (130 + 80 * u) * s, stroke('#2a1c18', 7, 0.8 * (1 - u)))


def claws(cv, it, t, md):
    x, y, s, rot = it.get('x', 540), it.get('y', 700), it.get('scale', 1.0), it.get('rot', 12)
    u = max(0.0, min(1.0, (t - it['T0']) / it.get('grow', 0.7)))
    if u <= 0:
        return
    a = _fadeio(t, it['T0'], it['T1'], 0.05, 0.4)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    for j in range(4):
        uu = max(0.0, min(1.0, u * 1.4 - j * 0.12))
        if uu <= 0:
            continue
        lx = -90 + j * 60
        L = 420 * uu
        p = skia.Path(); p.moveTo(lx, -L / 2); p.quadTo(lx + 14, 0, lx - 6, L / 2)
        cv.drawPath(p, stroke('#0c0610', 20, 0.9 * a)); cv.drawPath(p, stroke('#e8dcc0', 8, a))
        cv.drawPath(p, stroke('#fff6dc', 2.5, a))
    cv.restore()


def blanket(cv, it, t, md):
    u = (t - it['T0']) / max(0.2, it.get('fly', 1.1))
    if u < 0 or t > it['T1']:
        return
    u = min(1.0, u)
    x0, y0, x1, y1 = it.get('x0', 300), it.get('y0', 1100), it.get('x1', 900), it.get('y1', 500)
    e = _ease_out(u)
    x, y = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e - math.sin(u * math.pi) * 160
    s = it.get('scale', 1.0) * (1 + 0.4 * u)
    cv.save(); cv.translate(x, y); cv.rotate(-30 + 120 * u + math.sin(t * 9) * 6); cv.scale(s, s * (0.7 + 0.3 * math.cos(t * 8)))
    cols = ['#a8564a', '#d8b86a', '#5f82b4', '#e8dcc0']
    for i in range(4):
        for j in range(3):
            cv.drawRect(skia.Rect.MakeXYWH(-140 + i * 70, -90 + j * 60, 70, 60), fill(cols[(i + j) % 4], 1 - 0.6 * max(0, u - 0.8) / 0.2))
    cv.drawPath(rrect(-140, -90, 280, 180, 8), ink(5, 1 - 0.6 * max(0, u - 0.8) / 0.2))
    cv.restore()
    for j in range(6):                                                      # speed lines
        yy = y + 70 - j * 28
        cv.drawLine(x - 240 * u, yy, x - 120 * u - 80, yy, stroke('#ffffff', 4, 0.5 * (1 - u)))


def slap(cv, it, t, md):
    age = t - it['T0']
    if age < 0:
        return
    x, y, s = it.get('x', 540), it.get('y', 1250), it.get('scale', 1.0)
    a = max(0.0, 1 - max(0.0, age - 0.5) / max(0.2, it['T1'] - it['T0'] - 0.5))
    if age < 0.35:
        k = 1 - age / 0.35
        st = []
        for j in range(20):
            r_ = (170 if j % 2 == 0 else 70) * s * (1.1 - 0.4 * k)
            a_ = j / 20 * 6.283
            st.append((x + math.cos(a_) * r_, y + math.sin(a_) * r_))
        cv.drawPath(path_poly(st), fill('#fff2b0', k)); cv.drawPath(path_poly(st), stroke('#ff7a3a', 6, k))
    cv.save(); cv.translate(x, y); cv.rotate(-14); cv.scale(s, s)
    cv.drawPath(rrect(-30, -10, 60, 76, 22), fill('#d8343c', 0.55 * a))
    for j in range(4):
        cv.drawPath(rrect(-32 + j * 17, -62 + abs(j - 1.5) * 8, 13, 58, 7), fill('#d8343c', 0.5 * a))
    cv.restore()


def bubble(cv, it, t, md):
    a = _fadeio(t, it['T0'], it['T1'], 0.1, 0.2)
    if a <= 0:
        return
    x, y, s = it.get('x', 700), it.get('y', 900), it.get('scale', 1.0)
    k = _pop((t - it['T0']) / 0.3)
    tx, ty = it.get('tx', x - 60), it.get('ty', y + 200)
    cv.save(); cv.translate(x, y); cv.scale(s * k, s * k)
    w, h = it.get('w', 360), it.get('h', 200)
    _glow(cv, 0, 0, max(w, h) * 0.9, (150, 170, 255), 0.35 * a)
    tail = path_poly([(-40, h / 2 - 8), (40, h / 2 - 8), ((tx - x) / (s * k + 1e-3), (ty - y) / (s * k + 1e-3))])
    cv.drawPath(tail, fill(PALE, 0.95 * a)); cv.drawPath(tail, ink(6, a))
    cv.drawPath(rrect(-w / 2, -h / 2, w, h, 70), fill(PALE, 0.95 * a)); cv.drawPath(rrect(-w / 2, -h / 2, w, h, 70), ink(7, a))
    cv.drawPath(rrect(-40, h / 2 - 12, 80, 18, 4), fill(PALE, 0.95 * a))
    c = it.get('content', 'squiggle')
    ink_c = '#2a2038'
    if c == 'squiggle':
        for j in range(3):
            p = skia.Path(); yy = -50 + j * 50
            p.moveTo(-w / 2 + 50, yy)
            for q in range(10):
                p.quadTo(-w / 2 + 50 + q * 26 + 13, yy + (12 if (q + int(t * 6)) % 2 else -12), -w / 2 + 50 + (q + 1) * 26, yy)
            cv.drawPath(p, stroke(ink_c, 7, a))
    elif c == 'skull':
        cv.drawPath(ellipse(0, -14, 62, 56), fill('#f6f2ea', a)); cv.drawPath(ellipse(0, -14, 62, 56), ink(6, a))
        cv.drawPath(rrect(-32, 24, 64, 36, 8), fill('#f6f2ea', a)); cv.drawPath(rrect(-32, 24, 64, 36, 8), ink(6, a))
        for ex in (-24, 24):
            cv.drawPath(ellipse(ex, -14, 15, 19), fill(ink_c, a))
        cv.drawPath(path_poly([(0, 6), (-8, 22), (8, 22)]), fill(ink_c, a))
        for j in range(-1, 2):
            cv.drawLine(j * 16, 30, j * 16, 56, stroke(ink_c, 4, a))
    elif c == 'text':
        draw_text(cv, it.get('text', '...'), 0, 24, it.get('size', 90), ink_c, align='center')
    elif c == 'dots':
        n = 1 + int(((t - it['T0']) * 4) % 3)
        for j in range(3):
            cv.drawCircle(-70 + j * 70, 0, 20, fill(ink_c, a if j < n else a * 0.25))
    elif c == 'notes':
        for j in range(3):
            nx = -100 + j * 100
            cv.drawPath(ellipse(nx, 30 + math.sin(t * 5 + j) * 8, 22, 16), fill(ink_c, a))
            cv.drawLine(nx + 20, 30, nx + 20, -50, stroke(ink_c, 6, a))
            cv.drawPath(path_smooth([(nx + 20, -50), (nx + 56, -34), (nx + 48, -10)], close=False), stroke(ink_c, 6, a))
    cv.restore()


def notes(cv, it, t, md):
    a = _fadeio(t, it['T0'], it['T1'], 0.3, 0.5)
    x, y, s = it.get('x', 540), it.get('y', 1300), it.get('scale', 1.0)
    for j in range(it.get('n', 7)):
        ph = (t - it['T0'] + j * 0.37) % 2.4
        u = ph / 2.4
        nx = x + math.sin(ph * 3 + j) * 90 * s + (j - 3) * 46 * s
        ny = y - u * 700 * s
        al = a * math.sin(u * math.pi)
        cv.drawPath(ellipse(nx, ny, 22 * s, 16 * s), fill('#e6e9f6', al)); cv.drawPath(ellipse(nx, ny, 22 * s, 16 * s), stroke('#1a1230', 4, al))
        cv.drawLine(nx + 19 * s, ny, nx + 19 * s, ny - 70 * s, stroke('#e6e9f6', 6, al))
        cv.drawPath(path_smooth([(nx + 19 * s, ny - 70 * s), (nx + 52 * s, ny - 52 * s), (nx + 44 * s, ny - 28 * s)], close=False), stroke('#e6e9f6', 6, al))


def coffin(cv, it, t, md):
    x, y, s = it.get('x', 540), it.get('y', 1750), it.get('scale', 1.0)
    u = min(1.0, max(0.0, (t - it['T0']) / max(0.5, it.get('drop', 2.0))))
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawPath(ellipse(0, 0, 330, 56), fill('#07040e'))                    # the open grave
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-420, -700, 420, 6))
    dy = u * 120
    cb = path_poly([(-210, -70 + dy), (-130, -130 + dy), (130, -130 + dy), (215, -70 + dy), (130, -10 + dy), (-130, -10 + dy)])
    cv.drawPath(cb, fill('#6a4a32')); cv.drawPath(cb, ink(8))
    cv.drawPath(path_poly([(-130, -130 + dy), (130, -130 + dy), (215, -70 + dy), (-210, -70 + dy)]), fill('#85603e'))
    cv.drawPath(cb, ink(8))
    cv.drawLine(-150, -100 + dy, 160, -100 + dy, stroke('#c8a050', 8)); cv.drawLine(0, -126 + dy, 0, -74 + dy, stroke('#c8a050', 8))
    for sx in (-150, 150):
        cv.drawLine(sx, -120 + dy, sx * 0.6, -560, stroke('#d8c89a', 6))
    cv.restore()
    cv.drawPath(path_poly([(-330, 4), (-250, -40), (-130, -16)]), fill('#3a2a22')); cv.drawPath(path_poly([(330, 4), (250, -40), (130, -16)]), fill('#3a2a22'))
    cv.restore()


def orbs(cv, it, t, md):
    a = _fadeio(t, it['T0'], it['T1'], 0.3, 0.4)
    if a <= 0:
        return
    u = (t - it['T0']) / max(0.1, it['T1'] - it['T0'])
    x0, y0, x1, y1 = it.get('x0', 800), it.get('y0', 950), it.get('x1', 500), it.get('y1', 1500)
    s = it.get('scale', 1.0)
    for j in range(it.get('n', 3)):
        uu = max(0.0, min(1.0, u * it.get('speed', 1.0) - j * 0.06))
        e = uu * uu if it.get('accel') else uu
        x = x0 + (x1 - x0) * e + math.sin(t * 3 + j * 2) * 60 * s
        y = y0 + (y1 - y0) * e + math.cos(t * 4 + j) * 40 * s
        r = (50 + 90 * e * it.get('grow', 1.0)) * s
        _glow(cv, x, y, r * 3.2, (170, 255, 230), 0.55 * a)
        cv.drawCircle(x, y, r * 0.5, fill('#f0fffa', a))
        cv.drawCircle(x, y, r * 0.5, stroke('#7affe0', 4, a))


def car(cv, it, t, md):
    u = (t - it['T0']) / max(0.1, it['T1'] - it['T0'])
    if u < -0.05 or u > 1.05:
        return
    x0, x1, y, s = it.get('x0', -200), it.get('x1', 1300), it.get('y', 1500), it.get('scale', 1.0)
    d = 1 if x1 >= x0 else -1
    x = x0 + (x1 - x0) * max(0, min(1, u)) + math.sin(t * 5) * 6
    cv.save(); cv.translate(x, y + math.sin(t * 13) * 3); cv.scale(d * s, s)
    cv.drawPath(path_poly([(60, -60), (330, -60), (400, 40)]), fill('#fff2b0', 0.0))
    beam = skia.Paint(AntiAlias=True)
    beam.setShader(skia.GradientShader.MakeLinear([(240, -40), (760, -40)], [argb((255, 240, 170), 0.6), argb((255, 240, 170), 0)]))
    cv.drawPath(path_poly([(230, -50), (760, -150), (760, 70), (230, -10)]), beam)
    body = path_smooth([(-200, 0), (-200, -70), (-120, -80), (-70, -150), (60, -154), (120, -84), (230, -70), (240, 0)], tension=0.25)
    cv.drawPath(body, fill('#7a2a2a')); cv.drawPath(body, ink(7))
    cv.drawPath(path_poly([(-60, -140), (50, -144), (92, -84), (-100, -84)]), fill('#a8c8e8', 0.9)); cv.drawPath(path_poly([(-60, -140), (50, -144), (92, -84), (-100, -84)]), ink(5))
    cv.drawCircle(-20, -120, 22, fill('#f4f0f6')); cv.drawCircle(-20, -120, 22, ink(4))
    cv.drawCircle(-18, -122, 8, fill('#1a1230'))
    for wx in (-120, 150):
        cv.save(); cv.translate(wx, 4); cv.rotate(t * 500 * (1 if True else -1))
        cv.drawCircle(0, 0, 46, fill('#1a1424')); cv.drawCircle(0, 0, 46, ink(6)); cv.drawCircle(0, 0, 20, fill('#c8c8d8'))
        cv.drawLine(-20, 0, 20, 0, stroke('#1a1424', 5)); cv.restore()
    _glow(cv, 236, -40, 60, (255, 240, 170), 0.9)
    cv.restore()


def dizzy(cv, it, t, md):
    a = _fadeio(t, it['T0'], it['T1'], 0.2, 0.3)
    x, y, s = it.get('x', 540), it.get('y', 1200), it.get('scale', 1.0)
    for j in range(5):
        a_ = t * 4 + j * 1.2566
        px, py = x + math.cos(a_) * 120 * s, y + math.sin(a_) * 32 * s
        st = []
        for q in range(10):
            r_ = (22 if q % 2 == 0 else 9) * s
            st.append((px + math.cos(q / 10 * 6.283 + t) * r_, py + math.sin(q / 10 * 6.283 + t) * r_))
        cv.drawPath(path_poly(st), fill('#bff08a', a)); cv.drawPath(path_poly(st), ink(3, a))
    if it.get('sick', True):
        _glow(cv, x, y + 260 * s, 380 * s, (120, 230, 120), 0.18 * a * (0.6 + 0.4 * math.sin(t * 6)))


def vial(cv, it, t, md):
    a = _fadeio(t, it['T0'], it['T1'], 0.15, 0.3)
    if a <= 0:
        return
    x, y, s = it.get('x', 540), it.get('y', 1000), it.get('scale', 1.0)
    cv.save(); cv.translate(x, y); cv.scale(s * _pop((t - it['T0']) / 0.4), s * _pop((t - it['T0']) / 0.4)); cv.rotate(math.sin(t * 2) * 3)
    _glow(cv, 0, 20, 520, (90, 255, 140), 0.42 * a * (0.8 + 0.2 * math.sin(t * 5)))
    bt = path_smooth([(-60, 190), (-62, 20), (-130, -40), (-136, -90), (-40, -150), (-40, -230), (40, -230), (40, -150), (136, -90), (130, -40), (62, 20), (60, 190)], tension=0.3)
    cv.drawPath(bt, fill('#e8fff0', 0.2 * a))
    cv.save(); cv.clipPath(bt, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(-200, -60 + math.sin(t * 3) * 6, 200, 260), fill('#4aff8a', 0.9 * a))
    for j in range(6):
        ph = (t * 0.8 + j * 0.31) % 1.0
        cv.drawCircle(-50 + j * 20, 150 - ph * 220, 7 + (j % 3) * 3, fill('#d8ffe4', 0.8 * a * (1 - ph)))
    cv.restore()
    cv.drawPath(bt, ink(9, a))
    cv.drawPath(rrect(-52, -270, 104, 50, 12), fill('#b8864a', a)); cv.drawPath(rrect(-52, -270, 104, 50, 12), ink(8, a))
    cv.drawPath(rrect(-96, 40, 192, 100, 8), fill('#e6d8b4', 0.95 * a)); cv.drawPath(rrect(-96, 40, 192, 100, 8), ink(5, a))
    cv.drawPath(ellipse(0, 78, 26, 24), fill('#2a1c28', a)); cv.drawPath(path_poly([(-12, 96), (12, 96), (8, 116), (-8, 116)]), fill('#2a1c28', a))
    cv.drawCircle(-9, 76, 6, fill('#e6d8b4', a)); cv.drawCircle(9, 76, 6, fill('#e6d8b4', a))
    cv.restore()


def eyes(cv, it, t, md):
    a = _fadeio(t, it['T0'], it['T1'], 0.5, 0.2)
    if a <= 0:
        return
    col = it.get('col', (255, 238, 140))
    for (x, y, s) in it.get('pairs', [(540, 1000, 1.0)]):
        bl = 1.0 if (int(t * 2.3 + x) % 7) else 0.12
        for ex in (-1, 1):
            px = x + ex * 40 * s
            _glow(cv, px, y, 90 * s, col, 0.75 * a)
            cv.drawPath(ellipse(px, y, 15 * s, 25 * s * bl), fill('#fffbe0', a))
            cv.drawPath(ellipse(px, y, 6 * s, 20 * s * bl), fill('#2a1c10', a))


def hand(cv, it, t, md):
    """Pale ghost hand reaching in from the side."""
    age = t - it['T0']
    if age < 0:
        return
    a = _fadeio(t, it['T0'], it['T1'], 0.2, 0.3)
    x, y, s, rot = it.get('x', 300), it.get('y', 1300), it.get('scale', 1.0), it.get('rot', 0)
    reach = _ease_out(age / it.get('reach', 1.4))
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    _glow(cv, 120 * reach, 0, 300, (160, 180, 255), 0.25 * a)
    L = 520 * reach
    cv.drawPath(path_smooth([(-300, -36), (L - 80, -28), (L, -14), (L, 14), (L - 80, 30), (-300, 44)]), fill(PALE, 0.92 * a))
    cv.drawPath(path_smooth([(-300, -36), (L - 80, -28), (L, -14), (L, 14), (L - 80, 30), (-300, 44)]), ink(7, a))
    for j, ang in enumerate((-34, -12, 10, 32)):
        curl = (1 - reach) * 20 + math.sin(t * 5 + j) * 5
        cv.save(); cv.translate(L - 6, -18 + j * 12); cv.rotate(ang * 0.8 + curl)
        cv.drawPath(path_smooth([(0, -9), (90, -7 + curl * 0.3), (118, 0), (90, 8), (0, 9)]), fill(PALE, 0.95 * a))
        cv.drawPath(path_smooth([(0, -9), (90, -7), (118, 0), (90, 8), (0, 9)]), ink(5, a))
        cv.drawPath(path_poly([(100, -5), (140, 0), (100, 5)]), fill('#2a2038', a))
        cv.restore()
    cv.restore()


def calendar(cv, it, t, md):
    a = _fadeio(t, it['T0'], it['T1'], 0.15, 0.3)
    if a <= 0:
        return
    x, y, s = it.get('x', 540), it.get('y', 1000), it.get('scale', 1.0)
    seq = it.get('seq', ['1820'])
    per = max(0.1, (it['T1'] - it['T0']) / len(seq))
    i = min(len(seq) - 1, int((t - it['T0']) / per))
    ph = ((t - it['T0']) - i * per) / per
    flip = abs(math.cos(min(1.0, ph / 0.22) * math.pi / 2)) if ph < 0.22 and i > 0 else 1.0
    cv.save(); cv.translate(x, y); cv.rotate(-4); cv.scale(s * (1.0 + 0.04 * math.sin(t * 20)) * _pop((t - it['T0']) / 0.3), s * flip)
    cv.drawPath(rrect(-230, -190, 460, 380, 22), fill('#efe6cf', a)); cv.drawPath(rrect(-230, -190, 460, 380, 22), ink(8, a))
    cv.drawPath(rrect(-230, -190, 460, 90, 22), fill('#a82a34', a)); cv.drawPath(rrect(-230, -190, 460, 90, 22), ink(8, a))
    for hx in (-120, 120):
        cv.drawCircle(hx, -190, 14, fill('#2a2038', a))
    draw_text(cv, it.get('head', 'YEARS LATER'), 0, -120, 46, '#fff2e8', align='center')
    draw_text(cv, seq[i], 0, 80, it.get('size', 130), '#2a1c28', align='center')
    cv.restore()


def glow(cv, it, t, md):
    a = _fadeio(t, it['T0'], it['T1'], 0.3, 0.4)
    if a > 0:
        col = it.get('col', (90, 255, 140))
        _glow(cv, it.get('x', 540), it.get('y', 900), it.get('r', 260), col, it.get('a', 0.6) * a * (0.8 + 0.2 * math.sin(t * 6)))


def skull(cv, it, t, md):
    bubble(cv, dict(it, content='skull'), t, md)


KINDS = dict(card=card, map=map_tn, animal=animal, flash=flash, rings=rings, claws=claws, blanket=blanket, slap=slap,
             bubble=bubble, notes=notes, coffin=coffin, orbs=orbs, car=car, dizzy=dizzy, vial=vial, eyes=eyes, hand=hand,
             calendar=calendar, skull=skull, glow=glow)


def draw_item(cv, it, t, mood):
    fn = KINDS.get(it['kind'])
    if fn is None:
        return
    if t < it['T0'] - 0.01 or t > it['T1'] + (1.2 if it['kind'] in ('animal', 'flash', 'slap') else 0.05):
        return
    fn(cv, it, t, mood)
