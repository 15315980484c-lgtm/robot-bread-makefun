#!/usr/bin/env python3
"""Tiny earnest robot proudly presenting a hilariously lopsided sourdough loaf.
Stdlib only: hand-rolled RGB canvas + PNG encoder (zlib/struct). No text in image.
"""
import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

def px(x, y, c, a=255):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            buf[i:i+3] = bytes(c)
        else:
            for k in range(3):
                buf[i+k] = (c[k]*a + buf[i+k]*(255-a)) // 255

def rect(x0, y0, x1, y1, c, a=255):
    for y in range(max(0,int(y0)), min(H,int(y1))):
        for x in range(max(0,int(x0)), min(W,int(x1))):
            px(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=255, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + 2
    for y in range(int(cy-R), int(cy+R)+1):
        for x in range(int(cx-R), int(cx+R)+1):
            dx, dy = x-cx, y-cy
            u = dx*cr + dy*sr
            v = -dx*sr + dy*cr
            if (u/rx)**2 + (v/ry)**2 <= 1.0:
                px(x, y, c, a)

def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, a)

def rrect(x0, y0, x1, y1, r, c, a=255):
    rect(x0+r, y0, x1-r, y1, c, a); rect(x0, y0+r, x1, y1-r, c, a)
    for cx, cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]:
        circle(cx, cy, r, c, a)

def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for y in range(max(0,int(min(ys))), min(H,int(max(ys))+1)):
        xs = []
        n = len(pts)
        for i in range(n):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            for x in range(max(0,int(xs[i])), min(W,int(xs[i+1])+1)):
                px(x, y, c, a)

def line(x1, y1, x2, y2, w, c, a=255):
    steps = max(2, int(math.hypot(x2-x1, y2-y1)))
    for i in range(steps+1):
        t = i/steps
        circle(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, c, a)

def arc(cx, cy, r, a0, a1, w, c, alpha=255):
    steps = 90
    prev = None
    for i in range(steps+1):
        t = a0 + (a1-a0)*i/steps
        p = (cx+r*math.cos(t), cy+r*math.sin(t))
        if prev: line(prev[0], prev[1], p[0], p[1], w, c, alpha)
        prev = p

# palette
CREAM=(255,243,214); PEACH=(255,214,165); WALL=(255,226,188); WALL2=(248,196,150)
WOOD=(176,106,62); WOOD2=(140,78,42); MINT=(126,216,190); MINT_D=(74,168,150)
FACE=(255,250,235); INK=(58,44,52); GOLD=(232,155,63); GOLD_D=(196,112,38)
GOLD_L=(248,190,100); WHITE=(255,255,252); PINK=(255,150,150); RED=(232,92,92)
BLUE=(150,205,235); TEAL=(52,120,130)

def draw():
    # warm kitchen backdrop: vertical gradient
    for y in range(H):
        t = y/H
        c = tuple(int(WALL[i]*(1-t)+WALL2[i]*t) for i in range(3))
        rect(0, y, W, y+1, c)
    # tile hints
    for x in range(0, W, 128):
        rect(x, 640, x+4, 835, (255,255,255), 55)
    rect(0, 640, W, 644, (255,255,255), 55); rect(0, 738, W, 742, (255,255,255), 45)

    # window (left)
    rrect(52, 70, 292, 372, 26, (255,250,238))
    rrect(72, 90, 272, 352, 18, BLUE)
    circle(215, 150, 38, (255,222,110))
    ellipse(130, 300, 95, 42, (140,205,150)); ellipse(240, 322, 85, 36, (110,190,135))
    ellipse(130, 140, 52, 22, WHITE, 220); ellipse(168, 128, 40, 20, WHITE, 220)
    rect(166, 90, 178, 352, (255,250,238)); rect(72, 212, 272, 224, (255,250,238))
    # little plant on sill
    poly([(96,372),(150,372),(140,410),(106,410)], RED)
    for dx,dy in [(-18,-28),(0,-40),(18,-28)]:
        ellipse(123+dx, 372+dy, 13, 26, (84,170,100), rot=dx*0.02)

    # shelf + jars (right)
    rect(742, 300, 986, 322, WOOD); rect(760, 322, 778, 352, WOOD2); rect(940, 322, 958, 352, WOOD2)
    for x, c, h in [(770,(240,140,120),78),(838,(140,200,220),96),(908,(250,200,110),68)]:
        rrect(x, 300-h, x+56, 300, 10, c); rect(x+6, 300-h-14, x+50, 300-h, WOOD2)
        ellipse(x+28, 300-h/2, 16, 20, WHITE, 110)
    # hanging utensils (right wall)
    line(790, 390, 790, 470, 10, WOOD2); ellipse(790, 500, 30, 38, (210,215,220))
    line(870, 390, 870, 465, 10, WOOD2)
    for dx in (-18,0,18): line(870+dx, 465, 870+dx, 525, 8, (190,198,205))
    line(945, 390, 945, 475, 10, WOOD2); circle(945, 505, 32, (235,150,90))

    # bunting across top corners
    cols=[RED,(250,190,80),MINT_D,(120,180,230),PINK]
    for i in range(7):
        x=330+i*58; y=44+int(16*math.sin(i/6*math.pi))
        poly([(x,y),(x+44,y+4),(x+22,y+52)], cols[i%5])

    # ---- robot arms behind loaf/body (raised) ----
    line(360, 700, 300, 430, 58, MINT_D)   # left arm up
    line(665, 700, 735, 405, 58, MINT_D)   # right arm up
    line(360, 700, 300, 430, 40, MINT)
    line(665, 700, 735, 405, 40, MINT)
    # flour dust on arms
    for x,y,r in [(322,520,17),(340,610,13),(705,510,16),(688,605,12)]:
        circle(x,y,r,WHITE,200)

    # ---- body ----
    ellipse(512, 800, 215, 185, MINT_D)
    ellipse(512, 790, 200, 172, MINT)
    # apron
    poly([(420,690),(604,690),(640,880),(384,880)], WHITE)
    poly([(420,690),(604,690),(612,740),(412,740)], (255,238,220))
    line(430, 692, 392, 620, 14, WHITE); line(594, 692, 632, 620, 14, WHITE)
    rrect(462, 795, 562, 865, 14, (255,226,200))
    # heart on apron
    circle(492, 770, 17, RED); circle(532, 770, 17, RED)
    poly([(476,778),(548,778),(512,822)], RED)
    # body flour spots + buttons
    for x,y,r in [(400,760,20),(625,745,16),(450,880,15)]:
        circle(x,y,r,WHITE,190)

    # ---- head ----
    circle(352, 555, 34, MINT_D); circle(672, 555, 34, MINT_D)  # ear caps
    circle(352, 555, 18, (250,190,80)); circle(672, 555, 18, (250,190,80))
    ellipse(512, 548, 168, 152, MINT_D)
    ellipse(512, 540, 156, 142, MINT)
    ellipse(512, 552, 132, 116, FACE)
    # antenna (poking left of hat)
    line(430, 425, 398, 352, 12, TEAL); circle(395, 345, 20, (250,190,80)); circle(388, 338, 7, WHITE)
    # chef hat askew (left, tilted)
    ellipse(430, 408, 92, 52, WHITE, rot=-0.35)
    circle(378, 382, 48, WHITE); circle(438, 362, 56, WHITE); circle(492, 390, 44, WHITE)
    ellipse(438, 420, 96, 30, (238,240,245), rot=-0.30)
    # eyes: big, looking up proudly at loaf
    for cx in (458, 566):
        ellipse(cx, 535, 30, 38, INK)
        circle(cx-9, 518, 11, WHITE); circle(cx+10, 550, 6, WHITE)
    # brows raised
    arc(458, 500, 34, math.pi*1.15, math.pi*1.85, 9, INK)
    arc(566, 500, 34, math.pi*1.15, math.pi*1.85, 9, INK)
    # rosy cheeks
    ellipse(415, 600, 30, 18, PINK, 200); ellipse(609, 600, 30, 18, PINK, 200)
    # proud open smile
    ellipse(512, 612, 34, 26, (150,60,60))
    ellipse(512, 626, 22, 12, (240,130,130))
    rect(478, 586, 546, 606, FACE)  # flatten top of mouth into a grin
    arc(512, 592, 36, 0.15*math.pi, 0.85*math.pi, 9, INK)
    # flour dust on head/face
    for x,y,r in [(405,478,18),(620,470,15),(600,640,13),(425,645,11)]:
        circle(x,y,r,WHITE,215)

    # ---- THE LOAF: huge, lopsided, tilted, held high ----
    rot = -0.20
    # main crust: big bulge right, droopy left tip — hilariously lopsided
    ellipse(545, 258, 330, 148, GOLD_D, rot=rot)
    ellipse(540, 244, 322, 140, GOLD, rot=rot)
    ellipse(665, 185, 190, 128, GOLD, rot=rot)          # tall lopsided hump
    ellipse(652, 172, 162, 102, GOLD_L, rot=rot)
    ellipse(760, 150, 92, 72, GOLD_L, rot=0.3)          # extra wonky knob
    ellipse(520, 352, 150, 54, GOLD, rot=-0.12)         # sagging belly underneath
    ellipse(520, 364, 120, 36, (216,134,52), rot=-0.12)
    ellipse(288, 330, 100, 56, GOLD, rot=0.45)          # droopy left end
    ellipse(272, 348, 72, 38, GOLD_L, rot=0.45)
    # baked speckles
    for x,y,r in [(420,250,10),(560,300,12),(720,250,10),(650,150,9),(480,180,8),(790,300,9)]:
        circle(x,y,r,GOLD_D,150)
    # scoring slashes (pale, opened)
    for (x,y) in [(400,215),(520,180),(645,158),(755,190)]:
        line(x-52, y+22, x+52, y-22, 30, (255,232,190))
        line(x-52, y+22, x+52, y-22, 13, (255,246,220))
    # hands gripping loaf underside
    circle(302, 408, 38, MINT_D); circle(302, 408, 30, MINT)
    circle(738, 382, 38, MINT_D); circle(738, 382, 30, MINT)
    for x,y in [(282,392),(302,384),(322,392),(718,366),(738,358),(758,366)]:
        circle(x,y,13,MINT)
    circle(295, 400, 14, WHITE, 210); circle(745, 375, 13, WHITE, 210)
    # chef hat askew, slipped to the left of the head (in front of loaf edge)
    circle(352, 438, 44, WHITE); circle(402, 414, 52, WHITE); circle(448, 438, 40, WHITE)
    ellipse(400, 462, 78, 26, (238,240,245), rot=-0.28)
    circle(378, 420, 13, WHITE, 255)
    # antenna poking out on the right, bell ringing with pride
    line(628, 448, 678, 392, 11, TEAL); circle(684, 384, 19, (250,190,80)); circle(677, 377, 6, WHITE)
    arc(684, 384, 34, -0.9, 0.5, 6, (250,190,80))

    # flour puff clouds around loaf
    for x,y,r in [(205,250,34),(245,215,26),(845,215,36),(880,260,27),(512,92,30),(455,78,22),(575,80,24)]:
        circle(x,y,r,WHITE,225); circle(x-r//2,y+8,r*2//3,WHITE,200)
    # sparkles of pride
    for x,y in [(168,470),(862,455),(880,610),(140,640)]:
        poly([(x,y-30),(x+8,y-8),(x+30,y),(x+8,y+8),(x,y+30),(x-8,y+8),(x-30,y),(x-8,y-8)], (255,205,80))

    # ---- counter ----
    rect(0, 838, W, 872, WOOD); rect(0, 872, W, H, WOOD2)
    for x in range(60, W, 170): rect(x, 890, x+110, 898, (120,66,36), 160)
    ellipse(512, 852, 250, 26, (90,50,28), 90)  # robot shadow on counter
    # spilled flour on counter
    ellipse(250, 862, 130, 20, WHITE, 235); ellipse(790, 866, 120, 18, WHITE, 235)
    ellipse(512, 884, 180, 16, WHITE, 160)
    # mixing bowl (left)
    ellipse(205, 800, 92, 30, TEAL); poly([(113,800),(297,800),(262,862),(148,862)], (66,150,160))
    ellipse(205, 798, 80, 22, WHITE)  # flour in bowl
    line(255, 800, 330, 730, 14, WOOD)  # spoon handle
    ellipse(338, 722, 20, 14, WOOD, rot=-0.7)
    # rolling pin (right)
    line(700, 828, 905, 800, 44, (222,170,110))
    line(668, 834, 705, 828, 20, WOOD2); line(900, 801, 940, 795, 20, WOOD2)
    circle(790, 815, 15, WHITE, 200); circle(845, 808, 11, WHITE, 200)
    # flour sack (far left)
    poly([(38,760),(118,760),(128,862),(28,862)], (245,232,205))
    ellipse(78, 762, 42, 16, WHITE); rect(38, 782, 118, 796, RED)
    # eggs (far right)
    ellipse(952, 828, 26, 32, (255,240,220)); ellipse(905, 838, 24, 29, (250,225,195))

def encode_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y*W*3:(y+1)*W*3]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    draw()
    try:
        os.makedirs("/output", exist_ok=True)
        print("wrote /output/entry.png", encode_png("/output/entry.png"))
    except Exception as e:
        print("output dir unavailable:", e)
    try:
        print("wrote entry.png", encode_png("entry.png"))
    except Exception as e:
        print("local write unavailable:", e)

if __name__ == "__main__":
    main()
