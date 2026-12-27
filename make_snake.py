"""Draws a full game of Snake on top of the GitHub contribution graph.

Every run plays a new game (seeded by the date), so the profile gets a different one each day.
Run: GITHUB_TOKEN=... python3 make_snake.py <github user> <output folder>
     python3 make_snake.py --fake 40 <output folder>     (offline, 40 made-up active days)
"""
import datetime, json, os, random, sys, urllib.request
from collections import deque
from make_art import FONT, raccoon_head

COLS, ROWS, CELL = 53, 11, 16          # the graph is 7 rows; 2 spare rows above and below
GRAPH_TOP = 2
OX, OY = 16, 34                        # board position inside the image
W, H = COLS*CELL + 2*OX, OY + ROWS*CELL + 14
STEP, FAST = .105, .06                 # seconds per cell, normal and after coffee
PLAY = 62                              # seconds of play before the snake gets reckless
MAX_LEN = 26

THEMES = {
 "dark": dict(bg="#120c16", dots=["#1f1824", "#5c1628", "#a01f38", "#ff5a6e", "#ffc145"], line="#4b4362",
              snake="#6cc04a", stripe="#469a35", text="#fff3dc", dim="#9a93ad", hot="#ff5a6e", gold="#ffc145", rim="#08050a"),
 "light": dict(bg="#faf6fb", dots=["#ece6ee", "#ffb3b3", "#ff5a6e", "#e0243c", "#8f1b30"], line="#9a93ad",
               snake="#469a35", stripe="#2f7424", text="#1c121c", dim="#6b6280", hot="#e0243c", gold="#b36b00", rim="#08050a"),
}

GLYPHS = dict(FONT)
GLYPHS.update({c: r.split() for c, r in {
 "0":"01110 10001 10011 10101 11001 10001 01110", "1":"010 110 010 010 010 010 111",
 "2":"01110 10001 00001 00110 01000 10000 11111", "3":"11110 00001 00001 01110 00001 00001 11110",
 "4":"00010 00110 01010 10010 11111 00010 00010", "5":"11111 10000 11110 00001 00001 10001 01110",
 "6":"01110 10000 10000 11110 10001 10001 01110", "7":"11111 00001 00010 00100 01000 01000 01000",
 "8":"01110 10001 10001 01110 10001 10001 01110", "9":"01110 10001 10001 01111 00001 00001 01110",
 "+":"000 000 010 111 010 000 000", "!":"1 1 1 1 1 0 1", "?":"01110 10001 00001 00110 00100 00000 00100",
 "Q":"01110 10001 10001 10001 10101 10010 01101", "Z":"11111 00001 00010 00100 01000 10000 11111",
 "'":"1 1 0 0 0 0 0", ",":"00 00 00 00 00 01 10", ":":"0 0 1 0 1 0 0"}.items()})

INK = {"k":"#08050a", "r":"#e0243c", "R":"#8f1b30", "o":"#ff7a66", "y":"#ffc145", "Y":"#ffdf9e", "w":"#fff3dc",
       "b":"#a8674f", "B":"#6b3a2e", "g":"#6cc04a", "p":"#b79cf0", "P":"#7d5fc7", "s":"#cbb8ff"}
SPRITES = {
 "bug":    ["s..s..s..s", ".s..ss..s.", "...PPPP...", "ssPkPPkPss", "..pppppp..", "sspPppPpss", "..pppppp..", ".spPppPps.", "s..pppp..s", ".........."],
 "coffee": ["..s..s....", "...s..s...", "..s..s....", "wwwwwwww..", "wBBBBBBwww", "wwwwwwww.w", "wwwwwwwwww", "wwwwwwww..", ".wwwwww...", ".........."],
 "pizza":  ["bbbbbbbbbb", "bYYYYYYYYb", ".yyrryyyy.", ".yyrryyry.", "..yyyyyy..", "..yryyyy..", "...yyrr...", "...yyyy...", "....yy....", "....y....."],
 "star":   ["....yy....", "....yy....", "...yyyy...", "yyyyyyyyyy", ".yykyykyy.", "..ykyyky..", "..yyyyyy..", ".yyyyyyyy.", ".yyy..yyy.", ".y......y."],
 "skull":  ["..wwwwww..", ".wwwwwwww.", "wwwwwwwwww", "wkkwwwwkkw", "wkkkwwkkkw", "wwwwkkwwww", ".wwwwwwww.", "..wkwwkw..", "..wkwwkw..", ".........."],
}
#        points, change in length, words shown when eaten
SNACK = {
 "bug":    (10, 1, ["FIXED", "NOT A BUG", "WORKS ON MY PC", "CAN'T REPRODUCE", "WONTFIX", "2 NEW BUGS"]),
 "coffee": (20, 1, ["CAFFEINE!", "NO SLEEP", "2 A.M. MODE"]),
 "pizza":  (30, 3, ["LUNCH", "STILL WARM", "FLOOR PIZZA"]),
 "star":   (50, 2, ["LGTM!", "TESTS PASS?!", "NO REVIEW"]),
 "skull":  (0, -5, ["DEADLINE", "SCOPE CREEP", "JUST A QUICK CALL"]),
}
WALL = ["MERGE CONFLICT", "SEGFAULT", "GIT PUSH --FORCE", "DEPLOYED ON FRIDAY", "404 SNAKE NOT FOUND"]
SELF = ["STACK OVERFLOW", "CIRCULAR DEPENDENCY", "INFINITE LOOP"]
YOINK = ["YOINK", "MINE NOW", "THANKS BRO"]
DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]


# ---------------------------------------------------------------- contributions

def fetch(user, token):
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      weeks{contributionDays{weekday contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": user}}).encode(),
        {"Authorization": "bearer " + token, "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if data.get("errors"): raise SystemExit(f"GitHub API error: {data['errors']}")
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"][-COLS:]
    level = dict(NONE=0, FIRST_QUARTILE=1, SECOND_QUARTILE=2, THIRD_QUARTILE=3, FOURTH_QUARTILE=4)
    return {(x, d["weekday"]+GRAPH_TOP): level[d["contributionLevel"]]
            for x, w in enumerate(weeks) for d in w["contributionDays"]}

def fake(n):
    r = random.Random(n)
    days = {(x, y+GRAPH_TOP): 0 for x in range(COLS) for y in range(7) if x < COLS-1 or y < 3}
    for c in r.sample(sorted(days), n): days[c] = r.randint(1, 4)
    return days


# ---------------------------------------------------------------- the game

class Stuck(Exception): pass

def play(days, seed):
    """Plays one game and returns everything the drawing needs. Raises Stuck if the snake traps itself early."""
    rnd = random.Random(seed)
    path = [(x, 5) for x in range(-40, 4)]      # every cell the head has been in; the last one is now
    start = len(path)-1
    clock, length, lengths = [0.0], 4, [4]
    left = {c: v for c, v in days.items() if v}
    goals = set(rnd.sample(sorted(left), min(10, len(left))))
    snacks, eaten, pops, score, scores = {}, {}, [], 0, [(0.0, 0)]
    done, boosts, stars, raids, blocked, raid_end = [], [], [], [], set(), 0
    fast_until = 0
    bag = []
    raid_at = [PLAY*.3, PLAY*.7]

    def body(): return path[-length:]
    def spawn():
        nonlocal bag
        if not bag:
            bag = ["bug"]*4 + ["coffee"]*2 + ["pizza"]*2 + ["star", "skull"]
            rnd.shuffle(bag)
        free = [(x, y) for x in range(1, COLS-1) for y in range(1, ROWS-1)
                if (x, y) not in body() and (x, y) not in left and (x, y) not in blocked
                and all(abs(x-a)+abs(y-b) > 5 for a, b in snacks)]
        snacks[rnd.choice(free)] = (bag.pop(), clock[-1])
    def route(goal):
        """Shortest way to goal that never meets the body, given that the tail keeps moving."""
        b = body(); gone = {c: i+1 for i, c in enumerate(b)}      # step at which each body cell is free again
        ds = DIRS[:]; rnd.shuffle(ds)      # one order for the whole search keeps the route mostly straight
        seen, todo = {path[-1]: None}, deque([(path[-1], 0)])
        while todo:
            c, n = todo.popleft()
            if c == goal:
                out = []
                while seen[c]: out.append(c); c = seen[c]
                return out[::-1]
            for dx, dy in ds:
                d = (c[0]+dx, c[1]+dy)
                if d in seen or not (0 <= d[0] < COLS and 0 <= d[1] < ROWS) or d in blocked: continue
                if gone.get(d, 0) > n: continue
                seen[d] = c; todo.append((d, n+1))
        return None

    for _ in range(4): spawn()
    grow = 0
    def advance(c):
        nonlocal length, grow, score, fast_until
        path.append(c)
        clock.append(clock[-1] + (FAST if clock[-1] < fast_until else STEP))
        if grow > 0 and length < MAX_LEN: length += 1; grow -= 1
        now = clock[-1]
        if c in left:
            eaten[c] = now; score += 5*left.pop(c); goals.discard(c); grow += 1; scores.append((now, score))
            if not pops or now-pops[-1][0] > 1.5: pops.append((now, c, "+COMMIT", "gold"))
        if c in snacks:
            kind, born = snacks.pop(c)
            pts, dl, words = SNACK[kind]
            done.append((kind, c, born, now)); score += pts; scores.append((now, score))
            if dl < 0: length = max(4, length+dl); grow = 0
            else: grow += dl
            if kind == "coffee": fast_until = now+3; boosts.append((now, now+3))
            if kind == "star": stars.append((now, now+4))
            pops.append((now, c, rnd.choice(words), "hot" if kind == "skull" else "text"))
            spawn()
        lengths.append(length)

    target = None
    while clock[-1] < PLAY:
        now = clock[-1]
        if blocked and now >= raid_end: blocked.clear()
        if raid_at and now >= raid_at[0] and not blocked:
            hx, hy = path[-1]
            for c in sorted(snacks, key=lambda c: -abs(c[0]-hx)):
                x, y = c
                zone = {(i, j) for i in range(x-1, x+4) for j in range(y-1, ROWS)}
                if y < 5 or x > COLS-6 or abs(x-hx) < 14 or zone & set(body()): continue
                kind, born = snacks.pop(c); reach = 1.6
                done.append((kind, c, born, now+reach)); raids.append((now, reach, c, kind))
                pops.append((now+reach, c, rnd.choice(YOINK), "hot"))
                blocked |= zone; raid_end = now+2*reach+.6; raid_at.pop(0); target = None
                spawn()
                break
        if target not in snacks and target not in left: target = None
        if target is None:
            hx, hy = path[-1]
            options = list(snacks) + sorted(goals)
            options = [c for c in options if c not in blocked]
            options.sort(key=lambda c: abs(c[0]-hx)+abs(c[1]-hy)+rnd.uniform(0, 14))
            target = next((c for c in options if route(c)), None)
        r = route(target) if target else None
        if r is None:
            hx, hy = path[-1]; target = None
            free = [(hx+a, hy+b) for a, b in DIRS]
            free = [c for c in free if 0 <= c[0] < COLS and 0 <= c[1] < ROWS and c not in body()[1:] and c not in blocked]
            if not free: raise Stuck
            advance(rnd.choice(free))
        else: advance(r[0])

    # out of patience: straight on until something hard gets in the way
    dx, dy = path[-1][0]-path[-2][0], path[-1][1]-path[-2][1]
    while True:
        c = (path[-1][0]+dx, path[-1][1]+dy)
        if not (0 <= c[0] < COLS and 0 <= c[1] < ROWS): words = rnd.choice(WALL); break
        if c in body()[1:]: words = rnd.choice(SELF); break
        if c in blocked and clock[-1] < raid_end: raise Stuck
        advance(c)
    if len(raids) < 2: raise Stuck
    end = clock[-1]
    for c, (kind, born) in snacks.items(): done.append((kind, c, born, None))
    return dict(path=path, start=start, clock=clock, lengths=lengths, eaten=eaten, snacks=done, pops=pops, scores=scores,
                boosts=boosts, stars=stars, raids=raids, end=end, words=words, score=score)


# ---------------------------------------------------------------- the drawing

LEAD, TAIL = 1.4, 5.0          # "ready?" before the game, game over screen after it

def pixels(rows):
    """A sprite as SVG paths, with a dark outline so it reads on both themes."""
    w = len(rows[0])+2
    rows = ["."*w] + [f".{r}." for r in rows] + ["."*w]
    solid = lambda x, y: 0 <= y < len(rows) and 0 <= x < w and rows[y][x] != "."
    rows = ["".join("k" if ch == "." and any(solid(x+a, y+b) for a, b in DIRS) else ch for x, ch in enumerate(r)) for y, r in enumerate(rows)]
    by = {}
    for y, r in enumerate(rows):
        x = 0
        while x < len(r):
            n = x
            while n < len(r) and r[n] == r[x]: n += 1
            if r[x] != ".": by.setdefault(r[x], []).append(f"M{x} {y}h{n-x}v1h{x-n}z")
            x = n
    return "".join(f'<path fill="{INK[c]}" d="{"".join(d)}"/>' for c, d in by.items())

def text(t, x, y, k, color, anchor="start"):
    w = (sum(len(GLYPHS[c][0])+1 for c in t)-1)*k
    if anchor == "middle": x -= w/2
    if anchor == "end": x -= w
    x = min(max(x, 14), W-14-w) if anchor == "middle" else x
    d, cx = [], 0
    for ch in t:
        for j, r in enumerate(GLYPHS[ch]):
            i = 0
            while i < len(r):
                n = i
                while n < len(r) and r[n] == "1": n += 1
                if n > i: d.append(f"M{cx+i} {j}h{n-i}v1h{i-n}z")
                i = max(n, i+1)
        cx += len(GLYPHS[ch][0])+1
    return f'<path fill="{color}" transform="translate({x:g} {y:g}) scale({k:g})" d="{"".join(d)}"/>'

def draw(days, game, th):
    total = LEAD+game["end"]+TAIL
    css, out = [], []
    pct = lambda t: f"{min(max((t+LEAD)/total*100, 0), 100):.3f}".rstrip("0").rstrip(".")+"%"
    at = lambda c: (OX+c[0]*CELL, OY+c[1]*CELL)
    names = iter(range(10**6))

    def show(inner, a, b, base=0, extra=""):
        """Visible only between times a and b (None = from the first or to the last frame)."""
        n = f"v{next(names)}"
        first = 1 if a is None else 0
        k = f"0%{{opacity:{first}}}"
        if a is not None: k += f"{pct(a)}{{opacity:1}}"
        if b is not None: k += f"{pct(b)},to{{opacity:0}}"
        else: k += "to{opacity:1}"
        css.append(f"@keyframes {n}{{{k}}}")
        return f'<g class="v" style="opacity:{base};animation-name:{n}"{extra}>{inner}</g>'

    # board and contribution graph
    out.append(f'<rect x="{OX-5}" y="{OY-5}" width="{COLS*CELL+8}" height="{ROWS*CELL+8}" rx="4" fill="{th["bg"]}" stroke="{th["line"]}" stroke-width="2"/>')
    cell = lambda c, f: f'<rect x="{at(c)[0]+1}" y="{at(c)[1]+1}" width="12" height="12" rx="2" fill="{f}"/>'
    out += [cell(c, th["dots"][0]) for c in sorted(days)]
    for c, v in sorted(days.items()):
        if v: out.append(show(cell(c, th["dots"][v]), None, game["eaten"][c], 1) if c in game["eaten"] else cell(c, th["dots"][v]))

    # snacks
    for kind, c, a, b in game["snacks"]:
        x, y = at(c)
        pic = f'<g transform="translate({x-2} {y-2}) scale(1.5)"><g class="bob">{pixels(SPRITES[kind])}</g></g>'
        out.append(show(pic, a if a > 0 else None, b, int(a == 0)))

    # snake: every segment follows the head's path, k cells behind
    path, start, clock, lengths = game["path"], game["start"], game["clock"], game["lengths"]
    steps, longest, segs = len(clock), max(lengths), []
    for k in range(longest):
        spot = lambda s: path[start+s-k]
        keys, last = [(-LEAD, spot(0))], None
        for s in range(steps-1):
            seen = lengths[min(s+1, steps-1)] > k or lengths[s] > k
            p, q, dt = spot(s), spot(s+1), clock[s+1]-clock[s]
            v = (q[0]-p[0], q[1]-p[1], round(dt, 3)) if seen else None
            if v != last: keys.append((clock[s], p))
            last = v
        keys.append((game["end"], spot(steps-1)))
        css.append(f"@keyframes s{k}{{" + "".join(f"{pct(t)}{{transform:translate({c[0]*CELL}px,{c[1]*CELL}px)}}" for t, c in keys)
                   + f"to{{transform:translate({keys[-1][1][0]*CELL}px,{keys[-1][1][1]*CELL}px)}}}}")
        on, marks = lengths[0] > k, []
        for s in range(1, steps):
            if (lengths[s] > k) != on: on = not on; marks.append((clock[s], int(on)))
        if on: marks.append((game["end"]+1.1+(longest-k)*.05, 0))       # falls apart from the tail
        css.append(f"@keyframes o{k}{{0%{{opacity:{int(lengths[0] > k)}}}" + "".join(f"{pct(t)}{{opacity:{o}}}" for t, o in marks)
                   + f"to{{opacity:{marks[-1][1]}}}}}")
        if k == 0:
            turns, ang = [(-LEAD, 0)], 0
            for s in range(1, steps):
                p, q = path[start+s-1], path[start+s]
                want = DIRS.index((q[0]-p[0], q[1]-p[1]))*90
                if (want-ang) % 360: ang += (want-ang+180) % 360-180; turns.append((clock[s-1], ang))
            css.append("@keyframes turn{" + "".join(f"{pct(t)}{{transform:rotate({a}deg)}}" for t, a in turns) + f"to{{transform:rotate({ang}deg)}}}}")
            dead = "".join(f'<path d="M4 {y-2}l4 4m0-4l-4 4" stroke="{th["rim"]}" stroke-width="1.5"/>' for y in (-4, 4))
            eyes = "".join(f'<rect x="2" y="{y-2.5}" width="5" height="5" rx="1" fill="#fff"/><rect x="4.5" y="{y-1.5}" width="2.5" height="3" fill="#08050a"/>' for y in (-4, 4))
            shape = (f'<g transform="translate(7 7)"><g class="turn"><path class="lick" d="M8 0h5m0 0l3-2m-3 2l3 2" stroke="{th["hot"]}" stroke-width="1.5" fill="none"/>'
                     f'<rect x="-8" y="-8" width="17" height="16" rx="5"/>{show(eyes, None, game["end"], 1)}{show(dead, game["end"], None)}</g></g>')
        else:
            m = 0 if k < longest*.7 else min(3, (k-longest*.7)*.5)
            shape = f'<rect x="{m:.1f}" y="{m:.1f}" width="{14-2*m:.1f}" height="{14-2*m:.1f}" rx="4"/>'
            if k % 3 == 0: shape += f'<rect x="4" y="4" width="6" height="6" rx="2" fill="{th["stripe"]}"/>'
        segs.append(f'<g class="s" style="animation-name:s{k};transform:translate({spot(0)[0]*CELL}px,{spot(0)[1]*CELL}px)">'
                    f'<g class="v" style="opacity:{int(lengths[0] > k)};animation-name:o{k}">{shape}</g></g>')
    tint = [(-LEAD, th["snake"])]
    glow = []
    for a, b in game["stars"]: glow += [(a+i*.2, ["#ff5a6e", "#ffc145", "#6cc04a", "#5ab8ff", "#b79cf0"][i % 5]) for i in range(int((b-a)/.2))] + [(b, th["snake"])]
    for a, b in game["boosts"]:
        if not any(x < b and a < y for x, y in game["stars"]): glow += [(a, "#ff7a66"), (b, th["snake"])]
    tint += sorted(glow)
    css.append("@keyframes tint{" + "".join(f"{pct(t)}{{fill:{c}}}" for t, c in tint) + f"to{{fill:{th['snake']}}}}}")
    out.append(f'<g class="tint" fill="{th["snake"]}" transform="translate({OX} {OY})">' + "".join(reversed(segs)) + "</g>")

    # the raccoon: a head pops up from below and one very long arm takes the food
    head = raccoon_head(0, 0).svg('shape-rendering="crispEdges"')
    raids = ""
    for i, (t, reach, c, kind) in enumerate(game["raids"]):
        x, y = at(c); floor = OY+ROWS*CELL+4; far = floor-y+4
        css.append(f"@keyframes h{i}{{0%,{pct(t)}{{transform:translateY(40px)}}{pct(t+.4)},{pct(t+2*reach)}{{transform:none}}{pct(t+2*reach+.4)},to{{transform:translateY(40px)}}}}")
        css.append(f"@keyframes a{i}{{0%,{pct(t+.4)}{{transform:translateY({far}px)}}{pct(t+reach)}{{transform:none}}{pct(t+reach+.2)}{{transform:none}}{pct(t+2*reach)},to{{transform:translateY({far}px)}}}}")
        loot = show(f'<g transform="translate({x-2} {y-8}) scale(1.5)">{pixels(SPRITES[kind])}</g>', t+reach, t+2*reach+.4)
        arm = (f'<rect x="{x+2}" y="{y+8}" width="10" height="{far+20}" fill="#9a93ad" stroke="#08050a"/>'
               + f'<path d="M{x} {y+4}h3v4h2v-5h4v5h2v-4h3v10h-14z" fill="#4b4362" stroke="#08050a"/>')
        raids += (f'<g class="r" style="animation-name:a{i};transform:translateY({far}px)">{loot}{arm}</g>'
                  f'<g class="r" style="animation-name:h{i};transform:translateY(40px)"><g transform="translate({x+38} {floor-13})">{head}</g></g>')
    out.append(f'<clipPath id="board"><rect x="{OX-4}" y="{OY-4}" width="{COLS*CELL+6}" height="{ROWS*CELL+6}"/></clipPath><g clip-path="url(#board)">{raids}</g>')

    # words that float up when something is eaten
    for t, c, words, color in sorted(game["pops"], key=lambda p: p[0]):
        x, y = at(c); n = f"p{next(names)}"; y = y-16 if c[1] > 1 else y+20
        label = text(words, x+7, y, 1.5, th[color], "middle")
        css.append(f"@keyframes {n}{{0%,{pct(t)}{{opacity:0;transform:none}}{pct(t+.05)}{{opacity:1}}{pct(t+.9)}{{opacity:1}}{pct(t+1.3)},to{{opacity:0;transform:translateY(-10px)}}}}")
        halo = label.replace(f'fill="{th[color]}"', f'fill="none" stroke="{th["bg"]}" stroke-width="2.5" stroke-linejoin="round"')
        out.append(f'<g class="r" style="opacity:0;animation-name:{n}">{halo}{label}</g>')

    # score line, ready and game over
    out.append(text("SCORE", OX-4, 8, 2, th["dim"]))
    sc = game["scores"]
    for i, (t, v) in enumerate(sc):
        nxt = sc[i+1][0] if i+1 < len(sc) else None
        if nxt == t: continue
        out.append(show(text(f"{v:04d}", OX+68, 8, 2, th["text"]), t if i else None, nxt, int(i == 0)))
    out.append(text("HI 9999 RACCOON", W-OX+4, 8, 2, th["dim"], "end"))
    out.append(show(f'<rect x="{W/2-90}" y="{OY+56}" width="180" height="56" rx="4" fill="{th["bg"]}" stroke="{th["snake"]}" stroke-width="3"/>'+text("READY?", W/2, OY+70, 4, th["text"], "middle"), None, 0))
    box = lambda w: f'<rect x="{W/2-w/2}" y="{OY+44}" width="{w}" height="86" rx="4" fill="{th["bg"]}" stroke="{th["hot"]}" stroke-width="3"/>'
    over = box(560)+text(game["words"], W/2, OY+58, 4, th["hot"], "middle")+f'<g class="flash">{text("GAME OVER. BLAME THE INTERN", W/2, OY+102, 2, th["text"], "middle")}</g>'
    out.append(show(over, game["end"]+1.2, None))

    style = (f".v,.s,.r,.tint,.turn{{animation:{total:.2f}s linear infinite}}.v{{animation-timing-function:step-end}}"
             ".tint{animation-name:tint;animation-timing-function:step-end}.turn{animation-name:turn;animation-timing-function:step-end}"
             ".bob{animation:bob .8s steps(1) infinite}@keyframes bob{50%{transform:translateY(-1px)}}"
             ".lick{animation:lick 1.7s steps(1) infinite}@keyframes lick{0%{opacity:0}80%{opacity:1}}"
             ".flash{animation:flash 1s steps(1) infinite}@keyframes flash{70%{opacity:0}}"
             "@media (prefers-reduced-motion:reduce){*{animation:none!important}}" + "".join(css))
    title = "A snake playing its way across my GitHub contribution graph while a raccoon steals its food"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}">'
            f'<title>{title}</title><style>{style}</style>{"".join(out)}</svg>\n')


def main():
    if sys.argv[1] == "--fake": days, folder = fake(int(sys.argv[2])), sys.argv[3]
    else: days, folder = fetch(sys.argv[1], os.environ["GITHUB_TOKEN"]), sys.argv[2]
    day = os.environ.get("SNAKE_SEED") or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    for attempt in range(200):
        try: game = play(days, f"{day}/{attempt}"); break
        except Stuck: continue
    else: raise SystemExit("no playable game found")
    os.makedirs(folder, exist_ok=True)
    for name, th in THEMES.items():
        with open(os.path.join(folder, f"snake-{name}.svg"), "w") as f: f.write(draw(days, game, th))
    print(f"seed {day}/{attempt}: {game['end']:.0f}s, score {game['score']}, longest {max(game['lengths'])}, "
          f"{len(game['eaten'])} contributions and {len(game['snacks'])} snacks, ending: {game['words']}")

if __name__ == "__main__": main()
