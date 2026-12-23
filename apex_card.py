"""APEX VIP signal picture: the APEX header and robot artwork (apex_template.png) plus a BUY/SELL button and price boxes drawn fresh for each signal."""
import os
from datetime import datetime, timedelta
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W = 1081
BG = (1, 4, 12)
BLUE = ((30, 120, 255), (8, 48, 170))
RED = ((235, 55, 70), (140, 18, 40))


def font(size, bold=True):
    for p in (os.path.join(HERE, "Inter-Bold.otf" if bold else "Inter-Medium.otf"),
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def fit(draw, text, max_w, size, bold=True):
    while size > 18:
        f = font(size, bold)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return font(18, bold)


def gradient(w, h, top, bottom):
    g = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return g


def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    return m


def money(x):
    return f"{x:,.2f}"


def render(tr, path="scalp.png", total=60):
    up = tr["side"] == "BUY"
    top = Image.open(os.path.join(HERE, "apex_template.png")).convert("RGB")
    th = top.size[1]
    H = th + 335
    img = Image.new("RGB", (W, H), BG)
    img.paste(top, (0, 0))
    d = ImageDraw.Draw(img)

    # fade the bottom of the artwork into the dark background
    fade = 60
    strip = img.crop((0, th - fade, W, th))
    dark = Image.new("RGB", strip.size, BG)
    mask = Image.linear_gradient("L").resize(strip.size)
    img.paste(Image.composite(dark, strip, mask), (0, th - fade))

    # wipe the sample BUY button and draw the real one
    wm = Image.new("L", img.size, 0)
    ImageDraw.Draw(wm).rounded_rectangle([34, 384, 612, 568], 60, fill=255)
    wm = wm.filter(ImageFilter.GaussianBlur(10))
    img.paste(Image.new("RGB", img.size, (1, 4, 13)), (0, 0), wm)
    d = ImageDraw.Draw(img)
    bx0, by0, bx1, by1 = 40, 392, 607, 560
    c_top, c_bot = BLUE if up else RED
    glow = Image.new("RGB", img.size, (0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([bx0 - 6, by0 - 6, bx1 + 6, by1 + 6], 56, fill=c_bot)
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img.paste(Image.composite(glow, img, Image.eval(glow.convert("L"), lambda v: min(255, v * 2))), (0, 0))
    btn = gradient(bx1 - bx0, by1 - by0, c_top, c_bot)
    img.paste(btn, (bx0, by0), rounded_mask(bx1 - bx0, by1 - by0, 52))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([bx0, by0, bx1, by1], 52, outline=(150, 200, 255) if up else (255, 150, 160), width=3)
    cy = (by0 + by1) // 2
    ax = bx0 + 100
    if up:
        d.polygon([(ax - 50, cy + 32), (ax, cy - 38), (ax + 50, cy + 32), (ax + 26, cy + 32), (ax, cy - 6), (ax - 26, cy + 32)], fill=(255, 255, 255))
    else:
        d.polygon([(ax - 50, cy - 32), (ax, cy + 38), (ax + 50, cy - 32), (ax + 26, cy - 32), (ax, cy + 6), (ax - 26, cy - 32)], fill=(255, 255, 255))
    f = font(130)
    word = tr["side"]
    d.text((bx0 + 190 + (bx1 - bx0 - 190) // 2, cy - 2), word, font=f, fill=(255, 255, 255), anchor="mm")

    # signal counter badge (top, left of the tagline)
    pill = f"SIGNAL  {tr['n']:02d} / {total}"
    pf = font(40)
    pw = int(d.textlength(pill, font=pf)) + 56
    px0, py0 = 275, 26
    d.rounded_rectangle([px0, py0, px0 + pw, py0 + 70], 35, fill=(6, 28, 66), outline=(70, 150, 255), width=3)
    d.text((px0 + pw // 2, py0 + 35), pill, font=pf, fill=(255, 255, 255), anchor="mm")

    # price boxes
    gap, m = 20, 40
    bw = (W - 2 * m - 2 * gap) // 3
    y0, y1 = th + 5, th + 255
    items = [("ENTRY", money(tr["entry"]), (255, 255, 255), "market price"),
             ("STOP LOSS (SL)", money(tr["sl"]), (255, 85, 95), f"-{abs(tr['entry'] - tr['sl']):.2f} points"),
             ("TAKE PROFIT (TP)", money(tr["tp"]), (70, 235, 120), f"+{abs(tr['tp'] - tr['entry']):.2f} points")]
    for i, (label, val, col, sub) in enumerate(items):
        x0 = m + i * (bw + gap)
        d.rounded_rectangle([x0, y0, x0 + bw, y1], 30, fill=(3, 12, 28), outline=(30, 95, 175), width=3)
        d.text((x0 + bw // 2, y0 + 48), label, font=fit(d, label, bw - 40, 30, False), fill=(150, 185, 230), anchor="mm")
        d.line([(x0 + 28, y0 + 90), (x0 + bw - 28, y0 + 90)], fill=(25, 60, 105), width=2)
        d.text((x0 + bw // 2, y0 + 170), val, font=fit(d, val, bw - 36, 70), fill=col, anchor="mm")
        d.text((x0 + bw // 2, y0 + 222), sub, font=font(26, False), fill=(130, 165, 210), anchor="mm")
    try:
        when = (datetime.fromisoformat(tr["opened_at"]) + timedelta(hours=1)).strftime("%H:%M")
    except Exception:
        when = (datetime.utcnow() + timedelta(hours=1)).strftime("%H:%M")
    foot = f"{tr.get('session', 'MORNING').upper()} SESSION  \u00b7  {when} WAT  \u00b7  RISK : REWARD  1 : {tr['ratio']:g}"
    d.text((W // 2, y1 + 34), foot, font=font(27, False), fill=(140, 175, 220), anchor="mm")
    img.save(path)
    return path
