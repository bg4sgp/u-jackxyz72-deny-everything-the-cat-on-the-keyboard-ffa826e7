#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame gag: an orange tabby sits squarely ON the keyboard, one paw
still planted on the glowing ENTER key, the other raised in a "stop,
wasn't me" gesture, halo tilted, eyes sliding sideways -- while the
monitor behind it announces that the gibberish email has just been
sent to the boss.
"""
import os

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W = H = 1024

INK = (38, 32, 48)
ORANGE = (244, 150, 58)
ORANGE_D = (214, 110, 34)
CREAM = (255, 240, 214)
PINK = (244, 130, 150)
RED = (226, 54, 62)
GOLD = (255, 205, 66)


def font(size, bold=True, mono=False):
    names = []
    if mono:
        names = ["DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf"]
    else:
        names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        for name in names:
            try:
                return ImageFont.truetype(base + name, size * S)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size * S)
    except Exception:
        return ImageFont.load_default()


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), (24, 34, 64))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def _b(self, box):
        return [v * S for v in box]

    def rr(self, box, r, **kw):
        if "width" in kw:
            kw["width"] *= S
        self.d.rounded_rectangle(self._b(box), radius=r * S, **kw)

    def ell(self, box, **kw):
        if "width" in kw:
            kw["width"] *= S
        self.d.ellipse(self._b(box), **kw)

    def poly(self, pts, **kw):
        self.d.polygon([(x * S, y * S) for x, y in pts], **kw)

    def line(self, pts, fill, width=6, joint="curve"):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill,
                    width=width * S, joint=joint)

    def arc(self, box, a0, a1, fill, width=6):
        self.d.arc(self._b(box), a0, a1, fill=fill, width=width * S)

    def text(self, xy, s, size, fill, anchor="mm", bold=True, mono=False,
             stroke=0, stroke_fill=None):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size, bold, mono),
                    fill=fill, anchor=anchor, stroke_width=stroke * S,
                    stroke_fill=stroke_fill)


def gradient(c, top, bottom, y0=0, y1=H):
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        c.d.line([(0, y * S), (W * S, y * S)], fill=col, width=S)


def draw_monitor(c):
    # frame + stand
    c.rr((26, 30, 998, 596), 34, fill=(30, 34, 52), outline=INK, width=7)
    c.poly([(462, 596), (562, 596), (596, 668), (428, 668)], fill=(30, 34, 52))
    # screen
    for y in range(58, 568):
        t = (y - 58) / 510
        col = (int(214 - 60 * t), int(244 - 40 * t), int(252 - 30 * t))
        c.d.line([(54 * S, y * S), (970 * S, y * S)], fill=col, width=S)
    c.rr((54, 58, 970, 568), 22, outline=(120, 200, 220), width=4)
    # the crime, announced
    c.rr((162, 78, 862, 152), 36, fill=RED, outline=(150, 24, 34), width=5)
    c.text((512, 116), "EMAIL SENT TO BOSS!", 46, (255, 255, 255))
    # gibberish the cat typed, spilling down both sides of its head
    lines = ["asdfghjkl;;;;", "qwertyuiop[]", "zxcvbnm,./!!",
             "pppppppppppp", ";;;;asdf;;;;", "lkjhgfdsaaaa"]
    for i, s in enumerate(lines):
        y = 205 + i * 58
        c.text((78, y), s, 40, (52, 96, 140), anchor="lm", mono=True)
        c.text((946, y), s[::-1], 40, (52, 96, 140), anchor="rm", mono=True)
    c.text((512, 540), "asdfghjkl; asdfghjkl; asdfghjkl;", 38,
           (52, 96, 140), mono=True)


def draw_keyboard(c):
    # desk
    gradient(c, (150, 96, 58), (110, 66, 38), 836, H)
    c.line([(0, 836), (W, 836)], (90, 54, 30), width=6)
    # board, in slight perspective
    c.poly([(96, 742), (928, 742), (1006, 1002), (18, 1002)],
           fill=(52, 58, 82))
    c.line([(96, 742), (928, 742), (1006, 1002), (18, 1002), (96, 742)],
           INK, width=7)
    rows = ["1234567890", "QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,./"]
    for r, row in enumerate(rows):
        y = 762 + r * 56
        spread = 26 + r * 10
        x0, x1 = 96 - spread + 34, 928 + spread - 34
        kw = (x1 - x0) / len(row)
        for i, ch in enumerate(row):
            x = x0 + i * kw
            c.rr((x + 4, y, x + kw - 4, y + 46), 9,
                 fill=(226, 232, 244), outline=(150, 158, 182), width=3)
            c.text((x + kw / 2, y + 24), ch, 30, (70, 78, 104))
    # space bar
    c.rr((300, 952, 724, 994), 12, fill=(226, 232, 244),
         outline=(150, 158, 182), width=3)
    # the ENTER key, glowing under the guilty paw
    c.rr((768, 828, 978, 962), 16, fill=RED, outline=(150, 24, 34), width=6)
    c.text((873, 934), "ENTER", 38, (255, 255, 255))


def draw_cat(c):
    cx = 500
    # tail curling round the left side of the board, tip twitching up
    c.line([(330, 850), (210, 880), (128, 852), (110, 770), (150, 712)],
           ORANGE, width=64)
    c.line([(330, 850), (210, 880), (128, 852), (110, 770), (150, 712)],
           INK, width=70)
    c.line([(330, 850), (210, 880), (128, 852), (110, 770), (150, 712)],
           ORANGE, width=56)
    c.ell((112, 674, 188, 750), fill=ORANGE, outline=INK, width=7)
    for x, y in [(150, 760), (122, 820), (190, 868)]:
        c.line([(x - 22, y - 16), (x + 22, y + 16)], ORANGE_D, width=16)
    # haunches + body, planted on the keys
    c.ell((252, 560, 748, 920), fill=ORANGE, outline=INK, width=8)
    c.ell((368, 640, 632, 905), fill=CREAM)
    # hind feet splayed on the board
    for fx, fw in [(300, 92), (618, 74)]:
        c.ell((fx - fw, 842, fx + fw, 922), fill=ORANGE, outline=INK, width=7)
        for t in (-46, 0, 46):
            c.line([(fx + t, 856), (fx + t, 884)], ORANGE_D, width=7)

    # raised left paw: "stop -- wasn't me" (pads to camera, clear of face)
    c.line([(356, 676), (226, 606)], INK, width=100)
    c.line([(356, 676), (226, 606)], ORANGE, width=84)
    c.ell((128, 448, 312, 640), fill=ORANGE, outline=INK, width=8)
    c.ell((182, 532, 258, 606), fill=PINK)                    # main pad
    for px, py in [(162, 508), (204, 484), (250, 488), (282, 520)]:
        c.ell((px - 20, py - 26, px + 20, py + 26), fill=PINK)
    for r in (124, 160):                                     # waving arcs
        c.arc((220 - r, 544 - r, 220 + r, 544 + r), 195, 282, GOLD, width=11)

    # guilty right leg, paw still planted on ENTER
    c.line([(636, 668), (788, 800), (856, 862)], INK, width=100)
    c.line([(636, 668), (788, 800), (856, 862)], ORANGE, width=88)
    c.ell((762, 798, 944, 898), fill=ORANGE, outline=INK, width=8)
    for t in (-52, 0, 52):
        c.line([(853 + t, 812), (853 + t, 844)], ORANGE_D, width=8)

    # ears, flattened sideways in alarm
    c.poly([(318, 330), (196, 268), (262, 448)], fill=ORANGE)
    c.poly([(682, 330), (804, 268), (738, 448)], fill=ORANGE)
    c.poly([(318, 330), (196, 268), (262, 448)], outline=INK)
    c.poly([(682, 330), (804, 268), (738, 448)], outline=INK)
    c.poly([(300, 336), (238, 300), (272, 408)], fill=PINK)
    c.poly([(700, 336), (762, 300), (728, 408)], fill=PINK)

    # head
    c.ell((272, 218, 728, 660), fill=ORANGE, outline=INK, width=9)
    for x, ln in [(424, 74), (500, 92), (576, 74)]:           # forehead stripes
        c.line([(x, 238), (x, 238 + ln)], ORANGE_D, width=20)
    for sx in (292, 708):                                     # cheek stripes
        for dy in (0, 52):
            c.line([(sx, 470 + dy), (sx + (44 if sx < 500 else -44),
                    486 + dy)], ORANGE_D, width=14)
    # muzzle
    c.ell((392, 492, 608, 648), fill=CREAM)
    c.poly([(472, 522), (528, 522), (500, 556)], fill=PINK, outline=INK)
    c.arc((452, 540, 502, 592), 15, 165, INK, width=8)        # tiny "w" mouth
    c.arc((498, 540, 548, 592), 15, 165, INK, width=8)
    # blush
    c.ell((316, 512, 404, 560), fill=(250, 170, 150, 170))
    c.ell((596, 512, 684, 560), fill=(250, 170, 150, 170))
    # huge innocent eyes, pupils slid hard sideways, away from the crime
    for ex in (408, 592):
        c.ell((ex - 72, 348, ex + 72, 512), fill=(255, 255, 255),
              outline=INK, width=8)
        c.ell((ex - 66, 372, ex - 2, 452), fill=(70, 160, 90))     # iris
        c.ell((ex - 52, 384, ex - 16, 440), fill=INK)               # pupil
        c.ell((ex - 46, 388, ex - 24, 410), fill=(255, 255, 255))   # shine
        c.ell((ex - 30, 424, ex - 16, 438), fill=(255, 255, 255))
    # raised brows
    c.arc((330, 306, 486, 386), 195, 330, INK, width=13)
    c.arc((514, 306, 670, 386), 210, 345, INK, width=13)
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in [(-26, -34), (6, 0), (38, 34)]:
            x0 = cx + sgn * 108
            c.line([(x0, 548 + dy), (x0 + sgn * 190, 548 + dy + tilt)],
                   (255, 255, 255), width=7)
    # tilted halo: butter wouldn't melt
    halo = Image.new("RGBA", (420 * S, 130 * S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([14 * S, 30 * S, 406 * S, 100 * S], outline=GOLD + (255,),
               width=22 * S)
    halo = halo.rotate(11, resample=Image.BICUBIC, expand=True)
    c.img.paste(halo, ((cx - 210) * S, 128 * S), halo)
    c.d = ImageDraw.Draw(c.img, "RGBA")


def draw_bubble(c):
    c.poly([(724, 330), (806, 262), (838, 348)], fill=(255, 255, 255))
    c.line([(730, 326), (806, 262)], INK, width=6)
    c.line([(806, 262), (834, 344)], INK, width=6)
    c.rr((706, 168, 986, 330), 44, fill=(255, 255, 255), outline=INK, width=7)
    c.text((846, 222), "wasn't", 62, INK)
    c.text((846, 286), "me.", 62, INK)


def main():
    c = Canvas()
    gradient(c, (26, 36, 72), (16, 58, 74))
    c.ell((120, 60, 904, 760), fill=(255, 226, 160, 46))   # lamp glow
    draw_monitor(c)
    draw_keyboard(c)
    draw_cat(c)
    draw_bubble(c)
    img = c.img.resize((W, H), Image.LANCZOS)
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out, optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
