"""Fonts and text for Everyday Why: Urdu (Noto Nastaliq, right to left) and Latin (Inter)."""
import os

from PIL import ImageFont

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


def draw_block(draw, text, center_x, top, size, fill, max_width, max_lines=3, weight="bold", stroke=0, stroke_fill=None, align="center"):
    """Draws wrapped text with its top at `top`; returns the bottom y."""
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


def block_height(draw, text, size, max_width, max_lines=3, weight="bold"):
    urdu = is_urdu(text)
    size, lines = fit(draw, text, size, max_width, max_lines, weight)
    return len(lines) * line_height(size, urdu)
