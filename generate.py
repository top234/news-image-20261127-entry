#!/usr/bin/env python3
"""The World in One Day - Friday 27 November 2026. Draws entry.png 1024x1024.
Deterministic: no random, no time, no network. Facts only from FACTS.md.
Exits non-zero with WARNING if any text overflows its box."""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (11, 29, 51)
GOLD = (232, 193, 90)
PAPER = (250, 247, 238)
WHITE = (255, 255, 255)
INK = (20, 24, 34)
GREY = (90, 96, 110)
RED = (178, 34, 34)
ORANGE = (224, 122, 30)
BLUE = (46, 92, 138)
SKY = (214, 232, 242)
GREEN = (110, 160, 110)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

WARNINGS = []

def font(path, size):
    return ImageFont.truetype(path, size)

def text_w(d, s, f):
    return d.textlength(s, font=f)

def fit_font(d, s, path, start, min_size, max_w):
    size = start
    while size > min_size and text_w(d, s, font(path, size)) > max_w:
        size -= 1
    if text_w(d, s, font(path, size)) > max_w:
        WARNINGS.append(f"OVERFLOW single-line: {s[:60]!r} at size {size} > {max_w}px")
    return font(path, size)

def wrap(d, s, f, max_w):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_w(d, t, f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def para(d, s, f, x, y, max_w, max_lines, lh, color):
    lines = wrap(d, s, f, max_w)
    if len(lines) > max_lines:
        WARNINGS.append(f"OVERFLOW para ({len(lines)}>{max_lines} lines): {s[:60]!r}")
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=f, fill=color)
    return y + len(lines) * lh

def headline_fit(d, s, x, y, max_w, max_lines, start, min_size, lh, color):
    size = start
    f = font(FB, size)
    while size > min_size and len(wrap(d, s, f, max_w)) > max_lines:
        size -= 1
        f = font(FB, size)
    lines = wrap(d, s, f, max_w)
    if len(lines) > max_lines:
        WARNINGS.append(f"OVERFLOW headline: {s[:60]!r}")
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=f, fill=color)
    return y + len(lines) * lh

def pin(d, x, y, n):
    d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=RED, outline=WHITE, width=2)
    f = font(FB, 11)
    tw = text_w(d, str(n), f)
    d.text((x - tw / 2, y - 8), str(n), font=f, fill=WHITE)

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 88], fill=NAVY)
    f1 = fit_font(d, "THE WORLD IN ONE DAY", FB, 46, 15, 980)
    tw = text_w(d, "THE WORLD IN ONE DAY", f1)
    d.text(((W - tw) / 2, 6), "THE WORLD IN ONE DAY", font=f1, fill=WHITE)
    f2 = fit_font(d, "FRIDAY 27 NOVEMBER 2026", FB, 24, 15, 980)
    tw2 = text_w(d, "FRIDAY 27 NOVEMBER 2026", f2)
    d.text(((W - tw2) / 2, 56), "FRIDAY 27 NOVEMBER 2026", font=f2, fill=GOLD)
    d.rectangle([0, 88, W, 92], fill=GOLD)

    # ---- Hero panels ----
    heroes = [
        dict(x=12, title="DRONES KILL TWO ITALIANS IN KUWAIT",
             body="Italian Rheinmetall technicians killed at a Kuwaiti air-defence station. Italy and Kuwait blame Iran; Tehran denies it. Two more wounded.",
             kind="radar"),
        dict(x=350, title="THANKSGIVING STORM HITS AMERICA",
             body="800,000+ without power; Macy's 100th parade postponed - a first in 100 years; 1,500+ flights delayed.",
             kind="storm"),
        dict(x=688, title="ISRAELI STRIKES KILL 10 IN GAZA",
             body="10 killed, including a Hamas official and his wife in Deir al-Balah. Hamas weighs its response; the ceasefire strains.",
             kind="gaza"),
    ]
    HY, HH, HW = 100, 238, 324
    for h in heroes:
        x = h["x"]
        d.rectangle([x, HY, x + HW, HY + HH], fill=WHITE, outline=NAVY, width=2)
        ix, iy, iw, ih = x + 2, HY + 2, HW - 4, 82
        if h["kind"] == "radar":
            d.rectangle([ix, iy, ix + iw, iy + ih], fill=(30, 44, 66))
            # radar mast + dish
            d.polygon([(ix + 60, iy + ih), (ix + 110, iy + ih), (ix + 85, iy + 18)], fill=(120, 130, 145))
            d.arc([ix + 55, iy + 2, ix + 115, iy + 42], 180, 360, fill=GOLD, width=4)
            d.line([ix + 85, iy + 22, ix + 85, iy + ih], fill=(120, 130, 145), width=3)
            # drone silhouette
            d.ellipse([ix + 210, iy + 30, ix + 240, iy + 42], fill=(200, 205, 215))
            d.line([ix + 200, iy + 26, ix + 250, iy + 26], fill=(200, 205, 215), width=3)
            d.line([ix + 200, iy + 46, ix + 250, iy + 46], fill=(200, 205, 215), width=3)
            # explosion burst
            cx, cy = ix + 285, iy + 58
            for ang in range(0, 360, 30):
                import math
                r1, r2 = 8, 22
                a = math.radians(ang)
                d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                        cx + r2 * math.cos(a), cy + r2 * math.sin(a)], fill=ORANGE, width=3)
            d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=GOLD)
        elif h["kind"] == "storm":
            d.rectangle([ix, iy, ix + iw, iy + ih], fill=(52, 58, 74))
            # dark clouds
            for cx, cy, r in [(ix + 60, iy + 28, 26), (ix + 100, iy + 20, 32), (ix + 150, iy + 30, 26), (ix + 200, iy + 22, 28)]:
                d.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], fill=(30, 34, 46))
            # rain
            for rx in range(ix + 20, ix + iw - 10, 18):
                d.line([rx, iy + 52, rx - 6, iy + 72], fill=(150, 190, 220), width=2)
            # deflated parade balloon (sagging)
            d.ellipse([ix + 225, iy + 48, ix + 305, iy + 76], fill=(196, 90, 90))
            d.line([ix + 245, iy + 76, ix + 235, iy + 80], fill=(196, 90, 90), width=2)
        else:  # gaza skyline + smoke
            d.rectangle([ix, iy, ix + iw, iy + ih], fill=(224, 178, 120))
            d.rectangle([ix, iy + 55, ix + iw, iy + ih], fill=(120, 110, 100))
            for bx, bw, bh in [(ix + 15, 40, 34), (ix + 65, 30, 48), (ix + 105, 45, 30), (ix + 160, 35, 42), (ix + 205, 40, 36), (ix + 255, 45, 30), (ix + 305, 15, 20)]:
                d.rectangle([bx, iy + ih - bh, bx + bw, iy + ih], fill=(70, 64, 58))
            for sx, sy, r in [(ix + 80, iy + 22, 16), (ix + 105, iy + 12, 20), (ix + 220, iy + 18, 18), (ix + 245, iy + 8, 14)]:
                d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(140, 135, 128))
            d.ellipse([ix + 250, iy + 40, ix + 290, iy + 70], fill=ORANGE)
        ty = headline_fit(d, h["title"], x + 10, HY + 92, HW - 20, 2, 21, 18, 24, NAVY)
        para(d, h["body"], font(FR, 15), x + 10, ty + 4, HW - 20, 4, 19, INK)

    # ---- By the numbers strip ----
    SY = 346
    d.rectangle([12, SY, 1012, SY + 40], fill=NAVY)
    for li, strip in enumerate([
            "2 KILLED IN KUWAIT  \u2022  800,000+ WITHOUT POWER  \u2022  9 HURT IN BANGKOK  \u2022  12,021 EBOLA CASES",
            "7,000 T DIESEL ADRIFT  \u2022  168 MOURNED IN HONG KONG"]):
        fs = fit_font(d, strip, FB, 15, 11, 980)
        tw = text_w(d, strip, fs)
        d.text(((W - tw) / 2, SY + 4 + li * 19), strip, font=fs, fill=GOLD)

    # ---- Medium cards 2 cols x 5 rows ----
    cards = [
        ("4", "BANGKOK REFINERY BLAST", "9 hurt, 3 critical, in a fire at Bangchak's Bangkok refinery.", "flame"),
        ("5", "TANKER SINKS OFF IBIZA", "Med Emre sank with 7,000 t diesel; 17 rescued, 1 died.", "ship"),
        ("6", "TRUMP TARGETS 'FAKE' GDP", "Trump seeks a probe into 'fake' GDP, revised up to 4.3%.", "chart"),
        ("7", "CHESS: MARATHON DRAW", "Gukesh vs Sindarov draw Game 3; all square after three.", "chess"),
        ("8", "UK MIGRATION FALLS", "Net migration lowest since 1997, excluding pandemic.", "down"),
        ("9", "EBOLA PASSES 12,000", "Congo outbreak: 12,021 cases, nearly half dead.", "virus"),
        ("10", "HONG KONG, ONE YEAR ON", "168 mourned a year after the Wang Fuk Court fire.", "candle"),
        ("11", "NEPAL LANDSLIDE DEAD", "Government declares 4,000 missing landslide victims dead.", "mount"),
        ("12", "UK TRAIN KNIFEMAN GUILTY", "Williams, 33, guilty of 14 attempted murders.", "train"),
        ("13", "MUSK: SPACEX SHARES FOR KIDS", "Musk: every US child will get two SpaceX shares.", "star"),
    ]
    CY, CH, CW = 394, 46, 494
    for i, (num, title, body, kind) in enumerate(cards):
        col, row = i % 2, i // 2
        x = 12 + col * (CW + 6)
        y = CY + row * (CH + 6)
        d.rectangle([x, y, x + CW, y + CH], fill=WHITE, outline=(200, 198, 188), width=1)
        # icon box
        d.rectangle([x + 5, y + 6, x + 35, y + CH - 6], fill=NAVY)
        d.text((x + 8, y + 12), num, font=font(FB, 15), fill=GOLD)
        # headline + body, autofit headline to one line
        fh = fit_font(d, title, FB, 14, 11, CW - 48)
        d.text((x + 42, y + 4), title, font=fh, fill=NAVY)
        para(d, body, font(FR, 13), x + 42, y + 23, CW - 48, 1, 16, INK)

    # ---- World map with 10 pins ----
    MY, MH = 656, 126
    d.rectangle([12, MY, 1012, MY + MH], fill=SKY, outline=NAVY, width=1)
    d.text((22, MY + 4), "WHERE IT HAPPENED", font=font(FB, 13), fill=NAVY)
    # rough continents (abstract shapes)
    d.polygon([(60, 700), (150, 672), (240, 682), (230, 720), (150, 745), (80, 730)], fill=GREEN)  # N America
    d.polygon([(210, 748), (260, 745), (265, 772), (225, 778)], fill=GREEN)  # S America
    d.polygon([(480, 672), (540, 668), (560, 700), (520, 712), (485, 700)], fill=GREEN)  # Europe
    d.polygon([(500, 712), (580, 708), (600, 745), (560, 772), (515, 750)], fill=GREEN)  # Africa
    d.polygon([(600, 668), (760, 660), (900, 680), (880, 730), (760, 745), (640, 730), (600, 700)], fill=GREEN)  # Asia
    d.polygon([(880, 752), (950, 748), (965, 768), (900, 772)], fill=GREEN)  # Australia
    pins = [(1, 640, 700), (2, 210, 692), (3, 622, 716), (4, 820, 728), (5, 520, 694),
            (8, 505, 672), (9, 560, 744), (10, 868, 722), (11, 792, 708), (18, 952, 770)]
    for n, px, py in pins:
        pin(d, px, py, n)
    d.text((700, MY + 4), "Pins are illustrative, not survey positions.", font=font(FR, 11), fill=GREY)

    # ---- Also list #14-32, two columns ----
    AY = 790
    d.text((12, AY), "ALSO ON FRIDAY 27 NOVEMBER", font=font(FB, 15), fill=NAVY)
    d.rectangle([12, AY + 22, 1012, AY + 24], fill=GOLD)
    also = [
        (14, "DEPARDIEU TO STAND TRIAL", "To stand trial over alleged 2018 rape."),
        (15, "TRUMP TO PUTIN: PULL BACK", "Trump tells Putin to pull back in Europe."),
        (16, "ZELENSKY TO BBC", "Ukraine hit a Russian warship in Libya, he confirms."),
        (17, "BLACK FRIDAY", "NZ watchdog: 1 in 3 retailers raised prices first."),
        (18, "NZ ELECTION FINAL", "Coalition holds a slim 67 of 131 seats."),
        (19, "INDIA TOP COURT", "Judicial member must confirm PMLA attachments."),
        (20, "SCHOOL BOMB THREATS", "Schools in Germany and Denmark threatened."),
        (21, "POPE'S DIARIES", "Francis's diaries reveal visions of the devil."),
        (22, "UN: 47,000 WOMEN KILLED", "47,000+ women killed by relatives in 2025."),
        (23, "IRANIAN SINGER LASHED", "Singer gets 74 lashes for performing unveiled."),
        (24, "CHINA DEATH FOR SPYING", "Official sentenced to death for spying."),
        (25, "EARTH ABOVE 2\u00b0C", "Six days running at least 2\u00b0C above preindustrial."),
        (26, "KIM: PERMANENT NUCLEAR ARMAMENT", "Kim accuses US of increasing threats."),
        (27, "BELGIUM SATELLITE FACTORY", "Europe's largest satellite factory opens."),
        (28, "US ARMY DETONATES EXPLOSIVES", "Amid contamination fears in Iowa."),
        (29, "SPAIN VOTES", "Spanish elections: what to know and what's at stake."),
        (30, "MYANMAR DEFIES ICJ", "Myanmar refuses parts of the ICJ genocide ruling."),
        (31, "HIV JAB REACHES AFRICA", "Cheaper HIV prevention jab reaches Africa."),
        (32, "UK RESERVISTS CALLED", "Reservists contacted as threat rises."),
    ]
    fa = font(FB, 11)
    fb = font(FR, 11)
    for i, (num, title, fact) in enumerate(also):
        col, row = (0, i) if i < 10 else (1, i - 10)
        x = 12 + col * 506
        y = AY + 30 + row * 16
        d.text((x, y), f"#{num} {title}", font=fa, fill=NAVY)
        twt = text_w(d, f"#{num} {title} ", fa)
        # fact on same line, autofit by truncating with ellipsis if needed
        ftext = " - " + fact
        while text_w(d, ftext, fb) > 506 - twt - 4 and len(ftext) > 8:
            ftext = ftext[:-4] + "\u2026"
        if ftext.endswith("\u2026"):
            WARNINGS.append(f"TRUNCATED also-list #{num}: {fact[:50]!r}")
        d.text((x + twt, y), ftext, font=fb, fill=INK)

    # ---- Footer ----
    d.text((12, 986), "All facts from Reuters / AP / BBC wires of 26-27 November 2026. Press time 00:30 GMT, 27 Nov 2026.",
           font=font(FR, 12), fill=GREY)

    img.save(out, "PNG", optimize=True)
    if WARNINGS:
        for wmsg in WARNINGS:
            print("WARNING:", wmsg, file=sys.stderr)
        sys.exit(1)
    print(f"Wrote {out} {W}x{H}")

if __name__ == "__main__":
    main()
