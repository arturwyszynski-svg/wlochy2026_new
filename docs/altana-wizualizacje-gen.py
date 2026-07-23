import math

# ---- isometric projection ----
S = 62.0            # px per meter
COS = math.cos(math.radians(30))
SIN = math.sin(math.radians(30))
OX, OY = 0.0, 0.0   # set later

def proj(x, y, z):
    sx = OX + (x - y) * COS * S
    sy = OY + (x + y) * SIN * S - z * S
    return sx, sy

def poly(pts, fill, stroke="none", sw=0, opacity=1, extra=""):
    d = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    o = f' opacity="{opacity}"' if opacity != 1 else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" else ""
    return f'<polygon points="{d}" fill="{fill}"{st}{o} {extra}/>'

# draw an axis-aligned box (min corner x0,y0,z0 + dims) -> 3 visible faces
def box(x0, y0, z0, dx, dy, dz, ctop, cx, cy, edge="none", sw=0.5, op=1):
    # vertices
    def P(x,y,z): return proj(x,y,z)
    # top face z=z0+dz
    top = [P(x0,y0,z0+dz), P(x0+dx,y0,z0+dz), P(x0+dx,y0+dy,z0+dz), P(x0,y0+dy,z0+dz)]
    # +x face (x=x0+dx) : right
    xf  = [P(x0+dx,y0,z0), P(x0+dx,y0,z0+dz), P(x0+dx,y0+dy,z0+dz), P(x0+dx,y0+dy,z0)]
    # +y face (y=y0+dy) : left/front
    yf  = [P(x0,y0+dy,z0), P(x0,y0+dy,z0+dz), P(x0+dx,y0+dy,z0+dz), P(x0+dx,y0+dy,z0)]
    s = ""
    s += poly(yf, cy, edge, sw, op)
    s += poly(xf, cx, edge, sw, op)
    s += poly(top, ctop, edge, sw, op)
    return s

# ---- palette ----
STEEL_T = "#4a5150"; STEEL_X = "#3a4140"; STEEL_Y = "#2c3231"
LARCH_T = "#d68a4b"; LARCH_X = "#bd7534"; LARCH_Y = "#9c5a24"
PLANT_T = "#586e46"; PLANT_X = "#516540"; PLANT_Y = "#3f5031"

FOOT = 2.20
CW   = 0.09        # column 90mm
H    = 2.25        # clear height (underside of beam)
BEAM = 0.09
OVER = 0.16        # roof overhang
SEAT_H = 0.45
PLANT_H = 0.50     # planter height
PLANT_W = 0.40

# column min-corners
cols = [(0,0),(FOOT-CW,0),(0,FOOT-CW),(FOOT-CW,FOOT-CW)]

def draw_column(cx0, cy0):
    return box(cx0, cy0, 0, CW, CW, H, STEEL_T, STEEL_X, STEEL_Y)

def draw_beam_ring():
    s = ""
    z = H
    # two beams along x (y=0 and y=FOOT-BEAM), two along y
    s += box(0, 0, z, FOOT, BEAM, BEAM, STEEL_T, STEEL_X, STEEL_Y)
    s += box(0, FOOT-BEAM, z, FOOT, BEAM, BEAM, STEEL_T, STEEL_X, STEEL_Y)
    s += box(0, 0, z, BEAM, FOOT, BEAM, STEEL_T, STEEL_X, STEEL_Y)
    s += box(FOOT-BEAM, 0, z, BEAM, FOOT, BEAM, STEEL_T, STEEL_X, STEEL_Y)
    return s

def draw_roof():
    # slats run along y, spaced in x, sitting on beam top
    s = ""
    z = H + BEAM
    n = 15
    slat = 0.05
    span_x = FOOT + 2*OVER
    gap = (span_x - n*slat)/(n-1)
    for i in range(n):
        x = -OVER + i*(slat+gap)
        s += box(x, -OVER, z, slat, FOOT+2*OVER, 0.045, LARCH_T, LARCH_X, LARCH_Y)
    return s

def draw_trellis(wall):
    # wall 'back' (y~0) or 'left' (x~0): vertical slats + 2 rails
    s=""
    slat=0.035; n=11; z0=PLANT_H; z1=H
    if wall=='back':
        span=FOOT; gap=(span-n*slat)/(n-1)
        for i in range(n):
            x=i*(slat+gap)
            s+=box(x,0.02,z0,slat,0.03,z1-z0,LARCH_T,LARCH_X,LARCH_Y)
        for zr in (z0+0.25,(z0+z1)/2,z1-0.25):
            s+=box(0,0.02,zr,FOOT,0.03,0.03,LARCH_T,LARCH_X,LARCH_Y)
    else:
        span=FOOT; gap=(span-n*slat)/(n-1)
        for i in range(n):
            y=i*(slat+gap)
            s+=box(0.02,y,z0,0.03,slat,z1-z0,LARCH_T,LARCH_X,LARCH_Y)
        for zr in (z0+0.25,(z0+z1)/2,z1-0.25):
            s+=box(0.02,0,zr,0.03,FOOT,0.03,LARCH_T,LARCH_X,LARCH_Y)
    return s

def draw_planters():
    s=""
    # back planter (along y=0), left planter (along x=0)
    s+=box(0.45, 0.0, 0, 1.30, PLANT_W, PLANT_H, "#3b4140", "#2f3534", "#242928")
    # soil top
    s+=box(0.49, 0.02, PLANT_H-0.03, 1.22, PLANT_W-0.04, 0.03, "#2a2018","#241b14","#1d160f")
    s+=box(0.0, 0.45, 0, PLANT_W, 1.30, PLANT_H, "#3b4140", "#2f3534", "#242928")
    s+=box(0.02, 0.49, PLANT_H-0.03, PLANT_W-0.04, 1.22, 0.03, "#2a2018","#241b14","#1d160f")
    return s

def draw_bench():
    s=""
    d=0.42  # seat depth
    # L bench along the two OPEN sides: right arm (x near FOOT) + front arm (y near FOOT)
    # ---- right arm (runs along y) ----
    s+=box(FOOT-d-0.02, 0.30, 0, d, 0.05, SEAT_H, STEEL_T, STEEL_X, STEEL_Y)      # legs blade near
    s+=box(FOOT-d-0.02, 1.45, 0, d, 0.05, SEAT_H, STEEL_T, STEEL_X, STEEL_Y)
    s+=box(FOOT-d-0.02, 0.30, SEAT_H, d, 1.20, 0.05, LARCH_T, LARCH_X, LARCH_Y)   # seat slats
    # ---- front arm (runs along x) ----
    s+=box(0.30, FOOT-d-0.02, 0, 0.05, d, SEAT_H, STEEL_T, STEEL_X, STEEL_Y)
    s+=box(1.10, FOOT-d-0.02, 0, 0.05, d, SEAT_H, STEEL_T, STEEL_X, STEEL_Y)
    s+=box(0.30, FOOT-d-0.02, SEAT_H, 1.10, d, 0.05, LARCH_T, LARCH_X, LARCH_Y)
    return s

def draw_shadow():
    # ground shadow parallelogram under footprint (works on light & dark)
    pad=0.15
    pts=[proj(-pad,-pad,0),proj(FOOT+pad+OVER,-pad,0),proj(FOOT+pad+OVER,FOOT+pad+OVER,0),proj(-pad,FOOT+pad+OVER,0)]
    return poly(pts,"#7c7c78",opacity=0.16)

import random
GREENS=["#3f5330","#4a5f38","#566d41","#63794b","#728858","#809766"]

def _leaf_mass(centers, seed, leaves_per, rmin, rmax):
    random.seed(seed)
    pts=[]
    for (cx,cy,cz,spread) in centers:
        for _ in range(leaves_per):
            jx=random.uniform(-spread,spread); jz=random.uniform(-spread,spread)
            jy=random.uniform(-0.05,0.12)
            pts.append((cx+jx, cy+jy, cz+jz, random.uniform(rmin,rmax)))
    return pts

def foliage(dense):
    s=""
    centers=[]
    zmax = H+0.10 if dense else PLANT_H+0.55
    # back wall (y~0): grid of cluster centers
    nx = 8 if dense else 4
    nz = 6 if dense else 2
    for i in range(nx):
        for k in range(nz):
            x = 0.15 + i*(FOOT-0.3)/(nx-1)
            z = PLANT_H + 0.05 + k*(zmax-PLANT_H-0.05)/(nz-1)
            centers.append((x,0.03,z,0.16 if dense else 0.12))
    # left wall (x~0)
    for i in range(nx):
        for k in range(nz):
            y = 0.15 + i*(FOOT-0.3)/(nx-1)
            z = PLANT_H + 0.05 + k*(zmax-PLANT_H-0.05)/(nz-1)
            centers.append((0.03,y,z,0.16 if dense else 0.12))
    if dense:
        # drape over roof edges (front-left & front-back beams) + a few tendrils
        for i in range(10):
            centers.append((i*FOOT/9, 0.03, H+0.06, 0.15))
            centers.append((0.03, i*FOOT/9, H+0.06, 0.15))
        for i in range(6):
            centers.append((0.03, 0.03, PLANT_H+0.1+i*0.25, 0.14))  # corner column column of green
    lv = 9 if dense else 5
    pts=_leaf_mass(centers, 7 if dense else 3, lv, 0.045, 0.10)
    # painter: back/lower first, front/upper last
    pts.sort(key=lambda p:(p[0]+p[1])*0.9 - p[2]*0.5)
    for (x,y,z,r) in pts:
        px,py=proj(x,y,z)
        rr=r*S
        idx=int(abs(math.sin((x*3.1+y*2.7+z*1.9)))*len(GREENS))%len(GREENS)
        s+=f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rr:.1f}" fill="{GREENS[idx]}" opacity="0.94"/>'
    return s

def scale_figure(x,y):
    # person silhouette ~1.75m standing on ground at (x,y)
    gx,gy=proj(x,y,0.0)
    hipx,hipy=proj(x,y,0.85)
    shx,shy=proj(x,y,1.45)
    hx,hy=proj(x,y,1.62)
    c="#33403a"
    s=f'<g opacity="0.62" fill="{c}" stroke="{c}" stroke-linecap="round">'
    # legs
    s+=f'<line x1="{gx-5:.1f}" y1="{gy:.1f}" x2="{hipx:.1f}" y2="{hipy:.1f}" stroke-width="6"/>'
    s+=f'<line x1="{gx+5:.1f}" y1="{gy:.1f}" x2="{hipx:.1f}" y2="{hipy:.1f}" stroke-width="6"/>'
    # torso
    s+=f'<line x1="{hipx:.1f}" y1="{hipy:.1f}" x2="{shx:.1f}" y2="{shy:.1f}" stroke-width="11"/>'
    # head
    s+=f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="7.5" stroke="none"/></g>'
    return s

def scene(dense):
    return (draw_shadow()
            + draw_column(*cols[0])
            + draw_trellis('back') + draw_trellis('left')
            + draw_column(*cols[1]) + draw_column(*cols[2])
            + draw_planters()
            + draw_bench()
            + draw_column(*cols[3])
            + draw_beam_ring()
            + draw_roof()
            + foliage(dense))

def render(dense, w=560, h=372):
    global OX, OY
    OX = 250
    OY = 180
    body = scene(dense)
    fig = scale_figure(2.95, 0.30)
    return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid meet">{body}{fig}</svg>'

with open("view_green.svg","w") as f: f.write(render(True))
with open("view_bare.svg","w") as f: f.write(render(False))
print("done")
