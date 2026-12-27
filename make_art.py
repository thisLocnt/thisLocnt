"""Pixel art for the profile README. Run: python3 make_art.py
All characters are original designs. Edit here, never in the generated SVGs."""
import math, os, random
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
BG, NIGHT, PLUM, LINE = "#0e0a10", "#1c121c", "#3d2030", "#08050a"
CREAM, CORAL, GOLD, MINT, LILAC, BLUSH = "#fff3dc", "#ff7a66", "#ffc145", "#7fd8be", "#b79cf0", "#ff9d9d"
PAL = {}

FONT = {c: r.split() for c, r in {
 "A":"01110 10001 10001 11111 10001 10001 10001","B":"11110 10001 10001 11110 10001 10001 11110",
 "C":"01111 10000 10000 10000 10000 10000 01111","D":"11110 10001 10001 10001 10001 10001 11110",
 "E":"11111 10000 10000 11110 10000 10000 11111","F":"11111 10000 10000 11110 10000 10000 10000",
 "G":"01111 10000 10000 10011 10001 10001 01111","H":"10001 10001 10001 11111 10001 10001 10001",
 "I":"111 010 010 010 010 010 111","J":"00111 00010 00010 00010 00010 10010 01100",
 "K":"10001 10010 10100 11000 10100 10010 10001","L":"10000 10000 10000 10000 10000 10000 11111",
 "M":"10001 11011 10101 10101 10001 10001 10001","N":"10001 11001 10101 10011 10001 10001 10001",
 "O":"01110 10001 10001 10001 10001 10001 01110","P":"11110 10001 10001 11110 10000 10000 10000",
 "R":"11110 10001 10001 11110 10100 10010 10001","S":"01111 10000 10000 01110 00001 00001 11110",
 "T":"11111 00100 00100 00100 00100 00100 00100","U":"10001 10001 10001 10001 10001 10001 01110",
 "V":"10001 10001 10001 10001 10001 01010 00100","W":"10001 10001 10001 10101 10101 11011 10001",
 "X":"10001 10001 01010 00100 01010 10001 10001","Y":"10001 10001 01010 00100 00100 00100 00100",
 " ":"000 000 000 000 000 000 000","-":"000 000 000 111 000 000 000",".":"0 0 0 0 0 0 1","/":"001 001 010 010 010 100 100"}.items()}

class Layer:
    def __init__(s): s.p = {}
    def px(s, x, y, c):
        s.p[(int(x), int(y))] = c
        return s
    def rect(s, x, y, w, h, c):
        for j in range(h):
            for i in range(w): s.px(x+i, y+j, c)
        return s
    def sprite(s, x, y, rows):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != ".": s.px(x+i, y+j, PAL[ch])
        return s
    def line(s, x0, y0, x1, y1, c, t=1):
        n = max(abs(x1-x0), abs(y1-y0))
        for k in range(n+1):
            x, y = round(x0+(x1-x0)*k/n), round(y0+(y1-y0)*k/n)
            s.rect(x, y, t, t, c)
        return s
    def text(s, x, y, t, c, k=1):
        for ch in t:
            g = FONT[ch]
            for j, r in enumerate(g):
                for i, b in enumerate(r):
                    if b == "1": s.rect(x+i*k, y+j*k, k, k, c)
            x += (len(g[0])+1)*k
        return s
    def outline(s, c):
        for (x, y) in list(s.p):
            for d in ((1,0),(-1,0),(0,1),(0,-1)):
                s.p.setdefault((x+d[0], y+d[1]), c)
        return s
    def svg(s, attrs=""):
        by = {}
        for y in sorted({k[1] for k in s.p}):
            xs = sorted(x for x, yy in s.p if yy == y); i = 0
            while i < len(xs):
                j = i; c = s.p[(xs[i], y)]
                while j+1 < len(xs) and xs[j+1] == xs[j]+1 and s.p[(xs[j+1], y)] == c: j += 1
                by.setdefault(c, []).append(f"M{xs[i]} {y}h{j-i+1}v1h-{j-i+1}z"); i = j+1
        return f"<g {attrs}>" + "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in by.items()) + "</g>"

def textw(t, k=1): return (sum(len(FONT[c][0])+1 for c in t)-1)*k

CSS = """
.a{animation:f .5s steps(1) infinite}.b{animation:f .5s steps(1) -.25s infinite}
.s1{animation:f .25s steps(1) infinite}.s2{animation:f .25s steps(1) -.125s infinite}
.bob{animation:bob .5s steps(1) infinite}.dip{animation:bob .5s steps(1) -.25s infinite}
.blink{animation:bl 4s steps(1) infinite}.open{animation:op 4s steps(1) infinite}
.sway{animation:sway 1s steps(1) infinite}.sway2{animation:sway 1s steps(1) -.5s infinite}
.beam{animation:beam 4s ease-in-out infinite alternate}
.note{opacity:0;animation:note 3s linear infinite}
.jump{animation:jump .6s steps(1) infinite}.drift{animation:drift 9s ease-in-out infinite alternate}.drift2{animation:drift 7s ease-in-out infinite alternate-reverse}
.ash{animation:ash 6s linear infinite}
@keyframes jump{0%{transform:translateY(0)}50%{transform:translateY(2px)}}
@keyframes drift{from{transform:translateX(-12px)}to{transform:translateX(12px)}}
@keyframes ash{0%{opacity:0;transform:translate(0,-18px)}20%{opacity:1}100%{opacity:0;transform:translate(-8px,24px)}}
.eq rect{transform-box:fill-box;transform-origin:50% 100%;animation:eq .8s steps(5) infinite alternate}
@keyframes f{0%{opacity:1}50%{opacity:0}}
@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(1px)}}
@keyframes bl{0%{opacity:0}94%{opacity:1}98%{opacity:0}}
@keyframes op{0%{opacity:1}94%{opacity:0}98%{opacity:1}}
@keyframes sway{0%{transform:translate(0,0)}25%{transform:translate(0,1px)}50%{transform:translate(1px,0)}75%{transform:translate(1px,1px)}}
@keyframes beam{from{opacity:.08}to{opacity:.2}}
@keyframes note{0%{opacity:0;transform:translate(0,0)}15%{opacity:1}100%{opacity:0;transform:translate(6px,-26px)}}
@keyframes eq{from{transform:scaleY(.2)}to{transform:scaleY(1)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.b,.s2,.blink{opacity:0}.note{opacity:1}}
"""
def wrap(w, h, k, title, inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*k}" height="{h*k}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{title}"><title>{title}</title><style>{CSS}</style>{inner}</svg>\n')


def ell(L, cx, cy, rx, ry, c):
    for y in range(int(cy-ry)-1, int(cy+ry)+2):
        for x in range(int(cx-rx)-1, int(cx+rx)+2):
            if ((x-cx)/(rx+.3))**2 + ((y-cy)/(ry+.3))**2 <= 1: L.px(x, y, c)
    return L
def eye(L, x, y, w=4, h=5, c="#120c20"):
    """Big round eye with two highlights."""
    L.rect(x+1, y, w-2, h, c).rect(x, y+1, w, h-2, c)
    return L.rect(x+1, y+1, 2, 2, "#ffffff").px(x+w-2, y+h-2, "#cbb8ff")
def flat(L, x, y, w=4): return L.rect(x, y+3, w, 1, LINE)
def ol(L): return L.outline(LINE)

def raccoon_head(cx, cy, blink=False):
    G, D, W = "#9a93ad", "#4b4362", CREAM
    L = Layer()
    for s in (-1, 1):                                          # ears
        ell(L, cx+s*11, cy-11, 4, 5, G); ell(L, cx+s*11, cy-11, 2, 3, BLUSH); L.px(cx+s*13, cy-17, G).px(cx+s*14, cy-17, G)
    ell(L, cx, cy, 15, 11, G)
    for s in (-1, 1): ell(L, cx+s*8, cy+3, 7, 6, W)            # cheeks
    ell(L, cx, cy+6, 7, 5, W)
    for s in (-1, 1):
        ell(L, cx+s*8, cy+1, 5, 4, D)                          # mask
        L.rect(cx+s*8-3, cy-5, 7, 1, W)
    L.rect(cx-1, cy-11, 3, 8, D)
    L.rect(cx-13, cy-7, 27, 2, CORAL)                           # headband
    L.rect(cx+14, cy-7, 3, 2, CORAL).rect(cx+16, cy-5, 2, 4, CORAL)
    for s in (-1, 1):
        x = cx+s*7-2+(s > 0)
        flat(L, x, cy-1) if blink else eye(L, x, cy-1)
        L.rect(cx+s*12-1, cy+6, 3, 1, BLUSH)
    L.rect(cx-1, cy+4, 3, 2, LINE).px(cx, cy+6, LINE)
    L.px(cx-2, cy+7, LINE).px(cx+2, cy+7, LINE).rect(cx-1, cy+8, 3, 1, LINE).px(cx, cy+9, CORAL).px(cx-1, cy+9, CORAL).px(cx+1, cy+9, CORAL)
    return ol(L)

def cym(cx, cy, tilt):
    L = Layer()
    for i in range(-8, 9): L.rect(cx+i, cy+round(tilt*i/6), 1, 2, GOLD if i % 5 else "#fff0b8")
    return ol(L)

def drums(cx, y):  # y = riser top
    L = Layer()
    for s in (-1, 1): L.rect(cx+s*24, y-24, 1, 24, LILAC).line(cx+s*24, y-4, cx+s*28, y-1, LILAC).line(cx+s*24, y-4, cx+s*20, y-1, LILAC)
    for s in (-1, 1):
        ell(L, cx+s*17, y-6, 6, 5, CORAL); L.rect(cx+s*17-6, y-11, 13, 2, CREAM)       # floor toms
    out = [ol(L).svg()]
    L = Layer(); ell(L, cx, y-9, 10, 9, CORAL); ell(L, cx, y-9, 8, 7, CREAM)
    paw = ["..##.##..", "..##.##..", "#.......#", "##.###.##", "..#####..", "..#####..", "...###..."]
    for j, r in enumerate(paw):
        for i, ch in enumerate(r):
            if ch == "#": L.px(cx-4+i, y-13+j, PLUM)
    out.append(ol(L).svg())
    return "".join(out)

def drum_arm(cx, cy, s, up):
    """One raised or struck arm with its stick."""
    G = "#9a93ad"; L = Layer(); hx, hy = cx+s*(17 if up else 15), cy+(1 if up else 11)
    L.line(cx+s*8, cy+13, hx, hy+2, G, 3)
    L.line(hx+1, hy+1, hx+s*7+1, hy-(8 if up else -1), "#ffdf9e", 1).line(hx+1, hy+2, hx+s*7+1, hy-(7 if up else -2), "#d99a5b", 1)
    L.rect(hx-1, hy, 4, 4, "#4b4362")
    return ol(L)

def guitar(x, y, c, d, flip=1):
    """Round-bodied guitar. (x, y) = body centre; neck goes up towards flip."""
    L = Layer()
    L.line(x, y, x+flip*20, y-13, "#8a5a3c", 2)
    L.rect(x+flip*20-(flip < 0)*3, y-17, 5, 5, c).px(x+flip*21, y-17, GOLD).px(x+flip*22, y-14, GOLD)
    ell(L, x-flip*4, y+2, 7, 6, c); ell(L, x+flip*3, y-1, 5, 5, c); ell(L, x-flip*4, y+3, 4, 3, d)
    ol(L); L.line(x-flip*5, y+3, x+flip*19, y-13, CREAM)
    return L

def platypus(cx, fy, blink=False):
    F, S, B, BD = "#a8674f", "#7f4a3c", "#5d5672", "#474059"
    L = Layer()
    ell(L, cx-15, fy-7, 7, 4, S); ell(L, cx-18, fy-9, 4, 4, S)                     # paddle tail
    for s in (-1, 1): ell(L, cx+s*6, fy-2, 5, 2, BD)
    ell(L, cx, fy-14, 11, 12, F); ell(L, cx, fy-11, 7, 9, "#f0d3ac")
    ell(L, cx, fy-29, 12, 10, F)
    L.rect(cx-11, fy-40, 23, 6, "#7fc152").rect(cx-9, fy-43, 19, 3, "#7fc152").rect(cx-12, fy-36, 25, 3, "#5a9638")  # beanie
    for i in range(-10, 12, 3): L.rect(cx+i, fy-36, 1, 3, "#7fc152")
    ell(L, cx, fy-46, 2, 2, CREAM)
    for s in (-1, 1):
        x = cx+s*6-2+(s > 0)
        flat(L, x, fy-32) if blink else eye(L, x, fy-32)
        L.rect(cx+s*10-1, fy-26, 3, 1, BLUSH)
    for x, y in ((-9,-19),(9,-17),(-8,-13),(9,-11),(-18,-8),(-15,-6)): L.rect(cx+x, fy+y, 2, 1, S)
    for i in range(-9, 10): L.rect(cx+i, fy-20, 1, 3, "#7fc152" if (i//3) % 2 else CREAM)      # scarf
    ell(L, cx, fy-24, 10, 3, B); L.rect(cx-10, fy-23, 21, 1, BD).px(cx-2, fy-26, LINE).px(cx+2, fy-26, LINE)
    return ol(L)

def duck(cx, fy, blink=False):
    """Original round duck: cream white, coral punk tuft, studded collar."""
    W, S, O, OD = CREAM, "#e3d3b8", "#ff9a3c", "#d9701f"
    L = Layer()
    for s in (-1, 1): L.rect(cx+s*7-4, fy-4, 9, 3, O).rect(cx+s*7-5, fy-2, 11, 2, OD)      # feet
    ell(L, cx, fy-14, 14, 11, W); ell(L, cx+1, fy-10, 9, 6, "#fffaf0")                     # round body
    L.rect(cx+12, fy-19, 4, 4, W).rect(cx+14, fy-22, 3, 4, W)                              # tail flick
    ell(L, cx, fy-31, 12, 11, W)
    for i, (x, h) in enumerate(((-4,4),(-1,7),(2,9),(5,6))):                               # tuft, swept to one side
        L.rect(cx+x, fy-41-h, 3, h+1, CORAL).rect(cx+x+1, fy-41-h-1, 2, 2, CORAL)
    for s in (-1, 1):
        x = cx+s*6-2+(s > 0)
        flat(L, x, fy-35) if blink else eye(L, x, fy-35)
        L.rect(cx+s*10-1, fy-28, 3, 1, BLUSH)
    ell(L, cx, fy-27, 7, 2, O); L.rect(cx-5, fy-25, 11, 2, OD).px(cx-2, fy-28, OD).px(cx+2, fy-28, OD)   # bill
    L.rect(cx-9, fy-22, 19, 2, "#43316b")
    for i in range(-8, 9, 4): L.px(cx+i, fy-22, "#ffffff")                                 # studs
    return ol(L)

def lizard(cx, fy, blink=False):
    """Original goofy green lizard: long curly tail, back spikes, googly eyes, tongue out."""
    F, S, B, SP = "#6cc04a", "#469a35", "#dff2a8", "#ffd166"
    L = Layer()
    for i, (x, y, r) in enumerate(((-6,-7,4),(-10,-5,4),(-14,-4,3),(-18,-5,3),(-21,-8,2),(-22,-12,2),(-20,-15,2),(-17,-15,2),(-16,-13,1))):
        ell(L, cx+x, fy+y, r, max(r-1, 1), F)                                              # tail
    for x, y in ((-18,-9),(-14,-8),(-10,-10),(-9,-15),(-9,-20),(-10,-25),(-11,-31),(-9,-36),(-5,-39)):
        L.rect(cx+x, fy+y, 3, 2, SP).px(cx+x+1, fy+y-1, SP)                                # spikes
    for s in (-1, 1): L.rect(cx+s*5-2, fy-7, 5, 6, S).rect(cx+s*5-3, fy-2, 8, 2, S)
    ell(L, cx, fy-14, 8, 10, F); ell(L, cx+1, fy-12, 5, 7, B)
    ell(L, cx+1, fy-30, 11, 9, F); ell(L, cx+5, fy-26, 11, 5, F)                           # long snout
    ell(L, cx+6, fy-24, 8, 3, "#5c1f45"); L.rect(cx+2, fy-26, 2, 2, CREAM).rect(cx+10, fy-26, 2, 2, CREAM)
    L.rect(cx+6, fy-23, 5, 3, "#ff6b8b").rect(cx+9+(1 if blink else 0), fy-20, 4, 5, "#ff6b8b")
    L.px(cx+12, fy-30, S).px(cx+14, fy-30, S)                                              # nostrils
    ell(L, cx-5, fy-37, 5, 5, "#ffffff"); ell(L, cx+5, fy-37, 4, 4, "#ffffff")
    if blink: L.rect(cx-8, fy-37, 7, 1, LINE).rect(cx+2, fy-37, 7, 1, LINE)
    else: L.rect(cx-4, fy-37, 3, 3, LINE).rect(cx+4, fy-39, 2, 2, LINE)
    for x, y in ((-4,-18),(5,-33),(-7,-30)): L.rect(cx+x, fy+y, 2, 1, S)                   # freckles
    return ol(L)

def notes():
    N = Layer()
    for x, y, w in ((2,0,2),(2,1,1),(2,2,1),(0,3,3),(0,4,3)): N.rect(x, y, w, 1, GOLD)
    return N
def group(inner, cls="", x=0, y=0, st=""):
    return f'<g transform="translate({x} {y})"><g class="{cls}" style="{st}">{inner}</g></g>'
def face(fn, *a):
    return fn(*a).svg('class="open"') + fn(*a, True).svg('class="blink"')

def atmosphere(W, H, F):
    """Smoke, falling ash and three rows of crowd in front of the stage."""
    rnd = random.Random(21); o = []
    for n, cls in ((0, "drift"), (1, "drift2")):                # stage smoke
        S = Layer()
        for x in range(-20+n*13, W+20, 26): ell(S, x, F+3+n*2, rnd.randint(12, 18), rnd.randint(3, 6), "#d9cfe0")
        o.append(f'<g opacity=".13">{S.svg(f"class=\'{cls}\'")}</g>')
    for i in range(34):                                         # ash
        x, y = rnd.randrange(W), rnd.randrange(30, F)
        o.append(f'<rect class="ash" style="animation-delay:-{rnd.random()*6:.2f}s" x="{x}" y="{y}" width="1" height="1" fill="{rnd.choice(("#fff3dc", "#ff5a6e", "#9a93ad"))}"/>')
    rows = ((F+16, 13, "#2a1622", "#e0243c", 4), (F+27, 16, "#170c14", "#8f1b30", 5), (F+40, 19, "#07040a", "#4a1220", 6))
    for r, (base, step, fill, rim, hr) in enumerate(rows):
        groups = [Layer(), Layer(), Layer()]
        for i, x in enumerate(range(-4+r*5, W+8, step)):
            G = Layer(); x += rnd.randint(-2, 2); y = base+rnd.randint(-3, 3)
            ell(G, x, y, hr, hr, fill); ell(G, x, y+hr+7, hr+3, 7, fill)
            G.rect(x-hr-3, y+hr+6, 2*hr+7, H, fill)
            hair = rnd.randrange(4)
            if hair == 0:                                       # long fringe
                ell(G, x-1, y+1, hr+1, hr+1, fill); G.rect(x-hr-1, y, 3, hr+6, fill)
            elif hair == 1:                                     # spikes
                for k in range(-hr+1, hr, 3): G.rect(x+k, y-hr-3, 1, 4, fill).rect(x+k, y-hr-1, 2, 2, fill)
            arm = rnd.randrange(5)
            if arm < 3:
                s = -1 if arm == 0 else 1; ax, top = x+s*(hr+3), y-hr-rnd.randint(4, 9)
                G.line(x+s*hr, y+hr+4, ax, top+5, fill, 3)
                if arm < 2:                                     # horns
                    G.rect(ax-1, top+1, 5, 5, fill).rect(ax-1, top-3, 1, 4, fill).rect(ax+3, top-3, 1, 4, fill)
                else:                                           # phone light
                    G.rect(ax, top, 3, 5, "#fff3dc")
            for (px, py), c in list(G.p.items()):               # red backlight on the top edge
                if c == fill and (px, py-1) not in G.p: G.p[(px, py)] = rim
            groups[rnd.randrange(3)].p.update(G.p)
        for k, g in enumerate(groups): o.append(g.svg(f'class="jump" style="animation-delay:-{k*.17+r*.07:.2f}s"'))
    return "".join(o)

def banner():
    random.seed(7); W, H, F = 320, 150, 102
    o = [f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    bg = Layer()                                               # curtain folds
    for x in range(0, W, 16): bg.rect(x, 0, 7, F, "#2b0d17").rect(x+2, 0, 2, F, "#3a111d")
    o.append(bg.svg())
    for x0, a, b, c, d in ((40,10,74,"#e0243c",0),(160,112,208,"#fff3dc",-1.3),(280,226,300,"#e0243c",-2.6),(100,76,150,"#fff3dc",-3),(220,176,246,"#e0243c",-.6)):
        o.append(f'<polygon class="beam" style="animation-delay:{d}s" opacity=".14" fill="{c}" points="{x0-3},0 {x0+3},0 {b},{F} {a},{F}"/>')
    t = "MERGE CONFLICT"; tw = textw(t, 2); tx = (W-tw)//2     # band name on a backdrop
    b = Layer().rect(tx-10, 5, tw+20, 24, PLUM).rect(tx-8, 7, tw+16, 20, NIGHT)
    b.rect(tx-4, 0, 1, 5, LILAC).rect(tx+tw+3, 0, 1, 5, LILAC)
    b.text(tx+1, 11, t, CORAL, 2).text(tx, 10, t, CREAM, 2); o.append(b.svg())
    o.append(Layer().rect(0, F, W, H-F, NIGHT).rect(0, F, W, 2, CORAL).svg())
    for ay in (56, 79):                                        # amps, right side
        A = Layer().rect(279, ay, 32, 22, PLUM).rect(281, ay+2, 28, 18, NIGHT); o.append(ol(A).svg())
        for cl, r in (("a", 6), ("b", 7)):
            C = Layer()
            for cx in (288, 302): ell(C, cx, ay+11, r, r, LILAC); ell(C, cx, ay+11, r-1, r-1, LINE); ell(C, cx, ay+11, 2, 2, LILAC)
            o.append(C.svg(f'class="{cl}"'))
    # raccoon and kit on the riser
    cx, ry = 160, 88
    o.append(ol(Layer().rect(cx-36, ry, 72, 14, PLUM).rect(cx-36, ry, 72, 2, LILAC)).svg())
    B = Layer(); ell(B, cx, ry-20, 10, 11, "#9a93ad"); B.rect(cx-10, ry-26, 21, 10, "#2f2450"); o.append(ol(B).svg())
    for cl, dx in (("a", 0), ("b", 1)):                        # ringed tail, hanging over the riser
        T = Layer()
        for i, (x, y) in enumerate(((40,-6),(43,-5),(45,-2),(46,2),(46,6),(45,10))): ell(T, cx+x+(dx if i > 2 else 0), ry+y, 4 if i < 5 else 3, 3, "#4b4362" if i % 2 else "#9a93ad")
        o.append(ol(T).svg(f'class="{cl}"'))
    o.append(group(face(raccoon_head, cx, ry-36), "bob"))
    o.append(drums(cx, ry))
    for s, c1, c2 in ((-1, "s1", "s2"), (1, "s2", "s1")):
        o.append(cym(cx+s*25, ry-27, .8*s).svg(f'class="{c1}"')); o.append(cym(cx+s*25, ry-26, -.8*s).svg(f'class="{c2}"'))
        o.append(drum_arm(cx, ry-35, s, True).svg(f'class="{c1}"')); o.append(drum_arm(cx, ry-35, s, False).svg(f'class="{c2}"'))
    # platypus, guitar
    px, fy = 97, 110
    o.append(group(face(platypus, px, fy) + guitar(px-2, fy-13, CORAL, "#d9503f").svg()
        + ol(Layer().line(px-10, fy-18, px-6, fy-12, "#a8674f", 3).rect(px-6, fy-13, 4, 4, "#474059")).svg('class="s1"')
        + ol(Layer().line(px-10, fy-18, px-6, fy-9, "#a8674f", 3).rect(px-6, fy-10, 4, 4, "#474059")).svg('class="s2"')
        + ol(Layer().line(px+9, fy-18, px+11, fy-21, "#a8674f", 3).rect(px+11, fy-23, 4, 4, "#474059")).svg(), "sway"))
    # duck, bass
    sx = 240
    o.append(group(face(duck, sx, fy) + guitar(sx+2, fy-13, GOLD, "#d99a2b", -1).svg()
        + ol(Layer().line(sx+9, fy-19, sx+8, fy-13, CREAM, 3).rect(sx+3, fy-13, 4, 4, "#e3d3b8")).svg('class="s2"')
        + ol(Layer().line(sx+9, fy-19, sx+8, fy-11, CREAM, 3).rect(sx+3, fy-10, 4, 4, "#e3d3b8")).svg('class="s1"')
        + ol(Layer().line(sx-10, fy-18, sx-13, fy-20, CREAM, 3).rect(sx-15, fy-23, 4, 4, "#e3d3b8")).svg(), "sway2"))
    # lizard, vocals
    lx = 42
    o.append(group(face(lizard, lx, fy)
        + ol(Layer().rect(lx+17, fy-19, 1, 18, LILAC).rect(lx+13, fy-1, 9, 1, LILAC).line(lx+17, fy-19, lx+13, fy-21, LILAC).rect(lx+10, fy-24, 4, 4, "#5b5470").px(lx+11, fy-24, CREAM)).svg()
        + ol(Layer().line(lx+5, fy-16, lx+15, fy-13, "#6cc04a", 2)).svg()
        + ol(Layer().line(lx-5, fy-16, lx-14, fy-12, "#6cc04a", 2).line(lx-14, fy-12, lx-20, fy-22, "#6cc04a", 2).rect(lx-22, fy-25, 5, 3, "#469a35").rect(lx-22, fy-28, 1, 3, "#469a35").rect(lx-18, fy-28, 1, 3, "#469a35")).svg(), "bob"))
    for x, y, d in ((64, 62, 0), (126, 50, -1), (200, 52, -2), (262, 60, -.5)): o.append(group(notes().svg(), "note", x, y, f"animation-delay:{d}s"))
    o.append(atmosphere(W, H, F))
    return wrap(W, H, 4, "Pixel art animal rock band called Merge Conflict: a raccoon on drums, a goofy green lizard singing, a platypus in a green beanie on guitar and a round duck on bass", "".join(o))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    s = banner(); open(os.path.join(OUT, "banner.svg"), "w").write(s); print(len(s)//1024, "KB")
