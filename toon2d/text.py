"""Fonts, in-world text and burned-in captions."""
import functools
import math
import os

import skia

from .paint import C, fill, stroke, argb, INK, HERE

FONT_PATH = os.path.join(HERE, 'fonts', 'Poppins-ExtraBold.ttf')           # in-world text
CAP_FONT_PATH = os.path.join(HERE, 'fonts', 'Oswald-SemiBold.ttf')         # burned-in captions (tall, condensed)


@functools.lru_cache(maxsize=4)
def typeface(path=FONT_PATH):
    return skia.Typeface.MakeFromFile(path)


@functools.lru_cache(maxsize=256)
def font(size, path=FONT_PATH):
    f = skia.Font(typeface(path), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def text_width(s, size):
    return font(size).measureText(s)


def draw_text(cv, s, cx, baseline, size, col='#ffffff', outline=None, ow=0.0, align='center', skew=0.0):
    f = font(size)
    w = f.measureText(s)
    x = cx - w / 2 if align == 'center' else (cx - w if align == 'right' else cx)
    blob = skia.TextBlob.MakeFromString(s, f)
    if outline:
        cv.drawTextBlob(blob, x, baseline, stroke(outline, ow))
    cv.drawTextBlob(blob, x, baseline, fill(col))
    return w


# ----------------------------------------------------------------------------- captions
CAP_SIZE = 84            # cap height ~68 px: tall condensed caps
CAP_Y = 0.68             # centre of the caption block, fraction of height
CAP_MAX_W = 900          # inside the Shorts safe zone (90 px side margins)
CAP_TRACK = 0.035        # extra letter spacing, in em
CAP_COL = '#ece1c2'      # warm cream


def _cap_font(size):
    return font(size, CAP_FONT_PATH)


def _tracked_width(s, size):
    f = _cap_font(size)
    return sum(f.measureText(ch) for ch in s) + CAP_TRACK * size * max(0, len(s) - 1)


def caption_lines(words, size=CAP_SIZE):
    """1-2 words -> max 2 lines that fit the safe width."""
    txt = ' '.join(words)
    if _tracked_width(txt, size) <= CAP_MAX_W or len(words) == 1:
        return [txt]
    return [words[0], ' '.join(words[1:])]


def _tracked_blob(s, size):
    f = _cap_font(size)
    b = skia.TextBlobBuilder()
    x = 0.0
    xs = []
    for ch in s:
        xs.append(x)
        x += f.measureText(ch) + CAP_TRACK * size
    glyphs = list(f.textToGlyphs(s))
    b.allocRunPos(f, glyphs, [skia.Point(gx, 0) for gx in xs])
    return b.make(), _tracked_width(s, size)


def draw_caption(cv, words, age, W=1080, H=1920, size=CAP_SIZE):
    """age = seconds since the chunk's onset (drives the quick pop-in)."""
    if not words:
        return
    k = min(1.0, age / 0.12)
    sc = 0.9 + 0.16 * math.sin(k * math.pi * 0.5) if k < 1 else 1.0
    if 0.6 < k < 1.0:
        sc = 1.04 - (k - 0.6) / 0.4 * 0.04
    alpha = min(1.0, age / 0.05 + 0.3)
    lines = caption_lines(words, size)
    lh = size * 1.0
    cy = H * CAP_Y - (len(lines) - 1) * lh / 2
    cv.save()
    cv.translate(W / 2, H * CAP_Y)
    cv.scale(sc, sc)
    cv.translate(-W / 2, -H * CAP_Y)
    for i, ln in enumerate(lines):
        base = cy + i * lh + size * 0.40
        blob, w = _tracked_blob(ln, size)
        x = W / 2 - w / 2
        sh = skia.Paint(AntiAlias=True)
        sh.setColor4f(C((0x0c, 0x08, 0x18), 0.80 * alpha))
        sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))
        cv.drawTextBlob(blob, x + 2, base + 5, sh)
        cv.drawTextBlob(blob, x, base, stroke((0x14, 0x0e, 0x1e), 3.5, 0.55 * alpha))
        cv.drawTextBlob(blob, x, base, fill(CAP_COL, alpha))
    cv.restore()
