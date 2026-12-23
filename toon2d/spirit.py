"""The Bell Witch: an original pale hooded spirit that hovers, sways and glows. No feet, no face, just two lit eyes.

draw_spirit(cv, x, y, scale, t, mood_name, dir, expr). (x, y) = the ground point under the hover; the figure is ~560 units tall.
expr: 'neutral' (calm), 'angry' (eyes narrow and burn red-gold), 'laughing' (the hood shakes, the eyes arc)."""
import math

import skia

from .paint import fill, stroke, ink, path_smooth, path_poly, ellipse, rad_grad, argb, INK, shade, mix

SHEET = '#dfe3f0'
SHEET_SHADE = '#a9aecb'
VOID = '#150f1f'
EYE = (255, 240, 170)


def draw_spirit(cv, x, y, scale, t, mood_name='night', dir=1, expr='neutral', col=SHEET, talk=False):
    cv.save()
    cv.translate(x, y)
    cv.scale(scale * dir, scale)
    hover = 70 + math.sin(t * 1.6) * 18
    sway = math.sin(t * 1.1) * 14
    top = -hover - 560
    hem = -hover
    # --- eerie halo behind the figure
    gl = skia.Paint(AntiAlias=True)
    gl.setShader(rad_grad((0, -hover - 280), 420, [argb(EYE, 0.30), argb((170, 180, 255), 0.12), argb((170, 180, 255), 0)], [0.0, 0.45, 1]))
    cv.drawCircle(0, -hover - 280, 420, gl)
    # --- wispy sleeves (behind the body)
    for sx in (-1, 1):
        w = math.sin(t * 1.9 + sx) * 22
        arm = path_smooth([(sx * 54, top + 210), (sx * 150 + w, top + 270), (sx * 210 + w * 1.4, top + 360 + w),
                           (sx * 170 + w, top + 392), (sx * 120, top + 330), (sx * 56, top + 300)])
        cv.drawPath(arm, fill(col, 0.82)); cv.drawPath(arm, ink(5.5, 0.9))
        hx_, hy_ = sx * 190 + w * 1.4, top + 376 + w                     # long dark claws at the sleeve ends
        for j in range(4):
            ang = math.radians(90 + sx * (-30 + j * 20) + w * 0.5)
            ex_, ey_ = hx_ + math.cos(ang) * 78, hy_ + math.sin(ang) * 78
            cv.drawLine(hx_, hy_, ex_, ey_, stroke('#150f1f', 11)); cv.drawLine(hx_, hy_, ex_, ey_, stroke('#c9cde4', 5))
    # --- body: a tall cone of cloth with a ragged hem
    pts = [(-40 + sway * 0.2, top + 40), (-96, top + 180), (-150 - sway * 0.5, hem - 150), (-170 + sway, hem - 20)]
    n = 7
    hemp = []
    for k in range(n + 1):
        u = k / n
        hx_ = -170 + 340 * u + sway
        hy_ = hem + (28 if k % 2 == 0 else -22) + math.sin(t * 2.4 + k * 1.3) * 14
        hemp.append((hx_, hy_))
    pts += hemp
    pts += [(170 + sway, hem - 20), (150 - sway * 0.5, hem - 150), (96, top + 180), (40 + sway * 0.2, top + 40)]
    body = path_smooth(pts, tension=0.35)
    cv.drawPath(body, fill(col, 0.92))
    cv.save(); cv.clipPath(body, doAntiAlias=True)
    shd = skia.Path(); shd.addOval(skia.Rect.MakeLTRB(30, top + 60, 330, hem + 80))
    cv.drawPath(shd, fill(SHEET_SHADE, 0.55))
    for k in range(4):                                    # soft vertical folds
        fx = -90 + k * 60 + sway * 0.4
        cv.drawPath(path_smooth([(fx, top + 230), (fx + 8, top + 380), (fx - 6, hem - 40)], close=False), stroke(SHEET_SHADE, 5, 0.5))
    cv.restore()
    cv.drawPath(body, ink(7))
    # --- hood: pointed, with a dark opening
    hood = path_smooth([(-100, top + 150), (-96, top + 70), (-40, top + 6), (8 + sway * 0.3, top - 34), (46, top + 20),
                        (98, top + 78), (102, top + 150), (50, top + 196), (-50, top + 196)], tension=0.45)
    cv.drawPath(hood, fill(col)); cv.drawPath(hood, ink(7))
    cv.drawPath(path_smooth([(-100, top + 150), (-96, top + 70), (-40, top + 6)], close=False), stroke('#ffffff', 6, 0.5))
    face = ellipse(0, top + 118, 64, 74)
    cv.drawPath(face, fill(VOID)); cv.drawPath(face, ink(5))
    # --- the eyes
    e = EYE if expr != 'angry' else (255, 170, 70)
    shake = math.sin(t * 38) * 3 if expr == 'laughing' else 0
    for sx in (-1, 1):
        ex, ey = sx * 26 + shake, top + 112
        halo = skia.Paint(AntiAlias=True)
        halo.setShader(rad_grad((ex, ey), 46, [argb(e, 0.9), argb(e, 0.25), argb(e, 0)], [0.1, 0.5, 1]))
        cv.drawCircle(ex, ey, 46, halo)
        if expr == 'laughing':
            arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(ex - 14, ey - 10, ex + 14, ey + 18), 200, 140)
            cv.drawPath(arc, stroke(e, 7))
        elif expr == 'angry':
            cv.drawPath(path_poly([(ex - 15 * sx, ey - 14), (ex + 15 * sx, ey - 2), (ex + 10 * sx, ey + 12), (ex - 12 * sx, ey + 8)]), fill(e))
        else:
            cv.drawPath(ellipse(ex, ey, 9, 14), fill(e))
    mouth_open = (expr in ('laughing', 'grin') or talk)
    if mouth_open or expr == 'angry':
        mo = top + 168
        wob = (0.5 + 0.5 * math.sin(t * (30 if talk else 16))) if (talk or expr == 'laughing') else 1.0
        if expr == 'angry' and not talk:
            zz = [(-40, mo), (-24, mo - 8), (-8, mo + 6), (8, mo - 8), (24, mo + 6), (40, mo)]
            cv.drawPath(path_poly(zz, close=False), stroke((255, 190, 120), 6))
        else:
            hgt = 18 + 34 * wob
            gl2 = skia.Paint(AntiAlias=True)
            gl2.setShader(rad_grad((0, mo + 10), 110, [argb(EYE, 0.5), argb(EYE, 0)], [0.0, 1]))
            cv.drawCircle(0, mo + 10, 110, gl2)
            cres = path_smooth([(-50, mo - 12), (-26, mo + hgt * 0.5), (0, mo + hgt), (26, mo + hgt * 0.5), (50, mo - 12), (0, mo - 4)], tension=0.4)
            cv.drawPath(cres, fill('#fff6c8')); cv.drawPath(cres, ink(3.5))
            for j in range(-3, 4):
                cv.drawPath(path_poly([(j * 14 - 6, mo - 8 + abs(j) * 3), (j * 14 + 6, mo - 8 + abs(j) * 3), (j * 14, mo + 8 + abs(j) * 2)]), fill(VOID))
    cv.restore()
