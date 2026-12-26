"""Eight Arms, One Ramen Pot — scene drawing.

A focused octopus chef (hachimaki headband, apron) works a steaming ramen
counter. All eight arms are individually readable and each holds a different
tool: strainer, ladle, serving bowl, scallion sprinkle, pot lid, chopsticks
with egg, serving bowl, seasoning bottle. No text anywhere.
"""
import math

from canvas import Canvas, arc_pts, bezier

# palette
INK = (74, 32, 38)
CORAL = (240, 112, 84)
CORAL_LT = (255, 152, 112)
CORAL_DK = (205, 76, 66)
CREAM = (255, 240, 214)
WHITE = (255, 252, 244)
RED = (196, 44, 44)
INDIGO = (43, 62, 110)
INDIGO_DK = (32, 46, 86)
WOOD = (146, 88, 52)
WOOD_DK = (104, 58, 36)
WOOD_LT = (186, 122, 72)
BROTH = (246, 178, 84)
BROTH_DK = (222, 138, 54)
NOODLE = (255, 224, 150)
STEEL = (92, 98, 110)
STEEL_DK = (58, 62, 74)
GREEN = (84, 168, 84)
GREEN_DK = (46, 112, 62)
GOLD = (255, 196, 92)


def steam(cv, cx, cy, scale=1.0, alpha=0.55):
    for dx, ph in ((-20, 0.0), (14, 1.9)):
        pts = []
        for i in range(25):
            t = i / 24
            pts.append((cx + dx * scale + math.sin(ph + t * 3.1) * 9 * scale,
                        cy - t * 92 * scale))
        cv.thick_path(pts, 15 * scale, 5 * scale, WHITE, alpha=alpha * 0.22)
        cv.thick_path(pts, 7 * scale, 2.5 * scale, WHITE, alpha=alpha * 0.45)


def bowl(cv, cx, cy, s=1.0, toppings=True, variant=0):
    """Ramen bowl centred at rim centre (cx, cy), s = scale (rim rx=118s)."""
    # shadow + foot
    cv.ellipse(cx, cy + 92 * s, 96 * s, 16 * s, (40, 20, 18), alpha=0.35)
    cv.polygon([(cx - 42 * s, cy + 66 * s), (cx + 42 * s, cy + 66 * s),
                (cx + 34 * s, cy + 88 * s), (cx - 34 * s, cy + 88 * s)], INDIGO_DK)
    # body: layered half-ellipses clipped by rim line via polygon-ish stack
    body_col = (INDIGO, (38, 92, 96), INDIGO, (128, 52, 56))[variant % 4]
    body_dk = (INDIGO_DK, (28, 68, 72), INDIGO_DK, (96, 38, 44))[variant % 4]
    for i in range(28, -1, -1):
        t = i / 28
        ry = 74 * s * math.sin(math.acos(min(1.0, t))) if t < 1 else 0
        col = body_col if i % 7 else CREAM
        cv.ellipse(cx, cy + 74 * s * t, (118 - 46 * t * t) * s, max(3, ry * 0.34),
                   col)
    cv.ellipse(cx, cy + 30 * s, 84 * s, 40 * s, body_col)
    cv.ellipse(cx, cy + 44 * s, 62 * s, 26 * s, body_dk, alpha=0.55)
    # red band + dots on body
    cv.ring(cx, cy + 6 * s, 112 * s, 30 * s, 7 * s, RED, a0=18, a1=162)
    for dx in (-64, -32, 0, 32, 64):
        cv.circle(cx + dx * s, cy + 52 * s, 6 * s, CREAM, alpha=0.9)
    # rim + broth
    cv.ellipse(cx, cy, 120 * s, 36 * s, WHITE)
    cv.ellipse(cx, cy, 110 * s, 31 * s, BROTH)
    cv.ellipse(cx - 34 * s, cy - 8 * s, 52 * s, 15 * s, GOLD, alpha=0.65)
    if not toppings:
        return
    # noodle waves
    for row, yy in enumerate((-12, 2, 14)):
        pts = [(cx + (-88 + i * 11) * s,
                cy + (yy + math.sin(i * 1.5 + row * 2.0) * 6) * s)
               for i in range(17)]
        cv.thick_path(pts, 8 * s, 8 * s, NOODLE)
        cv.thick_path([(x, y - 2.4 * s) for x, y in pts], 3 * s, 3 * s,
                      (255, 240, 190))
    # chashu slices (count varies by variant so bowls are not clones)
    for dx, dy in ((-58, 8), (-30, 16), (-2, 20))[:2 + (variant % 2)]:
        cv.ellipse(cx + dx * s, cy + dy * s, 27 * s, 13 * s, (196, 120, 86))
        cv.ellipse(cx + dx * s, cy + dy * s, 17 * s, 8 * s, (226, 162, 118))
        cv.ellipse(cx + dx * s, cy + dy * s, 8 * s, 4 * s, (244, 206, 168))
    flip = -1 if variant % 2 else 1
    # egg half
    cv.ellipse(cx + flip * 58 * s, cy - 8 * s, 30 * s, 19 * s, WHITE)
    cv.ellipse(cx + flip * 58 * s, cy - 8 * s, 16 * s, 11 * s, (250, 166, 44))
    cv.ellipse(cx + flip * 53 * s, cy - 12 * s, 6 * s, 4 * s, (255, 206, 110))
    # narutomaki
    nx, ny = cx + flip * 18 * s, cy - 16 * s
    cv.circle(nx, ny, 17 * s, WHITE)
    cv.ring(nx, ny, 11 * s, 11 * s, 5 * s, (244, 130, 160), a0=-40, a1=300)
    cv.circle(nx, ny, 4.5 * s, (244, 130, 160))
    # nori
    cv.polygon([(cx - flip * 96 * s, cy - 6 * s), (cx - flip * 62 * s, cy - 34 * s),
                (cx - flip * 40 * s, cy - 8 * s), (cx - flip * 74 * s, cy + 12 * s)],
               (34, 66, 52))
    # scallions
    for dx, dy in ((-8, 10), (22, 12), (44, 8), (-40, -2), (78, 6), (2, -4)):
        dx += (variant - 1) * 7
        cv.circle(cx + dx * s, cy + dy * s, 6 * s, GREEN)
        cv.circle(cx + dx * s, cy + dy * s, 3 * s, (196, 240, 170))


def pot(cv, cx, cy, s=1.0, lid_off=True):
    cv.ellipse(cx, cy + 118 * s, 108 * s, 15 * s, (30, 16, 14), alpha=0.4)
    # flames
    for dx in (-62, -30, 0, 30, 62):
        cv.polygon([(cx + (dx - 13) * s, cy + 112 * s),
                    (cx + dx * s, cy + 76 * s),
                    (cx + (dx + 13) * s, cy + 112 * s)], (240, 120, 44))
        cv.polygon([(cx + (dx - 6) * s, cy + 110 * s),
                    (cx + dx * s, cy + 90 * s),
                    (cx + (dx + 6) * s, cy + 110 * s)], GOLD)
    cv.rounded_rect(cx - 104 * s, cy, 208 * s, 104 * s, 26 * s, STEEL)
    cv.rounded_rect(cx - 104 * s, cy + 52 * s, 208 * s, 52 * s, 24 * s, STEEL_DK,
                    alpha=0.75)
    cv.rect(cx - 88 * s, cy + 14 * s, 26 * s, 78 * s, (168, 178, 194), alpha=0.55)
    cv.ring(cx - 112 * s, cy + 34 * s, 20 * s, 26 * s, 10 * s, STEEL_DK,
            a0=90, a1=270)
    cv.ring(cx + 112 * s, cy + 34 * s, 20 * s, 26 * s, 10 * s, STEEL_DK,
            a0=-90, a1=90)
    for dx in (-70, -35, 0, 35, 70):
        cv.circle(cx + dx * s, cy + 88 * s, 5 * s, (190, 198, 212))
    cv.ellipse(cx, cy, 108 * s, 30 * s, STEEL_DK)
    cv.ellipse(cx, cy - 2 * s, 98 * s, 25 * s, BROTH_DK)
    cv.ellipse(cx, cy - 3 * s, 88 * s, 21 * s, BROTH)
    for dx, dy, r in ((-46, -4, 12), (8, 2, 15), (52, -6, 10), (-12, -10, 8)):
        cv.ellipse(cx + dx * s, cy + dy * s, r * s, r * 0.42 * s, GOLD,
                   alpha=0.8)
    # bubbles
    for dx, dy in ((-64, 4), (30, -12), (70, 4), (-24, 8)):
        cv.circle(cx + dx * s, cy + dy * s, 5 * s, CREAM, alpha=0.85)


def steamer(cv, cx, cy):
    """Bamboo steamer stack with buns, same footprint as the pot."""
    cv.ellipse(cx, cy + 118, 108, 15, (30, 16, 14), alpha=0.4)
    for i, yy in enumerate((cy + 62, cy + 26, cy - 8)):
        cv.rounded_rect(cx - 100, yy, 200, 42, 14, (216, 172, 112))
        cv.rect(cx - 100, yy + 30, 200, 8, (176, 128, 74))
        for dx in range(-84, 92, 24):
            cv.rect(cx + dx, yy + 6, 5, 26, (190, 144, 88), alpha=0.8)
    cv.ellipse(cx, cy - 8, 102, 24, (232, 192, 132))
    for dx in (-56, -18, 22, 58):  # plump buns on top
        cv.ellipse(cx + dx, cy - 18, 27, 19, WHITE)
        cv.ellipse(cx + dx - 7, cy - 26, 12, 8, (255, 244, 224))
        cv.circle(cx + dx, cy - 34, 5, (240, 220, 196))


def lantern(cv, cx, cy, s=1.0, color=(232, 84, 52)):
    cv.glow(cx, cy, 120 * s, (255, 170, 80), strength=0.5)
    cv.rect(cx - 3 * s, cy - 118 * s, 6 * s, 44 * s, INK)
    cv.rounded_rect(cx - 26 * s, cy - 78 * s, 52 * s, 14 * s, 5 * s, INK)
    cv.ellipse(cx, cy, 58 * s, 72 * s, color)
    cv.ellipse(cx - 16 * s, cy - 14 * s, 30 * s, 48 * s, (255, 150, 90),
               alpha=0.55)
    for dx in (-38, -19, 0, 19, 38):
        pts = arc_pts(cx + dx * s * 0.4, cy, abs(dx) * s + 6, 70 * s, -80, 80)
        if dx < 0:
            pts = arc_pts(cx, cy, abs(dx) * s + 8, 70 * s, 100, 260)
        cv.thick_path(pts, 3.4 * s, 3.4 * s, (160, 44, 40), alpha=0.65)
    cv.ellipse(cx, cy, 15 * s, 22 * s, (255, 214, 150), alpha=0.85)
    cv.rounded_rect(cx - 26 * s, cy + 64 * s, 52 * s, 14 * s, 5 * s, INK)
    for dx in (-12, 0, 12):
        cv.thick_path([(cx + dx * s, cy + 78 * s), (cx + dx * 1.5 * s, cy + 116 * s)],
                      4 * s, 2 * s, GOLD)


def jar(cv, cx, cy, w, h, color, lid=(120, 70, 44)):
    cv.rounded_rect(cx - w / 2, cy - h, w, h, 9, color)
    cv.rect(cx - w / 2 + 6, cy - h + 8, 9, h - 20, WHITE, alpha=0.35)
    cv.rounded_rect(cx - w / 2 - 3, cy - h - 12, w + 6, 14, 5, lid)
    cv.rounded_rect(cx - w * 0.3, cy - h * 0.62, w * 0.6, h * 0.34, 4, CREAM,
                    alpha=0.9)
    cv.rect(cx - w * 0.18, cy - h * 0.52, w * 0.36, 4, RED, alpha=0.8)


def arm(cv, pts, w0=66, w1=34):
    cv.thick_path(pts, w0 + 15, w1 + 13, INK)
    cv.thick_path(pts, w0, w1, CORAL)
    # top highlight, offset up-left
    hi = [(x - 9, y - 11) for x, y in pts]
    cv.thick_path(hi, w0 * 0.42, w1 * 0.4, CORAL_LT, alpha=0.75)
    # suckers along the underside near the tip half
    n = len(pts)
    for i in range(n // 2, n - 2, 5):
        x, y = pts[i]
        t = i / n
        r = (w0 + (w1 - w0) * t) * 0.16
        cv.circle(x + 8, y + 13, r * 0.8, (255, 205, 182), alpha=0.9)
        cv.circle(x + 8, y + 13, r * 0.36, CORAL_DK, alpha=0.55)


def tip(cv, x, y, r=20):
    cv.circle(x, y, r + 6, INK)
    cv.circle(x, y, r, CORAL)
    cv.circle(x - r * 0.35, y - r * 0.4, r * 0.42, CORAL_LT, alpha=0.8)


def draw():
    cv = Canvas()
    # ---------- background ----------
    cv.vgradient((58, 34, 40), (122, 66, 44))
    cv.glow(512, 430, 520, (255, 176, 96), strength=0.55)
    # wall planks
    for x in range(64, 1024, 128):
        cv.rect(x, 0, 4, 800, (0, 0, 0), alpha=0.14)
    # noren curtain across the top, indigo panels with cream motif
    for i, x0 in enumerate((196, 404, 612)):
        cv.rect(x0, 0, 216, 138, INDIGO if i != 1 else INDIGO_DK)
        cv.rect(x0, 126, 216, 12, RED)
        cv.circle(x0 + 108, 48, 16, GOLD, alpha=0.95)
        for rr in (74, 54, 34):
            cv.ring(x0 + 108, 140, rr, rr * 0.5, 6, CREAM, a0=180, a1=360,
                    alpha=0.8)
    cv.rect(0, 0, 196, 138, (74, 44, 46))
    cv.rect(828, 0, 196, 138, (74, 44, 46))
    # shelves with jars, both sides
    for side, xs in ((0, (52, 118, 184)), (1, (840, 906, 972))):
        cv.rect(xs[0] - 42, 268, 196, 14, WOOD_DK)
        cv.rect(xs[0] - 42, 268, 196, 5, WOOD_LT)
        cols = [(214, 132, 66), (120, 160, 110), (196, 84, 70)]
        for j, x in enumerate(xs):
            jar(cv, x, 268, 46, 62 + (j % 2) * 22, cols[(j + side) % 3])
        cv.rect(xs[0] - 42, 402, 196, 14, WOOD_DK)
        for j, x in enumerate(xs):
            if j == 1:  # stacked bowls
                for k in range(3):
                    cv.ellipse(x, 392 - k * 17, 34 - k * 3, 12, CREAM)
                    cv.ellipse(x, 388 - k * 17, 34 - k * 3, 9, INDIGO)
            else:
                jar(cv, x, 402, 42, 54, cols[(j + 1 + side) % 3])
    # string lights
    pts = [(60 + i * 22, 168 + math.sin(i / 41 * math.pi) * 46) for i in range(42)]
    cv.thick_path(pts, 3, 3, INK, alpha=0.8)
    for i in range(0, 42, 3):
        x, y = pts[i]
        cv.glow(x, y + 12, 34, (255, 190, 100), strength=0.55)
        cv.circle(x, y + 12, 9, GOLD)
        cv.circle(x - 3, y + 9, 3.5, WHITE)
    lantern(cv, 104, 150, 0.92)
    lantern(cv, 924, 138, 0.78, color=(240, 140, 52))
    # chili string hanging left of the noren (breaks the mirror symmetry)
    cv.thick_path([(258, 150), (252, 300)], 3.5, 3.5, GREEN_DK)
    for i in range(6):
        cy = 176 + i * 24
        cx = 256 - i * 2 + (10 if i % 2 else -10)
        cv.polygon([(cx - 8, cy), (cx + 8, cy), (cx + (14 if i % 2 else -14),
                    cy + 30)], RED)
        cv.circle(cx, cy, 7, GREEN)

    # ---------- stove counter behind ----------
    cv.rect(0, 742, 1024, 70, WOOD_DK)
    cv.rect(0, 742, 1024, 10, WOOD_LT)
    pot(cv, 178, 648, 1.0)          # the one ramen pot
    steamer(cv, 852, 648)           # bamboo steamer stack, not a second pot
    steam(cv, 178, 612, 1.15)
    steam(cv, 852, 612, 1.15)

    # ---------- the eight arms (behind head, tools drawn later) ----------
    arms = [
        bezier((392, 512), (300, 442), (246, 404), (228, 356)),   # 1 strainer up
        bezier((372, 578), (292, 566), (262, 556), (252, 552)),   # 2 ladle handle
        bezier((386, 648), (292, 696), (214, 724), (182, 750)),   # 3 bowl left
        bezier((420, 700), (346, 756), (356, 790), (392, 796)),   # 4 sprinkle
        bezier((632, 512), (724, 430), (776, 396), (792, 338)),   # 5 lid up
        bezier((652, 578), (760, 566), (838, 552), (884, 528)),   # 6 chopsticks
        bezier((638, 648), (732, 696), (810, 724), (842, 750)),   # 7 bowl right
        bezier((604, 700), (678, 756), (686, 790), (664, 812)),   # 8 seasoning
    ]
    for pts in arms:
        arm(cv, pts)

    # ---------- body + apron ----------
    cv.polygon([(392, 560), (632, 560), (676, 820), (348, 820)], CORAL)
    cv.polygon([(392, 560), (632, 560), (676, 820), (348, 820)], CORAL_DK,
               alpha=0.0)
    # apron
    cv.polygon([(424, 566), (600, 566), (640, 820), (384, 820)], CREAM)
    cv.polygon([(452, 620), (572, 620), (596, 820), (428, 820)], INDIGO)
    cv.rect(478, 712, 68, 54, INDIGO_DK)
    cv.rect(478, 712, 68, 10, RED)
    cv.circle(512, 690, 17, CREAM)
    cv.ring(512, 690, 11, 11, 4.5, INDIGO)
    # neckerchief
    cv.polygon([(452, 548), (572, 548), (512, 626)], RED)
    cv.circle(512, 562, 17, (168, 34, 38))
    cv.circle(506, 556, 6, (232, 96, 92))

    # ---------- head ----------
    cv.ellipse(512, 392, 196, 182, INK)                 # outline
    cv.ellipse(512, 392, 186, 172, CORAL)
    cv.ellipse(452, 318, 118, 92, CORAL_LT, alpha=0.65)
    cv.ellipse(512, 516, 150, 62, CORAL_DK, alpha=0.45)
    for x, y, r in ((382, 356, 15), (414, 300, 11), (636, 330, 13),
                    (660, 402, 10), (368, 430, 9)):
        cv.circle(x, y, r, CORAL_DK, alpha=0.5)
    # cheeks / blush
    cv.ellipse(402, 452, 40, 24, (255, 120, 110), alpha=0.65)
    cv.ellipse(622, 452, 40, 24, (255, 120, 110), alpha=0.65)
    # eyes: focused, pupils down toward the bowls
    for ex in (446, 578):
        cv.ellipse(ex, 410, 37, 44, INK)
        cv.ellipse(ex, 410, 33, 40, WHITE)
        cv.circle(ex - 6, 424, 17, (38, 26, 34))
        cv.circle(ex - 12, 416, 6, WHITE)
        cv.circle(ex + 4, 434, 3.5, WHITE, alpha=0.9)
        cv.ring(ex, 402, 34, 38, 9, INK, a0=200, a1=340)
    # focused brows, gently angled down toward centre (busy, not angry)
    cv.thick_path([(410, 346), (448, 350), (482, 352)], 10, 9, INK)
    cv.thick_path([(614, 346), (576, 350), (542, 352)], 10, 9, INK)
    # calm focused smile, smaller mouth
    cv.ellipse(512, 486, 37, 22, INK)
    cv.ellipse(512, 483, 32, 18, (128, 40, 44))
    cv.rect(492, 468, 40, 8, WHITE)
    cv.ellipse(512, 496, 23, 10, (244, 130, 140))
    # sweat / effort drops
    for x, y in ((330, 330), (694, 330), (352, 268)):
        cv.polygon([(x, y - 18), (x - 10, y + 8), (x + 10, y + 8)],
                   (150, 214, 240))
        cv.circle(x, y + 8, 10, (150, 214, 240))

    # ---------- headband (hachimaki) ----------
    band = bezier((336, 322), (420, 238), (604, 238), (688, 322), n=48)
    cv.thick_path(band, 74, 74, INK)
    cv.thick_path(band, 60, 60, WHITE)
    cv.thick_path([(x, y - 14) for x, y in band], 16, 16, (255, 255, 255),
                  alpha=0.9)
    cv.circle(512, 272, 31, RED)
    cv.circle(512, 272, 31, RED)
    cv.ellipse(500, 260, 11, 8, (240, 120, 110), alpha=0.8)
    # knot + fluttering tails on the right
    # plain cloth knot: two overlapping white lobes, no target motif
    cv.ellipse(676, 306, 20, 15, INK)
    cv.ellipse(676, 306, 16, 11, WHITE)
    cv.ellipse(690, 330, 19, 14, INK)
    cv.ellipse(690, 330, 15, 10, WHITE)
    cv.thick_path([(664, 318), (696, 320)], 7, 7, RED)

    # ---------- counter front + foreground bowls ----------
    cv.polygon([(0, 812), (1024, 812), (1024, 1024), (0, 1024)], WOOD)
    cv.rect(0, 812, 1024, 16, WOOD_LT)
    for x in range(0, 1024, 146):
        cv.rect(x, 828, 5, 196, WOOD_DK, alpha=0.65)
    cv.rect(0, 960, 1024, 64, WOOD_DK, alpha=0.55)
    # arms 4 + 8 ride in FRONT of the counter so all eight stay countable
    arm(cv, arms[3], w0=52, w1=32)
    arm(cv, arms[7], w0=52, w1=32)
    cv.glow(512, 900, 430, (255, 186, 104), strength=0.4)
    # serving shelf the foreground bowls actually rest on
    cv.rect(24, 974, 976, 18, WOOD_LT)
    cv.rect(24, 992, 976, 10, WOOD_DK)
    for i, (bx, bs, by) in enumerate(((168, 0.9, 894), (400, 0.95, 888),
                                      (624, 0.92, 892), (856, 0.88, 896))):
        bowl(cv, bx, by, bs, variant=i)
        steam(cv, bx, by - 40, 0.6, alpha=0.38)

    # ---------- tools at the eight arm tips ----------
    # 1 strainer lifting a noodle bundle (tip 228,356 grips the handle)
    cv.thick_path([(240, 344), (200, 408)], 17, 13, (168, 108, 62))
    cv.ellipse(182, 428, 62, 30, STEEL_DK)
    cv.ellipse(182, 420, 58, 26, STEEL)
    for dx in (-40, -20, 0, 20, 40):
        cv.thick_path([(182 + dx, 402), (182 + dx * 0.8, 442)], 3.5, 3.5,
                      STEEL_DK, alpha=0.8)
    for i in range(9):  # dangling noodles from strainer toward pot
        x = 140 + i * 11
        pts = [(x + math.sin(k * 1.7 + i) * 6, 392 + k * 26) for k in range(8)]
        cv.thick_path(pts, 6.5, 5, NOODLE)
    cv.ellipse(182, 388, 56, 24, NOODLE)
    cv.ellipse(164, 380, 34, 15, (255, 240, 190))
    # handle redrawn OVER the noodles so the grip reads clearly
    cv.thick_path([(238, 346), (206, 402)], 16, 12, (168, 108, 62))
    cv.thick_path([(238, 346), (206, 402)], 6, 5, (205, 150, 96))
    tip(cv, 228, 356, 19)
    # arm-tip curl wrapping over the handle = visible grip
    cv.circle(240, 366, 11, INK)
    cv.circle(240, 366, 8, CORAL)
    cv.circle(218, 348, 10, INK)
    cv.circle(218, 348, 7, CORAL_LT)

    # 2 ladle raised from the pot, broth streaming back (tip 252,552)
    cv.thick_path([(262, 540), (222, 606)], 17, 13, (168, 108, 62))
    cv.thick_path([(262, 540), (222, 606)], 6, 5, (205, 150, 96))
    for dx in (-10, 0, 10):  # clear golden broth stream back into the pot
        cv.thick_path([(214 + dx, 620), (212 + dx, 656)], 6, 4, BROTH)
        cv.circle(212 + dx, 660, 5, GOLD)
    cv.ellipse(216, 610, 34, 22, STEEL_DK)
    cv.ellipse(216, 605, 30, 18, STEEL)
    cv.ellipse(216, 603, 23, 13, BROTH)
    cv.ellipse(208, 599, 9, 5, GOLD)
    tip(cv, 252, 552, 18)
    cv.circle(264, 562, 11, INK)   # grip curl over the ladle handle
    cv.circle(264, 562, 8, CORAL)
    cv.circle(242, 542, 10, INK)
    cv.circle(242, 542, 7, CORAL_LT)

    # 3 serving bowl left (tip 252,762)
    bowl(cv, 252, 736, 0.72, variant=1)
    steam(cv, 252, 706, 0.55, alpha=0.42)
    tip(cv, 182, 750, 17)

    # 4 scallion sprinkle over front bowl 2 (tip 392,796)
    for i, (dx, dy) in enumerate(((-16, 26), (0, 38), (16, 32), (26, 50),
                                  (-8, 58), (10, 64), (22, 74), (0, 82))):
        cv.circle(392 + dx, 796 + dy, 6.5, GREEN)
        cv.circle(392 + dx, 796 + dy, 3, (196, 240, 170))
    tip(cv, 392, 796, 17)

    # 5 pot lid lifted high right (tip 792,338) + steam burst
    cv.ellipse(806, 392, 88, 30, (176, 128, 74))
    cv.ellipse(806, 380, 80, 34, (216, 172, 112))
    cv.ellipse(806, 366, 52, 24, (232, 192, 132))
    for dx in range(-64, 72, 22):
        cv.thick_path([(806 + dx, 362), (806 + dx * 1.15, 398)], 4, 4,
                      (190, 144, 88), alpha=0.85)
    cv.ellipse(780, 358, 30, 12, (246, 220, 172), alpha=0.85)
    cv.circle(806, 350, 15, WOOD_DK)
    cv.circle(801, 345, 5, WOOD_LT)
    for dx in (-52, 0, 52):
        cv.circle(806 + dx, 412, 6, (170, 220, 245), alpha=0.9)
    steam(cv, 852, 600, 1.15, alpha=0.42)
    tip(cv, 792, 338, 19)

    # 6 chopsticks holding an egg half (tip 884,528)
    cv.thick_path([(884, 528), (802, 466)], 10, 5, (74, 42, 28))
    cv.thick_path([(894, 546), (810, 492)], 10, 5, (74, 42, 28))
    cv.ellipse(798, 478, 34, 24, WHITE)
    cv.ellipse(798, 478, 18, 13, (250, 166, 44))
    cv.ellipse(791, 472, 7, 5, (255, 206, 110))
    tip(cv, 884, 528, 18)

    # 7 serving bowl right (tip 774,762)
    bowl(cv, 774, 736, 0.72, variant=2)
    steam(cv, 774, 706, 0.55, alpha=0.42)
    tip(cv, 842, 750, 17)

    # 8 seasoning bottle balanced on the arm tip over front bowl 3
    cv.rounded_rect(638, 726, 54, 70, 12, (196, 84, 60))
    cv.rect(648, 736, 12, 50, WHITE, alpha=0.35)
    cv.rounded_rect(651, 704, 28, 26, 6, INK)
    cv.rounded_rect(651, 754, 28, 26, 5, CREAM)
    cv.rect(657, 764, 16, 5, RED, alpha=0.85)
    for dx, dy in ((-40, 84), (-26, 100), (-12, 92), (-24, 116), (-36, 128),
                   (-18, 140), (-28, 154), (-20, 168)):
        cv.circle(664 + dx, 812 + dy - 84, 4.5, (214, 84, 52))
    tip(cv, 664, 812, 17)

    # motion arcs + broth droplets
    for cx, cy, r, a0, a1 in ((228, 356, 66, 150, 235), (792, 338, 70, -55, 30),
                              (884, 528, 58, -70, 10)):
        pts = arc_pts(cx, cy, r, r, a0, a1, n=26)
        for i in range(0, len(pts) - 4, 8):
            cv.thick_path(pts[i:i + 5], 6, 6, CREAM, alpha=0.75)
    for x, y in ((300, 470), (724, 470), (512, 640), (356, 612), (668, 612)):
        cv.circle(x, y, 6, GOLD, alpha=0.9)

    # warm vignette: darken corners, keep centre glowing
    for cx, cy in ((0, 0), (1024, 0), (0, 1024), (1024, 1024)):
        for i in range(10, 0, -1):
            cv.ellipse(cx, cy, 46 * i, 46 * i, (24, 10, 14), alpha=0.028)
    return cv
