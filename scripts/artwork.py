"""Locate a filled disc around each intended grid centre without stretching it."""

import math
from functools import lru_cache
from statistics import median

from PIL import Image, ImageDraw, ImageFont, ImageOps

SIZE = 1024
GOLD = "#ffdf94"
NAVY = "#10233b"


def load_png(path):
    with Image.open(path) as im:
        if im.format != "PNG" or im.is_animated:
            raise ValueError(f"{path.name} 须为静态 PNG")
        return im.convert("RGBA")


def span(image, x, y, dx, dy):
    # The centre must lie inside a solid round face. Stop at the first gutter,
    # even when a neighbouring card has drifted across the nominal grid line.
    def edge(sign):
        a, b = x, y
        while (
            0 <= a < image.width
            and 0 <= b < image.height
            and image.getpixel((a, b)) >= 128
        ):
            a += sign * dx
            b += sign * dy
        return a if dx else b

    return edge(-1) + 1, edge(1)


def locate(alpha, index, grid):
    step = min(alpha.size) / grid
    x = round((index % grid + 0.5) * alpha.width / grid)
    y = round((index // grid + 0.5) * alpha.height / grid)
    if step < 64 or alpha.getpixel((x, y)) < 128:
        raise ValueError("空格或中心透明，需完整实底圆卡")

    def bounds(horizontal):
        # A protruding number tab or a few stray dots must not set the diameter.
        spans = []
        for k in range(-4, 5):
            off = round(k * step / 60)
            spans.append(
                span(alpha, x, y + off, 1, 0)
                if horizontal
                else span(alpha, x + off, y, 0, 1)
            )
        return tuple(int(median(axis)) for axis in zip(*spans))

    for _ in range(2):
        left, right = bounds(True)
        top, bottom = bounds(False)
        x, y = (left + right) // 2, (top + bottom) // 2
    w, h = right - left, bottom - top
    short = min(w, h)
    if left <= 0 or top <= 0 or right >= alpha.width or bottom >= alpha.height:
        raise ValueError("轮廓触及原图边界，请增加透明留白")
    if short < step * 0.55 or max(w, h) > step * 1.06 or max(w, h) > short * 1.10:
        raise ValueError(f"轮廓异常 {w}×{h}，检查跨格、连接或椭圆")
    r = max(w, h) // 2 + 1
    box = (x - r, y - r, x + r, y + r)
    # Reject squares, broken circles and excessive holes; ignore nearby artwork.
    corners = sum(
        alpha.getpixel((x + i, y + j)) > 127
        for i in (-int(0.84 * r), int(0.84 * r))
        for j in (-int(0.84 * r), int(0.84 * r))
    )
    if corners > 1:
        raise ValueError("未找到圆形外轮廓")
    sample = alpha.crop(box).resize((96, 96), Image.Resampling.BOX)
    interior = [
        sample.getpixel((i, j))
        for i in range(96)
        for j in range(96)
        if (i - 47.5) ** 2 + (j - 47.5) ** 2 < 45**2
    ]
    if sum(v < 180 for v in interior) > len(interior) * 0.01:
        raise ValueError("圆内存在透明破洞")
    return box, (w, h)


@lru_cache
def mask():
    a = Image.new("L", (SIZE * 4, SIZE * 4))
    ImageDraw.Draw(a).ellipse((0, 0, a.width - 1, a.height - 1), fill=255)
    return a.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def normalize(im, pixel=False):
    # Back a jagged or slightly recessed edge with dark enamel, then apply
    # the exact same antialiased silhouette to both faces.
    mode = Image.Resampling.NEAREST if pixel else Image.Resampling.LANCZOS
    result = Image.new("RGBA", (SIZE, SIZE), NAVY)
    result.alpha_composite(im.resize(result.size, mode))
    result.putalpha(mask())
    return result


def draw_text(draw, font_path, value, x, y, width, height, color, stroke=0, minimum=26):
    for size in range(height, minimum - 1, -2):
        font = ImageFont.truetype(str(font_path), size)
        left, top, right, bottom = draw.textbbox((0, 0), value, font=font)
        if right - left <= width and bottom - top <= height:
            draw.text(
                (x - (left + right) / 2, y - (top + bottom) / 2),
                value,
                fill=color,
                font=font,
                stroke_width=stroke,
            )
            return
    raise ValueError(f"文字过长，缩短后重试：{value!r}")


def label(face, card, font):
    draw = ImageDraw.Draw(face)
    draw.ellipse((452, 22, 572, 142), fill=NAVY, outline=GOLD, width=6)
    draw_text(draw, font, card["id"], 512, 82, 100, 54, GOLD)
    draw.rounded_rectangle(
        (210, 746, 814, 890), radius=65, fill=NAVY, outline=GOLD, width=7
    )
    draw_text(draw, font, card["title"], 512, 816, 544, 88, GOLD)
    face.putalpha(mask())


def palette(design, card):
    return {
        "paper": ("#005271", "#86ecde"),
        "ink": ("#7f3024", "#ffca77"),
        "toy": ("#372475", "#bcb6ff"),
        "crayon": ("#185041", "#ffd875"),
    }.get(card.get("style", design.get("style")), (NAVY, GOLD))


def question(face, design, card, font):
    ink, accent = palette(design, card)
    y = 160 if design.get("position") == "top" else 864
    draw = ImageDraw.Draw(face)
    draw.ellipse((4, 4, 1019, 1019), outline=ink, width=14)
    draw.ellipse((18, 18, 1005, 1005), outline=accent, width=5)
    draw.rounded_rectangle(
        (202, y - 70, 822, y + 70), 70, fill=ink, outline="#fff8e6", width=6
    )
    draw.ellipse((224, y - 50, 324, y + 50), fill=accent)
    draw_text(draw, font, card["id"], 274, y, 88, 52, ink, 1)
    draw_text(draw, font, card["title"], 559, y, 448, 82, "#fff8e6", 2, minimum=52)
    face.putalpha(mask())


def thumbnail(face):
    """Preserve the whole scene before the question is typeset."""
    return face.resize((280, 280), Image.Resampling.LANCZOS)


def flip_face(icon, design, card, font):
    ink, accent = palette(design, card)
    cream = "#fff9e9"
    face = Image.new("RGBA", (SIZE, SIZE), ink)
    draw = ImageDraw.Draw(face)
    draw.ellipse((16, 16, 1007, 1007), outline=accent, width=6)
    draw.ellipse((62, 62, 961, 961), fill=cream)
    for i in range(60):
        angle = math.tau * i / 60
        x, y = 512 + 470 * math.cos(angle), 512 + 470 * math.sin(angle)
        r = 8 if i % 5 == 0 else 4
        draw.ellipse((x - r, y - r, x + r, y + r), fill=accent)
    draw.ellipse((360, 108, 664, 412), fill=ink)
    face.alpha_composite(icon, (372, 120))
    for x, y, r in [(272, 305, 36), (752, 305, 36), (320, 224, 15), (704, 224, 15)]:
        draw.polygon(
            [
                (x, y - r),
                (x + r * 0.25, y - r * 0.25),
                (x + r, y),
                (x + r * 0.25, y + r * 0.25),
                (x, y + r),
                (x - r * 0.25, y + r * 0.25),
                (x - r, y),
                (x - r * 0.25, y - r * 0.25),
            ],
            fill=ink,
        )
    draw_text(draw, font, card["answer"], 512, 524, 810, 150, ink, 3, minimum=64)
    draw.rounded_rectangle((362, 633, 662, 645), 6, fill=accent)
    draw_text(draw, font, card["hint"], 512, 715, 722, 76, ink, 1, minimum=52)
    draw.rounded_rectangle((298, 796, 726, 888), 46, fill=ink)
    draw_text(
        draw,
        font,
        design["series"] + "  ·  " + card["id"],
        512,
        842,
        390,
        48,
        cream,
        minimum=36,
    )
    face.putalpha(mask())
    return face


def retitle(face, card, font):
    """Replace a short AI title inside the low curved nameplate only."""
    draw = ImageDraw.Draw(face)
    draw.rounded_rectangle(
        (304, 832, 720, 958), radius=40, fill="#1a1410", outline="#e9ad50", width=5
    )
    draw.rounded_rectangle((312, 840, 712, 950), radius=33, outline="#835029", width=2)
    draw_text(draw, font, card["title"], 512, 895, 380, 88, GOLD, 2)
    face.putalpha(mask())


def attribute_face(card, font):
    frame = Image.new("RGBA", (SIZE, SIZE), NAVY)
    draw = ImageDraw.Draw(frame)
    for inset, width in [(10, 11), (34, 3), (64, 2)]:
        draw.ellipse(
            (inset, inset, 1023 - inset, 1023 - inset), outline=GOLD, width=width
        )
    draw_text(draw, font, card["id"], 512, 164, 250, 56, GOLD)
    draw_text(draw, font, card["title"], 512, 305, 690, 96, GOLD)
    draw.line((262, 402, 762, 402), fill=GOLD, width=3)
    lines = card["stats"].splitlines()
    if len(lines) > 4 or any(not l.strip() for l in lines):
        raise ValueError("属性文字需 1–4 个非空行")
    for i, line in enumerate(lines):
        draw_text(
            draw,
            font,
            line,
            512,
            610 + (i - (len(lines) - 1) / 2) * 84,
            630,
            58,
            "#fff6db",
        )
    frame.putalpha(mask())
    return frame


def preview(paths, columns, target, tile=410):
    pad = 18
    rows = (len(paths) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * tile + pad, rows * tile + pad), "#f5f2ea")
    for i, path in enumerate(paths):
        with Image.open(path) as im:
            thumb = ImageOps.contain(
                im, (tile - pad, tile - pad), Image.Resampling.LANCZOS
            )
            canvas.paste(
                thumb, (pad + i % columns * tile, pad + i // columns * tile), thumb
            )
    canvas.save(target)
