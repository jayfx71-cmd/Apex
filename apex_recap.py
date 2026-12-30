"""APEX VIP recap pictures (day / week / month / year): same header and robot as the signal card, then the numbers."""
import os
from PIL import Image, ImageDraw, ImageFilter
import apex_card as ac

W = ac.W
HEAD = 610   # how much of the artwork we keep (logo, robot head and shoulders)


def _check(d, cx, cy, r=15):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(18, 110, 60), outline=(70, 235, 120), width=2)
    d.line([(cx - 7, cy + 1), (cx - 2, cy + 7), (cx + 8, cy - 6)], fill=(255, 255, 255), width=4)


def render(title, sub, stats, list_title, rows, path="recap.png", two_cols=False):
    """stats: [(label, value, (r,g,b))] up to 3 boxes. rows: [(left_text, right_text)]."""
    top = Image.open(os.path.join(ac.HERE, "apex_template.png")).convert("RGB").crop((0, 0, W, HEAD))
    n = len(rows)
    cols = 2 if (two_cols and n > 8) else 1
    per = (n + cols - 1) // cols if n else 0
    row_h = 62
    list_h = 110 + max(per, 1) * row_h + 30
    H = HEAD + 200 + 40 + list_h + 90
    img = Image.new("RGB", (W, H), ac.BG)
    img.paste(top, (0, 0))
    d = ImageDraw.Draw(img)
    # fade artwork bottom
    fade = 70
    strip = img.crop((0, HEAD - fade, W, HEAD))
    img.paste(Image.composite(Image.new("RGB", strip.size, ac.BG), strip, Image.linear_gradient("L").resize(strip.size)), (0, HEAD - fade))
    # replace the sample button area with the title pill
    wm = Image.new("L", img.size, 0)
    ImageDraw.Draw(wm).rounded_rectangle([34, 384, 612, 568], 60, fill=255)
    img.paste(Image.new("RGB", img.size, (1, 4, 13)), (0, 0), wm.filter(ImageFilter.GaussianBlur(10)))
    bx0, by0, bx1, by1 = 40, 392, 607, 560
    btn = ac.gradient(bx1 - bx0, by1 - by0, ac.BLUE[0], ac.BLUE[1])
    img.paste(btn, (bx0, by0), ac.rounded_mask(bx1 - bx0, by1 - by0, 52))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([bx0, by0, bx1, by1], 52, outline=(150, 200, 255), width=3)
    d.text(((bx0 + bx1) // 2, by0 + 68), title, font=ac.fit(d, title, bx1 - bx0 - 60, 78), fill=(255, 255, 255), anchor="mm")
    d.text(((bx0 + bx1) // 2, by0 + 130), sub, font=ac.fit(d, sub, bx1 - bx0 - 60, 40, False), fill=(205, 225, 255), anchor="mm")

    # stat boxes
    gap, m = 20, 40
    k = max(1, len(stats))
    bw = (W - 2 * m - (k - 1) * gap) // k
    y0, y1 = HEAD + 5, HEAD + 200
    for i, (label, val, col) in enumerate(stats):
        x0 = m + i * (bw + gap)
        d.rounded_rectangle([x0, y0, x0 + bw, y1], 30, fill=(3, 12, 28), outline=(30, 95, 175), width=3)
        d.text((x0 + bw // 2, y0 + 40), label, font=ac.fit(d, label, bw - 30, 28, False), fill=(150, 185, 230), anchor="mm")
        d.line([(x0 + 28, y0 + 74), (x0 + bw - 28, y0 + 74)], fill=(25, 60, 105), width=2)
        d.text((x0 + bw // 2, y0 + 138), str(val), font=ac.fit(d, str(val), bw - 30, 84), fill=col, anchor="mm")

    # list panel
    ly0 = y1 + 40
    ly1 = ly0 + list_h
    d.rounded_rectangle([m, ly0, W - m, ly1], 30, fill=(3, 12, 28), outline=(30, 95, 175), width=3)
    d.text((W // 2, ly0 + 52), list_title, font=ac.font(34), fill=(205, 225, 255), anchor="mm")
    d.line([(m + 30, ly0 + 92), (W - m - 30, ly0 + 92)], fill=(25, 60, 105), width=2)
    colw = (W - 2 * m - 60) // cols
    if not rows:
        d.text((W // 2, ly0 + 150), "No winning trades to show", font=ac.font(30, False), fill=(130, 165, 210), anchor="mm")
    for i, (left, right) in enumerate(rows):
        c, r = divmod(i, per)
        x = m + 30 + c * colw
        y = ly0 + 110 + r * row_h + row_h // 2
        _check(d, x + 18, y)
        d.text((x + 50, y), left, font=ac.fit(d, left, colw - 125, 29, False), fill=(235, 242, 255), anchor="lm")
        d.text((x + colw - (30 if cols == 2 else 0) - 30, y), right, font=ac.font(31), fill=(70, 235, 120), anchor="rm")
    d.text((W // 2, H - 45), "APEX VIP  \u00b7  PREMIUM TRADING SIGNALS", font=ac.font(26, False), fill=(110, 145, 195), anchor="mm")
    img.save(path)
    return path


def day_card(label, wins, be_n, sent, path="recap.png"):
    rows = [(f"#{t['n']:02d}  {t['side']}  \u00b7  {t['session'].title()}", f"1:{t['ratio']:g}") for t in wins]
    stats = [("SIGNALS", sent, (255, 255, 255)), ("WINS", len(wins), (70, 235, 120)), ("BREAK-EVEN", be_n, (120, 180, 255))]
    return render("DAY RECAP", label, stats, "WINNING TRADES", rows, path, two_cols=True)


def period_card(data, path="recap.png"):
    rows = [(lab, f"{w} wins") for lab, w in data["rows"]]
    stats = [("SIGNALS", data["sent"], (255, 255, 255)), ("WINS", data["wins"], (70, 235, 120)), ("BREAK-EVEN", data["be"], (120, 180, 255))]
    return render(data["title"], data["sub"], stats, data["rowtitle"], rows, path)
