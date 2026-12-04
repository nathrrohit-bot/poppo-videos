"""Poppo Ep5 - Birthday Candle (a trick candle keeps relighting; Poppo inflates and blasts it out;
it relights; the Pigeon blows it out with one tiny puff, eats the cake, and gets Poppo's party hat.)"""
import math, sys, random, subprocess, cairo
from rig import *

W, H, FPS = 1080, 1920, 30
DUR = 17.0
G = 1430            # ground y (world)
PX = 330            # poppo x
S = 1.0
TY = G - 250        # table top
CX = 700            # cake centre x
QX = 850            # pigeon spot on table
FROST = (1.0, 0.62, 0.75)
SPONGE = (0.98, 0.86, 0.6)
HATC = (0.35, 0.65, 0.95)


def clamp(v, a=0, b=1): return max(a, min(b, v))
def prog(t, a, b): return clamp((t - a) / (b - a))
def eio(p): return 3 * p * p - 2 * p ** 3
def eout(p): return 1 - (1 - p) ** 3
def ein(p): return p * p
def lerp(a, b, p): return a + (b - a) * p
def back(p):
    k = 1.9; return 1 + (k + 1) * (p - 1) ** 3 + k * (p - 1) ** 2


def sym(c, txt, x, y, size, col=INK):
    if size < 2: return
    c.save(); c.translate(x, y)
    c.select_font_face("DejaVu Sans", 0, 1); c.set_font_size(size)
    e = c.text_extents(txt)
    c.move_to(-e.width / 2 - e.x_bearing, -e.height / 2 - e.y_bearing); c.text_path(txt)
    c.set_source_rgb(1, 1, 1); c.set_line_width(16); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
    c.restore()


def bulb(c, x, y, s):
    if s < 0.05: return
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(8):
        a = k * math.pi / 4
        c.move_to(70 * math.cos(a), 70 * math.sin(a) - 10); c.line_to(95 * math.cos(a), 95 * math.sin(a) - 10)
        stroke(c, 8, (0.98, 0.75, 0.1))
    c.arc(0, -10, 45, 0, 7); fillst(c, (1, 0.9, 0.3), 8)
    c.rectangle(-20, 30, 40, 30); fillst(c, (0.6, 0.6, 0.65), 6)
    c.restore()


def sparkle(c, x, y, s):
    if s < 0.05: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, -40); c.curve_to(5, -5, 5, -5, 40, 0); c.curve_to(5, 5, 5, 5, 0, 40)
    c.curve_to(-5, 5, -5, 5, -40, 0); c.curve_to(-5, -5, -5, -5, 0, -40); c.close_path()
    fillst(c, (1, 0.95, 0.5), 5); c.restore()


def party_hat(c, x, y, s=1.0, rot=0.0):
    """x,y = bottom centre of the hat"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.move_to(-50, 0); c.line_to(50, 0); c.line_to(0, -130); c.close_path(); fillst(c, HATC, 6)
    c.save(); c.move_to(-50, 0); c.line_to(50, 0); c.line_to(0, -130); c.close_path(); c.clip()
    for k in range(4):
        c.move_to(-60, -10 - k * 32); c.line_to(60, -30 - k * 32); stroke(c, 12, (1, 0.85, 0.25))
    c.restore()
    c.move_to(-50, 0); c.line_to(50, 0); c.line_to(0, -130); c.close_path(); stroke(c, 6)
    c.arc(0, -134, 16, 0, 7); fillst(c, (0.95, 0.35, 0.45), 5)
    c.restore()


# ---------------- candle state ----------------
OUTS = [2.55, 3.85, 4.45, 5.05, 7.72, 10.5]
RELIGHTS = [3.1, 4.15, 4.75, 5.35, 9.4, 15.45]


def lit(t):
    ev = sorted([(x, 0) for x in OUTS] + [(x, 1) for x in RELIGHTS])
    s = 1
    for tt, v in ev:
        if t >= tt: s = v
    return s


def last_before(lst, t):
    v = [x for x in lst if x <= t]
    return max(v) if v else -99


def flame(c, x, y, t, s=1.0):
    if s < 0.05: return
    fl = 1 + 0.08 * math.sin(t * 31) + 0.05 * math.sin(t * 17)
    c.save(); c.translate(x, y); c.scale(s, s * fl)
    c.move_to(0, -52); c.curve_to(22, -22, 24, 4, 0, 8); c.curve_to(-24, 4, -22, -22, 0, -52); c.close_path()
    fillst(c, (1, 0.62, 0.15), 5)
    c.move_to(0, -30); c.curve_to(10, -14, 11, 2, 0, 4); c.curve_to(-11, 2, -10, -14, 0, -30); c.close_path()
    c.set_source_rgb(1, 0.95, 0.5); c.fill()
    c.restore()


def smoke(c, x, y, p):
    if p <= 0 or p >= 1: return
    c.save(); c.translate(x, y - p * 90)
    c.move_to(0, 0)
    for j in range(1, 6):
        c.line_to(14 * math.sin(j * 1.4 + p * 6), -j * 16)
    c.set_source_rgba(0.5, 0.5, 0.55, 0.8 * (1 - p)); c.set_line_width(8); c.stroke()
    c.restore()


def cake(c, t, s, candle_lit):
    """returns flame position"""
    # plate
    ell(c, CX, TY - 6, 150, 18); fillst(c, (1, 1, 1), 6)
    base = TY - 12
    if s > 0.02:
        c.save(); c.translate(CX, base); c.scale(s, s)
        # bottom tier
        c.rectangle(-115, -90, 230, 90); fillst(c, SPONGE, 7)
        c.move_to(-118, -92); c.line_to(118, -92); c.line_to(118, -70)
        for i in range(6):
            x0 = 118 - (i + 1) * 236 / 6
            c.curve_to(x0 + 30, -70 + (22 if i % 2 else 10), x0 + 10, -50 + (0 if i % 2 else -14), x0, -70)
        c.close_path(); fillst(c, FROST, 6)
        # top tier
        c.rectangle(-78, -160, 156, 70); fillst(c, SPONGE, 7)
        c.move_to(-80, -162); c.line_to(80, -162); c.line_to(80, -142)
        for i in range(4):
            x0 = 80 - (i + 1) * 160 / 4
            c.curve_to(x0 + 26, -142 + (18 if i % 2 else 6), x0 + 8, -126, x0, -142)
        c.close_path(); fillst(c, FROST, 6)
        # sprinkles
        for k in range(9):
            sx_ = -95 + k * 24; sy_ = -40 + (k % 3) * 12
            c.move_to(sx_, sy_); c.line_to(sx_ + 8, sy_ - 6)
            stroke(c, 5, [(0.3, 0.6, 1), (1, 0.85, 0.2), (0.4, 0.8, 0.4)][k % 3])
        c.restore()
    top = base - 160 * s
    # candle (stays full size)
    c.rectangle(CX - 11, top - 74, 22, 74); fillst(c, (0.75, 0.9, 1.0), 5)
    for k in range(3):
        c.move_to(CX - 11, top - 14 - k * 22); c.line_to(CX + 11, top - 24 - k * 22); stroke(c, 4, (0.9, 0.3, 0.4))
    c.move_to(CX, top - 74); c.line_to(CX, top - 86); stroke(c, 4)
    fpos = (CX, top - 86)
    if candle_lit:
        lr = last_before(RELIGHTS, t)
        pop = back(prog(t, lr, lr + 0.15)) if t - lr < 0.3 else 1
        flame(c, fpos[0], fpos[1], t, pop)
    else:
        smoke(c, fpos[0], fpos[1] - 10, prog(t, last_before(OUTS, t), last_before(OUTS, t) + 0.8))
    return fpos


# ---------------- background ----------------
def background(c, t):
    g = cairo.LinearGradient(0, 100, 0, G)
    g.add_color_stop_rgb(0, 0.45, 0.75, 0.98); g.add_color_stop_rgb(1, 0.85, 0.94, 1.0)
    c.set_source(g); c.rectangle(-100, 0, 1300, G + 10); c.fill()
    for (cx, cy, r) in ((760, 330, 60), (850, 300, 75), (940, 335, 55)):
        c.arc(cx, cy, r, 0, 7); fillst(c, (1, 1, 1), 6)
    # bunting
    c.move_to(60, 720); c.curve_to(300, 820, 700, 820, 1020, 720); stroke(c, 5)
    cols = [(0.95, 0.35, 0.4), (1, 0.8, 0.2), (0.35, 0.65, 0.95), (0.45, 0.8, 0.45)]
    for i in range(10):
        u = (i + 0.5) / 10
        bx = (1 - u) ** 3 * 60 + 3 * (1 - u) ** 2 * u * 300 + 3 * (1 - u) * u * u * 700 + u ** 3 * 1020
        byy = (1 - u) ** 3 * 720 + 3 * (1 - u) ** 2 * u * 820 + 3 * (1 - u) * u * u * 820 + u ** 3 * 720
        sw = 4 * math.sin(t * 3 + i)
        c.move_to(bx - 26, byy); c.line_to(bx + 26, byy); c.line_to(bx + sw, byy + 56); c.close_path()
        fillst(c, cols[i % 4], 5)
    # fence
    for i in range(12):
        fx_ = i * 100 - 40
        c.move_to(fx_, G); c.line_to(fx_, G - 190); c.line_to(fx_ + 35, G - 225); c.line_to(fx_ + 70, G - 190)
        c.line_to(fx_ + 70, G); c.close_path(); fillst(c, (0.98, 0.93, 0.85), 6)
    c.rectangle(-100, G - 150, 1300, 24); fillst(c, (0.98, 0.93, 0.85), 6)
    # grass
    c.rectangle(-100, G, 1300, 700); c.set_source_rgb(0.45, 0.75, 0.35); c.fill()
    c.move_to(-100, G); c.line_to(1300, G); stroke(c, 8)
    for i in range(16):
        gx = (i * 97) % 1200 - 50; gy = G + 40 + (i % 3) * 30 + (180 if i % 2 else 0)
        c.move_to(gx, gy); c.line_to(gx + 6, gy - 22); c.move_to(gx + 12, gy); c.line_to(gx + 12, gy - 26)
        stroke(c, 4, (0.25, 0.5, 0.2))
    # balloons tied to the table
    for k, (bx, by, col) in enumerate(((560, 890, (0.95, 0.35, 0.4)), (620, 830, (1, 0.8, 0.2)))):
        sw = 8 * math.sin(t * 2 + k)
        c.move_to(560, TY); c.curve_to(560, TY - 100, bx + sw, by + 150, bx + sw, by + 70); stroke(c, 3)
        ell(c, bx + sw, by, 52, 64); fillst(c, col, 6)
        c.arc(bx + sw - 18, by - 22, 10, 0, 7); c.set_source_rgba(1, 1, 1, 0.6); c.fill()


def table(c):
    for lx in (560, 900):
        c.rectangle(lx - 12, TY, 24, G - TY); fillst(c, (0.6, 0.4, 0.25), 6)
    c.move_to(520, TY - 10); c.line_to(940, TY - 10); c.line_to(950, TY + 60); c.line_to(510, TY + 60); c.close_path()
    fillst(c, (1, 1, 1), 7)
    c.save(); c.move_to(520, TY - 10); c.line_to(940, TY - 10); c.line_to(950, TY + 60); c.line_to(510, TY + 60); c.close_path(); c.clip()
    for k in range(12):
        c.rectangle(500 + k * 40, TY - 10, 20, 80); c.set_source_rgba(0.95, 0.35, 0.4, 0.8); c.fill()
    c.restore()
    c.move_to(520, TY - 10); c.line_to(940, TY - 10); c.line_to(950, TY + 60); c.line_to(510, TY + 60); c.close_path(); stroke(c, 7)


def wind(c, x0, y0, x1, y1, p, n=3, w=7, spread=40):
    if p <= 0 or p >= 1: return
    for k in range(n):
        off = (k - (n - 1) / 2) * spread
        a = clamp(p * 1.6 - k * 0.15); b = clamp(p * 1.6 - k * 0.15 - 0.45)
        if a <= b: continue
        xa, ya = lerp(x0, x1, b), lerp(y0, y1, b) + off * (b)
        xb, yb = lerp(x0, x1, a), lerp(y0, y1, a) + off * (a)
        c.move_to(xa, ya); c.curve_to((xa + xb) / 2, ya - 14, (xa + xb) / 2, yb + 14, xb, yb)
        stroke(c, w, (0.4, 0.6, 0.9))


def cake_scale(t):
    if t < 11.6: return 1.0
    return clamp(1 - math.floor((t - 11.6) * 5 + 1) / 9)


# ---------------- frame ----------------
def frame(c, t):
    c.translate(540, 1330); c.scale(1.25, 1.25); c.translate(-540, -1180)
    background(c, t)
    fx = []
    px = PX; R = -240
    hands = [(-110, 100), (110, 100)]
    pp = {'mood': 'happy', 'look': (1, -0.3)}
    sx = sy = 1.0; lean = 0; sweat = False
    blows = [2.4, 3.7, 4.3, 4.9]
    blowing = any(b <= t < b + 0.3 for b in blows) or 7.6 <= t < 8.0

    if t < 1.6:
        b = abs(math.sin(t * 7)); R = -240 - b * 8
        clap = abs(math.sin(t * 7))
        hands = [(-30 - 50 * clap, 20), (30 + 50 * clap, 20)]
        if int(t * 2.5) % 2 == 0: fx.append(('sym', '♪', px - 190, 880 - (t * 40 % 30), 70))
    elif t < 2.4:
        p = eio(prog(t, 1.6, 2.3)); sx = 1 + 0.08 * p; sy = 1 + 0.04 * p
        pp = {'mood': 'normal', 'look': (1, -0.6)}
        hands = [(-120, 60), (120, 60)]
    elif t < 2.7:
        pp = {'mood': 'hum', 'look': (1, -0.6)}; lean = 8
    elif t < 3.1:
        pp = {'mood': 'happy', 'look': (1, -0.3)}
        hands = [(-150, -60), (150, -60)]; R = -240 - 10 * math.sin(prog(t, 2.7, 3.1) * math.pi)
    elif t < 3.7:
        pp = {'mood': 'shock', 'look': (1, -0.6)}; sweat = True
        fx.append(('sym', '!', px + 20, 790, 110 * back(prog(t, 3.1, 3.3)), (0.85, 0.15, 0.15)))
    elif t < 5.4:
        pp = {'mood': 'hum' if blowing else 'angry', 'look': (1, -0.6)}; sweat = True
        lean = 8 if blowing else 0
        hands = [(-150, 30), (140, 40)]
        if not blowing and int(t * 6) % 2 == 0: fx.append(('sym', '#@!', px - 30, 800, 62, (0.8, 0.15, 0.15)))
    elif t < 5.95:
        pp = {'mood': 'scheme', 'look': (1, -0.4)}
        fx.append(('bulb', px - 160, 830, back(prog(t, 5.4, 5.6))))
    elif t < 7.6:
        p = eio(prog(t, 5.95, 7.4)); sx = 1 + 0.42 * p; sy = 1 + 0.1 * p
        R = -240 - 20 * p
        pp = {'mood': 'hum', 'look': (1, -0.6)}; sweat = t > 6.8
        hands = [(-120 - 30 * p, 40), (120 + 30 * p, 40)]
        if t > 7.0:
            px += 5 * math.sin(t * 60)
    elif t < 8.0:
        p = prog(t, 7.6, 7.75)
        sx = lerp(1.42, 0.92, p) + 0.08 * prog(t, 7.75, 8.0); sy = lerp(1.1, 0.97, p) + 0.03 * prog(t, 7.75, 8.0)
        pp = {'mood': 'hum', 'look': (1, -0.6)}; lean = 14
        px -= 30 * eout(prog(t, 7.6, 7.8))
        fx.append(('sym', 'WHOOSH!', 560, 780, 88 * back(prog(t, 7.6, 7.75)), (0.2, 0.45, 0.85)))
    elif t < 9.4:
        px -= 30
        b = abs(math.sin((t - 8.0) * 8)); R = -240 - b * 14
        pp = {'mood': 'happy', 'look': (0.6, -0.5)}
        hands = [(-160, -80), (160, -80)]
        fx.append(('sparkle', px - 170, 830, back(prog(t, 8.1, 8.35)) * (1 - prog(t, 9.1, 9.35))))
    elif t < 11.6:
        px -= 30
        pp = {'mood': 'shock', 'look': (1, -0.6)}; sweat = t < 10.4
        hands = [(-150, -40), (150, -40)] if t < 10.4 else [(-110, 100), (110, 100)]
    elif t < 13.4:
        px -= 30
        pp = {'mood': 'sad', 'look': (1, 0)}
    else:
        px -= 30
        pp = {'mood': 'deadpan', 'look': (0, 0)}
        if t > 15.45:
            pp = {'mood': 'shock' if t < 15.9 else 'deadpan', 'look': (1, -0.6)}
            sweat = True
    pp.update({'R': R, 'hands': hands, 'sx': sx, 'sy': sy, 'lean': lean, 'sweat': sweat})
    head = (px, G + (R - 140 - 84) * S * sy)

    # ---------------- PIGEON ----------------
    qq = None; qx, qy = QX, TY - 10; qrot = 0.0; qs = 0.95
    belly = 1.0 + 0.4 * clamp((t - 11.6) / 1.8)
    if 9.6 <= t < 10.2:
        p = eout(prog(t, 9.6, 10.2))
        qx = lerp(1250, QX, p); qy = lerp(380, TY - 10, p)
        qq = {'facing': -1, 'flying': True, 'wings': 'up' if int(t * 14) % 2 else 'mid', 'mood': 'normal'}
    elif 10.2 <= t < 11.6:
        qq = {'facing': -1, 'mood': 'smug'}
        if 10.35 <= t < 10.65:
            qrot = -0.25 * math.sin(prog(t, 10.35, 10.65) * math.pi)
            qq['mood'] = 'normal'
    elif 11.6 <= t < 13.4:
        qx = QX - 30
        pk = max(0, math.sin((t - 11.6) * 5 * 2 * math.pi))
        qrot = -0.5 * pk
        qq = {'facing': -1, 'mood': 'happy', 'belly': belly}
        if pk > 0.9: fx.append(('crumb', CX + 60, TY - 60 - random.random() * 40))
    elif t >= 13.4:
        qx = QX - 30
        bob = 4 * abs(math.sin(t * 4)) if t > 14.1 else 0
        qq = {'facing': -1, 'mood': 'happy' if t < 15.45 else 'smug', 'belly': belly, 'bob': bob}
        if 14.1 < t < 15.4 and int(t * 2.5) % 2 == 0: fx.append(('sym', '♪', qx + 70, 830, 60))

    # ---------------- draw ----------------
    table(c)
    poppo(c, px, G, pp, S)
    # party hat on Poppo / flying / on pigeon
    hat_base = (head[0] + 5, head[1] + 14)
    if t < 7.72:
        party_hat(c, hat_base[0], hat_base[1], 1.0, 0.08 if not blowing else 0.2)
    elif t < 8.5:
        p = prog(t, 7.72, 8.5)
        party_hat(c, lerp(hat_base[0], hat_base[0] - 260, p), lerp(hat_base[1], 300, eout(p)), 1.0, -p * 9)
    s = cake_scale(t)
    fpos = cake(c, t, s, lit(t))
    if qq:
        c.save(); c.translate(qx, qy); c.rotate(qrot); pigeon(c, 0, 0, qq, qs); c.restore()
    # hat lands on the pigeon
    if t >= 13.4 and qq:
        p = prog(t, 13.4, 14.0)
        b = belly
        top = (qx - 32 * qs + 8, qy + (-90 - 72 - 36) * qs - 2 - (qq.get('bob', 0) * qs * 1.5))
        if p < 1:
            party_hat(c, lerp(top[0] - 120, top[0], p), lerp(250, top[1], ein(p)), 0.6, (1 - p) * 4)
        else:
            sq = 1 - 0.2 * math.exp(-(t - 14.0) * 8) * abs(math.cos((t - 14.0) * 20))
            party_hat(c, top[0], top[1], 0.6 * sq if False else 0.6, -0.15)
            if t < 14.5: fx.append(('sym', 'POMF', top[0] + 120, top[1] - 120, 54 * back(prog(t, 14.0, 14.15)), (0.85, 0.3, 0.5)))

    # wind
    mouth = (px + 60, head[1] + 84 + 44)
    for b in blows:
        if b <= t < b + 0.35:
            wind(c, mouth[0] + 40, mouth[1], fpos[0] - 10, fpos[1] - 10, prog(t, b, b + 0.35))
    if 7.6 <= t < 8.1:
        wind(c, mouth[0] + 40, mouth[1] - 20, 980, fpos[1] - 60, prog(t, 7.6, 8.05), n=6, w=11, spread=60)
    if 10.4 <= t < 10.7:
        beak = (qx - (32 + 64) * qs, qy + (-90 - 72) * qs)
        wind(c, beak[0], beak[1], fpos[0] + 10, fpos[1] - 10, prog(t, 10.4, 10.7), n=1, w=5)
        fx.append(('sym', 'pff', beak[0] + 30, beak[1] - 90, 46, (0.4, 0.4, 0.5)))
    # relight pop "!"
    lr = last_before(RELIGHTS, t)
    if 0 <= t - lr < 0.35 and lr > 3:
        sparkle(c, fpos[0] + 50, fpos[1] - 50, 0.7 * back(prog(t, lr, lr + 0.12)) * (1 - prog(t, lr + 0.2, lr + 0.35)))

    for f in fx:
        if f[0] == 'sym': sym(c, f[1], f[2], f[3], f[4], f[5] if len(f) > 5 else INK)
        elif f[0] == 'bulb': bulb(c, f[1], f[2], f[3])
        elif f[0] == 'sparkle': sparkle(c, f[1], f[2], f[3] * 1.4)
        elif f[0] == 'crumb':
            for k in range(4):
                c.arc(f[1] + k * 18 - 20, f[2] - k * 12, 7, 0, 7); fillst(c, SPONGE if k % 2 else FROST, 3)

    c.identity_matrix()
    if t > 16.35:   # end tag
        a = prog(t, 16.35, 16.6)
        c.set_source_rgba(0.08, 0.08, 0.1, a * 0.9); c.paint()
        if a > 0.5:
            sym(c, 'POPPO', W / 2, H / 2 - 120, 170 * back(prog(t, 16.45, 16.75)), (0.93, 0.66, 0.18))


def render(path):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)):
        random.seed(n)
        frame(cairo.Context(surf), n / FPS); surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close(); return proc.wait()


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        from PIL import Image
        ims = []
        for ts in sys.argv[2:]:
            surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); frame(cairo.Context(surf), float(ts))
            surf.write_to_png('_f.png'); ims.append(Image.open('_f.png').resize((360, 640)).copy())
        sheet = Image.new('RGB', (360 * 5, 640 * ((len(ims) + 4) // 5)), 'white')
        for i, im in enumerate(ims): sheet.paste(im, ((i % 5) * 360, (i // 5) * 640))
        sheet.save('sheet.png')
    else:
        sys.exit(render(sys.argv[2]))
