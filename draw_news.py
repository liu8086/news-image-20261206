#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024 PNG).

One image, six stories reported on Sunday 6 December 2026, drawn with PIL
so every word is crisp. All text is typed here from the day's reporting
(NBC News, AP, Reuters, TRT World); nothing is generated.
Run: python3 draw_news.py  -> writes entry.png next to this file.
"""
import math

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 247, 240)
NAVY = (13, 32, 61)
NAVY_SOFT = (148, 176, 204)
TEAL = (13, 122, 105)
AMBER = (206, 134, 28)
RED = (172, 52, 44)
INK = (22, 28, 36)
GREY = (94, 102, 110)
LINE = (200, 207, 213)
WHITE = (255, 255, 255)

FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, max_w):
    """Greedy word wrap; returns the lines that fit in max_w."""
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def block(d, x, y, lines, font, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def star(d, cx, cy, r, color):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)


def pick(d, cx, cy, s, color):
    """Crossed pickaxes over a ridge line."""
    r = s // 2
    d.line([cx - r * 0.7, cy + r * 0.5, cx + r * 0.7, cy + r * 0.5],
           fill=color, width=5)
    for sx in (-1, 1):
        d.line([cx, cy - r * 0.55, cx + sx * r * 0.55, cy + r * 0.25],
               fill=color, width=5)
        d.line([cx + sx * r * 0.55, cy + r * 0.25,
                cx + sx * r * 0.75, cy - r * 0.05], fill=color, width=5)


def flame(d, cx, cy, s, color):
    r = s // 2
    pts = [(cx, cy - r * 0.85), (cx + r * 0.42, cy - r * 0.25),
           (cx + r * 0.62, cy + r * 0.1), (cx + r * 0.3, cy + r * 0.35),
           (cx + r * 0.5, cy + r * 0.62), (cx - r * 0.5, cy + r * 0.62),
           (cx - r * 0.3, cy + r * 0.35), (cx - r * 0.62, cy + r * 0.1),
           (cx - r * 0.42, cy - r * 0.25)]
    d.polygon(pts, fill=color)


def factory(d, cx, cy, s, color):
    r = s // 2
    d.rectangle([cx - r * 0.7, cy + r * 0.05, cx + r * 0.7, cy + r * 0.6],
                fill=color)
    d.polygon([(cx - r * 0.7, cy + r * 0.05), (cx - r * 0.35, cy - r * 0.3),
               (cx, cy + r * 0.05), (cx + r * 0.35, cy - r * 0.3),
               (cx + r * 0.7, cy + r * 0.05)], fill=color)
    d.rectangle([cx - r * 0.6, cy - r * 0.75, cx - r * 0.35, cy + r * 0.05],
                fill=color)
    for wx in (-0.45, -0.05, 0.35):
        d.rectangle([cx + wx * r - 7, cy + r * 0.2, cx + wx * r + 7,
                     cy + r * 0.38], fill=PAPER)


def storm(d, cx, cy, s, color):
    r = s // 2
    d.ellipse([cx - r * 0.7, cy - r * 0.45, cx - r * 0.05, cy + r * 0.15],
              fill=color)
    d.ellipse([cx - r * 0.25, cy - r * 0.6, cx + r * 0.55, cy + r * 0.15],
              fill=color)
    d.ellipse([cx - r * 0.55, cy - r * 0.2, cx + r * 0.35, cy + r * 0.25],
              fill=color)
    for i, dx in enumerate((-0.4, 0, 0.4)):
        d.line([cx + dx * r, cy + r * 0.42, cx + dx * r - 6, cy + r * 0.78],
               fill=color, width=5)


def mic(d, cx, cy, s, color):
    r = s // 2
    d.rounded_rectangle([cx - r * 0.28, cy - r * 0.7, cx + r * 0.28,
                         cy + r * 0.15], radius=14, fill=color)
    d.arc([cx - r * 0.5, cy - r * 0.35, cx + r * 0.5, cy + r * 0.55],
          0, 180, fill=color, width=5)
    d.line([cx, cy + r * 0.1, cx, cy + r * 0.75], fill=color, width=5)
    d.line([cx - r * 0.35, cy + r * 0.75, cx + r * 0.35, cy + r * 0.75],
           fill=color, width=5)
    for yy in (-0.45, -0.15, 0.05):
        d.line([cx - r * 0.16, cy + yy * r, cx + r * 0.16, cy + yy * r],
               fill=PAPER, width=4)


def story(d, box, kicker, kc, headline, sub, icon, ic, tint, compact=False):
    """One story panel. Wide panels: icon disc left, text right.
    Compact panels: icon on top, centred text."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=10, fill=WHITE, outline=LINE, width=2)
    d.rounded_rectangle([x0, y0, x1, y0 + 6], radius=3, fill=kc)
    if compact:
        cx, cy = (x0 + x1) // 2, y0 + 42
        d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=tint)
        icon(d, cx, cy, 46, ic)
        y = y0 + 80
        kw = d.textlength(kicker, font=fnt(FONT_B, 17))
        d.text(((x0 + x1 - kw) / 2, y), kicker, font=fnt(FONT_B, 17), fill=kc)
        y += 25
        for ln in wrap(d, headline, fnt(FONT_B, 24), x1 - x0 - 28)[:2]:
            lw = d.textlength(ln, font=fnt(FONT_B, 24))
            d.text(((x0 + x1 - lw) / 2, y), ln, font=fnt(FONT_B, 24), fill=INK)
            y += 28
        y += 3
        for ln in wrap(d, sub, fnt(FONT_R, 17), x1 - x0 - 28)[:2]:
            lw = d.textlength(ln, font=fnt(FONT_R, 17))
            d.text(((x0 + x1 - lw) / 2, y), ln, font=fnt(FONT_R, 17), fill=GREY)
            y += 21
        return
    cx, cy = x0 + 80, y0 + (y1 - y0) // 2 + 4
    d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=tint)
    icon(d, cx, cy, 78, ic)
    tx = x0 + 150
    tw = x1 - tx - 18
    y = y0 + 20
    d.text((tx, y), kicker, font=fnt(FONT_B, 19), fill=kc)
    y += 31
    y = block(d, tx, y, wrap(d, headline, fnt(FONT_B, 29), tw)[:2],
              fnt(FONT_B, 29), INK, 35)
    y += 7
    block(d, tx, y, wrap(d, sub, fnt(FONT_R, 20), tw)[:3],
          fnt(FONT_R, 20), GREY, 26)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.text((28, 16), "THE WORLD IN ONE DAY", font=fnt(FONT_B, 24),
           fill=NAVY_SOFT)
    d.text((W - 28 - d.textlength("SUNDAY", font=fnt(FONT_B, 24)), 16),
           "SUNDAY", font=fnt(FONT_B, 24), fill=NAVY_SOFT)
    d.text((28, 46), "6 DECEMBER 2026", font=fnt(FONT_B, 62), fill=WHITE)

    # Lead story: Fort Hood execution
    x0, y0, x1, y1 = 28, 138, 996, 428
    d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=WHITE,
                        outline=LINE, width=2)
    d.rounded_rectangle([x0, y0, x1, y0 + 8], radius=4, fill=RED)
    cx, cy = x0 + 130, y0 + (y1 - y0) // 2 + 6
    d.ellipse([cx - 88, cy - 88, cx + 88, cy + 88], fill=(250, 232, 228))
    star(d, cx, cy, 96, RED)
    tx = x0 + 252
    tw = x1 - tx - 26
    y = y0 + 28
    d.text((tx, y), "JUSTICE  ·  UNITED STATES", font=fnt(FONT_B, 22),
           fill=RED)
    y += 38
    y = block(d, tx, y, ["FIRST U.S. MILITARY", "EXECUTION IN 65 YEARS"],
              fnt(FONT_B, 50), NAVY, 56)
    y += 10
    sub = ("Army executes Fort Hood gunman Nidal Hasan by firing squad, "
           "17 years after the attack that killed 13.")
    block(d, tx, y, wrap(d, sub, fnt(FONT_R, 25), tw),
          fnt(FONT_R, 25), INK, 33)

    # Middle row: two panels
    story(d, (28, 448, 506, 663), "PAKISTAN", RED,
          "MINE ATTACK KILLS 8 HOSTAGES",
          "Gunmen storm the Reko Diq camp; 7 attackers killed, "
          "1,000+ staff rescued.",
          pick, RED, (250, 232, 228))
    story(d, (518, 448, 996, 663), "CHINA", AMBER,
          "26 DIE IN TUNNEL FIRE",
          "Blaze traps a bus in a Fujian tunnel; the deadliest "
          "road tunnel fire in years.",
          flame, AMBER, (251, 238, 211))

    # Bottom row: three compact panels
    story(d, (28, 683, 342, 898), "UKRAINE WAR", NAVY,
          "KYIV HITS PLANT IN TVER",
          "Drones strike the Redkino plant Kyiv says fuels cruise missiles.",
          factory, NAVY, (232, 238, 244), compact=True)
    story(d, (355, 683, 669, 898), "GAZA", TEAL,
          "GAZA BRACES FOR NEW STORM",
          "Earlier storms hit 220,000 people and wrecked 103,000 tents.",
          storm, TEAL, (226, 240, 236), compact=True)
    story(d, (682, 683, 996, 898), "WASHINGTON", NAVY,
          "WALTZ NAMED PRESS SECRETARY",
          "Trump picks UN envoy Mike Waltz as press secretary.",
          mic, NAVY, (232, 238, 244), compact=True)

    # Footer
    d.line([28, 928, 996, 928], fill=LINE, width=2)
    foot = "Compiled from NBC News, AP, Reuters and TRT World  ·  6 December 2026"
    fw = d.textlength(foot, font=fnt(FONT_R, 20))
    d.text(((W - fw) / 2, 946), foot, font=fnt(FONT_R, 20), fill=GREY)

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
