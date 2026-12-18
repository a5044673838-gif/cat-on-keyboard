#!/usr/bin/env python3
"""Draw a one-frame cartoon: a cat caught sitting on a keyboard.

The cat stares at the viewer with huge innocent eyes and a tilted halo,
one paw raised in denial, the other still planted on a glowing key,
while the monitor behind it glows with the gibberish it just sent.
Rendered with Pillow at 2x and downscaled for smooth, bold shapes that
read at thumbnail size. Output is deterministic.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor
W = H = 1024

INK = (38, 32, 48)
BG = (23, 38, 63)
SCREEN = (216, 244, 255)
SCREEN_EDGE = (120, 205, 235)
ORANGE = (247, 160, 62)
ORANGE_DARK = (219, 116, 36)
CREAM = (255, 238, 205)
PINK = (244, 130, 150)
KEY = (238, 242, 248)
KEY_EDGE = (150, 163, 185)
BOARD = (52, 64, 92)
RED = (224, 49, 49)
GOLD = (255, 205, 64)
TEAL_TEXT = (18, 90, 110)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


def font(size):
    try:
        return ImageFont.load_default(size=sc(size))
    except TypeError:  # very old Pillow
        return ImageFont.load_default()


def ellipse(d, xy, fill, outline=None, width=0):
    d.ellipse(box(*xy), fill=fill, outline=outline, width=sc(width))


def rrect(d, xy, radius, fill, outline=None, width=0):
    d.rounded_rectangle(box(*xy), radius=sc(radius), fill=fill,
                        outline=outline, width=sc(width))


def line(d, coords, fill, width):
    d.line(pts(coords), fill=fill, width=sc(width), joint="curve")


def text(d, xy, s, size, fill, anchor="la"):
    d.text((sc(xy[0]), sc(xy[1])), s, font=font(size), fill=fill, anchor=anchor)


def draw_monitor(d):
    # glow halo behind the monitor
    ellipse(d, (10, -120, 1014, 640), (36, 62, 98))
    # frame and glowing screen
    rrect(d, (62, 38, 962, 548), 34, (30, 38, 58), outline=INK, width=8)
    rrect(d, (94, 70, 930, 492), 20, SCREEN, outline=SCREEN_EDGE, width=5)
    # window dots
    for i, c in enumerate([(240, 90, 90), (250, 190, 70), (90, 205, 120)]):
        ellipse(d, (122 + i * 42, 92, 150 + i * 42, 120), c)
    # the crime scene on screen: an email to the boss, already sent
    text(d, (268, 88), "To: BOSS", 40, TEAL_TEXT)
    # red SENT stamp, slightly rotated look via offset double print
    rrect(d, (716, 82, 902, 140), 10, None, outline=RED, width=6)
    text(d, (809, 111), "SENT!", 44, RED, anchor="mm")
    gibberish = [
        "asdfjkl; qwertyuiop",
        "zxcvbnm,,,,....;;;;",
        "ppppppppppppppppppp",
    ]
    for i, row in enumerate(gibberish):
        text(d, (126, 150 + i * 62), row, 47, TEAL_TEXT)
    # fragments peeking out on the right of the cat's head, so the
    # gibberish reads on both sides at thumbnail size
    for i, frag in enumerate(["uiop;;", "....!!", "ppppp"]):
        text(d, (776, 222 + i * 62), frag, 47, TEAL_TEXT)
    # blinking cursor block after the last line
    rrect(d, (126, 338, 158, 384), 4, TEAL_TEXT)
    # stand (mostly hidden behind the cat)
    d.polygon(pts([(462, 548), (562, 548), (592, 606), (432, 606)]),
              fill=(30, 38, 58), outline=INK, width=sc(6))


def draw_keyboard(d):
    # desk
    d.rectangle(box(0, 742, 1024, 1024), fill=(94, 62, 44))
    d.rectangle(box(0, 742, 1024, 762), fill=(122, 82, 56))
    # board in slight perspective
    d.polygon(pts([(58, 768), (966, 768), (1010, 1006), (14, 1006)]),
              fill=BOARD, outline=INK, width=sc(8))
    rows = [
        ("QWERTYUIOP", 792, 96, 84),
        ("ASDFGHJKL;", 868, 80, 84),
        ("ZXCVBNM,. ", 944, 64, 84),
    ]
    for letters, y, x0, kw in rows:
        for i, ch in enumerate(letters):
            x = x0 + i * (kw + 6)
            rrect(d, (x, y, x + kw, y + 62), 12, KEY,
                  outline=KEY_EDGE, width=4)
            if ch != " ":
                text(d, (x + kw / 2, y + 32), ch, 34, (70, 84, 110),
                     anchor="mm")
    # the key under the planted paw: pressed flat and glowing, drawn
    # oversized so its gold rim peeks out around the paw
    rrect(d, (566, 852, 730, 948), 14, GOLD, outline=RED, width=8)
    text(d, (648, 930), "P", 36, RED, anchor="mm")


def draw_tail(d):
    # tail curling up on the left, striped, tip twitching
    path = [(300, 830), (168, 822), (96, 748), (96, 650), (132, 582)]
    line(d, path, INK, 74)
    line(d, path, ORANGE, 58)
    ellipse(d, (96, 546, 170, 620), ORANGE, outline=INK, width=7)
    ellipse(d, (114, 564, 152, 602), CREAM)
    for x, y in [(98, 680), (112, 750)]:
        line(d, [(x - 24, y), (x + 26, y - 14)], ORANGE_DARK, 14)


def draw_cat_body(d):
    # body sitting squarely on the keyboard
    ellipse(d, (300, 596, 724, 892), ORANGE, outline=INK, width=9)
    ellipse(d, (402, 668, 622, 884), CREAM)
    # haunches spread over the keys
    ellipse(d, (252, 742, 452, 884), ORANGE, outline=INK, width=8)
    ellipse(d, (572, 742, 772, 884), ORANGE, outline=INK, width=8)
    # tabby stripes on the haunches
    for x in (300, 352, 404):
        line(d, [(x, 776), (x + 8, 826)], ORANGE_DARK, 13)
    for x in (620, 672, 724):
        line(d, [(x, 776), (x + 8, 826)], ORANGE_DARK, 13)


def draw_raised_paw(d):
    # left paw raised clear of the face: "wasn't me"
    line(d, [(356, 700), (246, 592), (206, 506)], INK, 92)
    line(d, [(356, 700), (246, 592), (206, 506)], ORANGE, 76)
    ellipse(d, (138, 412, 270, 544), ORANGE, outline=INK, width=8)
    # paw pads facing the viewer
    ellipse(d, (174, 474, 234, 524), PINK)
    for cx in (166, 204, 242):
        ellipse(d, (cx - 17, 434, cx + 17, 472), PINK)
    # denial wave arcs beside the paw
    for r in (86, 118):
        d.arc(box(204 - r, 478 - r, 204 + r, 478 + r), start=140, end=235,
              fill=GOLD, width=sc(11))


def draw_planted_paw(d):
    # right arm reaching down, paw planted on the glowing P key
    line(d, [(640, 688), (652, 792), (648, 852)], INK, 98)
    line(d, [(640, 688), (652, 792), (648, 852)], ORANGE, 82)
    ellipse(d, (580, 826, 716, 916), ORANGE, outline=INK, width=8)
    # toe beans squished on the key
    for cx in (614, 648, 682):
        ellipse(d, (cx - 17, 874, cx + 17, 908), PINK, outline=INK, width=4)
    # click starburst where paw meets key
    cx, cy = 648, 880
    for ang in range(0, 360, 40):
        if 55 < ang < 145:
            continue
        rad = math.radians(ang)
        line(d, [(cx + 96 * math.cos(rad), cy + 70 * math.sin(rad)),
                 (cx + 140 * math.cos(rad), cy + 102 * math.sin(rad))],
             GOLD, 14)


def draw_head(d):
    # ears
    for ear, inner in [
        ([(318, 392), (300, 196), (472, 292)],
         [(344, 356), (336, 252), (428, 306)]),
        ([(706, 392), (724, 196), (552, 292)],
         [(680, 356), (688, 252), (596, 306)]),
    ]:
        d.polygon(pts(ear), fill=ORANGE, outline=INK, width=sc(9))
        d.polygon(pts(inner), fill=PINK)
    # tilted halo of innocence, floating high above the ears so it
    # does not cover the gibberish on screen
    halo = Image.new("RGBA", (sc(276), sc(108)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([sc(16), sc(26), sc(260), sc(84)], outline=GOLD + (255,),
               width=sc(18))
    halo = halo.rotate(9, resample=Image.BICUBIC, expand=True)
    # head
    ellipse(d, (268, 262, 756, 716), ORANGE, outline=INK, width=10)
    # forehead stripes
    for x in (446, 512, 578):
        line(d, [(x, 292), (x, 348)], ORANGE_DARK, 16)
    # cream muzzle
    ellipse(d, (392, 520, 632, 700), CREAM)
    # huge innocent eyes, pupils slid sideways toward the screen
    for cx in (410, 614):
        ellipse(d, (cx - 82, 392, cx + 82, 556), (255, 255, 255),
                outline=INK, width=8)
        ellipse(d, (cx - 8, 448, cx + 62, 530), INK)
        ellipse(d, (cx + 12, 458, cx + 40, 490), (255, 255, 255))
        ellipse(d, (cx + 30, 500, cx + 46, 518), (255, 255, 255))
    # raised worried brows
    line(d, [(330, 372), (416, 344)], INK, 14)
    line(d, [(694, 372), (608, 344)], INK, 14)
    # nose and tiny "o" mouth of denial
    d.polygon(pts([(488, 566), (536, 566), (512, 594)]), fill=PINK,
              outline=INK, width=sc(5))
    ellipse(d, (492, 610, 532, 656), (120, 52, 60), outline=INK, width=6)
    # blush
    ellipse(d, (306, 540, 396, 596), (250, 170, 150))
    ellipse(d, (628, 540, 718, 596), (250, 170, 150))
    # whiskers
    for y0, y1 in [(566, 546), (596, 596), (626, 648)]:
        line(d, [(392, y0), (252, y1)], (255, 255, 255), 7)
        line(d, [(632, y0), (772, y1)], (255, 255, 255), 7)
    # one guilty sweat drop
    d.polygon(pts([(762, 330), (724, 408), (800, 408)]),
              fill=(120, 205, 245), outline=INK, width=sc(5))
    ellipse(d, (724, 386, 800, 448), (120, 205, 245), outline=INK, width=5)
    return halo


def main():
    img = Image.new("RGB", (sc(W), sc(H)), BG)
    d = ImageDraw.Draw(img)
    draw_monitor(d)
    draw_tail(d)
    draw_keyboard(d)
    draw_cat_body(d)
    draw_raised_paw(d)
    draw_planted_paw(d)
    halo = draw_head(d)
    img.paste(halo, (sc(374), sc(52)), halo)
    img = img.resize((W, H), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
