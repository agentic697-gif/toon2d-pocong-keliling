"""Bell Witch sets: bell_farm (moonlit Tennessee farm road), cabin (the Bell family's log cabin), graveyard.

Same conventions as outdoor.py / interiors.py: [(name, plane_z, painter(cv), opts), ...], meta."""
import math

import skia

from .paint import (fill, stroke, ink, shade, mix, path_poly, path_smooth, rrect, ellipse, blurred, lin_grad,
                    rad_grad, argb, rng, surface, draw_tex_quad, INK)
from . import textures as tx
from . import setkit as sk
from .light import MOODS, halo, pool
from .sets import Ground
from .outdoor import _band_painter
from .interiors import room_box


# =============================================================================== moonlit land (farm / graveyard)
def _land(mood, variant):
    m = MOODS[mood]
    vx, h0 = 540, 930
    G = Ground(vx, h0, 1.5)
    moon_on = mood in ('night', 'dream', 'dawn', 'haunt', 'dread')
    moon = (560, 330, 190)
    E = []                                              # lamp emitters (window of the cabin)
    tiles = [(tx.grass(900, 900, base='#5d6a40' if variant == 'farm' else '#566248', seed=7, density=1.25, blade=34), 4, 4, (-400, 400), {})]
    objs = []

    def road_x(Z):
        return 0.4 + 1.4 * (1 - math.exp(-max(Z - 3.0, 0) / 26.0)) * (1 if variant == 'farm' else 0.6)

    def road(z0, z1):
        def paint(cv):
            zs = []
            z = max(z0, 0.4)
            while z < z1:
                zs.append(z)
                z *= 1.06
            zs.append(z1)
            lp = skia.Paint()
            cv.saveLayer(None, lp)
            left = [G.proj(road_x(z) - 1.15, z) for z in zs]
            right = [G.proj(road_x(z) + 1.15, z) for z in zs]
            cv.drawPath(path_poly(left + right[::-1]), fill('#a88a66'))
            for off in (-0.65, 0.65):                     # wheel ruts
                pts = [G.proj(road_x(z) + off * 0.8, z) for z in zs]
                cv.drawPath(path_poly(pts, close=False), stroke('#7a5e44', 14, 0.45))
            for side in (left, right):
                cv.drawPath(path_poly(side, close=False), stroke('#4a3a2e', 3, 0.6))
            # fade the road out toward the far end of this band (and in from the near end) so planes at different
            # parallax never show a hard road apex poking above the horizon
            def y_of(Z):
                return G.proj(0, Z)[1]
            ya, yb = y_of(z1), y_of(z1 * 0.55)
            stops, pos = [argb((255, 255, 255), 0.0), argb((255, 255, 255), 1.0)], [0.0, 1.0]
            y_top, y_bot = ya, yb
            if z0 > 0.4:
                yc, yd = y_of(z0 * 1.5), y_of(z0)
                stops += [argb((255, 255, 255), 1.0), argb((255, 255, 255), 0.0)]
                span = yd - ya
                pos = [0.0, (yb - ya) / span, (yc - ya) / span, 1.0]
                y_bot = yd
            else:
                stops += [argb((255, 255, 255), 1.0)]
                pos = [0.0, (yb - ya) / (2600 - ya), 1.0]
                y_bot = 2600
            mk = skia.Paint(AntiAlias=True)
            mk.setShader(lin_grad((0, y_top), (0, y_bot), stops, pos))
            mk.setBlendMode(skia.BlendMode.kDstIn)
            cv.drawRect(skia.Rect.MakeLTRB(-900, -900, 2000, 3000), mk)
            cv.restore()
        return paint
    for (zz, a, b) in ((0.36, 0.35, 6.4), (6.1, 6.0, 42.0), (40.0, 40.0, 900.0)):
        if variant == 'grave':
            break
        fn = road(a, b)
        fn.__name__ = 'road'
        objs.append((zz, fn))

    def off_road(X, Z, margin=2.2):
        return abs(X - road_x(Z)) > margin

    r = rng(21)

    # ---- split-rail fence along the road
    def fence_piece(Z, side):
        def fn(cv):
            X = road_x(Z) + side * 2.3
            x, y = G.proj(X, Z)
            s = G.scale(Z)
            w = max(2.0, 0.09 * s)
            for dz in (0.0,):
                cv.drawLine(x, y, x, y - 1.15 * s, stroke('#4a3626', w))
            Z2 = Z + 2.2
            X2 = road_x(Z2) + side * 2.3
            x2, y2 = G.proj(X2, Z2)
            s2 = G.scale(Z2)
            for hh in (0.45, 0.9):
                cv.drawLine(x, y - hh * s, x2, y2 - hh * s2, stroke('#5a4430', max(1.5, 0.06 * s)))
        return fn
    if variant == 'farm':
        Z = 2.2
        while Z < 60:
            for side in (-1, 1):
                objs.append((Z, fence_piece(Z, side)))
            Z *= 1.0 + 0.45 / max(Z, 2.0) * 1.9

    # ---- log cabin on the far left (lit window)
    def cabin(cv):
        X, Z = -9.0 if variant == 'farm' else -14.0, 28.0
        x, y = G.proj(X, Z)
        s = G.scale(Z)
        W_, H_ = 5.2 * s, 2.5 * s
        cv.drawRect(skia.Rect.MakeLTRB(x - W_ / 2, y - H_, x + W_ / 2, y), fill('#5a4030'))
        for k in range(1, 7):
            cv.drawLine(x - W_ / 2, y - H_ + k * H_ / 7, x + W_ / 2, y - H_ + k * H_ / 7, stroke('#3a281e', max(1, 0.05 * s)))
        roof = path_poly([(x - W_ / 2 - 0.4 * s, y - H_), (x, y - H_ - 1.5 * s), (x + W_ / 2 + 0.4 * s, y - H_)])
        cv.drawPath(roof, fill('#3a2a28')); cv.drawPath(roof, ink(max(1, 0.06 * s)))
        cv.drawPath(rrect(x + W_ * 0.28 - 0.35 * s, y - 2.0 * s, 0.7 * s, 1.7 * s, 4), fill('#8a5a2e'))
        cv.drawPath(rrect(x + W_ * 0.28 - 0.35 * s, y - 2.0 * s, 0.7 * s, 1.7 * s, 4), ink(max(1, 0.04 * s)))
        wx, wy, ww, wh = x - 1.2 * s, y - 1.9 * s, 1.0 * s, 0.9 * s
        cv.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), fill('#f4c868'))
        cv.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, stroke('#3a281e', max(1, 0.05 * s)))
        cv.drawLine(wx, wy + wh / 2, wx + ww, wy + wh / 2, stroke('#3a281e', max(1, 0.05 * s)))
        cv.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), ink(max(1, 0.05 * s)))
        chim = rrect(x - W_ * 0.36, y - H_ - 1.6 * s, 0.7 * s, 1.6 * s, 3)
        cv.drawPath(chim, fill('#6a5a58')); cv.drawPath(chim, ink(max(1, 0.05 * s)))
        E.append(dict(kind='window', rect=(wx, wy, ww, wh)))
    if variant == 'farm':
        objs.append((28.0, cabin))

    # ---- bare trees (silhouettes) at several depths
    def bare_tree(X, Z, h, sd):
        def fn(cv):
            x, y = G.proj(X, Z)
            s = G.scale(Z)
            rr = rng(sd)
            col = '#20182c'
            tw = max(2.0, 0.22 * s)
            cv.drawLine(x, y, x + rr.uniform(-0.2, 0.2) * s, y - h * s, stroke(col, tw))
            def branch(bx, by, ang, ln, wd, depth):
                ex, ey = bx + math.cos(ang) * ln * s, by - math.sin(ang) * ln * s
                cv.drawLine(bx, by, ex, ey, stroke(col, max(1.0, wd * s)))
                if depth > 0:
                    branch(ex, ey, ang + rr.uniform(0.3, 0.8), ln * 0.68, wd * 0.62, depth - 1)
                    branch(ex, ey, ang - rr.uniform(0.3, 0.8), ln * 0.68, wd * 0.62, depth - 1)
            for k in range(4):
                by_ = y - h * s * (0.55 + k * 0.13)
                branch(x, by_, math.radians(60 + k * 12) if k % 2 else math.radians(120 - k * 12), h * 0.34, 0.11, 3)
        return fn
    tree_spots = [(-5.5, 6.5, 6.5), (7.5, 11.0, 8.0), (-11.0, 14.0, 9.0), (11.0, 20.0, 8.5), (-16.0, 40.0, 10.0),
                  (14.0, 46.0, 9.0), (-6.0, 70.0, 8.0), (9.0, 90.0, 9.0), (-12.0, 120.0, 9.0)]
    for k, (X, Z, h) in enumerate(tree_spots):
        objs.append((Z, bare_tree(X, Z, h, 30 + k)))

    # ---- corn / tall grass tufts
    for k in range(260):
        Z = 2.6 * (1.035 ** r.uniform(0, 120))
        X = r.choice([-1, 1]) * r.uniform(2.6, 32)
        if not off_road(X, Z, 2.8):
            continue
        def stalk(cv, X=X, Z=Z, sd=k):
            x, y = G.proj(X, Z)
            L = (1.5 if variant == 'farm' else 0.6) * G.scale(Z) * rng(sd).uniform(0.7, 1.15)
            rr = rng(sd)
            col = rr.choice(['#4a5a34', '#3e4e2e', '#566438'])
            for j in range(3):
                dx = rr.uniform(-0.12, 0.12) * L
                cv.drawLine(x + j * 3, y, x + j * 3 + dx, y - L, stroke(col, max(1, L / 28)))
        objs.append((Z, stalk))

    # ---- graveyard extras
    def stone(X, Z, kind, sd):
        def fn(cv):
            x, y = G.proj(X, Z)
            s = G.scale(Z)
            col = '#9a9ab0'
            if kind == 'cross':
                cv.drawPath(rrect(x - 0.07 * s, y - 1.3 * s, 0.14 * s, 1.3 * s, 3), fill('#7a5a3a'))
                cv.drawPath(rrect(x - 0.4 * s, y - 1.0 * s, 0.8 * s, 0.14 * s, 3), fill('#7a5a3a'))
                cv.drawPath(rrect(x - 0.07 * s, y - 1.3 * s, 0.14 * s, 1.3 * s, 3), ink(max(1, 0.03 * s)))
                cv.drawPath(rrect(x - 0.4 * s, y - 1.0 * s, 0.8 * s, 0.14 * s, 3), ink(max(1, 0.03 * s)))
                mound = ellipse(x, y - 0.05 * s, 1.0 * s, 0.22 * s)
                cv.drawPath(mound, fill('#4a3a30'))
            else:
                slab = skia.Path()
                slab.moveTo(x - 0.45 * s, y)
                slab.lineTo(x - 0.45 * s, y - 0.85 * s)
                slab.quadTo(x - 0.45 * s, y - 1.25 * s, x, y - 1.25 * s)
                slab.quadTo(x + 0.45 * s, y - 1.25 * s, x + 0.45 * s, y - 0.85 * s)
                slab.lineTo(x + 0.45 * s, y)
                slab.close()
                cv.drawPath(slab, fill(col)); cv.drawPath(slab, ink(max(1, 0.04 * s)))
                cv.drawLine(x, y - 1.05 * s, x, y - 0.65 * s, stroke('#6a6a82', max(1, 0.05 * s)))
                cv.drawLine(x - 0.15 * s, y - 0.9 * s, x + 0.15 * s, y - 0.9 * s, stroke('#6a6a82', max(1, 0.05 * s)))
            sp = fill('#120a2a', 0.4); blurred(sp, max(1, 0.1 * s))
            cv.drawPath(ellipse(x + 0.2 * s, y, 0.7 * s, 0.12 * s), sp)
        return fn
    if variant == 'grave':
        spots = [(-2.6, 3.2, 'cross'), (2.6, 3.9, 'stone'), (-4.6, 5.0, 'stone'), (4.8, 6.2, 'cross'), (-2.0, 7.5, 'stone'),
                 (2.2, 9.0, 'stone'), (-6.0, 10.0, 'stone'), (6.5, 12.0, 'stone'), (-3.0, 14.0, 'cross'), (3.5, 16.0, 'stone'),
                 (-7.0, 18.0, 'stone'), (7.0, 21.0, 'stone'), (-4.0, 24.0, 'stone'), (4.0, 28.0, 'stone'), (-8.0, 34.0, 'stone')]
        for k, (X, Z, kind) in enumerate(spots):
            objs.append((Z, stone(X, Z, kind, k)))

        def iron_fence(cv):
            for Z in [5 * (1.12 ** i) for i in range(0, 24)]:
                for side in (-1, 1):
                    X = side * 11.0
                    x, y = G.proj(X, Z)
                    s = G.scale(Z)
                    cv.drawLine(x, y, x, y - 1.3 * s, stroke('#1c1626', max(1.2, 0.05 * s)))
                    cv.drawPath(path_poly([(x - 0.05 * s, y - 1.3 * s), (x + 0.05 * s, y - 1.3 * s), (x, y - 1.5 * s)]), fill('#1c1626'))
        objs.append((9.0, iron_fence))

    def sky(cv):
        sk.sky(cv, m, x0=-600, y0=-800, x1=1700, y1=1000, seed=4, clouds=4, stars=70 if moon_on else 0,
               moon=moon if moon_on else None, sun=None if moon_on else (moon[0], moon[1] + 60, 120),
               cloud_band=(-200, 700))

    def far_extra(cv):
        sk.hills(cv, h0 + 8, -600, 1700, 90, '#2a2a52', seed=31, wav=420)
        sk.hills(cv, h0 + 24, -600, 1700, 40, '#232346', seed=32, wav=260)
        rr = rng(33)
        for k in range(16):
            x = rr.uniform(-300, 1400)
            if abs(x - vx) < 90:
                continue
            sk.foliage(cv, x, h0 + 8, rr.uniform(22, 50), '#20203e', seed=k + 60, ink_w=0)

    bands = [('ground', 1.0, 0.35, 6.4), ('mid', 1.12, 6.0, 42.0), ('far', 1.3, 40.0, 900.0)]

    def lights_sky(cv, mm):
        if moon_on:
            halo(cv, moon[0], moon[1], 520, (190, 200, 255), 0.20, core=0.1, hot=False)

    def lights_band(cv, mm):
        if E:
            sk.draw_emitters(cv, E, mm, mood in ('night', 'dream', 'haunt', 'dread'))

    layers = [('sky', 30.0, sky, dict(grade=False, lights=lights_sky))]
    fogc = {'night': '#7a86c8', 'haunt': '#3a4a88', 'dread': '#8a2a3a'}.get(mood, '#f0b8b0')
    for name, pz, z0, z1 in bands:
        ob = [o for o in objs if not (o[1].__name__ == 'road' and not (z0 <= o[0] < z1))]
        if name == 'far':
            ob.append((899.0, far_extra))
        opts = dict(lights=lights_band if name == 'mid' else None)
        if name == 'far':
            opts.update(blur=0.8)
        if opts.get('lights') is None:
            opts.pop('lights')
        layers.append((name, pz, _band_painter(G, tiles, ob, z0, z1, fog=(fogc, 0.55, 220), back=('#1c1236', 0.55)), opts))

    def near(cv):
        rr = rng(12)
        for k in range(60):
            x = rr.choice([rr.uniform(-300, 220), rr.uniform(860, 1400)])
            y = rr.uniform(1900, 2500)
            L = rr.uniform(260, 560)
            cv.drawPath(path_poly([(x - 9, y), (x + rr.uniform(-90, 90), y - L), (x + 9, y)]), fill(rr.choice(['#2a2a3e', '#34344a', '#222236'])))
    layers.append(('near', 0.55, near, dict(blur=10)))
    return layers, dict(ground=G, ground_y=1650, h0=h0, vx=vx, moon=moon)


def bell_farm(mood):
    return _land(mood, 'farm')


def graveyard(mood):
    return _land(mood, 'grave')


# =============================================================================== CABIN INTERIOR
def cabin(mood):
    m = MOODS[mood]
    night = mood in ('night', 'dream', 'haunt', 'dread')
    E = []
    back = (140, 200, 940, 1250)

    def room(cv):
        logs = tx.wood_planks(1200, 1600, plank=92, base='#6a4a32', seed=5, nails=False)
        room_box(cv, back,
                 back_tex=tx.wood_planks(800, 1050, plank=88, base='#74523a', seed=6, nails=False),
                 left_tex=logs, right_tex=logs,
                 floor_tex=tx.wood_planks(1400, 1400, plank=140, base='#5a3e2a', seed=8, vertical=True),
                 ceil_tex=tx.wood_planks(1400, 1000, plank=170, base='#4a3224', seed=9))
        # chinking lines between the logs on the back wall
        for yy in range(290, 1250, 88):
            cv.drawLine(140, yy, 940, yy, stroke('#b8a68a', 4, 0.55))
        # ---- stone fireplace, centre
        fx0, fx1, fy0 = 470, 700, 790
        cv.drawPath(rrect(fx0 - 20, fy0 - 60, fx1 - fx0 + 40, 1250 - fy0 + 60, 6), fill('#8a8696'))
        cv.drawPath(rrect(fx0 - 20, fy0 - 60, fx1 - fx0 + 40, 1250 - fy0 + 60, 6), ink(5))
        r = rng(3)
        for row in range(7):
            for col in range(4):
                bx_, by_ = fx0 - 10 + col * 58 + (row % 2) * 24, fy0 - 50 + row * 68
                cv.drawPath(rrect(bx_, by_, 52, 60, 8), fill(r.choice(['#9a96a6', '#7e7a8c', '#a8a4b4'])))
                cv.drawPath(rrect(bx_, by_, 52, 60, 8), ink(2.5, 0.6))
        hole = skia.Path(); hole.moveTo(fx0 + 20, 1250); hole.lineTo(fx0 + 20, 1020); hole.quadTo(fx0 + 20, 930, 585, 930)
        hole.quadTo(fx1 - 20, 930, fx1 - 20, 1020); hole.lineTo(fx1 - 20, 1250); hole.close()
        cv.drawPath(hole, fill('#1a1014')); cv.drawPath(hole, ink(6))
        fl = path_smooth([(520, 1250), (532, 1150), (560, 1090), (572, 1010), (590, 1100), (620, 1060), (640, 1140), (654, 1250)])
        cv.drawPath(fl, fill('#f08a30'))
        cv.drawPath(path_smooth([(552, 1250), (570, 1170), (590, 1120), (608, 1170), (624, 1250)]), fill('#ffe08a'))
        for lx_ in (520, 590, 650):
            cv.drawPath(rrect(lx_ - 38, 1226, 80, 24, 10), fill('#4a2e1e')); cv.drawPath(rrect(lx_ - 38, 1226, 80, 24, 10), ink(3))
        cv.drawPath(rrect(fx0 - 50, fy0 - 82, fx1 - fx0 + 100, 34, 6), fill('#5a3a24')); cv.drawPath(rrect(fx0 - 50, fy0 - 82, fx1 - fx0 + 100, 34, 6), ink(5))
        E.append(dict(kind='lamp', pos=(585, 1080), r=420, lit=True, ground=1260))
        # candle + hymnal on the mantel
        cv.drawPath(rrect(530, fy0 - 126, 18, 44, 3), fill('#f4eedc')); cv.drawPath(rrect(530, fy0 - 126, 18, 44, 3), ink(3))
        cv.drawPath(path_smooth([(527, fy0 - 126), (539, fy0 - 160), (551, fy0 - 126)]), fill('#ffd060'))
        E.append(dict(kind='lamp', pos=(539, fy0 - 134), r=150, lit=True, ground=None))
        cv.drawPath(rrect(600, fy0 - 108, 64, 26, 3), fill('#3a2a4a')); cv.drawPath(rrect(600, fy0 - 108, 64, 26, 3), ink(3))
        # ---- bed, left
        cv.drawPath(rrect(150, 880, 20, 370, 4), fill('#4a3020')); cv.drawPath(rrect(150, 880, 20, 370, 4), ink(4))
        cv.drawPath(rrect(150, 1020, 300, 60, 8), fill('#f0e6d0')); cv.drawPath(rrect(150, 1020, 300, 60, 8), ink(4))
        mat = path_poly([(170, 1090), (440, 1090), (460, 1250), (150, 1250)])
        cv.drawPath(mat, fill('#a8564a'))
        cv.save(); cv.clipPath(mat, doAntiAlias=True)
        for ix in range(8):
            for iy in range(4):
                cv.drawRect(skia.Rect.MakeXYWH(150 + ix * 40, 1090 + iy * 40, 40, 40), fill(r.choice(['#a8564a', '#d8b86a', '#5f82b4', '#e8dcc0'])))
        cv.restore()
        cv.drawPath(mat, ink(4))
        cv.drawPath(path_smooth([(176, 1020), (260, 990), (330, 1010), (340, 1060), (180, 1062)]), fill('#f4eee0'))
        # ---- cabinet with the vial, right
        cv.drawPath(rrect(745, 840, 180, 410, 8), fill('#5a3a24')); cv.drawPath(rrect(745, 840, 180, 410, 8), ink(5))
        cv.drawPath(rrect(760, 860, 150, 150, 6), fill('#2a1c18')); cv.drawPath(rrect(760, 860, 150, 150, 6), ink(3.5))
        cv.drawLine(760, 935, 910, 935, stroke('#6a4a30', 8))
        cv.drawPath(rrect(760, 1030, 70, 200, 6), fill('#6a4a30')); cv.drawPath(rrect(760, 1030, 70, 200, 6), ink(3.5))
        cv.drawPath(rrect(840, 1030, 70, 200, 6), fill('#6a4a30')); cv.drawPath(rrect(840, 1030, 70, 200, 6), ink(3.5))
        for kx in (818, 852):
            cv.drawCircle(kx, 1130, 6, fill('#c8a050'))
        # the vial: small green glass bottle with a cork, on the top shelf
        vial = path_smooth([(808, 934), (808, 892), (820, 880), (820, 862), (844, 862), (844, 880), (856, 892), (856, 934)])
        cv.drawPath(vial, fill('#6ad88a')); cv.drawPath(path_poly([(810, 910), (854, 910), (856, 934), (808, 934)]), fill('#2fa860'))
        cv.drawPath(vial, ink(4))
        cv.drawPath(rrect(823, 850, 18, 16, 3), fill('#b8864a')); cv.drawPath(rrect(823, 850, 18, 16, 3), ink(3))
        cv.drawPath(ellipse(816, 896, 4, 12), fill('#ffffff', 0.6))
        E.append(dict(kind='lamp', pos=(832, 905), r=90, lit=True, ground=None))
        cv.drawPath(rrect(775, 905, 22, 29, 4), fill('#c8a050')); cv.drawPath(rrect(775, 905, 22, 29, 4), ink(3))
        # ---- window with moonlight (back wall, between bed and fireplace, high)
        wx, wy, ww, wh = 290, 470, 120, 200
        cv.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), fill('#2a3a7a' if night else '#a8c8ec'))
        if night:
            cv.drawCircle(wx + 84, wy + 56, 26, fill('#f4f2ff'))
            for k in range(7):
                cv.drawCircle(wx + 10 + k * 17, wy + 150 - (k * 37) % 120, 2.2, fill('#ffffff', 0.9))
        cv.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, stroke('#4a3020', 8))
        cv.drawLine(wx, wy + wh / 2, wx + ww, wy + wh / 2, stroke('#4a3020', 8))
        cv.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), ink(6))
        cv.drawPath(rrect(wx - 12, wy + wh, ww + 24, 14, 4), fill('#5a3a24')); cv.drawPath(rrect(wx - 12, wy + wh, ww + 24, 14, 4), ink(3.5))
        cv.drawPath(path_poly([(wx - 8, wy - 6), (wx + 26, wy - 6), (wx + 12, wy + wh * 0.75), (wx - 8, wy + wh * 0.8)]), fill('#e8dcc0'))
        cv.drawPath(path_poly([(wx + ww + 8, wy - 6), (wx + ww - 26, wy - 6), (wx + ww - 12, wy + wh * 0.75), (wx + ww + 8, wy + wh * 0.8)]), fill('#e8dcc0'))
        # rag rug
        rug = path_poly([(340, 1330), (840, 1330), (980, 1560), (200, 1560)])
        cv.drawPath(rug, fill('#7a3a3a'))
        cv.drawPath(path_poly([(380, 1350), (800, 1350), (920, 1530), (260, 1530)]), stroke('#d8b86a', 10, 0.9))
        # hanging cast-iron pot on the right wall
        cv.drawCircle(980, 420, 36, fill('#2a2634')); cv.drawCircle(980, 420, 36, ink(4))

    def near(cv):
        # blurred roof beam across the top and a chair back in the lower-left corner
        cv.drawPath(rrect(-300, -160, 1700, 150, 10), fill('#2a1c16'))
        cv.drawPath(rrect(-120, 1500, 190, 1100, 18), fill('#3a281e')); cv.drawPath(rrect(-120, 1500, 190, 1100, 18), ink(6))
        cv.drawPath(rrect(1010, 1760, 170, 900, 18), fill('#3a281e')); cv.drawPath(rrect(1010, 1760, 170, 900, 18), ink(6))

    def lights_room(cv, mm):
        sk.draw_emitters(cv, E, mm, True)

    return [
        ('room', 1.5, room, dict(lights=lights_room)),
        ('near', 0.62, near, dict(blur=9)),
    ], dict(ground_y=1500, fire=(585, 1080), vial=(832, 905), bed=(300, 1100))
