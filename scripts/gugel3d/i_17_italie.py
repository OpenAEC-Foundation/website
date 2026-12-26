"""Deel I, plaat 46: deuren uit de Italiaanse renaissance."""
from i_16_poortjes import *


# ---- Hulpen ----
def langs_(g, p, q, n, b, h, uit, d, vul=.6, soort='tand', mat=N):
    """Tanden of eieren langs een schuine lijn van p naar q; `h` is de hoogte links van de lijn, `b` telt niet mee als hij 0 is."""
    L = math.hypot(q[0]-p[0], q[1]-p[1]); ux, uy = (q[0]-p[0])/L, (q[1]-p[1])/L; nx, ny = uy, -ux; s = L/n; w = b or s*vul; a = math.degrees(math.atan2(ux, -uy))
    for i in range(n):
        m = s*(i+.5); P = lambda u, v: (p[0]+ux*(m+u)+nx*v, p[1]+uy*(m+u)+ny*v)
        if soort == 'tand': g.vlak([P(-w/2, 0), P(w/2, 0), P(w/2, h), P(-w/2, h)], uit+d, 1-uit, mat)
        else: bol(g, *P(0, h/2), w*.5, h*.56, h*.44, a-90, d, uit, .2, mat)


def griffioen(g, x, y, h, kant, uit, mat=N):
    """Een zittende griffioen van opzij met een geheven vleugel; de staart loopt achter hem uit in een rank. (x, y) is de borst."""
    s = kant; X = lambda u, v: (x+s*u*h, y+v*h)

    def maak():
        steel(g, [X(.02, -.02), X(-.12, .16), X(-.3, .3)], .15*h, .13*h, uit, 1.1, mat); steel(g, [X(.02, -.06), X(.08, -.22), X(.13, -.32)], .1*h, .07*h, uit+.4, 1.1, mat)
        bol(g, *X(.15, -.37), .125*h, .11*h, hoog=.14*h, uit=uit+.8, mat=mat); steel(g, [X(.22, -.4), X(.31, -.38), X(.33, -.31)], .055*h, .02*h, uit+1.4, 1.2, mat); bol(g, *X(.17, -.4), .022*h, .022*h, hoog=.03*h, uit=uit+.8+.12*h, mat=mat); bloemblad(g, *X(.08, -.42), .11*h, .05*h, -s*16, .05*h, uit+.8, .3, mat)
        for u in (0, .09): steel(g, [X(.06+u, .02), X(.17+u, .16), X(.13+u, .38), X(.2+u, .44)], .05*h, .034*h, uit+1-u*6, 1.3, mat)
        steel(g, [X(-.28, .28), X(-.1, .24), X(-.12, .42), X(0, .45)], .09*h, .04*h, uit+1, 1.2, mat)
        bol(g, *X(-.02, -.02), .15*h, .16*h, hoog=.14*h, uit=uit+.4, mat=mat)
    g.samen(maak); vleugel(g, *X(-.06, -.04), .62*h, .36*h, -s, uit+1.4, 40, mat, 3)


def tralienet(g, x0, x1, y0, y1, nx, ny, uit, r=1.1, mat=STAAL):
    """Een getraliede vulling van gezwenkte staven die elkaar om en om raken, met een klem op elk raakpunt."""
    dx, dy = (x1-x0)/nx, (y1-y0)/ny; e = r*1.15
    for j in range(ny):
        ya, yb = y0+j*dy, y0+(j+1)*dy
        for i in range(-1, nx+1):
            for s in (1, -1):
                xa = x0+dx*(i+.5 if j % 2 == 0 else i+1); xb = xa+s*dx/2
                if min(xa, xb) < x0-.1 or max(xa, xb) > x1+.1: continue
                ijzer(g, [(xa+s*e*(xa > x0+.1 or s > 0), ya+(0 if j else .1)), *[((1-t)**3*(xa+s*e)+3*t*(1-t)**2*(xa+s*e)+3*t*t*(1-t)*(xb-s*e)+t**3*(xb-s*e), (1-t)**3*ya+3*t*(1-t)**2*(ya+dy*.42)+3*t*t*(1-t)*(yb-dy*.42)+t**3*yb) for t in (.12, .25, .38, .5, .62, .75, .88)], (xb-s*e, yb)], r, uit)
    for j in range(ny+1):
        y = y0+j*dy
        for i in range(nx+1):
            x = x0+dx*(i+.5 if j % 2 == 0 else i)
            if x <= x1+.1: a, b = max(x0, x-r*3.3), min(x1, x+r*3.3); c, d = max(y0, y-r*1.6), min(y1, y+r*1.6); g.vlak((a, c, b, d), uit+r*1.5, -uit+r*1.5, mat); g.vlak((a+(a > x0)*r*.5, c+(c > y0)*r, b-(b < x1)*r*.5, d-(d < y1)*r), uit+r*2, -uit, mat)


def zwikken(g, V, uit, leden_, vloer, diep=14, r=.9):
    """Verdiepte velden met een lijst eromheen op de plaats van V; geeft de velden terug als gaten voor het vlak eromheen."""
    q = [rondpunt(d.exterior.coords, r) for d in delen(V) if d.area > 24]; [inzet(g, p, uit, leden_, vloer, N, diep) for p in q]; return q


# ---- Deuren ----
def fig_1(g):
    # 1: rondboog op pilasters; in het fronton een kop in een krans, in het fries griffioenen, onder aan de pilasters dolfijnen.
    c = 295.5; u = 3; Y = 448.5; M = [(c+s*122, 327) for s in (1, -1)]; O = poort(c-111.5, c+111.5, 458, Y)
    V = box(c-141, 308.4, c-19, 420).difference(Point(c, Y).buffer(150, quad_segs=32)).difference(Point(*M[1]).buffer(26, quad_segs=16)); V = unary_union([V, Polygon([(2*c-x, y) for x, y in d.exterior.coords]) if (d := max(delen(V), key=lambda k: k.area)) is None else V])
    V = unary_union([V, *[Polygon([(2*c-x, y) for x, y in d.exterior.coords]) for d in delen(V)]]); Q = zwikken(g, V, 0, 'k1.4+.8 r.8 r.6-1.6 r.4', -1.4); g.vlak((c-147.5, 302, c+147.5, 457), 0, 16, N, [O, *Q])
    g.lijst([(c-111.5, 457), (c-111.5, Y), *cirkelboog(c, Y, 111.5, 180, 0, stap=4)[1:-1], (c+111.5, Y), (c+111.5, 457)], 'r14.6+1.4 r.5+1 r3-.8 r.5+.4 r7.6 r.8+.8 h3.8+3 r2.7+1', 0)
    parels(g, [(c-128, 456), (c-128, Y), *cirkelboog(c, Y, 128, 180, 0, stap=4)[1:-1], (c+128, Y), (c+128, 456)], 4.6, 1.5, 1.8)
    for s, (x, y) in zip((1, -1), M): krans(g, x, y, 18.4, 3.6, 24, 0); kring(g, x, y, 14.6, 'k1.4+1.4 r.6-.6', 0); klein_borst(g, x-s, 326, 28, -s, .2)
    # de gebeeldhouwde sluitsteen
    wigsteen(g, (c-15.6, c+15.6), (c-10.6, c+10.6), [(9, 302.6), (8, 340.4)], 14); [steel(g, [(c+s*13.6, 304), (c+s*9.4, 339)], .9, .9, 8.6, 1.2) for s in (1, -1)]; acanthus(g, c, 322, 339, 13, 8.2, 3); [krul(g, c+s*5.6, 311, 3.6, s, 270, 1.3, .3, aan=[(c+s*1, 321), (c+s*3, 317)], uit=8.8) for s in (1, -1)]; bloem(g, c, 306.6, 3, 6, 8.8); [bol(g, c+s*4.6, 329, 2, 2, hoog=2, uit=8.6) for s in (1, -1)]
    # hoofdgestel: architraaf met een parelsnoer, fries, tanden en eieren
    g.vlak((c-147.5, 230, c+147.5, 303), u, 16); kap_(g, c-147.5, c+147.5, 302.8, 'r3.8 r6.8+.8 r.6+.6 r3.6-.4 r.6+.4 r10.8+.4 r.8+.8 k3.4+3 r3.6+2.4', u, 16); parels(g, [(c-148, 289.9), (c+148, 289.9)], 4.4, 1.5, u+1)
    kap_(g, c-147.5, c+147.5, 232.2, 'h5+4 r.8+.8 r6+1 r.8+.8 k6+5.6 r.8+1 r5.8+9.6 r1.6+.8', u, 16); g.tanden(c-153, c+153, 220.6, 226.2, 38, u+5.8, 2.6, .58); eierlijst(g, 31, c-156, c+156, 219.6, 213.6, u+6.6, u+11.6, 3)
    g.geveltop(c-170.6, c+170.6, 205.4, 121.4, 'h4.6+3.4 r.8+.6 r5+1 r.8+.6 k5.4+5.2 r.8+1 r7+9.4', 'r1+.8 z7+6 r2.2+1', u+1.4, u, diep=16); k = 84/170.6
    for s in (1, -1):
        for d, h, b_, soort, uu, dd, n in ((21.2, 5, 0, 'tand', u+5, 2.6, 27), (14.4, 5.4, 0, 'ei', u+7, 3.4, 23)):
            t = 121.4+d*math.hypot(1, k); p, q = (c-(205-t)/k+1.4, 205-.4), (c-1.6, t+.8); p, q = (p, q) if s < 0 else ((2*c-q[0], q[1]), (2*c-p[0], p[1])); langs_(g, p, q, n, b_, h, uu, dd, .56, soort)
    # het timpaan
    T = [Polygon([(c-83.6, 199.4), (c-20, 199.4), *cirkelboog(c, 180, 30.4, 222, 166, stap=8), (c-27, 171.6)])]; T.append(Polygon([(2*c-x, y) for x, y in T[0].exterior.coords])); [rand_(g, rondpunt(q.exterior.coords, .5), 'k1.2+1.2 r.6 r.4-.8', u, 1) for q in T]; krans(g, c, 179.4, 21, 4, 26, u); kring(g, c, 179.4, 16, 'k1.6+1.6 r.6-.6', u); kop(g, c, 170, 15, u+.6, 'golf'); bol(g, c, 189, 11, 5.6, 3, 0, 4, u); steel(g, [(c, 176), (c, 187)], 3, 4, u, 1.2)
    # het fries
    krans(g, c, 250, 12.6, 2.6, 18, u)

    def half():
        griffioen(g, c-40, 248, 33, 1, u); krul(g, c-45, 257.4, 6, -1, 0, 1.5, .28, aan=vloei([(c-13, 265), (c-22, 260), (c-30, 260.6), (c-36, 263), (c-39, 259)], 4), uit=u); [bloemblad(g, c+a, y, 9, 5, d, 2.4, u, .6) for a, y, d in ((-20, 260, 40), (-28, 262, 150), (-56, 252, -30))]
        x = c-74.6; vaas(g, x, 247, 235, 5, u, 1, 0, N, .6); [krul(g, x+s*11, 257.6, 6, s, 270 if s > 0 else 270, 1.5, .3, aan=vloei([(x+s*1, 248), (x+s*2, 258), (x+s*6, 264)], 4), uit=u) for s in (1, -1)]; bloemblad(g, x, 247, 14, 5, 180, 2.4, u, .6); [bloemblad(g, x+s*5, 246, 12, 6, s*46, 2.4, u, .5) for s in (1, -1)]; bloem(g, x, 234.6, 2.6, 5, u)
        griffioen(g, c-122, 248, 33, -1, u); krul(g, c-111, 257.4, 6, 1, 180, 1.5, .28, aan=vloei([(c-140, 264), (c-132, 259.6), (c-125, 260.6), (c-119, 263.6), (c-117, 259)], 4), uit=u); [bloemblad(g, c+a, y, 9, 5, d, 2.4, u, .6) for a, y, d in ((-134, 260, -40), (-127, 262, -150), (-101, 252, 30))]
        g.draai(c-144.4, 266, 2.6, 'r1.6+1 r2-1.6 z9+2 r1-2 t2+1 r1-1.6 z10+2 r2-2 r3+1.6', u+1)
        # pilaster met een kapiteel van bladwerk en de dolfijnen aan de voet
        a, b = c-146.5, c-111.5; m = c-129; g.vlak((a, 456, b, 770), 0, 16); kap_(g, a, b, 466.6, 'r1+2 k4.6+4.6 r1.2+1.2 h2.4+2 r1.8+1', 0, 16); eierlijst(g, 7, a-2, b+2, 465.6, 461.4, 2.4, 6, 2.2); g.vlak((a, 466, b, 495), 1, 16); kap_(g, a, b, 497.6, 'r.8+.6 t2+1', 0, 16)
        for d in (-12.6, 0, 12.6): acanthus(g, m+d, 474, 495, 12, 1, 3)
        for s in (1, -1): acanthus(g, m+s*6.4, 468.6, 482, 8, .8, 2); krul(g, m+s*13, 471, 3.4, s, 270, 1.3, .3, aan=[(m+s*5, 482), (m+s*8, 476)], uit=2)
        bloem(g, m, 470.6, 3.6, 6, 2)
        for s in (1, -1):
            v = [(m+s*15, 762), (m+s*6, 763.6), (m-s*2.4, 759.6), (m-s*6.4, 752.6), (m-s*3, 746.4), (m+s*4, 745.4), (m+s*9, 750), (m+s*11.4, 755)]
            r_ = (4.6, 4.8, 4.2, 3.4, 2.8, 2.3, 1.8, 1.4); [steel(g, v[i:i+2], r_[i], r_[i+1], .4+(s > 0)*(1.6 if i in (2, 3) else .2), 1.2) for i in range(7)]; bol(g, m+s*17, 761.6, 5.4, 4.6, hoog=5, uit=1); bol(g, m+s*18.4, 759.4, 1.2, 1.2, hoog=1.4, uit=5); bloemblad(g, m+s*20, 764, 5.4, 3.6, s*100, 2, 1, .6); [bloemblad(g, m+s*11.4, 756, 7, 4, s*w, 2, .6, .5) for w in (30, 80, 130)]; bloemblad(g, m+s*12, 760, 8, 4, s*20, 2, 1.6, .5)
        g.vlak((m-5, 742, m+5, 745), 1.4, 1); [bloemblad(g, m+d*2.4, 743, 5, 3, d*16, 1.6, .8, .5) for d in (-1.6, 0, 1.6)]
        g.vlak((c-151.4, 769, c-104.6, 777.4), 8, 16)
    beide(g, c, half); g.vlak((c-106, 769, c+106, 777.4), 3, 16); g.vlak((c-157.4, 777, c+157.4, 786.4), 14, 16); g.vlak((105, 786, 495, 789), 24, 16)


def poort_5(g):
    # 5: poortje met dubbele Toscaanse pilasters, een vlechtfries en een balustrade.
    c = 296.3; g.vlak((c-84, 504, c+84, 660), 0, 14, N, [poort(c-46, c+46, 661, 577)]); g.vlak((c-98, 658, c-84, 704), 0, 14); g.vlak((c+84, 658, c+98, 704), 0, 14); g.vlak((c-84, 658, c-46, 704), 0, 14); g.vlak((c+46, 658, c+84, 704), 0, 14)
    g.lijst(cirkelboog(c, 577, 46, stap=5), 'r2+.8 r4.4+.6 r.8+.6 h2.2+1.6 r1+.6', 0); wigsteen(g, (c-4.6, c+4.6), (c-3.4, c+3.4), [(5.6, 515.6), (5, 530.4)], 4)
    # hoofdgestel met twee ver uitspringende hoeken
    A = 'r4.2 r.6+.6 r3.6+.6 r.6+.6 r2+1.4'; F = 'h2+1.4 r.6+.6 r4+1 r.6+3.6 r4+4.6 r.6+.6 k2+1.6 r1+.6'
    for x0, x1, u in ((c-84, c+84, 4), *[(*sorted((c+s*57, c+s*73)), 8) for s in (1, -1)]): g.vlak((x0, 478, x1, 516), u, 14); kap_(g, x0, x1, 515.8, A, u, 14)
    for x0, x1, u in ((c-84, c+84, 4), (c-73, c+73, 8)): u == 4 and kap_(g, x0, x1, 492.6, F, u, 14)
    g.tanden(c-87, c+87, 486, 490, 16, 6.4, 2, .56); g.vlak((c-56, 492, c+56, 505), 5, 1)
    for s in (1, -1): x = c+s*65.2; rand_(g, (x-5.6, 494.6, x+5.6, 503.2), 'k1.4+1 r.6 r.4-.6', 8, 1); kring(g, x, 498.9, 1.6, 'r.8+.8 r.4-.4', 8); a, b = sorted((c+s*8, c+s*56)); rand_(g, (a, 494.6, b, 503.2), 'k1.2+1 r.6 r.4-.6', 5, 1); m = (a+b)/2; kring(g, m, 498.9, 1.6, 'r.8+.8 r.4-.4', 5)
    rand_(g, (c-5.4, 494.6, c+5.4, 503.2), 'k1.2+1 r.6 r.4-.6', 5, 1); kring(g, c, 498.9, 1.6, 'r.8+.8 r.4-.4', 5)
    # balustrade
    B = (c-51, c+51); g.balusters(*B, 11, 468.8, 450.4, 2.2, None, 3); g.vlak((c-97, 470.2, c+97, 478.4), 6, 6); kap_(g, c-97, c+97, 470.6, 'r1+.6 r1-.6', 6, 1, links=0, rechts=0); g.vlak((c-97, 443, c-82, 471), 3, 3); g.vlak((c+82, 443, c+97, 471), 3, 3); kap_(g, c-97, c+97, 450.6, 'r2+.8 r.6-.4 r3+1.4 r2+.8', 5, 1, links=0, rechts=0)
    for s in (1, -1):
        for a, b, u in ((57.8, 72.4, 9), (72.4, 83, 6)): x0, x1 = sorted((c+s*a, c+s*b)); g.vlak((x0, 444, x1, 478.4), u, 5); kap_(g, x0, x1, 450.6, 'r2+.8 r.6-.4 r3+1.4 r2+.8', u, 5)
        # pilasters, voetstukken en de plint langs de muur
        for a, b, u in ((56.8, 72.4, 8), (72.4, 84, 4)):
            x0, x1 = sorted((c+s*a, c+s*b)); g.vlak((x0, 515, x1, 660), u, 14); kap_(g, x0, x1, 525.8, 'r1.4+.4 r2.6-.4 r.8+.6 k2.6+1.8 r2.6+1', u, 14); kap_(g, x0, x1, 527.4, 'r.4+.4 r1.4+.6', u, 14)
            kap_(g, x0, x1, 665, 'r1.4+2.4 k2+-1.2 r.8-.4 r2.4+.6 r1.2-.8'.replace('+-', '-'), u, 14); g.vlak((x0, 660, x1, 704), u+1.6, 14); k = 1.6 if a < 60 else 0; kap_(g, x0-k, x1+k, 671.4, 'r1+.8 h2+1.6 r1+.6 r2.4+1' if a < 60 else 'r6+.8', u+1.6, 14); kap_(g, x0-k, x1+k, 703.4, 'r7+2 k1.4-1 r.8-.4', u+1.6, 14); g.vlak((x0-k-2, 703, x1+k+2, 716.4), u+4.4, 14)
        a, b = sorted((c+s*46, c+s*56.8)); g.vlak((a, 588, b, 704), 1.4, 14); kap_(g, a, b, 586, 'r.8+.4 h2.4+2.4 r1+.6 r3+1.2', 1.4, 14); g.vlak((a, 585, b, 591), 1.4, 14); kap_(g, a, b, 590.6, 'r.6+.4 r1.4+.6', 1.4, 14); kap_(g, a, b, 703.4, 'r7+1.6 k1.4-1 r.8-.4', 1.4, 14); a, b = sorted((c+s*42.4, c+s*60)); g.vlak((a, 703, b, 716.4), 5, 14)
        a, b = sorted((c+s*82, c+s*98)); k = dict(links=0, rechts=0); kap_(g, a, b, 671.4, 'r5+1.4 r1+.8', 0, 14, **k); kap_(g, a, b, 703.4, 'r7+2 k1.4-1 r.8-.4', 0, 14, **k); g.vlak((a, 703, b, 716.4), 4, 14)
    g.vlak((192, 716, 404, 718.6), 16, 14)


def fig_2(g):
    # 2: grote rondboog tussen composiete pilasters met een verdiept veld, en een sluitsteen met een klimmende leeuw.
    c = 754; Y = 428; O = [(c-120, 765), (c-120, Y), *cirkelboog(c, Y, 120, 180, 0, stap=4)[1:-1], (c+120, Y), (c+120, 765)]; V = box(c-132, 262, c+132, 372).difference(Point(c, Y).buffer(159.6, quad_segs=40)).difference(box(c-19, 200, c+19, 400)); Q = zwikken(g, V, 0, 'r1.4+.6 r.6-.8 r.4', -1.6, 14, .8); g.vlak((c-202, 246, c+202, 768), 0, 18, N, [Polygon(O), *Q])
    g.lijst([(c-120, 722), (c-129, 722), (c-129, Y), *cirkelboog(c, Y, 129, 180, 0, stap=4)[1:-1], (c+129, Y), (c+129, 722), (c+120, 722)], 'k2+1.4 r.8+.4 r6.8 r.8+.8 h2.6+1.8 r1+.4', 0); g.lijst([(c-143, 735), (c-143, Y), *cirkelboog(c, Y, 143, 180, 0, stap=4)[1:-1], (c+143, Y), (c+143, 735)], 'r2+3.4 r.8+.6 h7+2.6 r4+.6', 0); g.vlak((c-140, 248, c+140, 252.4), 2.4, 1); g.vlak((c-140, 259.6, c+140, 261.6), .8, 1)
    # hoofdgestel
    g.vlak((c-202, 150, c+202, 249), 8, 18); kap_(g, c-202, c+202, 248.4, 'r7.4 r1+1 r8.6+1.4 r1+.8 k2.6+1.6 r13.6+.8 r1.4+1.2 h5+4 r4.8+2', 8, 18); kap_(g, c-202, c+202, 160, 'r3.6+2.6 r3+2.2 h11+8 r14+18 r1+.8 k5+3 r2.4+1.6 z9.8+8 r5.6+1.6', 8, 18)
    # de sluitsteen
    wigsteen(g, (c-17.6, c+17.6), (c-14.4, c+14.4), [(15, 252.4), (14, 314)], 14); [steel(g, [(c+s*16.6, 253.6), (c+s*13.6, 313)], 1.1, 1.1, 14.4, 1.2) for s in (1, -1)]; g.vlak([(c-9, 247.6), (c+9, 247.6), (c+8, 256), (c-8, 256)], 17, 14)
    for s in (1, -1): krul(g, c+s*12, 262, 4.6, -s, 0 if s > 0 else 180, 1.3, .3, aan=[(c+s*5, 249), (c+s*11, 251), (c+s*15.6, 256)], uit=14.6); krul(g, c+s*8.6, 307, 4, s, 0 if s > 0 else 180, 1.2, .3, aan=[(c+s*12, 290), (c+s*13.6, 299)], uit=14.6)
    standleeuw(g, c+3, 267, 42, -1, 14.6)

    def half():
        x = c-174; a, b = x-25.5, x+25.5; W = box(a+3.6, 318.4, b-4, 713); g.vlak((a, 246, b, 760), 12, 18, N, [W]); g.vlak((b-1, 262, b+6, 736), 6, 18); inzet(g, W, 12, 'k1.6+1.6 r.6-1 h3.8-4 r.6', 8.4, N, 16); i_ = box(x-8.6, 331, x+8.6, 701); rand_(g, i_, 'k1.8+2.8 r2.4 k1.6-1.6 r1.4', 8.4, 1)
        g.kapiteel('romeins', x, 306, 248, 24, 11, N, .5); kap_(g, a, b, 313.4, 'r1.6+1 r.8-.4 t4.4+3', 12, 18)
        kap_(g, a, b, 749, 'r4+9 h7-5 r3-1 r9.6-2.4 r.8+1 t5+1.4 r1-2 h3-1', 12, 18); g.vlak((x-35, 748, x+35, 786.4), 21.6, 18); kap_(g, x-35, x+35, 771.6, 'r.6+.4 t6.4+3.2 r.6-3.4', 21.6, 18)
    beide(g, c, half); g.vlak((c-141, 764, c+141, 786.4), 6, 18); g.vlak((510, 786, 995, 789), 40, 18)


def poort_6(g):
    # 6: poortje met een boog van afwisselend lange en korte blokken, Ionische pilasters met een guirlande en een balustrade.
    c = 753; Y = 572.6; O = poort(c-44, c+44, 703, Y); g.vlak((c-92, 472, c+92, 703), -2, 14, N, [O]); P = lambda r, a: (c+r*math.sin(math.radians(a)), Y-r*math.cos(math.radians(a))); S = []
    for i, (a, b) in enumerate(((7.2, 17.4), (17.4, 31.4), (31.4, 42.4), (42.4, 56), (56, 67), (67, 82))): R = 72 if i % 2 else 64; S.append(Polygon([P(44, a), P(44, (a+b)/2), P(44, b), P(R, b), P(R, a)]).intersection(box(c-69, 400, c+69, 700)))
    S.append(Polygon([P(44, 82), (c+44, Y), (c+64.4, Y), P(64.6, 82)])); T = [Y, 586.6, 598, 611.6, 623.6, 637.6, 648.4, 663, 673.6, 687.6, 701.4]
    for i, (y0, y1) in enumerate(zip(T, T[1:])): S.append(box(c+44, y0, c+(69 if i % 2 == 0 else 64.4) if y1 < 650 else c+66, y1))
    S += [Polygon([(2*c-x, y) for x, y in q.exterior.coords]) for q in S]; [blok_(g, q.buffer(-.3, join_style=2), 1, 1, N, 14, 1.5) for q in S]
    # sluitsteen met groeven, waarop het middelste kapiteel staat
    q = Polygon([(c-8, 505), (c+8, 505), P(44, 7), P(44, 0), P(44, -7)]); G = [box(c+d-.8, 510.4, c+d+.8, 526) for d in (-3.8, 0, 3.8)]; g.vlak(q, 6, 14, N, [k for k in G]); g.vlak((c-7, 509, c+7, 527), 4.4, 6)

    def kapje(x, b, u):
        ion(g, x, 491, 505.6, b, u, diep=14); slinger(g, x-b*.9, 498, x+b*.9, 498, 6.4, 3, u+b*.2)
    kapje(c, 8.6, 6); K = 'r1+.6 r3+.8 r.6+.6 k1.4+1.4 r1+.8'
    g.vlak((c-92.5, 472, c+92.5, 491.4), 2, 14); kap_(g, c-92.5, c+92.5, 491.4, 'r2.4 r.6+.4 r1.8+.4 r1.2+1', 2, 14); F = 'r1+.8 h3.6+3.4 r.6+.6 r4.4+4.6 r.6+.6 z3+2.6 r2+1'; kap_(g, c-92.5, c+92.5, 473, F, 2, 14)
    for m, b in ((c, 9), (c-80, 11), (c+80, 11)): g.vlak((m-b, 472, m+b, 491.4), 5, 14); kap_(g, m-b, m+b, 491.4, 'r2.4 r.6+.4 r1.8+.4 r1.2+1', 5, 14); g.vlak([(m+(3.8 if k % 2 == 0 else 2.1)*math.sin(math.pi*k/6), 479.6-(3.8 if k % 2 == 0 else 2.1)*math.cos(math.pi*k/6)) for k in range(12)], 6.4, 1)
    # balustrade
    g.vlak((c-92, 451.6, c+92, 459), 5, 8); L = 'r1.6+.6 r.6-.4 r2.4+1.2 r2.4+.8'
    for s in (1, -1): a, b = sorted((c+s*9, c+s*69)); g.balusters(a, b, 7, 452, 433.4, 2.2, None, 1); g.vlak((a, 426.6, b, 433.6), 3, 4); a, b = sorted((c+s*86, c+s*92)); g.vlak((a, 427, b, 452), 4, 8); kap_(g, a, b, 433.6, L, 4, 8)
    for m, b in ((c, 9), (c-77.6, 8.6), (c+77.6, 8.6)): g.vlak((m-b, 427, m+b, 459), 7, 8); kap_(g, m-b, m+b, 433.6, L, 7, 8)
    kap_(g, c-69, c+69, 433.6, L, 3, 4, links=0, rechts=0)
    for s in (1, -1):
        x = c+s*78.4; kapje(x, 9.4, 8); a, b = sorted((c+s*69, c+s*87.6)); g.vlak((a, 504, b, 645), 8, 14); a_, b_ = sorted((c+s*86, c+s*92.5)); g.vlak((a_, 490, b_, 645), 4, 14); kap_(g, a, b, 511.4, 'r.4+.4 r1.2+.6', 8, 14)
        for p, q, u in ((a, b, 8), (a_, b_, 4)):
            kap_(g, p, q, 648.2, 'r2.6+2.4 r.6-.6 h2-1 r.8+.6 r2.4+.4 r1-1', u, 14)
            kap_(g, p, q, 654.4, 'r.8+.6 h2+2 r.8+.6 r2.6+1.2', u, 14); g.vlak((p, 653, q, 703), u, 14); kap_(g, p, q, 691.4, 'r2.4+2 k1.6-1 r.8-.4', u, 14); g.vlak((p-2, 691, q+2, 702), u+2, 14); g.vlak((p-3.4, 701.6, q+3.4, 716.4), u+3.6, 14)
        a, b = sorted((c+s*42.4, c+s*66)); g.vlak((a, 701.6, b, 716.4), 4, 14)
    g.vlak((641, 716, 865, 718.6), 18, 14)


def fig_3(g):
    # 3: deur met een getralied bovenlicht, versmallende pilasters en een rond fronton met een cartouche; links de doorsnede.
    c = 298; g.vlak((c-137, 920, c+137, 1064), 0, 16, N, [box(c-91.4, 943, c+91.4, 1062)]); g.vlak((c-141, 1062, c+141, 1100), 2, 16); g.vlak((c-137, 1098, c+137, 1437), 0, 16, N, [box(c-91, 1145, c+91, 1438)])
    rondkap(g, c-154.2, c+154.2, 907.8, 859, 'k1.4+1.4 r12.6 r.8+.6 k6+4.6 r1+.8 r5+6', 'r1+.8 z5.2+4.6 r2.6+1', 7, 4, N, 16)
    R = 262.2; g.vlak(Polygon(cirkelboog(c, 859+R, R-26.4, 120, 60, stap=3)).union(box(c-110, 900, c+110, 909)).intersection(box(c-150, 800, c+150, 908)).simplify(.02), 4, 16)
    # cartouche met een krul bovenaan
    wigsteen(g, (c-31, c+31), (c-24, c+24), [(17, 857), (13, 907.6)], 14); q = '270.6,863 B271,880,274,892,276,898 B279,905,287,906.6,298,906.6 B309,906.6,317,905,320,898 B322,892,325,880,325.4,863 B316,859,310,862,306,858 B302,855,294,855,290,858 B286,862,280,859,270.6,863'; q = g.vorm(q); g.vlak(q, 19, -13); rand_(g, q, 'k2+2.4 r1 r1-1.6 r.4', 19, 1); bol(g, c, 882, 24, 9, 18, hoog=4, uit=18.4)
    steel(g, [(c-31, 857), (c-22, 859), (c-13, 852.6), (c, 850.6), (c+13, 852.6), (c+22, 859), (c+31, 857)], 3.4, 3.4, 19, 1.2); [krul(g, c+s*8, 904, 4, -s, 270, 1.1, .34, aan=[(c+s*22, 896), (c+s*17, 905)], uit=21) for s in (1, -1)]
    for y, w, h in ((860.6, 4.4, 2.4), (866, 3.4, 3), (871, 4, 2), (877, 5, 4.4)): bol(g, c, y, w, h, hoog=w, uit=21)
    k = 'r14.6+0'; g.vlak((c-137, 906, c+137, 925), 4, 16); C = 'r9+13 r.8+-1 r3+2.6 r2.6+1.4'.replace('+-', '-'); kap_(g, c-137, c+137, 923.2, C, 5, 16); kap_(g, c-137, c+137, 941.6, 'r2.2+1.6 r.8-.8 r2+1.4 r.6-1', 0, 16)
    # het raam met zijn omlijsting en het traliewerk
    W = [(c-76.6, 1062), (c-76.6, 957.6), (c+76.6, 957.6), (c+76.6, 1062)]; g.lijst(W, 'r2+1 r1.4+1 r.6+.6 z7+3.4 r.8+.6 r3+.8', -5, 0, N, 11); g.vlak((c-76.6, 957.6, c+76.6, 1062), -8.8, 5, GLAS); tralienet(g, c-76.4, c+76.4, 958.6, 1060.4, 5, 6, -6)
    kap_(g, c-137, c+137, 1064.6, 'r2.6+1.4', 1, 16)
    # tussenlijst
    D = 'r1.6+1 h5+5 r1+1 r7.6+8 r1.4+1 k3.4+3 r3+1.4'; kap_(g, c-141, c+141, 1106.4, D, 2, 16, links=2); [g.vlak([(c+d-2.2, 1104.6), (c+d+2.2, 1104.6), (c+d, 1100)], 10.6, -4) for d in (-7.6, 0, 7.6)]
    Q = box(c-91.4, 1111, c+91.4, 1133); rand_(g, Q, 'r1+.8 r.4-.4', 0, 1)
    g.lijst([(c-78.6, 1437), (c-78.6, 1157.6), (c+78.6, 1157.6), (c+78.6, 1437)], 'r2+1 r1.4+1 r.6+.6 z7+3.4 r.8+.6 r3+.8', -5, 0, N, 11); g.lijst([(c-98, 1437), (c-98, 1139), (c+98, 1139), (c+98, 1437)], 'r.8+.6 r.4-.4', 0)

    def half():
        x = c-120.5                                                                              # versmallende pilaster boven
        g.vlak((x-16.4, 935, x+16.4, 960), 4, 14); kap_(g, x-16.4, x+16.4, 936.6, 'r1+.6 h11.4+8 r1.4+.6', 4, 14); kap_(g, x-16.4, x+16.4, 941.6, 'r2.2+1.6 r.8-.8 r2+1.4 r.6-1', 4, 14); kap_(g, x-16.4, x+16.4, 959.2, 'r1.6+1.6 r.8+.8 r1.4+1', 4, 14); g.vlak((x-12.4, 941, x+12.4, 957), 6, 1)
        P = Polygon([(x-13, 967.4), (x+13, 967.4), (x+9.6, 1056.6), (x+6.6, 1056.6), (x+6.4, 1060), (x-6.4, 1060), (x-6.6, 1056.6), (x-9.6, 1056.6)]); g.vlak([(x-16.6, 959), (x+16.6, 959), (x+13, 1063), (x-13, 1063)], 4, 14, N, [P]); inzet(g, P, 4, 'k1.4+1.4 r.6-4 r.4', .6, N, 14); [g.vlak([(x-10.6+5.3*i-2.2, 965), (x-10.6+5.3*i+2.2, 965), (x-10.6+5.3*i+1, 959.4), (x-10.6+5.3*i-1, 959.4)], 6, 1) for i in range(5)]
        g.vlak((x-19.6, 1064, x+19.6, 1100), 5, 14); kap_(g, x-16.4, x+16.4, 1064.8, 'r2.6+1.4', 5, 14); y = c-122.6
        g.vlak((y-20, 1104, y+20, 1141), 4, 14); g.vlak((y-14.6, 1106, y+14.6, 1140), 7, 14); [kap_(g, a, b, 1107.6, 'r1.6+1 h5.4+4 r1+.8', u, 14) for a, b, u in ((y-20, y+20, 4), (y-14.6, y+14.6, 7))]; [kap_(g, a, b, 1144.4, 'r1+.4 h2+1.6 r2.4+.6', u, 14) for a, b, u in ((y-18, y+18, 4), (y-14, y+14, 7))]
        # benedenpilaster met een krulconsole en een verdiept veld
        Z = box(y-11.6, 1182, y+11.6, 1391.4); g.vlak((y-18, 1140, y+18, 1398), 4, 14, N, [Z]); inzet(g, Z, 4, 'k1.6+1.4 r.6-4.4 r.4', .4, N, 14); g.vlak((y-11.8, 1146, y+11.8, 1165), 12, 1); g.vlak(cirkelboog(y, 1176, 12.4, 0, 360, 11.6, stap=12)[:-1], 7, 1); [krul(g, y+s*6, 1176.6, 4.6, -s, 0 if s > 0 else 180, 1.4, .3, aan=[(y+s*1, 1168), (y+s*6, 1165.6), (y+s*11, 1169)], uit=7) for s in (1, -1)]; bol(g, y, 1172, 4, 3.4, hoog=6, uit=7); bol(g, y, 1181, 3, 3, hoog=5, uit=7); steel(g, [(y-11, 1181), (y, 1187.6), (y+11, 1181)], 1.4, 1.4, 7, 1.2)
        kap_(g, y-18, y+18, 1400.6, 'r1+4.8 h4.4-4 r.6-.8', 4, 14); g.vlak((y-23.4, 1400, y+23.4, 1437), 9, 14)
    beide(g, c, half); kap_(g, c-158, c+158, 1447, 'r1.6+1 r.6+3 t8-.4 r.4-1', 22, 16); g.vlak((c-158, 1436, c+158, 1454.4), 22, 16); g.vlak((165, 1454, 480, 1457), 44, 16); g.vlak((68, 1454, 150, 1457), 14, 2)
    # de doorsnede: wat de snede raakt ligt voor, de rest van de gevel erachter
    v = '68,851 127.6,851 127.6,853.6 122,857 118.6,866 117.4,868 117.4,876.6 107,876.6 B102,881,100,886,99,889.6 95.4,891 95.4,908 124.4,908 122.6,912.4 119.6,916 118,923.6 110,923.6 B104,926,102,932,101.4,936 104.4,937 104.4,941 101.4,942.6 95,942.6 89.6,946 86,947 B84,952,80,953,79,955.6 68,955.6'; g.vlak(v, 8, 2)
    v = '68,1063 81,1063 81,1066 98.6,1066 98.6,1083 122.4,1083 121,1087 117.6,1089.6 116.6,1098.4 111,1099 B109,1103,106,1104,105,1107.6 108,1108.6 108,1139.6 106,1142 104,1148 84.6,1148 82,1150.6 B80,1154,74,1154,72,1158.4 68,1158.4'; g.vlak(v, 8, 2); g.vlak('68,1437 97.4,1437 B103,1438,103,1446,97.6,1446.6 94.4,1448 94.4,1455 68,1455', 8, 2)
    g.vlak((79, 955, 86, 1063.4), 0, 2); g.vlak((86, 946, 90, 1063.4), 2, 2); g.vlak((89.6, 942, 95, 1063.4), 0, 2); g.vlak((95, 942, 101, 956), 4, 2); g.vlak((95, 955.4, 104, 959), 5, 2); g.vlak([(95, 959), (101.4, 959), (101.4, 965), (99, 967), (95, 967)], 4, 2); g.vlak((72, 1158, 78.6, 1437.4), 0, 2); g.vlak((78.6, 1150, 82.4, 1437.4), 2, 2); g.vlak((82, 1147, 90, 1437.4), 0, 2); g.vlak((90, 1147, 104, 1166.4), 4, 2)
    krul(g, 95, 1177.6, 4.4, 1, 90, 1.4, .3, aan='103.6,1171 B99,1166,92,1167,91,1172', uit=3); g.vlak('90,1166 103,1166 104,1171 B99,1170,97,1174,99,1178 B99,1183,92,1184,90,1181', 2, 2); g.vlak('84,1396 90,1396 94.4,1401 94.4,1437.4 84,1437.4', 4, 2)
    krul(g, 124.4, 869, 7.4, 1, 90, 1.7, .2, aan='139,853 B134,850,131,858,124,858 B119,858,118,860,120,862', uit=6); steel(g, '129.6,875 B127,884,122,896,120.4,901 B120,906,126,908,127,902', 1.4, 1.4, 6, 1.2); g.vlak('117.4,866 130,866 128,877 120.4,901 119,907.6 95.4,907.6 95.4,891 107,877 117.4,877', 4, 2)


def poort_8(g):
    # 8: klein poortje met composiete pilasters, een vol gebeeldhouwd fries en medaillons in de zwikken.
    c = 297.5; g.vlak((c-56, 1217, c+56, 1396), 0, 12, N, [poort(c-35.5, c+35.5, 1400, 1276)]); g.lijst(cirkelboog(c, 1276, 35.5, stap=5), 'r2.6+.8 r.6+.6 r1.4 r.6+.6 r.6-.6', 0)
    V = box(c-40.6, 1231.6, c+40.6, 1262).difference(Point(c, 1276).buffer(42, quad_segs=24)); [g.vlak(max(delen(k.buffer(0)), key=lambda q: q.area), .8, 1) for k in delen(V) if k.area > 20]
    for s in (1, -1): kring(g, c+s*33, 1240, 4, 'k1.2+1.2 r1 r.4-.6', .8); bloem(g, c+s*33, 1240, 3.4, 6, .8)
    [bol(g, c+d, 1235.6, 2.4, 2.8, hoog=3, uit=1.6) for d in (-2.8, 2.8)]; wigsteen(g, (c-6.4, c+6.4), (c-5.4, c+5.4), [(2.4, 1231), (2.2, 1241)], 4)
    g.vlak((c-56, 1199, c+56, 1232), 2.4, 12); A = 'r2+.2 r2.6+.6 r.4+.4 r2.6+.6 r.6+.6 k2+1.4 r1.4+.8'; F = 'h2+2.4 r.6+.6 r2.8+4.4 r.6+.6 z3+2.8 r2+1'
    for x0, x1, u in ((c-56, c+56, 2.4), (c-56, c-41.6, 5), (c+41.6, c+56, 5)): g.vlak((x0, 1199, x1, 1232), u, 12); kap_(g, x0, x1, 1230.8, A, u, 12); kap_(g, x0, x1, 1200.2, F, u, 12)
    parels(g, [(c-40, 1221.4), (c+40, 1221.4)], 3, 1, 5.4); rankwerk(g, c-39.6, c-3, 1201, 1218, 3, 2.4, begin=1); rankwerk(g, c+3, c+39.6, 1201, 1218, 3, 2.4, begin=-1); vaas(g, c, 1218, 1202, 3.4, 2.4, 1, 0, N, .6)
    for s in (1, -1):
        x = c+s*48.9; bloem(g, x, 1209.4, 5.4, 8, 5); rand_(g, (x-6.6, 1201.6, x+6.6, 1217.6), 'r.8+.6 r.4-.4', 5, 1); E = [box(x-4.6, 1251.6, x+4.6, 1306.6), box(x-4.6, 1320.4, x+4.6, 1376.4)]; g.vlak((x-7, 1231, x+7, 1392), 4, 12, N, E); [inzet(g, e, 4, 'r.8+.5 r.8-1.9 r.4', 2.4, N, 12) for e in E]
        g.kapiteel('korinthisch', x, 1248, 1231, 6.6, 3.6, N, .5); kap_(g, x-7, x+7, 1250, 'r.4+.4 t1.6+.8', 4, 12); kring(g, x, 1313.6, 3.8, 'k1+1 r.6 r.4-.6', 4); bloem(g, x, 1313.6, 3.4, 6, 4)
        a, b = sorted((c+s*35.5, c+s*42)); g.vlak((a, 1275, b, 1396), .8, 12); g.vlak(((a+b)/2-.4, 1286, (a+b)/2+.6, 1378), 1.6, 1); kap_(g, a, b, 1279.6, 'h1.4+1.6 r.6+.4 r1.4+.8', .8, 12); kap_(g, a, b, 1285, 'r.4+.4 r1+.6', .8, 12)
        for p, q, u in ((x-7, x+7, 4), (a, b, .8)): kap_(g, p, q, 1394.2, 'r2.4+7.6 h4-3.4 r1-1 k4-2 r.8+.4 r2-.8', u, 12); g.vlak((p-9, 1394, q+9, 1407.4), u+9, 12) if u > 1 else g.vlak((p-6, 1394, q+6, 1407.4), 7, 12)
        p, q = sorted((c+s*55, c+s*76)); k = dict(links=0, rechts=0); g.vlak((p, 1387, q, 1407.4), 0, 12); kap_(g, p, q, 1394.2, 'r2.4+3 r2-1.4 r2-1', 0, 12, **k); g.vlak((p, 1394, q, 1407.4), 3.6, 12)
    g.vlak((c-28, 1394.4, c+28, 1407.4), 3, 12); g.vlak((c-28, 1399.4, c+28, 1407.4), 7, 12); g.vlak((220, 1407, 377, 1409.4), 18, 12)


def fig_4(g):
    # 4: rondboog tussen Toscaanse pilasters op hoge voetstukken met wapentrofeeën, en twee treden.
    c = 753; Y = 1067; V = 191; g.vlak((c-V+2.4, 920, c+V-2.4, 1430), 0, 18, N, [poort(c-111.5, c+111.5, 1431, Y)]); g.lijst(cirkelboog(c, Y, 111.5, stap=4), 'r3.8+1 r7+.8 r.8+.8 h2.4+1.6 r2+1 r.6-.4', 0)
    g.vlak((c-190, 846, c+190, 923), 8, 18); kap_(g, c-190, c+190, 922.6, 'r11.4 r1+.8 r1.8+.8 r12.6+.4 r1.4+1.2 h5.4+4 r4+1.8', 8, 18); kap_(g, c-190, c+190, 847.4, 'h4.4+4 r1.6+1.4 r1.2+1 r5+4 r1+1 k4.6+6 r7+11 r1+1 r1.6+1 z8.6+8 r3.4+1.6', 8, 18); g.vlak((c-128, 922, c+128, 928.4), 2.6, 1); g.vlak((c-128, 922, c+128, 925), 3.6, 1)
    # sluitsteen met een cartouche en rozetten in de zwikken
    wigsteen(g, (c-21.6, c+21.6), (c-15.4, c+15.4), [(9, 921), (8, 959)], 14); [steel(g, [(c+s*20, 923), (c+s*14.4, 958)], .9, .9, 8.6, 1.2) for s in (1, -1)]; h = [(8, 919), (12.4, 925), (12.4, 930.4), (16, 935), (15, 940), (9.4, 946), (8, 952), (8.6, 962.4), (4.4, 967)]; q = Polygon([(c+u, y) for u, y in h]+[(c-u, y) for u, y in h[::-1]]).buffer(-.9).buffer(.9); g.vlak(q.simplify(.05), 13, -7); rand_(g, q.simplify(.05), 'k1.6+1.4 r.6 r.4-.6', 13, 1); bol(g, c, 936, 9, 9, 24, hoog=3, uit=12.8)
    for s in (1, -1):
        x = c+s*101; [bloemblad(g, x+math.sin(a)*4, 951-math.cos(a)*4, 16.4, 9.8, math.degrees(a), 3.4, 0, -.2) for a in (2*math.pi*i/12 for i in range(12))]; bloem(g, x, 951, 9.4, 6, 2.6); bol(g, x, 951, 2.6, 2.6, hoog=3, uit=4.4)
        a, b = sorted((c+s*111.5, c+s*130)); g.vlak((a, 1079, b, 1431), 1, 18); kap_(g, a, b, 1080.4, 'r1+.8 r2+.8 h5.4+5 r1+.8 r4+1.4', 1, 18); g.vlak((a, 1079, b, 1100), 1, 18); kap_(g, a, b, 1097, 'r1+.8 t4+2.4 r.4-1', 1, 18)

    def half():
        x = c-151.2; W = box(x-15.4, 957, x+15.4, 1235); g.vlak((c-V, 922, x-20, 1396), 4, 18); g.vlak((x-21, 922, x+21, 1262), 10, 18, N, [W]); inzet(g, W, 10, 'k1.6+1.6 r.6-2.4 z3.6-3.6 r.8 r.6-1.8 r.4', 3.8, N, 16)
        K = 'r1+1 r2+1 k5.6+4.6 r1+1 r2.4+.8 r.8-.6 r3.6+1.2'
        for a, b, u in ((c-V, x-20, 4), (x-21, x+21, 10)): kap_(g, a, b, 940, K, u, 18); kap_(g, a, b, 953.4, 'r.6+.6 t3+2', u, 18)
        kap_(g, x-21, x+21, 1261.6, 'r4+5.6 r.6-.4 k4.6+.4 r1-1.6 h4.6-2.6 r.8+.6 t5+1.4 r.8-2', 10, 18); L = x-26.4, x+26.4; J = box(x-22.4, 1282, x+22.4, 1351); g.vlak((*L[:1], 1260, L[1], 1376), 15, 18, N, [J]); inzet(g, J, 15, 'k1.6+1.4 r.6-1 z3-3 r1-.6 r.4', 11.4, N, 16); kap_(g, *L, 1278.4, 'r1.4+1 r1.6+1 h3-0 k6+6 r1+.8 r4.4+1.4'.replace('h3-0', 'r.6+.4'), 15, 18)
        # helm, lansen en een ovaal schild
        u = 11.4; X = lambda a, y: (x+a, y); [steel(g, p, .9, .7, u, 1.2) for p in ([X(-4, 1329), X(-13.4, 1341.6)], [X(-1, 1333), X(-10, 1343.4)], [X(6, 1342.6), X(17, 1344.4)])]; steel(g, [X(0, 1303), X(1, 1316)], 3.4, 3, u, 1.2); steel(g, [X(7, 1318.6), X(16, 1308.6)], 1.7, 2.2, u, 1.1); steel(g, [X(8.4, 1313), X(14.6, 1319)], 1.1, 1.1, u+.6, 1.2); steel(g, [X(-15, 1301), X(-5, 1303), X(5, 1303), X(17, 1299)], 1.4, 1, u+.6, 1.2); bol(g, *X(0, 1296), 6, 6, 5, hoog=6, uit=u); steel(g, [X(-8, 1300), X(-6.4, 1291), X(0, 1288.6), X(6.4, 1291), X(8, 1300)], 1.6, 1.6, u+1, 1.2); [bloemblad(g, *X(a, 1294), 9, 4, d, 2, u+.6, .6) for a, d in ((-5, -28), (0, 0), (5, 28))]; bol(g, *X(-11.6, 1310), 2.6, 2.6, hoog=2.4, uit=u)
        k = math.radians(42); S_ = lambda a, l, m: (x+2.4+l*math.cos(a)*math.sin(k)+m*math.sin(a)*math.cos(k), 1324+l*math.cos(a)*math.cos(k)-m*math.sin(a)*math.sin(k)); t = [S_(2*math.pi*i/32, 18.4, 8.8) for i in range(32)]; g.vlak(t, u+3.4, -u); rand_(g, Polygon(t), 'k1.4+1.2 r.6 r.6-.8 r.4', u+3.4, 1); bol(g, *S_(0, 0, 0), 2.8, 2.8, hoog=3, uit=u+3.4)
        for i in range(8): (ax, ay), (bx, by) = S_(math.pi*i/4, 3, 2.4), S_(math.pi*i/4, 13.6, 6); d = math.hypot(bx-ax, by-ay); bloemblad(g, ax, ay, d, 2.2+d*.14, math.degrees(math.atan2(bx-ax, ay-by)), 1.2, u+3.3, .5)
        # voet van het voetstuk en het blok eronder
        kap_(g, *L, 1375, 'r4+9.4 r.6-.6 h7.6-5 r.8-.6 t6-.4 r1-1.8', 15, 18); g.vlak((x-37, 1374, x+37, 1395), 25, 18); g.vlak((x-38.8, 1394, x+38.8, 1428.6), 27, 18); rand_(g, (x-30.6, 1402.6, x+30.6, 1420), 'r1+.8 r.4-.4', 27, 1)
    beide(g, c, half); kap_(g, c-112, c+112, 1412.8, 'r2+1 r.6+1.4 r8-.4', 8, 18, links=0, rechts=0); g.vlak((c-112, 1410, c+112, 1430), 8, 18)
    for y0, y1, b, u in ((1428, 1455.6, 195, 44), (1455, 1477.6, 248.6, 60)): g.vlak((c-b, y0+7, c+b, y1), u, 18); kap_(g, c-b, c+b, y0+10.6, 'r2+1.4 r.8+3.6 t7.4+1 r.4-2.4', u, 18)
    g.vlak((496, 1477, 1010, 1480), 82, 18)


def poort_7(g):
    # 7: Dorisch poortje in een muur van gladde lagen: trigliefen met ringen, een kleine sluitsteen en een doorgaande plint.
    c = 752.6; Y = 1231; G = [1173, 1187.4, 1201.4, 1215.8, 1230.2, 1244.6, 1258.8, 1273, 1287.2, 1301.4, 1315.6, 1329.8, 1344]; r = 46.5; O = poort(c-r, c+r, 1348, Y); P = lambda a, q=r: (c+q*math.cos(math.radians(a)), Y-q*math.sin(math.radians(a)))
    L = [(658, y, c-60, y) for y in G]+[(c-60, y, c-r, y) for y in G[4:]]+[(c-60, 1173, c-38, 1173)]
    for y, a, x in ((1215.8, 14.4, -57), (1201.4, 28.6, -53), (1187.4, 41.8, -49)): p = P(a); L += [(c-61, y, c+x, y), (c+x, y, *p)]
    L += [(c-39, 1166, c-39, 1174), (c-39, 1174, *P(56.4)), (c-23.6, 1166, *P(68.4)), (c-8, 1166, *P(84))]; L += [(2*c-a, b, 2*c-d, e) for a, b, d, e in L]; voegwerk(g, (658, 1166, 850, 1346), L, unary_union([O, box(c-8.4, 1160, c+8.4, 1186)]), 0, 1.8, 12, 2.4, .5)
    wigsteen(g, (c-8.2, c+8.2), (c-5, c+5), [(2.6, 1169), (2.2, 1185)], 12); [g.vlak([(c+d-1.4, 1172), (c+d+1.4, 1172), (c+d*.8+1.1, 1182.6), (c+d*.8-1.1, 1182.6)], 3.6, 1) for d in (-3.6, 0, 3.6)]
    # hoofdgestel
    F = 'r1+.8 h3+2.6 r1+.8 r4+4.6 r.8+.6 r1.4+.6 z3+2.8 r2+1'
    for x0, x1, u, k in ((658, 850, 0, dict(links=0, rechts=0)), (c-74.6, c+74.6, 5, {})): g.vlak((x0, 1138, x1, 1167.6), u, 12); kap_(g, x0, x1, 1140.4, F, u, 12, **k); kap_(g, x0, x1, 1157.4, 'r.4+.4 r1.8+1', u, 12, **k)
    for i in range(7):
        x = c-66.4+22.13*i; g.vlak((x-4.8, 1140, x+4.8, 1155.2), 6, 1); [g.vlak((x+d-1.1, 1142, x+d+1.1, 1155.2), 7.4, 1) for d in (-3.4, 0, 3.4)]; g.vlak((x-5.4, 1139.4, x+5.4, 1142), 8, 1); g.vlak((x-4.8, 1157, x+4.8, 1158.2), 6.6, 1); [g.vlak([(x+d-.5, 1158), (x+d+.5, 1158), (x+d+.9, 1160), (x+d-.9, 1160)], 6.4, 1) for d in (-3.6, -1.2, 1.2, 3.6)]; i < 6 and kring(g, x+11.06, 1147.6, 3.8, 'k1.4+1.2 r.4-.6', 5)
    for s in (1, -1):
        x = c+s*66.4; a, b = x-8.4, x+8.4; g.vlak((a, 1166, b, 1306), 5, 12); kap_(g, a, b, 1174, 'r.8+.6 k2.6+1.8 r.8+.6 r3+1', 5, 12); kap_(g, a, b, 1179.4, 'r.4+.4 t1.8+.8', 5, 12); kap_(g, a, b, 1309.4, 'r2+3 r.6-.4 k2-.8 r.4-.4 r2-.4 r.6-1', 5, 12)
        g.vlak((x-10.2, 1308, x+10.2, 1345), 7, 12); kap_(g, x-10.2, x+10.2, 1314.6, 'r.8+.6 h2+2 r.6+.4 r2.4+1', 7, 12); kap_(g, x-10.2, x+10.2, 1344, 'r5.4+2 k1.4-1 r.8-.6', 7, 12); g.vlak((x-14.4, 1343.6, x+14.4, 1356), 11, 12); p, q = sorted((c+s*44.6, c+s*54)); g.vlak((p, 1343.6, q, 1356), 4, 12)
        p, q = sorted((c+s*74, c+s*(94.6 if s < 0 else 97.4))); k = dict(links=0, rechts=0); g.vlak((p, 1316, q, 1345), 1.6, 12); kap_(g, p, q, 1317.6, 'r2+1.4 r1+.6', 1.6, 12, **k); g.vlak((p, 1343.6, q, 1356), 5, 12)
    g.vlak((650, 1355.6, 858, 1358), 20, 12)


@blad('049L', 'Deuren uit de Italiaanse renaissance: acht deuren met pilasters, frontons en balustraden', (16, 6), 1450)
def _(b, H):
    g = Gevel(b, H)
    for f, d in ((fig_1, 1.5), (poort_5, 1.75), (fig_2, 1.45), (poort_6, 1.4), (fig_3, 1.4), (poort_8, 1.5), (fig_4, 1.45), (poort_7, 1.4)): dieper(g, d, lambda: f(g))
