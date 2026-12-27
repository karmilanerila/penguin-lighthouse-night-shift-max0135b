#!/usr/bin/env python3
"""Procedural illustration: penguin on night shift at a tiny lighthouse.
Stdlib only. Writes a 1024x1024 PNG to /output/entry.png or argv[1]."""
import math, os, struct, sys, zlib, random

W = H = 1024
px = bytearray(W * H * 3)

def blend(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            px[i], px[i+1], px[i+2] = c
        else:
            px[i]   = (c[0]*a + px[i]*(255-a)) // 255
            px[i+1] = (c[1]*a + px[i+1]*(255-a)) // 255
            px[i+2] = (c[2]*a + px[i+2]*(255-a)) // 255

def rect(x0, y0, x1, y1, c, a=255):
    for y in range(max(0,y0), min(H,y1)):
        for x in range(max(0,x0), min(W,x1)):
            blend(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=255):
    for y in range(int(cy-ry), int(cy+ry)+1):
        for x in range(int(cx-rx), int(cx+rx)+1):
            if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1:
                blend(x, y, c, a)

def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, a)

def ring(cx, cy, r, wdt, c, a=255):
    for y in range(int(cy-r-wdt), int(cy+r+wdt)+1):
        for x in range(int(cx-r-wdt), int(cx+r+wdt)+1):
            d = math.hypot(x-cx, y-cy)
            if r-wdt/2 <= d <= r+wdt/2:
                blend(x, y, c, a)

def polygon(pts, c, a=255):
    ys = [p[1] for p in pts]
    for y in range(max(0,min(ys)), min(H,max(ys)+1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(int(nodes[i]), int(nodes[i+1])+1):
                blend(x, y, c, a)

def line(x1, y1, x2, y2, wdt, c, a=255):
    steps = max(2, int(math.hypot(x2-x1, y2-y1)))
    for i in range(steps+1):
        t = i/steps
        circle(x1+(x2-x1)*t, y1+(y2-y1)*t, wdt/2, c, a)

def lerp(c1, c2, t):
    return tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3))

random.seed(42)

# --- sky gradient ---
for y in range(H):
    t = y / H
    c = lerp((10,18,52), (28,72,102), t) if t < 0.76 else lerp((28,72,102),(16,52,84),(t-0.76)/0.24)
    rect(0, y, W, y+1, c)

# stars
for _ in range(260):
    x, y = random.randrange(W), random.randrange(640)
    r = random.choice([1,1,2,2,3])
    circle(x, y, r, (255,246,200), random.choice([120,180,255]))
# a few sparkle stars
for (x,y) in [(120,120),(330,80),(470,210),(920,90),(60,330),(880,300)]:
    line(x-12,y,x+12,y,3,(255,240,180),200); line(x,y-12,x,y+12,3,(255,240,180),200)
    circle(x,y,4,(255,250,220))

# moon crescent top-left
circle(150, 140, 62, (250,238,190))
circle(182, 122, 54, (13,24,60))
circle(128, 168, 9, (232,214,160), 160); circle(112, 128, 6, (232,214,160), 140)

# --- light beam (behind lighthouse, over sky/sea) ---
polygon([(742,268),(0,470),(0,700),(742,330)], (255,214,92), 92)
polygon([(742,282),(0,540),(0,640),(742,318)], (255,232,150), 90)

# --- sea ---
rect(0, 790, W, H, (14,58,92))
for y in range(790, H):
    rect(0, y, W, y+1, lerp((20,76,112),(8,38,70),(y-790)/234))
# moon/beam glitter on water
for _ in range(180):
    x = random.randrange(0, 560); y = random.randrange(800, 1010)
    ln = random.randrange(10, 46)
    rect(x, y, x+ln, y+3, (255,220,130), random.choice([60,100,150]))
for _ in range(120):
    x = random.randrange(W); y = random.randrange(800, 1010)
    ln = random.randrange(12, 40)
    rect(x, y, x+ln, y+3, (150,210,235), random.choice([50,90,130]))
# wave crests
for (x,y) in [(70,850),(250,900),(430,855),(90,960),(360,975),(880,920),(700,960)]:
    for dx in range(0,90,6):
        yy = y + int(7*math.sin(dx/14))
        circle(x+dx, yy, 3, (190,230,245), 170)

# --- sleepy boat left, in the beam ---
polygon([(96,782),(300,782),(262,838),(132,838)], (146,64,44))
rect(96, 772, 300, 788, (196,96,58))
rect(168, 716, 238, 776, (238,226,196))
polygon([(160,718),(246,718),(203,682)], (70,90,120))
circle(203, 746, 17, (255,214,120)); ring(203,746,17,5,(90,60,40))
# closed sleepy eye on hull + Zzz
line(150,806,182,806,5,(40,26,22)); line(150,806,158,814,4,(40,26,22)); line(182,806,174,814,4,(40,26,22))
def draw_z(x, y, s, c):
    line(x, y, x+s, y, 6, c); line(x+s, y, x, y+s, 6, c); line(x, y+s, x+s, y+s, 6, c)
draw_z(268, 640, 34, (200,226,255)); draw_z(316, 592, 46, (200,226,255)); draw_z(378, 528, 60, (220,238,255))

# --- rocky island ---
polygon([(470,1024),(540,860),(640,812),(820,812),(940,880),(990,1024)], (44,52,66))
polygon([(540,860),(640,812),(700,900),(600,1024),(470,1024)], (56,66,82))
polygon([(820,812),(940,880),(990,1024),(850,1024)], (36,44,58))
for (x,y,r) in [(600,930,26),(760,960,34),(880,930,22),(660,880,16)]:
    ellipse(x,y,r,r//2,(72,84,102),180)
# foam at rocks
for (x,y) in [(500,880),(930,900),(560,1000),(950,1000)]:
    ellipse(x,y,52,10,(210,238,248),150)

# --- lighthouse tower (tapered, striped) ---
# tower body x center 730, top y392 halfw 96, bottom y848 halfw 132
def tower_half(y):
    return 96 + (y-392)*(132-96)/(848-392)
stripes = [(392,486,(238,232,218)),(486,578,(206,58,52)),(578,668,(238,232,218)),
           (668,758,(206,58,52)),(758,848,(238,232,218))]
for (y0,y1,c) in stripes:
    polygon([(730-tower_half(y0),y0),(730+tower_half(y0),y0),
             (730+tower_half(y1),y1),(730-tower_half(y1),y1)], c)
# shading right side
polygon([(730,392),(826,392),(862,848),(730,848)], (0,0,0), 42)
polygon([(634,392),(680,392),(660,848),(598,848)], (255,255,255), 36)
# door
rect(692, 752, 768, 848, (66,42,34)); ellipse(730,752,38,30,(66,42,34))
circle(752, 806, 6, (255,205,90))
# small window with warm light
rect(700, 606, 760, 664, (52,64,84)); rect(708, 614, 752, 656, (255,196,96))
line(730,614,730,656,5,(52,64,84)); line(708,635,752,635,5,(52,64,84))

# clock showing 3:00 on tower
circle(730, 532, 44, (250,246,232)); ring(730,532,44,8,(52,64,84))
for ang in range(0,360,30):
    x1 = 730+34*math.sin(math.radians(ang)); y1 = 532-34*math.cos(math.radians(ang))
    x2 = 730+40*math.sin(math.radians(ang)); y2 = 532-40*math.cos(math.radians(ang))
    line(x1,y1,x2,y2,4,(52,64,84))
line(730,532,730,500,7,(30,36,52))          # minute hand up (12)
line(730,532,758,532,7,(30,36,52))          # hour hand right (3)
circle(730,532,6,(206,58,52))

# gallery platform + railing
rect(588, 378, 872, 402, (52,64,84))
for x in range(600, 865, 24):
    rect(x, 344, x+5, 380, (52,64,84))
rect(592, 340, 868, 348, (52,64,84))

# --- lamp room ---
rect(612, 196, 848, 380, (255,224,150))            # warm glass glow
rect(612, 196, 848, 380, (255,190,90), 70)
# glass panes
for x in (612, 690, 770, 848):
    rect(x-4, 196, x+4, 380, (52,64,84))
rect(612, 196, 848, 206, (52,64,84)); rect(612, 370, 848, 380, (52,64,84))

# huge Fresnel lens right side of lamp room
circle(768, 288, 80, (255,206,84))
circle(768, 288, 80, (255,170,50), 60)
for r in (64, 48, 32):
    ring(768, 288, r, 7, (214,130,36), 200)
circle(768, 288, 20, (255,246,200))
circle(740, 258, 14, (255,255,240), 220)   # polished sparkle
line(716,306,700,326,5,(255,255,240),200); line(700,306,716,326,5,(255,255,240),200)
# lens frame
ring(768, 288, 82, 10, (52,64,84))

# --- stack of books penguin stands on ---
books = [(618,352,716,372,(58,110,140)), (626,330,710,352,(176,72,64)),
         (634,308,702,330,(72,140,96))]
for (x0,y0,x1,y1,c) in books:
    rect(x0,y0,x1,y1,c); rect(x0+6,y0+4,x1-4,y1-4,(246,238,214))
    rect(x0,y0,x0+10,y1,c)

# --- penguin tiptoe on books, polishing lens ---
# tail / feet (tiptoe: one foot up)
ellipse(640, 318, 26, 10, (240,150,40))            # flat foot on book
ellipse(676, 306, 22, 9, (240,150,40))             # raised tiptoe foot
# body (black silhouette, leaning right toward lens)
ellipse(662, 272, 46, 52, (24,28,40))
ellipse(678, 284, 30, 40, (250,248,242))           # white belly
# head
circle(678, 222, 34, (24,28,40))
ellipse(690, 232, 22, 22, (250,248,242))           # face patch
circle(694, 222, 6, (20,20,28))                    # eye (sleepy half-lid)
rect(686, 212, 704, 220, (24,28,40))
polygon([(708,230),(734,238),(708,246)], (240,150,40))  # beak toward lens
# nightcap
polygon([(648,204),(702,196),(716,168),(664,182)], (64,96,168))
circle(718, 166, 11, (250,248,242))
for (x,y) in [(674,190),(694,186)]:
    circle(x,y,4,(255,240,180))
# flipper reaching to lens with polishing cloth
line(690, 258, 742, 262, 20, (24,28,40))
ellipse(748, 256, 20, 15, (140,200,230))           # cloth on lens
line(736,244,758,268,4,(90,150,190)); line(758,244,738,268,4,(90,150,190))
# other flipper holding cocoa? (down, balancing)
line(632, 262, 606, 304, 18, (24,28,40))
# scarf
rect(648, 246, 706, 260, (206,58,52))
rect(646, 256, 664, 292, (206,58,52))
rect(646, 282, 664, 290, (250,226,160))

# cocoa mug on books edge + steam (going cold: faint steam)
rect(700, 332, 734, 362, (206,58,52))
ellipse(717, 332, 17, 6, (110,66,40))
ring(740, 347, 11, 6, (206,58,52))
for dx in (-8, 6):
    for i in range(26):
        t = i/26
        circle(717+dx+int(6*math.sin(t*6)), 322-i, 3, (255,255,255), int(150*(1-t)))

# roof cone + finial
polygon([(592,200),(868,200),(730,96)], (206,58,52))
polygon([(730,96),(868,200),(730,200)], (0,0,0), 46)
rect(724, 66, 736, 100, (52,64,84)); circle(730, 60, 12, (255,205,90))
# roof snow/frost rim
line(600,196,730,104,6,(240,246,252),180)

# foreground vignette corners (subtle)
for _ in range(0):
    pass

def write_png(path):
    raw = bytearray()
    stride = W*3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y*stride:(y+1)*stride])
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return png

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    data = write_png(out)
    # validation: PNG, exactly 1024x1024, <= 1 MiB
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not PNG"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), f"bad dims {w}x{h}"
    assert len(data) <= 1048576, f"too large {len(data)}"
    print(f"OK {w}x{h} {len(data)} bytes -> {out}")

if __name__ == "__main__":
    main()
