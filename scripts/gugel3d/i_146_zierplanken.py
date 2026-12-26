"""Gugel, plaat IV.8: sierplanken. Uitgezaagde planken onder goten en langs daklijsten, met hun lijstwerk; twee figuren uit losse staande plankjes."""
from i_145_gevellijsten import *

B_146 = '180L'


# ---- Hulp: tekenen in de maat van een uitsnede van de plaat ----
class Vel146:
    """Een uitsnede van de plaat: k beeldpunten per plaatmaat, met de linkerbovenhoek op (x0, y0)."""
    def __init__(s, k, x0, y0): s.k, s.x0, s.y0 = k, x0, y0

    def p(s, tekst, c=0): return [(s.x0+(x+c)/s.k, s.y0+y/s.k) for x, y in (pad(tekst) if isinstance(tekst, str) else tekst)]

    def v(s, tekst, c=0, sp=0):
        """Een vlak om de as c; met `sp` is de tekst de linkerhelft (of rechterhelft) en wordt hij gespiegeld."""
        q = pad(tekst) if isinstance(tekst, str) else list(tekst); return Polygon(s.p(q+[(-x, y) for x, y in q[::-1]] if sp else q, c)).buffer(0)

    def rij(s, tekst, C, sp=1): return unary_union([s.v(tekst, c, sp) for c in C])

    def d(s, y, r, C): return unary_union([Point(s.x0+c/s.k, s.y0+y/s.k).buffer(r/s.k, 12) for c in C])

    def b(s, x0, y0, x1, y1): return box(s.x0+x0/s.k, s.y0+y0/s.k, s.x0+x1/s.k, s.y0+y1/s.k)


L_146 = [Vel146(37/9, 115, y) for y in (120, 390, 780, 1120)]                      # de linkerkolom
R_146 = [Vel146(370/91, 595, y) for y in (150, 460, 780, 1130)]                    # de rechterkolom
reeks_ = lambda a, stap, n, i=0: [a+stap*(i+k) for k in range(n)]
DIK_146 = 9.


def bord_146(g, v, G=None, d=1.1, u=0., t=DIK_146, ri=((0, 0), (1, 0))):
    """Een uitgezaagde plank; langs `G` zijn d diepe groeven ingestoken."""
    if G is None: hout_(g, v, u, u-t, ri=ri)
    else: groef_in(g, v, G, u, d, t, ri)


def lijst_146(g, m, x0, x1, tekst, links=0, breuk=0.):
    """Een geschaafde lijst op de plank; `tekst` = (uitsprong, y) van boven naar beneden. Met `links` keert hij om de hoek terug, met `breuk` staat het rechtereinde zoveel schuin."""
    H = g.H; P = [(x/m.k, H-m.y0-y/m.k) for x, y in pad(tekst)]; X0, X1 = m.x0+x0/m.k, m.x0+x1/m.k; h = -breuk/m.k/(P[0][1]-P[-1][1]); d = []
    prof = [round(w, 2) for u, z in [(-1.6, P[0][1]), *P, (-1.6, P[-1][1])] for w in (-u, z)]; a = X0
    if links: a = X0+45 if breuk else X1; d.append([N, 5, [round(w, 2) for w in (a, 0, X0, 0, X0, DIK_146)], 0, [round(w, 2) for u, z in [(-1.6, P[-1][1]), *P[::-1], (-1.6, P[0][1])] for w in (u, z)]])
    if a < X1: d.append([N, 1, round(a, 2), round(X1-h*P[0][1], 3), prof]+([0, round(h, 5), 1] if h else []))
    g.b.d.append({'g': d, 'n': 1} if len(d) > 1 else d[0])


def schuin_146(g, P, u1, u0, h):
    """Een afgeschuinde rand: P = [A, B, B', A'] met AB de buitenrand; het voorvlak ligt binnen op u1 en zakt naar AB toe h weg."""
    (ax, ay), (bx, by) = P[0], P[1]; l = math.dist(P[0], P[1]); c, s = (bx-ax)/l, (ay-by)/l; q = [((x-ax)*c+(ay-y)*s, -(x-ax)*s+(ay-y)*c) for x, y in P]; d = q[2][1]; q = q if Polygon(q).exterior.is_ccw else q[::-1]
    g.b.d.append({'g': [[N, 0, round(h-u1, 2), round(-u0, 2), [round(w, 2) for e in q for w in e], round(-h/d, 5), 0, 1]], 'm': [round(w, 5) for w in (c, 0, -s, ax, 0, 1, 0, 0, s, 0, c, g.H-ay)]})


# ---- 1: tandrand onder een hanggoot van metaal, met de doorsnede ernaast ----
def fig_1(g):
    m = L_146[0]; H = g.H; w = Bouw(); w.X = 9e3; h = Gevel(w, H); T = reeks_(131, 160.4, 11); D = reeks_(211.2, 160.4, 10); veld = m.b(135, 0, 1783, 999)
    tand = [(131, 528)]+[p for i in range(11) for p in ((211.2+160.4*i, 432), (291.4+160.4*i, 528))]; v = m.v([(131, 246), *tand, (1900, 528), (1900, 246)]).intersection(veld); binnen = [(131, 507)]+[p for i in range(11) for p in ((211.2+160.4*i, 411), (291.4+160.4*i, 507))]
    v0 = m.v([(131, 246), *binnen, (1900, 507), (1900, 246)]).intersection(veld).difference(m.rij('-23,423 0,453', T[1:])); bord_146(h, v0)
    for i in range(len(tand)-1):                                                   # de tanden zijn rondom afgeschuind
        P = m.v([tand[i], tand[i+1], binnen[i+1], binnen[i]]).intersection(veld)
        if P.is_empty or P.area < 2: continue
        A, B, C, E = m.p([tand[i], tand[i+1], binnen[i+1], binnen[i]]); x0, _, x1, _ = veld.bounds; op = lambda p, q, x: (x, p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0])); a, b = max(A[0], x0), min(B[0], x1); schuin_146(h, [op(A, B, a), op(A, B, b), op(E, C, b), op(E, C, a)], 0, -DIK_146, 2.6)
    hout_(h, unary_union([m.b(135, 356, 1783, 366), *[scale(m.d(364, 38, [c]), 1, .95) for c in reeks_(212.3, 80.55, 21, -1)]]).intersection(m.b(135, 356, 1783, 440)), 2.6, 0, ri=((0, 0), (1, 0)))
    PR = '57,290 57,300 48,302 B46,316,40,328,28,332 20,335 20,345 10,348 10,357'; lijst_146(h, m, 135, 1783, PR)
    wig = pad('0,246 -10,231 -20,207 -24,186 -31,186 -31,246'); h.zet(N, 1, round(m.x0+135/m.k, 1), round(m.x0+1783/m.k, 1), [round(z, 2) for x, y in wig for z in (-x/m.k*DIK_146*m.k/31, H-m.y0-y/m.k)])
    ring = [(88+112*math.cos(a), 186+98*math.sin(a)) for a in (i*math.pi/20 for i in range(21))]; ring = ring+[(88+(x-88)*.955, 186+(y-186)*.95) for x, y in ring[::-1]]
    h.zet(LOOD, 1, round(m.x0+135/m.k, 1), round(m.x0+1783/m.k, 1), [round(z, 2) for x, y in ring for z in (-x/m.k, H-m.y0-y/m.k)])
    for x, y in ((198, 186), (-22, 180)): h.b.d.append([LOOD, 1, round(m.x0+135/m.k, 1), round(m.x0+1783/m.k, 1), [round(z, 2) for a in range(12) for z in (-x/m.k+2.2*math.cos(a*math.pi/6), H-m.y0-y/m.k+2.2*math.sin(a*math.pi/6))]])
    # de doorsnede: plank, lijst, goot en de voet van het dak
    s = lambda v, a=0, b=-40, mat=N: hout_(h, v, a, b, ri=((0, 0), (0, 1)), mat=mat); s(m.v([(100-x*1, y) for x, y in pad('0,249 0,508 -10,525 -31,525 -31,186 -24,186 -20,207 -10,231')])); s(m.v([(100-x, y) for x, y in pad(PR+' 0,357 0,290')])); s(m.b(90, 357.4, 99.8, 386))
    h.vlak(m.v([(100-x, y) for x, y in ring]), 0, 40, LOOD); [h.vlak(m.d(y, 9, [x]), .4, 40.4, LOOD) for x, y in ((-98, 186), (122, 180))]; h.vlak(m.v('128,146 430,43 432,58 131,161'), 0, 40, LEI); s(m.v('132,162 432,60 440,84 132,184')); verf(w.d, HOUT); g.b.d += w.d


@van(HOUT)
def fig_2(g):
    m = L_146[0]; C = [131, *reeks_(521, 388.7, 4)]; v = m.b(131, 731, 1785, 998).difference(unary_union([m.v([(c+178, 1040), *[(c+x, 1004-39*(1-((x-194.3)/143)**2)) for x in range(52, 340, 12)], (c+178, 1040)]) for c in C]))
    v = v.union(unary_union([m.rij('0,995 -33,995 -33,1050 0,1068', C), m.d(1029, 23, [c+d for c in C for d in (-33, 33)]), m.d(1067, 25, C)])).intersection(m.b(131, 0, 1785, 1200)); bord_146(g, v)
    lijst_146(g, m, 131, 1785, '0,763 83,795 76,815 40,817 B40,832,36,842,30,846 36,848 T-3:36,857 28,866 11,870 11,873', 1)
    hout_(g, m.b(120.5, 868, 1785, 881).union(m.rij('-27.8,880 0,911', reeks_(135, 55.5, 31))).intersection(m.b(120.5, 0, 1785, 999)), 2.7, 0)


@van(HOUT)
def fig_3(g):
    m = L_146[1]; P = reeks_(265, 147.9, 10); v = m.b(131, 377, 1785, 655)
    dal = [m.v([(a, 372), (a, 378), *[(a+(b-a)*t, 378+40*math.sin(math.pi*t)**.72) for t in (i/16 for i in range(1, 16))], (b, 378), (b, 372)]) for a, b in zip(P, P[1:])]
    bocht = '-89,372 -89,378 B-80,396,-66,396,-58,390 B-40,382,-26,370,-23,350 -23,340 -140,340'; dal += [m.v([(x*s, y) for x, y in pad(bocht)], 1687) for s in (1, -1)]+[m.v('28,340 40,340 40,352 B44,378,62,392,86,394 B110,396,124,390,134,378 134,340', 131)]
    kruis = lambda c: unary_union([m.d(243, 41, [c]), m.d(310, 42, [c-53, c+53]), m.d(312, 30, [c]), m.rij('-23,300 -23,392', [c]), m.rij('-30,243 -30,300', [c])]); v = v.difference(unary_union(dal)).union(kruis(1687)).union(kruis(137)).union(m.rij('0,350 -23,350 B-26,370,-40,382,-58,390 0,392', [1687]))
    # onderrand: zaagsneden vanuit een rond gat, de hoeken van elk vak afgeschuind
    v = v.union(m.b(131, 650, 1590, 677)).difference(m.rij('0,646 -27,677 -27,690 0,690', P)).difference(m.rij('-2.2,580 -2.2,660', P)).difference(m.b(131, 655, 262, 690)); lel = '-95,652 -76,652 -76,690 B-104,676,-106,722,-72,736 -40,736 B-36,758,-22,774,-10,796 0,820'
    v = v.union(m.rij(lel, [1687, 143])).difference(m.d(663, 21, [1634, 1740, 224])).intersection(m.b(131, 0, 1785, 999)).difference(m.b(1776, 655, 1790, 690)); v = v.difference(unary_union([m.d(446, 9.5, P), m.d(580, 13, [*P, 1687]), m.d(243, 8, [1687]), m.d(310, 8, [1634, 1740, 190]), m.d(312, 11, [1687]), m.d(714, 13, [1687])]))
    G = unary_union([m.d(y, 34, [c]).difference(m.d(y, 31.4, [c])) for c, y in ((1687, 243), (1634, 310), (1740, 310), (137, 243), (190, 310))]).difference(unary_union([m.b(1655, 262, 1719, 400), m.b(131, 262, 165, 400)])); bord_146(g, v, G)
    lijst_146(g, m, 131, 1785, '0,483 68,493 71,500 B69,510,62,515,56,515 43,520 39,523 39,530 B26,532,16,546,8,558 0,562', 1)


@van(HOUT)
def fig_4(g):
    m = L_146[1]; C = [135, 537, 938.5, 1340, 1735]; v = m.b(131, 1097, 1785, 1250).union(m.rij('-52,1100 -52,1077 -31,1077 A0,1077,0,1046,+', C[:4]))
    half = '0,1240 -201,1240 -201,1250 -192,1250 B-188,1264,-184,1272,-177,1276 -168,1281 -166,1289 B-184,1296,-186,1330,-160,1332 B-130,1332,-108,1308,-90,1295 B-70,1280,-34,1272,-26,1306 -28,1324 -38,1328 -38,1342 B-26,1343,-16,1350,-11,1363 0,1363'
    v = v.union(m.rij(half, C)).difference(m.rij('0,1240 -9,1250 -9,1400 0,1400', [c+201 for c in C[:4]])).intersection(m.b(131, 0, 1785, 1500)).difference(m.d(1250, 8.5, [c+d for c in C for d in (-111, 111) if c+d < 1700])); bord_146(g, v)
    lijst_146(g, m, 131, 1785, '0,1141 30,1143 30,1150 24,1152 B22,1160,18,1166,10,1168 10,1172 T-3:10,1183 6,1186 B8,1194,6,1202,0,1207')


@van(HOUT)
def fig_5(g):
    m = L_146[2]; C = reeks_(224, 185.4, 9); v = m.b(133, 168, 1788, 440).union(m.rij('0,167 -36,128 -36,170 0,170', reeks_(133, 277.7, 7)).difference(m.b(0, 100, 133, 200)))
    v = v.difference(m.rij('0,380 -18,383 B-16,392,-22,398,-30,397 B-50,393,-70,400,-79,422 -84,440 -84,460 0,460', C)).difference(m.d(372, 21, C)).difference(m.d(373, 8.5, reeks_(316.7, 185.4, 8))).intersection(m.b(133, 0, 1788, 999)); bord_146(g, v)
    lijst_146(g, m, 133, 1788, '0,236 34,240 34,258 28,262 B27,272,22,280,14,282 14,294 T-3:14,304 B12,306,9,312,6,318 0,319')


# ---- 6: sierplank die de voorkant van een goot vormt, met de doorsnede ernaast ----
def fig_6(g):
    m = L_146[2]; w = Bouw(); w.X = 9e3; h = Gevel(w, g.H); C = reeks_(271.5, 141.35, 11); s = lambda v, a, b, ri, mat=N: hout_(h, v, a, b, ri=ri, mat=mat); O = ((0, 0), (0, 1))
    v = m.b(146, 792, 1787, 1090).union(m.rij('0,1080 -71,1080 -71,1089 B-64,1089,-62,1096,-60,1100 -51,1102 B-47,1140,-24,1160,0,1169', [130, *C, C[-1]+141.35])).difference(m.rij('0,1080 -6,1062 B-8,1036,-22,1018,-44,1009 -10,1017 0,1022', C)).difference(m.d(1109, 10, C)).intersection(m.b(146, 0, 1787, 1200)); bord_146(h, v)
    KAP, PR = '0,792 23,811 23,825 12,826 0,827', '0,848 35,851 57,861 57,875 39,880 39,905 B37,920,26,932,14,938 0,946'; lijst_146(h, m, 146, 1787, KAP); lijst_146(h, m, 146, 1787, PR)
    s(m.b(105, 790, 142.4, 1165), 0, -40, O); [s(m.v([(104.6-x, y) for x, y in pad(q)]), 0, -40, O) for q in (KAP, PR)]                # plank, dekstuk en lijst doorgesneden
    lijn = lambda x, d=0: 909-.4214*(x-143)+d; D = ((0, 0), (100, -42.1)); t0, t1 = -DIK_146-1, -40; s(m.v([(143, lijn(143)), (562, lijn(562)), (565, lijn(565, 11)), (143, lijn(143, 11))]), t0, t1, D, LEI); s(m.v([(143, lijn(143, 11.6)), (562, lijn(562, 11.6)), (562, lijn(562, 31)), (143, lijn(143, 31))]), t0, t1, D)
    s(m.v([(143, lijn(143, 31.6)), (562, lijn(562, 31.6)), (604, 860), (610, 948), *pad('575,952 B560,958,532,958,520,950 510,957 300,1005 B240,1016,206,1040,196,1085 143,1078')]), t0, t0-18, D); s(m.v('143,856 214,863 143,905'), t0-.4, t1, O); verf(w.d, HOUT); g.b.d += w.d


@van(HOUT)
def fig_7(g):
    m = L_146[3]; K = [129, 711.5, 1294]; P = [k+d for k in K for d in (-485.5, -388.4, -291.3, -194.2, -97.1, 97.1, 194.2, 291.3, 388.4, 485.5) if 129 < k+d < 1800]; P = sorted({round(p, 1) for p in P}); v = m.b(129, 196, 1785, 541)
    v = v.union(m.rij('0,147 -8,153 B-12,163,-20,166,-30,172 B-42,180,-48,188,-48.5,200 0,200', P)).difference(m.d(210, 12.5, [p+s*48.5 for p in P for s in (-1, 1)])); klaver = unary_union([m.d(140, 26, K), m.d(172, 23, [k+d for k in K for d in (-24, 24)]), m.rij('-18,150 -30,190 -22,204 0,204', K)]); v = v.union(klaver)
    v = v.difference(unary_union([m.v(q, k) for k in K for q in ('-50,222 B-62,214,-58,200,-46,199 -26,190 B-22,196,-26,204,-34,207 -40,212 B-38,220,-44,224,-50,222', '50,222 B62,214,58,200,46,199 26,190 B22,196,26,204,34,207 40,212 B38,220,44,224,50,222')])).difference(m.d(173, 10.5, K[1:]))
    ster = lambda c: m.v([((60 if i % 2 == 0 else 29)*math.sin(i*math.pi/6), 441-(60 if i % 2 == 0 else 29)*math.cos(i*math.pi/6)) for i in range(12)], c); S_ = [420, 1002, 1586]
    v = v.union(m.rij('0,535 -60,535 -50,543 -54,558 -48,572 -36,574 -24,570 -18,582 0,593', S_)).difference(m.d(543, 11, [c+d for c in S_ for d in (-42, 42)]))
    haak = '-86,560 -86,515 B-86,480,-46,480,-43,500 B-42,514,-54,520,-58,509 -64,505 B-78,508,-72,540,-52,541 -36,545 -36,552 -44,560'; v = v.union(m.rij('0,535 -36,540 -38,552 -24,566 0,593', K)).difference(unary_union([m.v([(x*s, y) for x, y in pad(haak)], k) for k in K for s in (-1, 1)]))
    v = v.union(m.rij('0,535 -36,545 -38,552 -24,566 0,593', K)).difference(unary_union([ster(c) for c in S_])).difference(m.d(520, 10.5, K[1:])).intersection(m.b(129, 0, 1785, 700)); v = unary_union(max(delen(v), key=lambda d: d.area)) if v.geom_type != 'Polygon' else v
    hout_(g, v, 0, -DIK_146, [(m.p([(a, 541)])[0], m.p([(b, 541)])[0], 'ss') for a, b in ((234, 356), (484, 622), (818, 940), (1066, 1206), (1384, 1524), (1650, 1784))], 2.2, 0, ((0, 0), (1, 0)))
    lijst_146(g, m, 129, 1785, '0,295 32,298 32,309 26,312 B25,320,20,326,12,327 12,334 T-3:12,345 B10,347,8,353,6,357 0,358')


@van(HOUT)
def fig_8(g):
    m = R_146[0]; T = reeks_(125, 71.17, 24); K = reeks_(149, 242.6, 7); v = m.b(120, 116, 1766, 366).union(m.rij('0,73 B-8,88,-18,96,-24,98 -30,107 -35.6,113 -35.6,120 0,120', T)).difference(m.d(121, 9.5, [t+35.6 for t in T]))
    boog = [m.v([(0, 420), *[(x-121.3, 332+33*((x-121.3)/90)**2) for x in range(31, 215, 9)], (0, 420)], k+121.3) for k in K]; v = v.difference(unary_union(boog)).difference(m.rij('0,366 -60,366 -60,420 0,420', [k+121.3 for k in K])).union(m.rij('0,360 -31,362 -30,368 -48,386 -23,410 0,383', K))
    v = v.difference(m.rij('-62,304 0,334', K[1:])).difference(m.v('0,304 60,304 0,334', 152)).intersection(m.b(120, 0, 1766, 600)); bord_146(g, v); lijst_146(g, m, 120, 1766, '0,163 70,183 64,200 50,205 20,212 B20,222,16,230,12,232 12,240 T-5:12,256 0,262', 1)


@van(HOUT)
def fig_9(g):
    m = R_146[0]; T = reeks_(127.6, 140.5, 12); v = m.b(120, 657, 1765, 900).union(m.rij('0,606 -28,632 -22,644 -31,652 -42,647 -50,660 0,660', reeks_(128, 280, 6)))
    v = v.union(m.b(120, 899, 1765, 957)).difference(m.rij('0,888 -9,889 -12,902 B-34,904,-56,926,-68,957 -68,970 0,970', [t+70.2 for t in T])).difference(m.d(865, 12, T[1:])).intersection(m.b(120, 0, 1765, 958)); bord_146(g, v)
    lijst_146(g, m, 120, 1092, '0,718 58,732 55,748 25,755 20,765 20,775 T-3:20,787 2,800', 1, 42)


@van(HOUT)
def fig_10(g):
    m = R_146[1]; O = reeks_(120, 147.4, 12); T = [o+73.7 for o in O[:11]]; v = m.b(120, 98, 1763, 392).union(m.rij('-65,100 -62,85 -47,83 A0,83,0,36,+', reeks_(120, 516, 4)))
    v = v.difference(m.rij('0,308 -8,322 -30,345 -37,341 -43,352 -37,360 -44,366 -73,392 -73,400 0,400', O)).difference(m.d(312, 13, O[1:])).difference(m.d(312, 9, T)).difference(m.d(82, 11, reeks_(636, 516, 3))).intersection(m.b(120, 0, 1763, 999)); bord_146(g, v)
    lijst_146(g, m, 120, 1064, '0,157 48,170 58,178 T-3:56,189 45,195 20,203 B20,216,14,226,14,232 22,240 22,246 0,247', 1, -28)


@van(HOUT)
def fig_11(g):
    m = R_146[1]; T = reeks_(117.7, 145.2, 12); v = m.b(120, 780, 1785, 934).union(m.rij('0,736 -22,757 -46,757 -46,782 0,782', reeks_(114, 291, 6)))
    v = v.union(m.rij('0,930 -72.6,930 -38,969 -47,974 B-60,990,-54,1008,-36,1011 -31,1022 -20,1026 B-12,1034,-6,1044,-5,1057 0,1057', T)).difference(m.d(992, 11.5, T[1:])).intersection(m.b(120, 0, 1785, 1100))
    G = unary_union([LineString(m.p([(-66, 886), (0, 949), (66, 886)], t)).buffer(.45, join_style=2) for t in T]+[LineString(m.p([(-22, 886), (0, 907), (22, 886)], t)).buffer(.45, join_style=2) for t in T]); bord_146(g, v, G); lijst_146(g, m, 120, 1785, '0,806 32,810 32,826 26,829 B25,838,20,848,12,850 12,868 T-3:12,880 B10,881,8,886,6,888 0,889')


@van(HOUT)
def fig_12(g):
    m = R_146[2]; O = reeks_(172, 102.25, 17); T = reeks_(-33, 205.4, 10); v = m.b(120, 157, 1812, 437).union(unary_union([m.rij('0,127 -28,158 0,158', T), *[m.v([(x, 157-32*(1-(x/74.7)**2)) for x in range(-75, 76, 10)]+[(75, 160), (-75, 160)], t+102.7) for t in T]]))
    v = v.difference(m.rij('0,340 -3,351 B-6,360,-14,366,-20,371 -31,389 B-36,402,-44,420,-51.1,438 -51.1,450 0,450', O)).difference(m.d(338, 13, O)).difference(m.d(380, 8, [o+d for o in O for d in (-26, 26)])).difference(m.d(352, 8, [o+51.1 for o in O])).intersection(m.b(120, 0, 1812, 999)); bord_146(g, grote(v, 1))
    lijst_146(g, m, 120, 1116, '0,196 40,200 40,215 32,218 B30,232,24,244,14,246 14,268 T-5:14,286 B12,288,9,296,6,300 0,301', 0, -32)


# ---- 13 en 14: vlakke planken met een ingestoken lijn die de rand en de openingen volgt ----
def omlijnd_(g, m, v, los, d, x0, x1, y0, y1):
    """Een plank uit een doorlopend patroon, afgezaagd op x0 en x1; de rand en de openingen worden op afstand d door een groef gevolgd, behalve de losse openingen `los`."""
    G = unary_union([LineString(r.coords).buffer(.42, join_style=2) for e in delen(v.buffer(-d, join_style=2)) for r in (e.exterior, *e.interiors)]).difference(m.b(-999, y0, 9999, y1)).difference(los.buffer(.8)); stuk = m.b(x0, -99, x1, 1999); bord_146(g, v.difference(los).intersection(stuk), G.intersection(stuk), .9)


@van(HOUT)
def fig_13(g):
    m = Vel146(9.25, 620, 970); x0, x1 = 46, 1803; T, D = reeks_(46, 292.7, 9, -1), reeks_(266, 292.7, 8, -1); a, b = T[0], T[-1]
    v = m.v([p for t in T for p in ((t, 56), (t+146.3, 200))]+[(b+146.3, 500), (a, 500)]).union(m.v([(a, 500), (b, 500), *[p for d in D[::-1] for p in ((d+73, 884), (d, 822), (d-73, 884), (d-146.3, 806))]])).intersection(m.b(a+20, 0, b-20, 999)).difference(m.rij('0,196 -72,276', [t+146.3 for t in T])).difference(m.rij('0,658 -74,733 0,808', D[1:]))
    omlijnd_(g, m, max(delen(v), key=lambda d: d.area), m.rij('0,154 -46,200 0,246', T), 2.6, x0, x1, 330, 612)
    hout_(g, m.b(x0, 336, x1, 480), 1.6, 0); [hout_(g, m.b(x0, a, x1, b), 3, 1.6) for a, b in ((341, 372), (444, 478))]; [g.knop(m.x0+t/m.k, m.y0+408/m.k, 2, 'k1+1 r1', 1.6, N) for t in T[2:7]]
    hout_(g, m.b(x0, 480, x1, 540).union(m.rij('-54,538 0,586', reeks_(143, 107.6, 18, -1))).intersection(m.b(x0, 0, x1, 999)), 1.2, 0); hout_(g, m.b(x0, 604, x1, 611), .7, 0)


@van(HOUT)
def fig_14(g):
    m = Vel146(9.0244, 835, 970); x0, x1 = 48, 1752; T, D = reeks_(48, 394, 7, -1), reeks_(245, 394, 7, -1); v = m.b(-300, 156, 2300, 784).union(m.rij('0,58 -98,156 0,156', T)).union(m.rij('0,876 -92,784 0,784', T)).difference(m.rij('0,150 -28,150 -28,158 -56,208 0,262', D)).difference(m.rij('0,790 -68,712', D))
    omlijnd_(g, m, max(delen(v), key=lambda d: d.area), m.rij('0,210 -48,256 0,302', T).union(m.rij('0,594 -50,642 0,692', T)), 3., x0, x1, 330, 660)
    hout_(g, m.b(x0, 344, x1, 480), 1.6, 0); [hout_(g, m.b(x0, a, x1, b), 3.2, 1.6) for a, b in ((345, 380), (458, 480))]; hout_(g, m.b(x0, 392, x1, 402), 2.4, 1.6); [g.knop(m.x0+t/m.k, m.y0+430/m.k, 1.9, 'k1+1 r.9', 1.6, N) for t in reeks_(245, 197, 8)]
    hout_(g, m.b(x0, 480.5, x1, 542).union(m.b(x0, 541, x1, 570).difference(m.rij('-14,541 -14,580', reeks_(68, 102.3, 17)))), 1.2, 0)


@van(HOUT)
def fig_15(g):
    m = R_146[3]; K, LANG, W = reeks_(286, 328.9, 5), (286, 1601.6), reeks_(121.5, 328.9, 6); v = m.b(120, 115, 1770, 490)
    onder = '0,480 -98,480 B-98,500,-92,508,-82,509 -60,505 -40,498 -32,508 -21,498 -10,509 0,498'; v = v.union(m.rij(onder, W))
    geul = '-68,520 -66,470 -66,404 B-66,382,-38,380,-36,396 B-36,406,-44,410,-50,407 -51,431 -44,440 -51,450 -51,480 -35,480 -33,470 -24,472 -20,480 -20,520'; v = v.difference(m.b(120, 480, 1770, 520).difference(m.rij(onder, W))).difference(unary_union([m.v([(x*s, y) for x, y in pad(geul)], c) for c in K for s in (1, -1)]))
    kort, lang = '0,470 -26,470 -23,480 -17,482 B-14,496,-6,502,0,514', '0,462 -20,462 -35,482 B-26,506,-18,520,-14,574 -8,584 0,591'; v = v.union(m.rij(kort, [c for c in K if c not in LANG])).union(m.rij(lang, LANG))
    v = v.difference(m.d(440, 12, K)).difference(m.rij('-15,376 -6,388 -3.4,392 -3.4,440 0,440', K)).difference(m.d(440, 17, W[1:])).difference(unary_union([m.b(w+s*37-23, 437, w+s*37+23, 443) for w in W for s in (-1, 1)])).difference(m.d(440, 7.5, [w+d for w in W for d in (-64, 64)])).intersection(m.b(120, 0, 1770, 999)); v = unary_union([d for d in delen(v) if d.area > 40])
    G = m.d(440, 25, W[1:]).difference(m.d(440, 21, W[1:])); bord_146(g, v, G)
    lijst_146(g, m, 120, 828, '0,173 44,177 44,186 36,189 T-3:36,198 28,201 B27,210,22,218,14,220 14,262 9,265 9,276', 0, -34); hout_(g, m.b(120, 275, 782, 300).union(m.b(120, 299, 782, 322).difference(unary_union([scale(m.d(322, 17, [c]), 1, 1.35, origin=(0, m.y0+322/m.k)) for c in reeks_(144, 40.5, 16)]))), 2.2, 0)


# ---- 16: sierplank met een doorbroken rank, een medaillon en hangende stijlen ----
@van(HOUT)
def fig_16(g):
    m, q = R_146[3], Vel146(8.6047, 610, 1400); c = 1766; sp = lambda v: scale(v, -1, 1, origin=(q.x0+c/q.k, 0)); vl = lambda P: q.v(vloei(P, 5)); RAND = 118
    top = ['408,118 520,118 B480,130,440,150,414,186', '620,118 722,118 B756,132,762,164,742,188 B726,160,692,136,640,126', '788,118 858,118 B832,126,812,136,800,152', '908,118 1012,118 B1002,150,970,166,940,140', '1034,118 1112,118 B1080,138,1062,160,1046,186 B1044,160,1040,140,1034,118', '1234,120 1392,120 B1362,136,1340,150,1324,176 B1306,150,1276,136,1234,120', '1438,120 1580,120 B1592,146,1582,170,1564,186 B1552,160,1520,146,1480,140']
    A = [(590, 190), (545, 181), (505, 191), (482, 218), (478, 250), (492, 278), (515, 292), (536, 284), (540, 268), (528, 256), (519, 240), (536, 236), (562, 222), (590, 200)]; B = [(604, 188), (642, 201), (682, 236), (722, 281)]; B2 = [(722, 281), (695, 264), (670, 259), (650, 268)]; B3 = [(650, 268), (643, 244), (622, 226), (602, 208)]
    E = [(832, 262), (868, 274), (905, 262), (930, 238), (944, 222)]; E2 = [(1008, 214), (965, 256), (920, 288), (880, 297), (835, 286), (802, 256), (794, 226), (808, 207), (830, 204), (847, 218), (840, 232), (822, 233), (832, 262)]
    s = lambda P, d: [(x+d, y+4*(d > 0)) for x, y in P]; gat = [q.v(t) for t in top]
    for d in (0, 611): gat += [vl(s(A, d)), q.v(vloei(s(B, d), 5)+vloei(s(B2, d), 5)+vloei(s(B3, d), 5))]
    for d in (0, 577): gat.append(q.v(vloei(s(E, d), 5)+vloei(s(E2, d), 5)))
    rand = ['410,100', '410,262', 'B418,290,430,312,440,322', '446,376', '466,376', 'B480,352,500,348,512,364', 'B560,382,620,360,652,336', 'B684,330,700,350,712,378', 'B736,352,744,330,750,308', 'B790,350,840,378,890,375', 'B930,366,950,346,960,334', '970,373 986,373', 'B1000,330,1010,300,1032,290', 'B1056,300,1046,330,1030,346', 'B1040,384,1090,390,1128,350', 'B1170,376,1230,362,1264,332', '1272,376 1300,380', 'B1326,362,1336,320,1338,296', 'B1376,350,1440,382,1512,372', '1540,360', 'B1560,392,1590,380,1616,344', '1766,344 1766,100']
    band = q.v(' '.join(rand)).difference(unary_union(gat)); schijf = Point(q.x0+c/q.k, q.y0+280/q.k).buffer(158/q.k, 24); band = band.union(sp(band)).union(box(*q.b(1700, 100, 1840, 300).bounds)); eind = q.b(410, 60, 520, 120).union(q.v(' '.join(rand[:7])+' 652,100')).difference(unary_union([gat[0], gat[7]]))
    P1, P2 = 271, 2*c-271; stijl = '0,60 -141,60 -141,396 B-186,404,-204,450,-190,492 B-180,526,-150,528,-140,508 B-120,482,-84,484,-66,506 B-42,530,-36,566,-32,634 B-70,634,-100,672,-84,706 -72,722 -52,731 -48,755 B-26,768,-12,786,-8,820 0,822'
    v = unary_union([m.b(120, 888, 1780, 1140), band, translate(eind, (P2-P1)/q.k, 0), q.rij(stijl, [P1, P2])]).intersection(m.b(90, 0, 1780, 1600)); v = v.union(schijf)
    paneel = '0,116 -60,116 -60,400 -26,428 0,492'; dons = grote(unary_union(lijnwerk(B_146, 'stijl16', (632, 1412, 651, 1458), klein=1.2, sluit=.12)).intersection(q.v(paneel, P1, 1)), 1.5); K = translate(dons, (P2-P1)/q.k, 0)
    klaver = unary_union([Point(q.x0+(c+x)/q.k, q.y0+(280+y)/q.k).buffer(23/q.k) for x, y in ((-36, 0), (36, 0), (0, -36), (0, 36))]+[q.b(c-20, 260, c+20, 300)]); mid = schijf.centroid; ring = lambda a, b: mid.buffer(a/q.k, 24).difference(mid.buffer(b/q.k, 24))
    bord_146(g, v.difference(klaver), unary_union([dons, K, ring(84, 78), ring(66, 61), ring(158, 154).difference(q.b(0, 0, 3000, 118))]), 1.6)
    lijst_146(g, m, 120, 1780, '0,910 44,914 44,926 36,929 B35,938,28,946,20,947 20,952 B16,954,12,964,8,968 0,969'); lijst_146(g, m, 120, 1780, '0,1084 16,1088 T-6:16,1120 14,1122 B14,1132,8,1143,4,1147 0,1148')
    for x in reeks_(189, 353.2, 5): p = m.p([(x, 1018)])[0]; g.knop(*p, 37/m.k, 'r1+3 k1.6+1.4 r1.4-1.6 k3+1.8 r1.8', 0, N); g.vlak(box(p[0]-.5, p[1]-2.6, p[0]+.5, p[1]+2.6), 5.2, 0, ZWART)


# ---- 17 en 18: staande plankjes met een lijst eroverheen ----
@van(HOUT)
def fig_17(g):
    m = L_146[3]
    for c in reeks_(214.6, 188.3, 4):
        v = m.v('0,900 -40,927 -82,927 -93.4,940 -93.4,1210 B-93,1250,-76,1270,-46,1274 -28,1275 B-32,1300,-42,1322,-62,1335 B-52,1350,-38,1350,-29,1344 B-24,1370,-12,1390,0,1413', c, 1).union(m.d(895, 53, [c])).difference(m.d(895, 11, [c])).difference(m.d(1325, 10, [c])); bord_146(g, v, ri=((0, 0), (0, 1)))
    lijst_146(g, m, 120, 878, '0,1031 28,1034 28,1050 22,1054 B21,1068,16,1084,8,1086 8,1092 T-12:8,1124 B12,1138,8,1150,6,1157 0,1158')


@van(HOUT)
def fig_18(g):
    m = L_146[3]; E = reeks_(1047.5, 183.6, 5)
    for i, c in enumerate(reeks_(1139.3, 183.6, 4)):
        v = m.v('0,875 -40,949 -28,957 B-24,976,-30,996,-48,998 -62,996 -76,1008 B-60,1014,-54,1034,-62,1058 -91,1104 -91,1386 -82,1403 -62,1402 B-42,1402,-34,1428,-58,1444 -57,1460 B-32,1460,-14,1480,-10,1510 0,1513', c, 1); hart = '0,1062 B-12,1088,-34,1098,-34,1116 B-34,1140,-8,1140,0,1114'
        v = v.difference(m.v(hart, c, 1)).difference(m.d(1387, 13, [c])).difference(m.d(1152, 13, E[i:i+2])).difference(m.d(1332, 16, E[i:i+2])); bord_146(g, v, ri=((0, 0), (0, 1)))
    lijst_146(g, m, 1047.5, 1782, '0,1185 26,1188 26,1204 18,1207 18,1224 T-4:18,1238 B17,1240,14,1250,8,1254 8,1264 12,1267 12,1280 0,1283')


@blad(B_146, 'Sierplanken', (-24, 13), 1642)
def _(b, H):
    g = Gevel(b, H, B_146)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18): f(g)
