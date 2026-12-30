"""Fonts and text for Dunya Ki Sair: Urdu (Noto Nastaliq, right to left) and Latin (Inter)."""
import os
from collections import OrderedDict

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
URDU = os.path.join(HERE, "NotoNastaliqUrdu.ttf")
LATIN = {"bold": os.path.join(HERE, "Inter-Bold.otf"), "black": os.path.join(HERE, "Inter-Black.otf"), "medium": os.path.join(HERE, "Inter-Medium.otf")}
_cache = {}


def is_urdu(text):
    return any("\u0600" <= ch <= "\u06ff" or "\ufb50" <= ch <= "\ufeff" for ch in text or "")


def font(size, urdu=False, weight="bold"):
    key = (size, urdu, weight)
    if key not in _cache:
        path = URDU if urdu else LATIN[weight]
        _cache[key] = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    return _cache[key]


def _opts(urdu):
    return {"direction": "rtl", "language": "ur"} if urdu else {}


def measure(draw, text, size, weight="bold"):
    urdu = is_urdu(text)
    box = draw.textbbox((0, 0), text, font=font(size, urdu, weight), **_opts(urdu))
    return box[2] - box[0], box


def wrap(draw, text, size, max_width, weight="bold"):
    """Breaks text into lines no wider than max_width (words keep their reading order in both scripts)."""
    words = text.split()
    lines, current = [], []
    for word in words:
        trial = " ".join(current + [word])
        if current and measure(draw, trial, size, weight)[0] > max_width:
            lines.append(" ".join(current)); current = [word]
        else:
            current.append(word)
    if current: lines.append(" ".join(current))
    return lines


def line_height(size, urdu):
    return int(size * (1.75 if urdu else 1.22))


def fit(draw, text, size, max_width, max_lines, weight="bold", smallest=28):
    """The biggest size (down to `smallest`) at which the text fits in max_lines lines."""
    while size > smallest:
        lines = wrap(draw, text, size, max_width, weight)
        if len(lines) <= max_lines: return size, lines
        size -= 4
    return size, wrap(draw, text, size, max_width, weight)


_sprites = OrderedDict()
_SPRITE_LIMIT = 160


def _sprite(text, size, max_width, max_lines, weight, align):
    """The text as a grey mask, laid out once and reused: shaping Nastaliq on every frame is slow."""
    key = (text, size, max_width, max_lines, weight, align)
    hit = _sprites.get(key)
    if hit is not None:
        _sprites.move_to_end(key)
        return hit
    scratch = ImageDraw.Draw(Image.new("L", (8, 8)))
    urdu = is_urdu(text)
    size, lines = fit(scratch, text, size, max_width, max_lines, weight)
    lh = line_height(size, urdu)
    f = font(size, urdu, weight)
    boxes = [measure(scratch, line, size, weight) for line in lines]
    # Nastaliq letters reach well above and below their line box, so the mask keeps a wide margin all round.
    pad = int(size * 0.9)
    width = max((w for w, _ in boxes), default=1)
    mask = Image.new("L", (int(width + 2 * pad), max(1, lh * len(lines)) + 2 * pad), 0)
    d = ImageDraw.Draw(mask)
    for i, (line, (w, box)) in enumerate(zip(lines, boxes)):
        x = pad + ((width - w) / 2 if align == "center" else (width - w if align == "right" else 0))
        d.text((x - box[0], pad + i * lh - box[1] + (lh - (box[3] - box[1])) / 2), line, font=f, fill=255, **_opts(urdu))
    _sprites[key] = (mask, width, pad, lh * len(lines))
    if len(_sprites) > _SPRITE_LIMIT: _sprites.popitem(last=False)
    return _sprites[key]


def draw_block(draw, text, center_x, top, size, fill, max_width, max_lines=3, weight="bold", stroke=0, stroke_fill=None, align="center"):
    """Draws wrapped text with its top at `top`; returns the bottom y."""
    if not text: return top
    target = getattr(draw, "_image", None)
    if stroke or target is None or target.mode not in ("RGB", "RGBA"):
        return _draw_block_direct(draw, text, center_x, top, size, fill, max_width, max_lines, weight, stroke, stroke_fill, align)
    mask, width, pad, height = _sprite(text, size, max_width, max_lines, weight, align)
    if align == "center": x = center_x - width / 2
    elif align == "right": x = center_x - width
    else: x = center_x
    target.paste(tuple(fill), (int(round(x)) - pad, int(round(top)) - pad), mask)
    return top + height


def _draw_block_direct(draw, text, center_x, top, size, fill, max_width, max_lines=3, weight="bold", stroke=0, stroke_fill=None, align="center"):
    urdu = is_urdu(text)
    size, lines = fit(draw, text, size, max_width, max_lines, weight)
    lh = line_height(size, urdu)
    f = font(size, urdu, weight)
    y = top
    for line in lines:
        width, box = measure(draw, line, size, weight)
        if align == "center": x = center_x - width / 2
        elif align == "right": x = center_x - width
        else: x = center_x
        draw.text((x - box[0], y - box[1] + (lh - (box[3] - box[1])) / 2), line, font=f, fill=fill,
                  stroke_width=stroke, stroke_fill=stroke_fill, **_opts(urdu))
        y += lh
    return y


_heights = {}


def block_height(draw, text, size, max_width, max_lines=3, weight="bold"):
    key = (text, size, max_width, max_lines, weight)
    if key not in _heights:
        urdu = is_urdu(text)
        size2, lines = fit(draw, text, size, max_width, max_lines, weight)
        _heights[key] = len(lines) * line_height(size2, urdu)
    return _heights[key]
