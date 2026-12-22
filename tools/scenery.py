"""The drawn scenery of the website: sky, islands, swim ring, sand and rock. Everything is SVG in the page itself,
coloured with the variables of assets/dive.css, so day and night only change the variables."""
import math
import random


def curve(points, closed=False, digits=0):
    """A soft line through the points (Catmull-Rom, written as Bézier curves)."""
    p = list(points)
    n = len(p)
    at = (lambda i: p[i % n]) if closed else (lambda i: p[max(0, min(n - 1, i))])
    xy = lambda x, y: f"{round(x, digits) + 0:g} {round(y, digits) + 0:g}"
    d = "M" + xy(*p[0])
    for i in range(n if closed else n - 1):
        a, b, c, e = at(i - 1), at(i), at(i + 1), at(i + 2)
        d += f"C{xy(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6)} {xy(c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6)} {xy(*c)}"
    return d + ("Z" if closed else "")


# ---------------------------------------------------------------- Sky

def cloud(cls, lumps, width, base):
    """Round lumps on a flat base with a cool underside, like the clouds over the app's lake."""
    shapes = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in lumps)
    x0, x1 = min(x - r for x, y, r in lumps), max(x + r for x, y, r in lumps)
    body = f'{shapes}<rect x="{x0 + 6}" y="{base - 26}" width="{x1 - x0 - 12}" height="26" rx="13"/>'
    shade = curve([(x0 - 4, base - 13)] + [(x0 + (x1 - x0) * k / 5, base - 13 - (5 if k % 2 else -1)) for k in range(1, 5)] + [(x1 + 4, base - 14)])
    return (f'<svg class="cloud {cls}" viewBox="0 0 {width} {base + 2}" aria-hidden="true"><clipPath id="{cls}">{body}</clipPath>'
            f'<g fill="var(--cloud)">{body}</g><path clip-path="url(#{cls})" fill="var(--cloud-shade)" d="{shade}L{x1 + 4} {base + 2}L{x0 - 4} {base + 2}Z"/></svg>')


CLOUDS = (
    cloud("cloud-a", [(38, 62, 24), (72, 44, 34), (118, 34, 33), (158, 50, 30), (190, 66, 20)], 214, 88)
    + cloud("cloud-b", [(30, 46, 20), (62, 32, 26), (96, 36, 25), (126, 50, 17)], 148, 68)
    + cloud("cloud-c", [(26, 42, 17), (54, 28, 23), (88, 34, 20), (112, 45, 13)], 128, 60)
)


def tree(x, y, r, tone):
    return f'<g fill="var(--{tone})"><circle cx="{x}" cy="{y - r * 1.5:.0f}" r="{r}"/><circle cx="{x - r * .7:.0f}" cy="{y - r * .9:.0f}" r="{r * .75:.0f}"/><circle cx="{x + r * .7:.0f}" cy="{y - r * .9:.0f}" r="{r * .7:.0f}"/><rect x="{x - 1.5}" y="{y - r}" width="3" height="{r}"/></g>'


LIGHTHOUSE = """<g transform="translate({x} {y})">
<linearGradient id="beam" x1="1" x2="0"><stop stop-color="#ffe9ae" stop-opacity=".62"/><stop offset="1" stop-color="#ffe9ae" stop-opacity="0"/></linearGradient><path class="beam" fill="url(#beam)" d="M0-90L-230-122V-54L0-86Z"/>
<path fill="var(--rock-far)" d="M-46 2c4-14 14-13 20-19 7-8 17-6 24-9 10-4 20 3 25 9 6 7 16 5 21 19z"/>
<path fill="#fffdf6" d="M-11-20l4-58h14l4 58z"/><path fill="var(--coral)" d="M-9.700-39l1.200-14h17l1.200 14zM-7.800-64l.8-12h14l.8 12z"/>
<path fill="rgba(16,51,58,.1)" d="M3-78h4l4 58H4z"/>
<rect x="-11" y="-82" width="22" height="4.500" rx="2" fill="#35545b"/><rect class="lantern-room" x="-6" y="-94" width="12" height="12" rx="2"/>
<path fill="var(--coral)" d="M-9-94c1-7 5-10 9-13 4 3 8 6 9 13z"/><circle cx="0" cy="-108" r="1.800" fill="#35545b"/></g>"""


def isles():
    """Two far islands on the horizon and the lighthouse that greets in the bottle letters."""
    far = curve([(-20, 60), (60, 34), (130, 44), (210, 12), (300, 30), (370, 8), (450, 36), (540, 40), (620, 60)])
    near = curve([(-10, 70), (70, 50), (150, 56), (240, 40), (330, 58), (420, 70)])
    right = curve([(0, 60), (90, 44), (170, 20), (240, 32), (330, 6), (430, 40), (520, 46), (620, 60)])
    left_trees = "".join(tree(x, y, r, "isle-tree") for x, y, r in [(84, 54, 9), (104, 55, 7), (150, 57, 8), (214, 46, 11), (236, 43, 8), (296, 50, 9)])
    return (f'<svg class="isle isle-l" viewBox="0 0 640 62" aria-hidden="true"><path fill="var(--isle-far)" d="{far}V64H-20Z"/><path fill="var(--isle-near)" d="{near}V74H-10Z"/>{left_trees}</svg>'
            f'<svg class="isle isle-r" viewBox="0 -70 620 132" aria-hidden="true"><path fill="var(--isle-far)" d="{right}V64H0Z"/>{LIGHTHOUSE.format(x=250, y=60)}</svg>')


# ---------------------------------------------------------------- The phone's swim ring

def ring(part):
    """One half of the ring: 'back' goes behind the phone, 'front' in front of it. A real torus, seen a little from above,
    so stripes, shade and waterline follow the round tube. `t` runs round the ring (front: 0 to pi), `f` round the tube."""
    front = part == "front"
    R, r, up, away = 190, 23, .35, .937
    sin, cos, pi = math.sin, math.cos, math.pi
    at = lambda t, f: (220 + (R + r * cos(f)) * cos(t), 100 + (R + r * cos(f)) * sin(t) * up - r * sin(f) * away)
    mid = lambda t: math.atan2(up, sin(t) * away)          # the part of the tube that looks at us; it is seen a quarter turn to both sides
    lo, hi = (lambda t: mid(t) - pi / 2), (lambda t: mid(t) + pi / 2)
    line = lambda points: curve(points, digits=1)
    span = lambda a, b, n: [a + (b - a) * k / n for k in range(n + 1)]
    if not front:
        lo, hi = hi, lo

    def patch(t0, t1, f0, f1, n):
        """The piece of the tube between two stripes and two heights."""
        ts = span(t0, t1, n)
        side = lambda t, a, b: [at(t, f) for f in span(a(t), b(t), 6)]
        edges = [at(t, f0(t)) for t in ts], side(t1, f0, f1), [at(t, f1(t)) for t in reversed(ts)], side(t0, f1, f0)
        return "".join(line(e) if not k else line(e)[line(e).index("C"):] for k, e in enumerate(edges)) + "Z"

    t0, t1 = (0, pi) if front else (pi, 2 * pi)
    stripes = "".join(patch(t0 + pi * k / 6 + pi / 12, t0 + pi * k / 6 + pi / 12 + pi / 6, lo, hi, 4) for k in (0, 2, 4))
    whole = patch(t0, t1, lo, hi, 18)
    # Shade where the tube turns away from the light above, a taper of light on its back.
    turn = lambda deg: (lambda t: max(lo(t), min(hi(t), math.radians(deg))) if front else min(lo(t), max(hi(t), math.radians(180 - deg))))
    shade = patch(t0, t1, lo, turn(14), 18)
    body = f'<path d="{whole}" fill="var(--ring)"/><path d="{stripes}" fill="var(--coral)"/><path d="{shade}" fill="rgba(16,51,58,.13)"/>'
    if front:
        a, b = .42, pi - .42
        w = lambda t: 9 * sin((t - a) / (b - a) * pi) ** .7
        light = patch(a, b, lambda t: math.radians(78 - w(t)), lambda t: math.radians(78 + w(t)), 12)
        wet = lambda t: max(lo(t), math.radians(-22))
        body += (f'<path d="{light}" fill="rgba(255,255,255,.62)"/><path d="{patch(t0, t1, lo, wet, 18)}" fill="var(--sea-1)" opacity=".62"/>'
                 f'<path d="{line([at(t, wet(t)) for t in span(.16, pi - .16, 14)])}" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="2.200" stroke-linecap="round"/>')
        # Small waves where it bobs.
        for k, (x0, x1, off, o) in enumerate([(.5, 1.25, 12, .6), (1.7, 2.7, 13, .5), (.95, 2.05, 24, .32)]):
            body += f'<path d="{line([(220 + (R + r + off) * cos(t), 104 + (R + r + off * .8) * sin(t) * up + r * .5 * sin(t)) for t in span(x0, x1, 8)])}" fill="none" stroke="#fff" stroke-opacity="{o}" stroke-width="2.200" stroke-linecap="round"/>'
    else:
        hole = [at(t, mid(t) + pi / 2) for t in span(0, 2 * pi, 36)]
        body = f'<path d="{line(hole)}Z" fill="var(--sea-1)"/>' + body
    return f'<svg class="ring {part}" viewBox="0 0 440 200" aria-hidden="true">{body}</svg>'


# ---------------------------------------------------------------- Sand and rock

def ripples(w, y0, y1, seed, n=9):
    r = random.Random(seed)
    out = ""
    for _ in range(n):
        x, y, l = r.uniform(0.02, 0.86) * w, r.uniform(y0, y1), r.uniform(40, 130)
        out += f"M{x:.0f} {y:.0f}q{l / 4:.0f}-{r.uniform(3, 7):.0f} {l / 2:.0f} 0t{l / 2:.0f} 0"
    return f'<path class="ripple" d="{out}"/>'


def grains(w, y0, y1, seed, n=26):
    r = random.Random(seed)
    return '<g class="grain">' + "".join(
        f'<circle cx="{r.uniform(0, w):.0f}" cy="{r.uniform(y0, y1):.0f}" r="{r.choice([1.2, 1.6, 2, 2.6])}"/>' for _ in range(n)) + "</g>"


def ledge():
    """The lagoon's sand and the drop-off where the open water begins: sand to the edge, then a reef wall with shelves,
    a cave (the moray lives there, see tools/home.py) and boulders, fading into the blue."""
    back = curve([(-20, 74), (150, 44), (330, 62), (520, 36), (720, 58), (900, 40), (1030, 62), (1110, 88), (1150, 122), (1120, 160)])
    top = [(-20, 116), (140, 98), (320, 112), (520, 92), (700, 108), (880, 94), (1010, 112), (1090, 132)]
    edge = [(1090, 132), (1128, 150), (1136, 178), (1104, 204), (1040, 214)]
    sand = curve(top + edge[1:])
    lip = [(1040, 214), (930, 236), (840, 224), (720, 250), (610, 236), (480, 262), (360, 250), (250, 278), (120, 268), (-20, 290)]
    under = curve(lip)
    wall = curve([(1104, 176), (1086, 214), (1042, 240), (1004, 268), (994, 300), (1036, 313), (1098, 315), (1138, 326), (1142, 350),
                  (1110, 377), (1056, 399), (1018, 430), (1000, 472), (990, 516), (986, 544), (1026, 558), (1078, 560), (1106, 574), (1104, 600),
                  (1066, 627), (1006, 650), (962, 682), (940, 716), (934, 738), (972, 750), (1018, 753), (1042, 768), (1036, 794), (992, 822), (936, 854), (896, 900), (874, 970)])
    # Boulders in the wall: a dark copy a little lower, the stone on top of it.
    stones = [[(40, 350), (190, 312), (350, 330), (400, 400), (310, 464), (130, 470), (40, 420)], [(440, 330), (590, 300), (706, 330), (716, 410), (610, 456), (480, 444)],
              [(170, 540), (350, 506), (470, 556), (446, 640), (290, 684), (150, 636)], [(520, 510), (690, 496), (770, 550), (742, 640), (600, 676), (506, 612)],
              [(-40, 520), (90, 516), (130, 600), (90, 700), (-40, 720)], [(300, 730), (470, 694), (620, 736), (600, 820), (420, 850), (290, 800)],
              [(690, 700), (826, 676), (890, 740), (846, 826), (716, 834)], [(806, 536), (912, 520), (950, 580), (916, 648), (826, 650)], [(890, 286), (964, 280), (976, 344), (952, 392), (890, 372)]]
    boulders = "".join(f'<path class="cleft" d="{curve([(x + 5, y + 11) for x, y in c], True)}"/><path class="stone" d="{curve(c, True)}"/>' for c in stones)

    def shelf(x0, x1, y):
        """A shelf inside the wall: the top catches the light, underneath it is dark."""
        w = x1 - x0
        return (f'<path class="cleft" d="{curve([(x0, y + 8), (x0 + w * .5, y + 16), (x1, y + 10), (x1 - w * .16, y + 40), (x0 + w * .45, y + 56), (x0 + w * .12, y + 36)], True)}"/>'
                f'<path class="shelf" d="{curve([(x0, y), (x0 + w * .3, y - 8), (x0 + w * .7, y - 8), (x1, y + 2), (x1 - w * .2, y + 15), (x0 + w * .3, y + 17)], True)}"/>')

    shelves = shelf(196, 356, 520) + shelf(548, 726, 700)
    # The three shelves that stand out into the open water: (light top, dark underside).
    noses = [([(994, 297), (1036, 311), (1098, 313), (1139, 326), (1108, 338), (1050, 336), (1004, 322)], [(1143, 346), (1110, 378), (1056, 400), (1018, 431), (1000, 474), (970, 470), (984, 420), (1030, 378), (1092, 354)]),
             ([(986, 541), (1026, 556), (1078, 558), (1107, 574), (1080, 584), (1030, 580), (990, 567)], [(1107, 596), (1066, 628), (1006, 651), (962, 683), (940, 718), (910, 712), (930, 668), (984, 634), (1050, 608)]),
             ([(934, 735), (972, 748), (1018, 751), (1043, 767), (1014, 778), (972, 773), (938, 759)], [(1040, 790), (992, 823), (936, 855), (896, 902), (866, 896), (900, 848), (960, 814)])]
    for light, dark in noses:
        shelves += f'<path class="cleft" d="{curve(dark, True)}"/><path class="shelf" d="{curve(light, True)}"/>'
    cave = [(764, 430), (776, 394), (816, 374), (866, 375), (908, 396), (922, 430), (904, 467), (860, 486), (806, 482), (772, 462)]
    hole = (f'<path class="stone" d="{curve([(843 + (x - 843) * 1.2, 432 + (y - 430) * 1.24) for x, y in cave], True)}"/><path class="hole" d="{curve(cave, True)}"/>'
            f'<path class="hole" d="{curve([(836 + (x - 843) * .8, 424 + (y - 430) * .74) for x, y in cave], True)}"/>')
    cracks = "M604 372q22 16 14 44M250 392q34 10 40 40M330 590q-8 28-40 34M640 560q26 18 20 48M70 590q18 20 10 48M464 768q20 14 18 34"
    return (f'<svg class="ledge" viewBox="0 0 1440 960" preserveAspectRatio="xMinYMin slice" aria-hidden="true">'
            f'<defs><linearGradient id="wall" gradientUnits="userSpaceOnUse" x1="0" y1="210" x2="0" y2="845"><stop offset="0" stop-color="var(--wall-1)"/><stop offset=".42" stop-color="var(--wall-2)"/><stop offset=".72" stop-color="var(--wall-3)" stop-opacity=".72"/><stop offset="1" stop-color="var(--wall-3)" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="sandfall" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="var(--sand)"/><stop offset="1" stop-color="var(--sand-deep)"/></linearGradient>'
            f'<linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="0" y1="260" x2="0" y2="835"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="in-wall"><path d="{wall}H-20V200Z"/></clipPath><mask id="deeper" maskUnits="userSpaceOnUse" x="-40" y="180" width="1500" height="700"><path fill="url(#fade)" d="M-40 180H1460V880H-40Z"/></mask></defs>'
            f'<path fill="var(--sand-far)" d="{back}H-20Z"/>'
            f'<path fill="url(#wall)" d="{wall}H-20V200Z"/>'
            f'<g clip-path="url(#in-wall)"><g mask="url(#deeper)">{boulders}{shelves}<path class="crack" d="{cracks}"/>{hole}'
            f'<path class="cleft" d="{curve([(x, y + 26) for x, y in lip])}V180H1100Z"/></g></g>'
            f'<path fill="url(#sandfall)" d="{sand}L1040 214{under[under.index("C"):]}Z"/><path class="sandlight" d="{sand}"/>'
            f'{ripples(1060, 124, 196, 4, 12)}{grains(1060, 118, 230, 9, 34)}</svg>')


def shore():
    """The sand under the text pages: it starts like the lagoon's and runs out into the colour of the page."""
    far = curve([(-20, 62), (170, 34), (360, 54), (560, 26), (760, 48), (960, 24), (1160, 46), (1330, 30), (1460, 52)])
    near = curve([(-20, 92), (150, 74), (340, 92), (540, 70), (740, 90), (930, 68), (1130, 88), (1310, 72), (1460, 92)])
    return (f'<svg viewBox="0 0 1440 190" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="shore" x1="0" y1="0" x2="0" y2="1"><stop offset=".1" stop-color="var(--sand)"/><stop offset=".94" stop-color="var(--sand50)"/></linearGradient></defs>'
            f'<path fill="var(--sand-far)" d="{far}V192H-20Z"/><path fill="url(#shore)" d="{near}V192H-20Z"/><path class="sandlight" d="{near}"/>{ripples(1440, 98, 132, 12, 12)}{grains(1440, 96, 146, 6, 30)}</svg>')


def seabed():
    """The very bottom: dark hills, silt, and room for the wreck."""
    far = curve([(-20, 120), (120, 60), (260, 96), (420, 30), (560, 84), (760, 50), (930, 92), (1100, 24), (1260, 76), (1460, 40)])
    mid = curve([(-20, 150), (180, 116), (360, 146), (560, 110), (780, 142), (980, 112), (1190, 146), (1460, 108)])
    near = curve([(-20, 196), (220, 172), (470, 198), (720, 174), (980, 200), (1220, 178), (1460, 196)])
    return (f'<svg class="seabed" viewBox="0 0 1440 320" preserveAspectRatio="xMidYMin slice" aria-hidden="true">'
            f'<path fill="var(--bed-3)" d="{far}V330H-20Z"/><path fill="var(--bed-2)" d="{mid}V330H-20Z"/><path fill="var(--bed-1)" d="{near}V330H-20Z"/>'
            f'{grains(1440, 206, 312, 3, 40)}</svg>')


def sandbar(cls, seed):
    """A small bank of sand for the scenes inside a feature."""
    r = random.Random(seed)
    back = curve([(-10, 40)] + [(x, 30 + r.uniform(-9, 9)) for x in range(70, 620, 90)] + [(650, 34)])
    front = curve([(-10, 58)] + [(x, 54 + r.uniform(-7, 7)) for x in range(80, 620, 110)] + [(650, 56)])
    return (f'<svg class="bank {cls}" viewBox="0 0 640 150" preserveAspectRatio="none" aria-hidden="true"><path fill="var(--bank-2)" d="{back}V160H-10Z"/><path fill="var(--bank-1)" d="{front}V160H-10Z"/></svg>')


def rocks_side(cls, seed, tone="rock"):
    """Rock at the edge of the screen, going down with the reader."""
    r = random.Random(seed)
    def side(depth, wobble):
        return curve([(0, 0), (depth * .12, 90), (depth * .4, 190)] + [(depth + r.uniform(-wobble, wobble), y) for y in range(300, 960, 90)] + [(depth * .4, 1060), (depth * .12, 1160), (0, 1240)])
    return (f'<svg class="side {cls}" viewBox="0 0 220 1240" preserveAspectRatio="none" aria-hidden="true"><path fill="var(--{tone}-3)" d="{side(150, 46)}Z"/><path fill="var(--{tone}-2)" d="{side(96, 36)}Z"/><path fill="var(--{tone}-1)" d="{side(46, 24)}Z"/></svg>')
