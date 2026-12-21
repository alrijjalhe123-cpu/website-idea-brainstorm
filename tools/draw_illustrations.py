"""Draws the illustrations used by the Good Works sites.

Run:  python3 tools/draw_illustrations.py
It writes one SVG per picture into assets/img/. A JPG with the same name
in assets/img/ (for example a real photo, home.jpg) is used instead of the drawing.

All pictures share one style: flat shapes, light from the top left,
a soft shadow under every object, and 3 to 5 depth layers.
"""
import os

W, H = 1600, 1000
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "img")

SKIN = ["#f1c7a3", "#d9a37c", "#b97b52", "#8a5634", "#5e3a22"]
HAIR = ["#2a1a12", "#4a2c1a", "#111111", "#7a4b2a", "#c9c3bb"]


# ---------------------------------------------------------------- basics
def svg(defs, body, bg="#ffffff"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'preserveAspectRatio="xMidYMid slice"><defs>{defs}</defs>'
            f'<rect width="{W}" height="{H}" fill="{bg}"/>{body}</svg>')


def lin(id_, c1, c2, x2=0, y2=1):
    return (f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')


def rad(id_, c1, c2, op=1):
    return (f'<radialGradient id="{id_}"><stop offset="0" stop-color="{c1}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{c2}" stop-opacity="0"/></radialGradient>')


def shadow(x, y, rx, ry=None, op=.18):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry or rx*.18}" fill="#000" opacity="{op}"/>'


def hills(y, color, amp=40, seed=0):
    pts = []
    for i in range(0, W + 201, 200):
        pts.append(f"{i},{y + amp * (((i // 200 + seed) * 7) % 5 - 2) / 2}")
    d = f"M0 {H} L" + " L".join(pts) + f" L{W} {H} Z"
    return f'<path d="{d}" fill="{color}" stroke-linejoin="round"/>'


def soft_hill(y, color, bulge=60):
    return (f'<path d="M0 {y} C {W*.25} {y-bulge} {W*.45} {y-bulge*.4} {W*.6} {y-bulge*.7} '
            f'S {W*.9} {y-bulge*1.1} {W} {y-bulge*.5} L{W} {H} L0 {H}Z" fill="{color}"/>')


def tree(x, y, s=1, leaf="#3f8f4a", dark="#2f6f39", trunk="#6b4a2b"):
    return (shadow(x + 20 * s, y, 70 * s) +
            f'<rect x="{x-9*s}" y="{y-120*s}" width="{18*s}" height="{120*s}" rx="{6*s}" fill="{trunk}"/>'
            f'<circle cx="{x}" cy="{y-170*s}" r="{75*s}" fill="{dark}"/>'
            f'<circle cx="{x-35*s}" cy="{y-150*s}" r="{55*s}" fill="{leaf}"/>'
            f'<circle cx="{x+10*s}" cy="{y-200*s}" r="{55*s}" fill="{leaf}"/>'
            f'<circle cx="{x-30*s}" cy="{y-205*s}" r="{22*s}" fill="#fff" opacity=".18"/>')


def house(x, y, w, h, wall, roof, win="#ffe7a3"):
    return (f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{wall}"/>'
            f'<path d="M{x-12} {y-h} L{x+w/2} {y-h-w*.45} L{x+w+12} {y-h}Z" fill="{roof}"/>'
            f'<rect x="{x+w*.18}" y="{y-h*.7}" width="{w*.22}" height="{h*.25}" fill="{win}"/>'
            f'<rect x="{x+w*.6}" y="{y-h*.7}" width="{w*.22}" height="{h*.25}" fill="{win}"/>'
            f'<rect x="{x+w*.4}" y="{y-h*.38}" width="{w*.2}" height="{h*.38}" fill="{roof}"/>'
            f'<rect x="{x+w*.7}" y="{y-h}" width="{w*.3}" height="{h}" fill="#000" opacity=".08"/>')


# ---------------------------------------------------------------- people
def person(x, y, s=1, skin=SKIN[1], top="#d9452b", bottom="#2b3445", hair=HAIR[0],
           arms="down", hijab=None, face=1, hold=None):
    """A standing person. (x, y) is the point between the feet."""
    S = lambda v: v * s
    sh = shadow(x, y, S(55), S(10))
    legs = (f'<rect x="{x-S(24)}" y="{y-S(120)}" width="{S(22)}" height="{S(116)}" rx="{S(9)}" fill="{bottom}"/>'
            f'<rect x="{x+S(2)}" y="{y-S(120)}" width="{S(22)}" height="{S(116)}" rx="{S(9)}" fill="{bottom}"/>'
            f'<ellipse cx="{x-S(16)}" cy="{y-S(4)}" rx="{S(17)}" ry="{S(8)}" fill="#1d2129"/>'
            f'<ellipse cx="{x+S(16)}" cy="{y-S(4)}" rx="{S(17)}" ry="{S(8)}" fill="#1d2129"/>')
    sl, sr = (x - S(34), y - S(196)), (x + S(34), y - S(196))
    ends = {
        "down": ((x - S(46), y - S(112)), (x + S(46), y - S(112))),
        "up": ((x - S(70), y - S(290)), (x + S(70), y - S(290))),
        "wave": ((x - S(46), y - S(112)), (x + S(78), y - S(285))),
        "forward": ((x + S(30), y - S(140)), (x + S(80), y - S(150))),
        "back": ((x - S(80), y - S(150)), (x - S(30), y - S(140))),
        "hold": ((x - S(30), y - S(140)), (x + S(30), y - S(140))),
        "low": ((x + S(10), y - S(85)), (x + S(60), y - S(80))),
    }[arms]
    arm = lambda a, b: (f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{top}" stroke-width="{S(22)}" stroke-linecap="round"/>'
                        f'<circle cx="{b[0]}" cy="{b[1]}" r="{S(11)}" fill="{skin}"/>')
    body = (f'<rect x="{x-S(40)}" y="{y-S(222)}" width="{S(80)}" height="{S(118)}" rx="{S(32)}" fill="{top}"/>'
            f'<rect x="{x+S(8)}" y="{y-S(222)}" width="{S(32)}" height="{S(118)}" rx="{S(16)}" fill="#000" opacity=".12"/>'
            f'<rect x="{x-S(32)}" y="{y-S(214)}" width="{S(16)}" height="{S(70)}" rx="{S(8)}" fill="#fff" opacity=".14"/>')
    head = (f'<rect x="{x-S(9)}" y="{y-S(238)}" width="{S(18)}" height="{S(20)}" fill="{skin}"/>'
            f'<circle cx="{x}" cy="{y-S(262)}" r="{S(30)}" fill="{skin}"/>')
    if hijab:
        head += (f'<path d="M{x-S(36)} {y-S(255)} a{S(36)} {S(38)} 0 0 1 {S(72)} 0 L{x+S(40)} {y-S(205)} '
                 f'Q{x} {y-S(190)} {x-S(40)} {y-S(205)}Z" fill="{hijab}"/>'
                 f'<circle cx="{x}" cy="{y-S(258)}" r="{S(22)}" fill="{skin}"/>')
    else:
        head += (f'<path d="M{x-S(31)} {y-S(258)} a{S(31)} {S(33)} 0 0 1 {S(62)} 0 '
                 f'q{-S(14)} {-S(16)} {-S(34)} {-S(14)} q{-S(18)} {S(2)} {-S(28)} {S(14)}Z" fill="{hair}"/>')
    if face:
        head += (f'<circle cx="{x+S(9)}" cy="{y-S(260)}" r="{S(3)}" fill="#2a1a12"/>'
                 f'<path d="M{x+S(2)} {y-S(246)} q{S(7)} {S(5)} {S(14)} 0" stroke="#2a1a12" stroke-width="{S(2.5)}" fill="none" stroke-linecap="round"/>')
    back_arm, front_arm = arm(sl, ends[0]), arm(sr, ends[1])
    held = hold(ends) if hold else ""
    return sh + legs + back_arm + body + head + front_arm + held


def box(x, y, w, h, c="#c98a4a", tape="#e8c48c"):
    """A cardboard box, bottom-left at (x, y), drawn in 3/4 view."""
    d = h * .22
    return (shadow(x + w / 2, y, w * .62, h * .1) +
            f'<path d="M{x} {y-h} L{x+d} {y-h-d} L{x+w+d} {y-h-d} L{x+w} {y-h}Z" fill="#e3ad6e"/>'
            f'<path d="M{x+w} {y-h} L{x+w+d} {y-h-d} L{x+w+d} {y-d} L{x+w} {y}Z" fill="#a8703a"/>'
            f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{c}"/>'
            f'<rect x="{x+w*.42}" y="{y-h}" width="{w*.16}" height="{h*.35}" fill="{tape}"/>')


def bread(x, y, s=1, c="#d99a4e"):
    return (shadow(x, y + 4 * s, 70 * s, 12 * s) +
            f'<ellipse cx="{x}" cy="{y-28*s}" rx="{75*s}" ry="{36*s}" fill="{c}"/>'
            f'<ellipse cx="{x-10*s}" cy="{y-40*s}" rx="{58*s}" ry="{20*s}" fill="#efc27e"/>'
            + "".join(f'<path d="M{x+i*s} {y-56*s} q{10*s} {14*s} {4*s} {30*s}" stroke="#b5732f" stroke-width="{6*s}" fill="none" stroke-linecap="round"/>'
                      for i in (-40, -10, 20)))


def fruit(x, y, r, c, leaf=True):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
            f'<circle cx="{x+r*.25}" cy="{y+r*.25}" r="{r*.75}" fill="#000" opacity=".1"/>'
            f'<circle cx="{x-r*.35}" cy="{y-r*.35}" r="{r*.28}" fill="#fff" opacity=".35"/>'
            + (f'<path d="M{x} {y-r} q{r*.3} {-r*.5} {r*.7} {-r*.5} q{-r*.2} {r*.5} {-r*.7} {r*.5}Z" fill="#4f8a3a"/>' if leaf else ""))


def plant(x, y, s=1, pot="#c96a3a"):
    leaves = "".join(
        f'<path d="M{x} {y-60*s} q{dx*s} {-60*s} {dx*1.6*s} {-110*s} q{-dx*.2*s} {50*s} {-dx*1.6*s} {110*s}Z" fill="{c}"/>'
        for dx, c in ((-30, "#3f8f4a"), (30, "#4fa35a"), (0, "#2f6f39")))
    return (shadow(x, y, 48 * s, 9 * s) + leaves +
            f'<path d="M{x-40*s} {y-62*s} L{x+40*s} {y-62*s} L{x+30*s} {y} L{x-30*s} {y}Z" fill="{pot}"/>'
            f'<rect x="{x-44*s}" y="{y-70*s}" width="{88*s}" height="{14*s}" rx="{4*s}" fill="{pot}"/>'
            f'<path d="M{x+10*s} {y-62*s} L{x+40*s} {y-62*s} L{x+30*s} {y} L{x+5*s} {y}Z" fill="#000" opacity=".12"/>')


def bin_(x, y, w, h, c, sym="recycle"):
    """A wheelie bin, bottom-left corner at (x, y)."""
    icons = {
        "recycle": f'<path d="M{x+w*.5} {y-h*.62} l{w*.13} {h*.13} h{-w*.26}z M{x+w*.33} {y-h*.36} l{w*.1} {-h*.12} l{w*.1} {h*.12}z M{x+w*.57} {y-h*.36} l{w*.1} {-h*.12} l{w*.1} {h*.12}z" fill="#fff" opacity=".9"/>',
        "leaf": f'<path d="M{x+w*.5} {y-h*.3} c{-w*.25} {-h*.05} {-w*.25} {-h*.3} 0 {-h*.35} c{w*.25} {h*.05} {w*.25} {h*.3} 0 {h*.35}z" fill="#fff" opacity=".9"/>',
        "bottle": f'<path d="M{x+w*.44} {y-h*.66} h{w*.12} v{h*.08} l{w*.06} {h*.08} v{h*.26} h{-w*.24} v{-h*.26} l{w*.06} {-h*.08}z" fill="#fff" opacity=".9"/>',
        "none": "",
    }
    return (shadow(x + w / 2, y + 4, w * .65, 12) +
            f'<path d="M{x} {y-h} L{x+w} {y-h} L{x+w-w*.06} {y} L{x+w*.06} {y}Z" fill="{c}"/>'
            f'<path d="M{x+w*.62} {y-h} L{x+w} {y-h} L{x+w-w*.06} {y} L{x+w*.6} {y}Z" fill="#000" opacity=".14"/>'
            f'<rect x="{x+w*.08}" y="{y-h+8}" width="{w*.12}" height="{h-16}" fill="#fff" opacity=".14"/>'
            f'<rect x="{x-8}" y="{y-h-22}" width="{w+16}" height="26" rx="6" fill="{c}"/>'
            f'<rect x="{x-8}" y="{y-h-6}" width="{w+16}" height="10" fill="#000" opacity=".18"/>'
            f'<circle cx="{x+w*.2}" cy="{y}" r="16" fill="#23272e"/><circle cx="{x+w*.8}" cy="{y}" r="16" fill="#23272e"/>'
            + icons[sym])


def bottle(x, y, s=1, c="#7cc4e8"):
    return (f'<path d="M{x-8*s} {y-150*s} h{16*s} v{22*s} q{22*s} {12*s} {22*s} {40*s} v{88*s} h{-60*s} v{-88*s} q0 {-28*s} {22*s} {-40*s}z" fill="{c}" opacity=".85"/>'
            f'<rect x="{x-10*s}" y="{y-162*s}" width="{20*s}" height="{14*s}" rx="{3*s}" fill="#2f6fed"/>'
            f'<rect x="{x-22*s}" y="{y-100*s}" width="{8*s}" height="{80*s}" rx="{4*s}" fill="#fff" opacity=".45"/>'
            f'<rect x="{x-30*s}" y="{y-70*s}" width="{60*s}" height="{28*s}" fill="#fff" opacity=".55"/>')


def can(x, y, s=1, c="#d9452b"):
    return (f'<rect x="{x-26*s}" y="{y-90*s}" width="{52*s}" height="{90*s}" rx="{6*s}" fill="{c}"/>'
            f'<ellipse cx="{x}" cy="{y-90*s}" rx="{26*s}" ry="{7*s}" fill="#d6dbe0"/>'
            f'<rect x="{x+6*s}" y="{y-88*s}" width="{20*s}" height="{86*s}" fill="#000" opacity=".15"/>'
            f'<rect x="{x-20*s}" y="{y-80*s}" width="{6*s}" height="{70*s}" rx="{3*s}" fill="#fff" opacity=".35"/>')


def book(x, y, w, h, c, page="#f4efe4"):
    return (f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" rx="4" fill="{c}"/>'
            f'<rect x="{x+w-8}" y="{y-h+4}" width="6" height="{h-8}" fill="{page}"/>'
            f'<rect x="{x+10}" y="{y-h*.7}" width="{w*.5}" height="6" fill="#fff" opacity=".5"/>')


def coin(x, y, r=26):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.42}" fill="#b8860b"/>'
            f'<ellipse cx="{x}" cy="{y-5}" rx="{r}" ry="{r*.42}" fill="#f2c94c"/>'
            f'<ellipse cx="{x}" cy="{y-5}" rx="{r*.62}" ry="{r*.25}" fill="none" stroke="#d4a72c" stroke-width="3"/>')


def string_lights(x1, x2, y, sag=40, n=14):
    path = f'<path d="M{x1} {y} Q{(x1+x2)/2} {y+sag*2} {x2} {y}" stroke="#2b2b2b" stroke-width="3" fill="none"/>'
    dots = ""
    for i in range(1, n):
        t = i / n
        bx = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * (x1 + x2) / 2 + t * t * x2
        by = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y + sag * 2) + t * t * y
        dots += f'<circle cx="{bx}" cy="{by+10}" r="22" fill="url(#glow)"/><circle cx="{bx}" cy="{by+10}" r="7" fill="#ffe08a"/>'
    return path + dots


# ---------------------------------------------------------------- scenes
def home():
    d = lin("sky", "#ffb36b", "#ffe9c4") + lin("bed", "#7a4e2d", "#5c3a20") + rad("sun", "#fff4cf", "#fff4cf")
    b = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
         f'<circle cx="1250" cy="330" r="260" fill="url(#sun)"/><circle cx="1250" cy="330" r="90" fill="#fff6d8"/>'
         + soft_hill(600, "#c9a77a", 50) + house(980, 560, 130, 110, "#e8d3b4", "#a65a3a") + house(1340, 570, 160, 120, "#f0dcc0", "#8a4a32")
         + soft_hill(680, "#8fb46a", 70) + tree(860, 650, .9) + tree(1520, 660, 1.1)
         + f'<rect x="0" y="700" width="{W}" height="300" fill="#6f9a4f"/>'
         + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="70" rx="10" fill="url(#bed)"/>'
                   f'<rect x="{x}" y="{y}" width="{w}" height="14" rx="6" fill="#9a6a42"/>'
                   + "".join(f'<path d="M{x+20+k*44} {y+4} q-16 -40 0 -60 q16 20 0 60" fill="#3f8f4a"/>'
                             f'<path d="M{x+20+k*44} {y+4} q10 -30 26 -36 q-6 26 -26 36" fill="#5fae5c"/>' for k in range(int(w // 44)))
                   for x, y, w in ((760, 760, 360), (1180, 800, 380), (820, 880, 420)))
         + person(1060, 900, .95, SKIN[2], "#2f6fed", "#2b3445", HAIR[0], "low")
         + person(1300, 860, .9, SKIN[0], "#f2b705", "#4a5568", HAIR[3], "wave", hijab="#d9452b")
         + person(1470, 940, 1, SKIN[3], "#15803d", "#1f2937", HAIR[2], "hold",
                  hold=lambda e: f'<rect x="{e[0][0]-10}" y="{e[0][1]-20}" width="80" height="50" rx="8" fill="#c96a3a"/>'
                                 f'<circle cx="{e[0][0]+10}" cy="{e[0][1]-24}" r="12" fill="#d9452b"/><circle cx="{e[0][0]+38}" cy="{e[0][1]-26}" r="12" fill="#e8613f"/>')
         + plant(700, 960, 1.1))
    return svg(d, b)


def about():
    d = lin("sky", "#1d2a4f", "#4a3a6a") + rad("glow", "#ffd98a", "#ffd98a", .6) + lin("tbl", "#a86b3c", "#7d4b26")
    people = ""
    for i, (x, sk, top, hair, hj) in enumerate(((740, 0, "#2f6fed", 0, None), (900, 2, "#d9452b", 1, "#0f6b6e"),
                                                (1060, 3, "#f2b705", 2, None), (1220, 1, "#15803d", 3, None), (1380, 4, "#7c4dbd", 2, "#c98a00"))):
        people += person(x, 860, .85, SKIN[sk], top, "#2b3445", HAIR[hair], "forward" if i % 2 else "hold", hijab=hj)
    b = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
         + "".join(f'<circle cx="{x}" cy="{y}" r="2" fill="#fff" opacity=".7"/>' for x, y in ((700, 90), (900, 160), (1100, 70), (1300, 140), (1500, 90), (1000, 220)))
         + soft_hill(560, "#2f3a5e", 40) + house(1150, 560, 140, 120, "#3a4570", "#283157", "#ffcf6b")
         + f'<rect x="0" y="620" width="{W}" height="380" fill="#3b3150"/>'
         + string_lights(620, 1600, 300, 60) + people
         + f'<rect x="640" y="740" width="900" height="34" rx="8" fill="url(#tbl)"/>'
         + f'<rect x="640" y="770" width="900" height="16" fill="#000" opacity=".25"/>'
         + f'<path d="M640 774 L620 990 M1540 774 L1560 990 M900 774 L890 990 M1280 774 L1290 990" stroke="#6b3f20" stroke-width="18" stroke-linecap="round"/>'
         + "".join(f'<ellipse cx="{x}" cy="734" rx="56" ry="16" fill="#f4efe8"/><ellipse cx="{x}" cy="728" rx="40" ry="11" fill="{c}"/>'
                   for x, c in ((740, "#e8a64f"), (900, "#8fb46a"), (1060, "#d9452b"), (1220, "#e8c48c"), (1380, "#c96a3a")))
         + bread(1130, 735, .5))
    return svg(d, b)


def how():
    d = lin("bg", "#2f6fed", "#1c3f9a") + lin("scr", "#ffffff", "#eef2fb")
    tiles = [("#d9452b", 0, 0), ("#0f6b6e", 1, 0), ("#b3122e", 0, 1), ("#1d3fa8", 1, 1), ("#0f8a5f", 0, 2), ("#c98a00", 1, 2)]
    x0, y0 = 1010, 240
    ui = "".join(f'<rect x="{x0+20+c*150}" y="{y0+150+r*150}" width="136" height="136" rx="18" fill="{col}"/>'
                 f'<rect x="{x0+38+c*150}" y="{y0+250+r*150}" width="70" height="10" rx="5" fill="#fff" opacity=".8"/>'
                 f'<circle cx="{x0+60+c*150}" cy="{y0+200+r*150}" r="20" fill="#fff" opacity=".85"/>' for col, c, r in tiles)
    b = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
         + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity=".06"/>' for x, y, r in ((300, 200, 260), (1400, 900, 300), (900, 80, 120)))
         + f'<path d="M1180 1000 C 1170 900 1150 820 1130 760 L 1420 760 C 1440 830 1470 920 1500 1000Z" fill="{SKIN[2]}"/>'
         + f'<rect x="1120" y="700" width="320" height="140" rx="60" fill="{SKIN[2]}"/>'
         + f'<rect x="{x0-20}" y="{y0-20}" width="360" height="720" rx="54" fill="#101418"/>'
         + f'<rect x="{x0}" y="{y0}" width="320" height="680" rx="38" fill="url(#scr)"/>'
         + f'<rect x="{x0+120}" y="{y0+12}" width="80" height="18" rx="9" fill="#101418"/>'
         + f'<rect x="{x0+20}" y="{y0+60}" width="180" height="22" rx="6" fill="#101418"/>'
         + f'<rect x="{x0+20}" y="{y0+96}" width="240" height="12" rx="6" fill="#c5ccd6"/>' + ui
         + "".join(f'<rect x="{x0-38}" y="{y}" width="64" height="40" rx="20" fill="{SKIN[2]}"/>' for y in (540, 590, 640, 690))
         + "".join(f'<rect x="{x0-30}" y="{y+8}" width="8" height="24" rx="4" fill="#000" opacity=".08"/>' for y in (540, 590, 640, 690))
         + f'<rect x="{x0+300}" y="{y0+420}" width="70" height="150" rx="35" fill="{SKIN[2]}" transform="rotate(-18 {x0+335} {y0+495})"/>'
         + f'<rect x="{x0+320}" y="{y0+430}" width="18" height="110" rx="9" fill="#fff" opacity=".15" transform="rotate(-18 {x0+335} {y0+495})"/>')
    return svg(d, b)


def food_share():
    d = lin("wall", "#f6e2c8", "#e9c9a3") + lin("tbl", "#a86b3c", "#7a4a24") + lin("pot", "#3e4a57", "#1f2731") + rad("win", "#fff8e3", "#fff8e3", .9)
    b = (f'<rect width="{W}" height="{H}" fill="url(#wall)"/>'
         f'<rect x="1080" y="90" width="380" height="330" rx="16" fill="#cfe7f5"/><rect x="1080" y="90" width="380" height="330" rx="16" fill="url(#win)"/>'
         f'<path d="M1270 90 V420 M1080 255 H1460" stroke="#fff" stroke-width="14"/>'
         f'<rect x="1060" y="410" width="420" height="22" rx="6" fill="#d8b48a"/>'
         + plant(1140, 410, .55, "#d9452b") + plant(1400, 410, .5, "#0f6b6e")
         + f'<rect x="0" y="600" width="{W}" height="400" fill="url(#tbl)"/>'
         + f'<rect x="0" y="600" width="{W}" height="16" fill="#c9884f"/>'
         + "".join(f'<path d="M0 {y} H{W}" stroke="#6b3f20" stroke-width="3" opacity=".35"/>' for y in (700, 820, 940))
         # basket of fruit
         + shadow(1300, 760, 200, 30)
         + f'<path d="M1120 640 Q1300 610 1480 640 L1440 760 Q1300 790 1160 760Z" fill="#c9843f"/>'
         + f'<path d="M1140 690 H1460 M1150 725 H1450" stroke="#a5652b" stroke-width="6"/>'
         + fruit(1210, 620, 44, "#d9452b") + fruit(1300, 605, 48, "#f28c28") + fruit(1390, 622, 42, "#e8c33a") + fruit(1250, 655, 38, "#8cbf3f", False) + fruit(1350, 660, 40, "#d9452b", False)
         # pot of soup
         + shadow(860, 760, 150, 26)
         + f'<path d="M720 590 H1000 V720 Q1000 760 960 760 H760 Q720 760 720 720Z" fill="url(#pot)"/>'
         + f'<rect x="700" y="575" width="320" height="26" rx="10" fill="#4a5866"/><rect x="690" y="600" width="40" height="18" rx="8" fill="#4a5866"/><rect x="990" y="600" width="40" height="18" rx="8" fill="#4a5866"/>'
         + f'<ellipse cx="860" cy="578" rx="140" ry="16" fill="#e0a24a"/>'
         + "".join(f'<path d="M{x} 540 q-18 -30 0 -60 q18 -30 0 -60" stroke="#fff" stroke-width="8" fill="none" opacity=".55" stroke-linecap="round"/>' for x in (810, 860, 910))
         + bread(560, 780, 1.1) + bread(1560, 860, .9, "#c98545")
         + f'<rect x="980" y="820" width="230" height="140" rx="12" fill="#f4efe8"/><rect x="980" y="820" width="230" height="36" rx="12" fill="#d9452b"/>'
         + f'<text x="1095" y="845" font-family="Arial" font-size="20" font-weight="700" fill="#fff" text-anchor="middle">TO SHARE</text>'
         + f'<rect x="1005" y="880" width="180" height="12" rx="6" fill="#c9b8a6"/><rect x="1005" y="905" width="120" height="12" rx="6" fill="#c9b8a6"/>')
    return svg(d, b)


def food_share_2():
    d = lin("sky", "#bfe3f2", "#eaf6fb") + lin("door", "#2f6f5e", "#225446")
    b = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
         + f'<rect x="300" y="120" width="1000" height="760" fill="#f0d9bd"/>'
         + "".join(f'<path d="M300 {y} H1300" stroke="#d9bd9b" stroke-width="3"/>' for y in range(170, 880, 60))
         + f'<rect x="640" y="330" width="320" height="550" rx="8" fill="url(#door)"/>'
         + f'<rect x="620" y="310" width="360" height="30" rx="6" fill="#8a5a3a"/>'
         + f'<circle cx="920" cy="620" r="12" fill="#f2c94c"/><rect x="680" y="370" width="110" height="200" rx="6" fill="#fff" opacity=".1"/>'
         + f'<rect x="0" y="880" width="{W}" height="120" fill="#c4c9cf"/><rect x="560" y="870" width="480" height="30" fill="#a9afb6"/>'
         + plant(470, 880, 1.2) + plant(1150, 880, .9, "#0f6b6e")
         + person(760, 880, 1.05, SKIN[1], "#d9452b", "#2b3445", HAIR[0], "forward", hijab="#2f6fed")
         + person(1060, 890, 1.1, SKIN[3], "#f2b705", "#1f2937", HAIR[2], "back")
         + box(820, 760, 150, 100)
         + fruit(860, 652, 18, "#d9452b") + fruit(900, 648, 18, "#f28c28") + f'<path d="M920 660 q20 -50 40 -50" stroke="#4f8a3a" stroke-width="10" fill="none"/>')
    return svg(d, b)


def volunteer():
    d = lin("wall", "#dfe9ea", "#c9d9db") + lin("floor", "#9fb3b4", "#7d9293")
    shelves = ""
    for sx in (60, 560):
        shelves += f'<rect x="{sx}" y="120" width="440" height="560" fill="#5c6f72"/>'
        for row in range(3):
            y = 290 + row * 180
            shelves += f'<rect x="{sx}" y="{y}" width="440" height="16" fill="#3e4c4f"/>'
            for k in range(4):
                shelves += box(sx + 20 + k * 104, y, 86, 60 + (k % 2) * 20, ["#c98a4a", "#d9a45f", "#b97b3e", "#e0b276"][(k + row) % 4])
    b = (f'<rect width="{W}" height="{H}" fill="url(#wall)"/>' + shelves
         + f'<rect x="0" y="700" width="{W}" height="300" fill="url(#floor)"/>'
         + f'<rect x="900" y="640" width="640" height="30" rx="6" fill="#8a5a3a"/><path d="M930 670 V900 M1510 670 V900" stroke="#6b3f20" stroke-width="20"/>'
         + box(960, 640, 160, 100) + box(1150, 640, 170, 110, "#d9a45f")
         + "".join(can(1360 + i * 50, 640, .8, c) for i, c in enumerate(("#d9452b", "#2f6fed", "#e8c33a")))
         + person(980, 960, 1.15, SKIN[2], "#ff7a1a", "#1f2937", HAIR[0], "hold",
                  hold=lambda e: box(e[0][0] - 20, e[0][1] + 20, 100, 70))
         + person(1220, 940, 1.05, SKIN[0], "#0f6b6e", "#2b3445", HAIR[3], "forward", hijab="#ff7a1a")
         + person(1430, 980, 1.1, SKIN[4], "#ff7a1a", "#374151", HAIR[2], "low"))
    return svg(d, b)


def volunteer_2():
    d = lin("sky", "#8ccbe8", "#e3f3fa")
    bag = lambda e: (f'<path d="M{e[1][0]-20} {e[1][1]} q-10 60 10 110 h70 q20 -50 10 -110z" fill="#1f2937"/>'
                     f'<path d="M{e[1][0]-12} {e[1][1]+10} q20 -14 50 0" stroke="#4b5563" stroke-width="4" fill="none"/>')
    b = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/><circle cx="280" cy="170" r="70" fill="#fff6d8"/>'
         + soft_hill(560, "#a9d18e", 60) + tree(200, 600, .9) + tree(1450, 590, 1) + tree(1180, 610, .7, "#5fae5c")
         + soft_hill(690, "#7cb85f", 40)
         + f'<path d="M0 860 C 400 800 900 900 1600 820 L1600 1000 L0 1000Z" fill="#d8c7a3"/>'
         + f'<rect x="0" y="700" width="{W}" height="20" fill="#5f9a46" opacity=".3"/>'
         + person(560, 900, 1.05, SKIN[1], "#15803d", "#2b3445", HAIR[1], "low", hold=bag)
         + person(860, 880, 1, SKIN[3], "#f2b705", "#1f2937", HAIR[2], "low",
                  hold=lambda e: f'<path d="M{e[1][0]} {e[1][1]} l70 110" stroke="#8a5a3a" stroke-width="8"/><path d="M{e[1][0]+55} {e[1][1]+100} l30 20 l-15 12z" fill="#6b7280"/>')
         + person(1120, 920, 1.1, SKIN[0], "#2f6fed", "#374151", HAIR[3], "wave", hijab="#15803d")
         + bottle(760, 930, .35, "#9ad0e8") + can(1000, 950, .45) + f'<rect x="1260" y="900" width="60" height="40" fill="#f4efe8" transform="rotate(-12 1290 920)"/>'
         + plant(1400, 960, .8, "#6b4a2b"))
    return svg(d, b)


def blood_donor():
    d = lin("wall", "#fbe9ec", "#f3d3d9") + lin("bag", "#c8102e", "#8e0b22")
    b = (f'<rect width="{W}" height="{H}" fill="url(#wall)"/>'
         + f'<rect x="0" y="760" width="{W}" height="240" fill="#e7c6cd"/>'
         + f'<rect x="1100" y="120" width="300" height="200" rx="16" fill="#fff"/><path d="M1250 170 v100 M1200 220 h100" stroke="#b3122e" stroke-width="34" stroke-linecap="round"/>'
         # drip stand + bag
         + f'<path d="M1450 860 V250 M1390 250 H1510" stroke="#8a94a0" stroke-width="10" stroke-linecap="round"/>' + shadow(1450, 865, 70)
         + f'<path d="M1400 270 h100 v170 q0 30 -30 30 h-40 q-30 0 -30 -30z" fill="url(#bag)"/>'
         + f'<rect x="1412" y="290" width="30" height="120" rx="15" fill="#fff" opacity=".25"/>'
         + f'<rect x="1415" y="340" width="70" height="40" rx="6" fill="#fff"/><text x="1450" y="368" font-family="Arial" font-weight="700" font-size="22" fill="#b3122e" text-anchor="middle">O+</text>'
         + f'<path d="M1450 470 C 1450 600 1250 560 1180 640" stroke="#b3122e" stroke-width="8" fill="none"/>'
         # chair
         + shadow(1020, 880, 330, 30)
         + f'<path d="M760 520 q-20 -20 0 -40 h120 q30 0 30 30 v220 h-150z" fill="#2f4a6d"/>'
         + f'<rect x="740" y="700" width="560" height="90" rx="40" fill="#3b5a82"/>'
         + f'<rect x="1100" y="610" width="230" height="40" rx="20" fill="#2f4a6d"/>'
         + f'<path d="M800 790 L780 880 M1240 790 L1260 880" stroke="#8a94a0" stroke-width="16" stroke-linecap="round"/>'
         # donor sitting
         + f'<path d="M860 700 h300 q40 0 40 40 v30 h-340z" fill="#2b3445"/>'
         + f'<rect x="1150" y="700" width="40" height="160" rx="18" fill="#2b3445"/><ellipse cx="1180" cy="865" rx="34" ry="14" fill="#1d2129"/>'
         + f'<rect x="830" y="470" width="120" height="250" rx="50" fill="#0f6b6e"/>'
         + f'<rect x="900" y="470" width="50" height="250" rx="25" fill="#000" opacity=".12"/>'
         + f'<circle cx="890" cy="420" r="56" fill="{SKIN[1]}"/><path d="M836 418 a56 58 0 0 1 112 -8 q-40 -24 -80 -8 q-20 10 -32 16z" fill="{HAIR[0]}"/>'
         + f'<circle cx="910" cy="420" r="5" fill="#2a1a12"/><path d="M904 444 q10 8 22 0" stroke="#2a1a12" stroke-width="4" fill="none" stroke-linecap="round"/>'
         + f'<path d="M920 560 L1180 630" stroke="{SKIN[1]}" stroke-width="40" stroke-linecap="round"/>'
         + f'<rect x="1080" y="590" width="60" height="44" rx="8" fill="#fff" transform="rotate(15 1110 612)"/>'
         + f'<circle cx="1200" cy="636" r="22" fill="{SKIN[1]}"/>'
         + f'<path d="M560 300 c-40 -60 -140 -40 -140 40 c0 70 100 120 140 160 c40 -40 140 -90 140 -160 c0 -80 -100 -100 -140 -40z" fill="#b3122e" opacity=".9"/>')
    return svg(d, b)


def blood_donor_2():
    d = lin("wall", "#2a1418", "#3b1a20") + lin("bag", "#d0122f", "#8e0b22") + lin("glass", "#ffffff", "#dfe7ef", 1, 0)
    rows = ""
    types = ["O−", "O+", "A−", "A+", "B−", "B+", "AB−", "AB+"]
    for r in range(2):
        y = 260 + r * 300
        rows += f'<rect x="540" y="{y+230}" width="1000" height="16" fill="#9aa6b2"/>'
        for k in range(4):
            x = 600 + k * 230
            t = types[r * 4 + k]
            rows += (f'<path d="M{x} {y} h120 v190 q0 30 -30 30 h-60 q-30 0 -30 -30z" fill="url(#bag)"/>'
                     f'<rect x="{x+12}" y="{y+20}" width="26" height="150" rx="13" fill="#fff" opacity=".22"/>'
                     f'<rect x="{x+20}" y="{y+70}" width="80" height="52" rx="8" fill="#fff"/>'
                     f'<text x="{x+60}" y="{y+106}" font-family="Arial" font-weight="700" font-size="28" fill="#b3122e" text-anchor="middle">{t}</text>'
                     f'<rect x="{x+50}" y="{y-24}" width="20" height="26" fill="#cfd6de"/>')
    b = (f'<rect width="{W}" height="{H}" fill="url(#wall)"/>'
         + f'<rect x="480" y="120" width="1120" height="800" rx="20" fill="#e9eef3"/>'
         + f'<rect x="500" y="140" width="1080" height="760" rx="14" fill="#f8fafc"/>' + rows
         + f'<rect x="500" y="140" width="1080" height="760" rx="14" fill="url(#glass)" opacity=".25"/>'
         + f'<path d="M560 140 L760 900 M860 140 L1060 900" stroke="#fff" stroke-width="30" opacity=".25"/>'
         + f'<rect x="1500" y="440" width="24" height="140" rx="12" fill="#9aa6b2"/>'
         + f'<rect x="480" y="920" width="1120" height="80" fill="#c9d1da"/>')
    return svg(d, b)


def medicine():
    d = lin("bg", "#ffd56b", "#ffbf3c") + lin("glass", "#e8f4ff", "#bcdcf5")
    days = ["M", "T", "W", "T", "F", "S", "S"]
    lids = ["#e5484d", "#f76b15", "#f2c94c", "#30a46c", "#2f6fed", "#8e4ec6", "#d6409f"]
    org = shadow(930, 790, 520, 36)
    for i, (dname, c) in enumerate(zip(days, lids)):
        x = 470 + i * 132
        pills = "".join(f'<ellipse cx="{x+38+dx}" cy="{720+dy}" rx="18" ry="11" fill="{pc}" transform="rotate({rot} {x+38+dx} {720+dy})"/>'
                        for dx, dy, pc, rot in ((-6, -10, "#fff", 20), (20, 6, "#1d3fa8", -30), (40, -14, "#e8613f", 10))[: 1 + i % 3])
        org += (f'<rect x="{x}" y="640" width="120" height="140" rx="16" fill="{c}" opacity=".35"/>'
                f'<rect x="{x}" y="640" width="120" height="140" rx="16" fill="none" stroke="{c}" stroke-width="6"/>' + pills
                + f'<path d="M{x} 640 l12 -70 h96 l12 70z" fill="{c}"/>'
                f'<text x="{x+60}" y="625" font-family="Arial" font-weight="700" font-size="34" fill="#fff" text-anchor="middle">{dname}</text>')
    b = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
         + f'<circle cx="1350" cy="240" r="220" fill="#fff" opacity=".18"/>'
         + f'<rect x="0" y="780" width="{W}" height="220" fill="#1d3fa8"/>' + org
         + shadow(1500, 790, 70)
         + f'<path d="M1440 460 h120 l-12 330 h-96z" fill="url(#glass)" opacity=".9"/><path d="M1446 560 h108 l-8 230 h-92z" fill="#8ec5f0" opacity=".55"/>'
         + f'<rect x="1452" y="480" width="14" height="290" rx="7" fill="#fff" opacity=".6"/>'
         )
    return svg(d, b)


def medicine_2():
    d = lin("wall", "#e9eefc", "#d4ddf5")
    shelf = ""
    for r in range(3):
        y = 220 + r * 150
        shelf += f'<rect x="700" y="{y}" width="860" height="14" fill="#9aa6c8"/>'
        for k in range(9):
            c = ["#fff", "#1d3fa8", "#e8613f", "#30a46c", "#f2c94c"][(k + r) % 5]
            h = 70 + (k * 13 % 40)
            shelf += f'<rect x="{720+k*92}" y="{y-h}" width="70" height="{h}" rx="8" fill="{c}"/><rect x="{720+k*92}" y="{y-h}" width="70" height="16" rx="6" fill="#000" opacity=".12"/>'
    b = (f'<rect width="{W}" height="{H}" fill="url(#wall)"/>' + shelf
         + person(1250, 860, 1.25, SKIN[0], "#ffffff", "#e5e9f2", HAIR[1], "forward", hijab="#1d3fa8")
         + f'<rect x="480" y="680" width="1120" height="320" fill="#1d3fa8"/><rect x="480" y="660" width="1120" height="30" rx="6" fill="#2b4fc0"/>'
         + f'<rect x="1080" y="600" width="110" height="60" rx="8" fill="#fff"/><rect x="1090" y="590" width="90" height="20" rx="6" fill="#e8613f"/>'
         + person(860, 1000, 1.2, SKIN[2], "#c98a00", "#2b3445", HAIR[4], "back")
         + f'<path d="M760 980 L720 640" stroke="#6b4a2b" stroke-width="12" stroke-linecap="round"/>')
    return svg(d, b)


def budget():
    d = lin("bg", "#0f8a5f", "#0b6a49") + lin("desk", "#f3efe7", "#e2dccf") + lin("jar", "#ffffff", "#d7eef0", 1, 0)
    rows = "".join(f'<path d="M690 {y} H990" stroke="#c9d6e6" stroke-width="3"/>' for y in range(420, 760, 40))
    b = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
         + f'<circle cx="300" cy="200" r="240" fill="#fff" opacity=".05"/>'
         + f'<path d="M0 520 L{W} 440 L{W} {H} L0 {H}Z" fill="url(#desk)"/>'
         # notebook
         + shadow(860, 800, 230, 26)
         + f'<g transform="rotate(-6 860 600)"><rect x="640" y="360" width="440" height="440" rx="14" fill="#fff"/>{rows}'
           f'<rect x="640" y="360" width="440" height="440" rx="14" fill="none" stroke="#dfe4ea" stroke-width="3"/>'
           f'<path d="M690 700 L770 640 L850 670 L930 560 L1000 590" stroke="#0f8a5f" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="10" fill="#0f8a5f"/>' for x, y in ((690, 700), (770, 640), (850, 670), (930, 560), (1000, 590)))
           + f'<rect x="690" y="400" width="160" height="16" rx="8" fill="#101418"/><rect x="690" y="430" width="240" height="10" rx="5" fill="#c5ccd6"/></g>'
         # calculator
         + shadow(1250, 820, 150, 20)
         + f'<g transform="rotate(8 1250 640)"><rect x="1140" y="460" width="220" height="330" rx="22" fill="#23272e"/><rect x="1165" y="490" width="170" height="70" rx="8" fill="#b8f5d0"/>'
           f'<text x="1320" y="540" font-family="Arial" font-weight="700" font-size="36" fill="#0b3d2a" text-anchor="end">245.50</text>'
           + "".join(f'<rect x="{1165+c*45}" y="{580+r*48}" width="36" height="36" rx="8" fill="{"#f2b705" if c==3 else "#4b5563"}"/>' for r in range(4) for c in range(4)) + '</g>'
         # coin jar
         + shadow(420, 840, 140, 22)
         + f'<path d="M300 520 h240 v40 q30 30 30 90 v150 q0 40 -40 40 h-220 q-40 0 -40 -40 v-150 q0 -60 30 -90z" fill="url(#jar)" opacity=".85"/>'
         + "".join(coin(x, y, 34) for x, y in ((360, 820), (440, 820), (510, 815), (400, 790), (475, 788), (370, 760), (450, 755), (520, 770), (420, 728), (490, 722)))
         + f'<rect x="290" y="500" width="260" height="40" rx="10" fill="#0b6a49"/>'
         + f'<rect x="318" y="580" width="20" height="200" rx="10" fill="#fff" opacity=".5"/>'
         + coin(1420, 880, 34) + coin(1480, 900, 34) + coin(1450, 860, 34)
         + f'<g transform="rotate(-14 1060 900)"><rect x="960" y="840" width="230" height="44" rx="22" fill="#2f6fed"/><rect x="1150" y="848" width="40" height="28" rx="6" fill="#101418"/></g>')
    return svg(d, b)


def study():
    d = (lin("night", "#141a3a", "#2a2f5f") + lin("desk", "#8a5a34", "#6b4224") + rad("lamp", "#ffe6a3", "#ffe6a3", .8)
         + lin("scr", "#2f6fed", "#1c3f9a"))
    b = (f'<rect width="{W}" height="{H}" fill="#2c2347"/>'
         + f'<rect x="1040" y="90" width="440" height="380" rx="14" fill="url(#night)"/>'
         + f'<circle cx="1360" cy="190" r="50" fill="#f6f1d8"/><circle cx="1382" cy="176" r="46" fill="url(#night)"/>'
         + "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="#fff"/>' for x, y in ((1110, 150), (1200, 230), (1280, 130), (1420, 300), (1160, 340)))
         + f'<path d="M1260 90 V470 M1040 280 H1480" stroke="#3a2f5a" stroke-width="16"/>'
         + f'<circle cx="640" cy="560" r="520" fill="url(#lamp)" opacity=".75"/>'
         + f'<rect x="0" y="640" width="{W}" height="360" fill="url(#desk)"/><rect x="0" y="640" width="{W}" height="16" fill="#a8703f"/>'
         # lamp
         + shadow(500, 700, 110)
         + f'<path d="M440 700 h120 l-20 -30 h-80z" fill="#c98a00"/><path d="M500 670 L560 450 L680 360" stroke="#c98a00" stroke-width="16" fill="none" stroke-linecap="round"/>'
         + f'<path d="M640 320 l110 40 l-50 90 z" fill="#f2b705"/><circle cx="700" cy="420" r="26" fill="#fff6d8"/>'
         # books stack
         + shadow(320, 700, 170, 20)
         + book(170, 700, 300, 50, "#e5484d") + book(190, 650, 270, 46, "#2f6fed") + book(160, 604, 300, 44, "#30a46c") + book(200, 560, 240, 40, "#c98a00")
         # laptop
         + shadow(1100, 712, 280, 26)
         + f'<path d="M860 690 h480 l40 30 h-560z" fill="#9aa6b2"/><rect x="900" y="400" width="400" height="290" rx="16" fill="#23272e"/>'
         + f'<rect x="918" y="418" width="364" height="254" rx="8" fill="url(#scr)"/>'
         + "".join(f'<rect x="940" y="{440+i*36}" width="{220-i*30}" height="14" rx="7" fill="#fff" opacity=".85"/>' for i in range(4))
         + f'<circle cx="1210" cy="590" r="50" fill="none" stroke="#fff" stroke-width="12" opacity=".35"/><path d="M1210 540 a50 50 0 0 1 50 50" stroke="#f2b705" stroke-width="12" fill="none" stroke-linecap="round"/>'
         # open notebook + pencil + mug
         + f'<path d="M560 860 L800 820 L800 960 L560 990Z" fill="#fffdf3"/><path d="M800 820 L1040 860 L1040 990 L800 960Z" fill="#f4efe0"/>'
         + "".join(f'<path d="M590 {880+i*22} L780 {848+i*22}" stroke="#c9d6e6" stroke-width="3"/>' for i in range(4))
         + f'<rect x="1080" y="880" width="220" height="16" rx="8" fill="#f2b705" transform="rotate(-20 1190 888)"/>'
         + shadow(1450, 800, 70) + f'<rect x="1390" y="700" width="110" height="100" rx="14" fill="#e5484d"/><path d="M1500 720 q40 0 40 30 q0 30 -40 30" stroke="#e5484d" stroke-width="14" fill="none"/>'
         + "".join(f'<path d="M{x} 680 q-14 -24 0 -48" stroke="#fff" stroke-width="6" fill="none" opacity=".4" stroke-linecap="round"/>' for x in (1425, 1465)))
    return svg(d, b)


def recycle():
    d = lin("sky", "#a8dcf0", "#e8f7fb")
    b = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/><circle cx="1400" cy="170" r="80" fill="#fff6d8"/>'
         + house(560, 620, 260, 330, "#f0dcc0", "#8a4a32") + house(900, 620, 320, 400, "#e3e8ee", "#5b6670") + house(1300, 620, 260, 300, "#f5e3c7", "#a65a3a")
         + tree(420, 640, .9) + tree(1560, 640, .8)
         + f'<rect x="0" y="620" width="{W}" height="380" fill="#c4c9cf"/>'
         + "".join(f'<path d="M{x} 620 L{x-60} 1000" stroke="#aeb4bb" stroke-width="4"/>' for x in range(200, 1700, 220))
         + f'<rect x="0" y="900" width="{W}" height="100" fill="#8d949c"/>'
         + bin_(640, 860, 150, 220, "#2563eb") + bin_(830, 860, 150, 220, "#e0a800", "bottle")
         + bin_(1020, 860, 150, 220, "#15803d") + bin_(1210, 860, 150, 220, "#8b5a2b", "leaf") + bin_(1400, 860, 150, 220, "#5b6670", "none"))
    return svg(d, b)


def recycle_2():
    d = lin("bg", "#e8f5ec", "#cfe9d6")
    g = lambda x, sc, inner: f'<g transform="translate({x} 840) scale({sc})">{inner}</g>'
    papers = "".join(f'<rect x="-110" y="{-36-i*36}" width="220" height="34" rx="4" fill="{c}"/>' for i, c in enumerate(("#e3d3b8", "#f4efe4", "#d8c39f", "#f4efe4", "#e3d3b8", "#d8c39f")))
    bottles = "".join(bottle(dx, -(i % 2) * 20, .9, c) for i, (dx, c) in enumerate(((-120, "#7cc4e8"), (-40, "#a7e0c4"), (40, "#7cc4e8"), (120, "#c4e3f2"))))
    cans = "".join(can(dx, 0, 1, c) for dx, c in ((-105, "#d9452b"), (-35, "#2f6fed"), (35, "#e0a800"), (105, "#15803d")))
    glass = "".join(f'<path d="M{dx-24} 0 v-110 q0 -30 16 -40 v-40 h16 v40 q16 10 16 40 v110z" fill="{c}" opacity=".85"/>' for dx, c in ((-60, "#2f7d4a"), (0, "#7a4a1a"), (60, "#3f9b6a")))
    import math
    def arrow(a0):
        cx, cy, r = 800, 300, 120
        a1 = a0 + 95
        pt = lambda a, rr=r: (cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a)))
        (x0, y0), (x1, y1) = pt(a0), pt(a1)
        tip, l, rgt = pt(a1 + 16), pt(a1, r - 30), pt(a1, r + 30)
        return (f'<path d="M{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}" stroke="#15803d" stroke-width="28" fill="none"/>'
                f'<path d="M{l[0]:.1f} {l[1]:.1f} L{tip[0]:.1f} {tip[1]:.1f} L{rgt[0]:.1f} {rgt[1]:.1f}Z" fill="#15803d"/>')
    b = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
         + f'<circle cx="800" cy="300" r="210" fill="#fff" opacity=".6"/>' + arrow(-90) + arrow(30) + arrow(150)
         + f'<rect x="0" y="840" width="{W}" height="160" fill="#15803d"/>'
         + "".join(shadow(x, 842, w) for x, w in ((260, 180), (640, 240), (1040, 200), (1400, 140)))
         + g(260, 1.3, papers) + g(640, 1.25, bottles) + g(1040, 1.35, cans) + g(1400, 1.4, glass)
         + "".join(f'<rect x="{x-w/2}" y="890" width="{w}" height="50" rx="25" fill="#fff" opacity=".95"/><text x="{x}" y="924" font-family="Arial" font-weight="700" font-size="26" fill="#15803d" text-anchor="middle">{t}</text>'
                   for x, w, t in ((260, 150, "Paper"), (640, 160, "Plastic"), (1040, 150, "Metal"), (1400, 140, "Glass"))))
    return svg(d, b)


SCENES = {"home": home, "about": about, "how": how, "food-share": food_share, "food-share-2": food_share_2,
          "volunteer": volunteer, "volunteer-2": volunteer_2, "blood-donor": blood_donor, "blood-donor-2": blood_donor_2,
          "medicine": medicine, "medicine-2": medicine_2, "budget": budget, "study": study,
          "recycle": recycle, "recycle-2": recycle_2}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in SCENES.items():
        with open(os.path.join(OUT, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name + ".svg")
