"""Deel I, plaat 36: vensters, deuren en togen in veelkleurige baksteen."""
from i_06_bekleedingen import *


class Muur(Metsel):
    """Baksteenmuur met banden, vakken en losse stenen in een andere kleur; de lagen lopen overal door."""
    def __init__(s, g, vak, lagen_, strek=17.2, mat=GEEL): super().__init__(g, vak, lagen_, (vak[2]-vak[0])/strek); s.h, s.strek, s.mat, s.zones = (vak[3]-vak[1])/lagen_, strek, mat, []

    def laag(s, y): return s.vak[1]+round((y-s.vak[1])/s.h)*s.h

    def zone(s, *vakken, mat=BAK, uit=0):
        """Vakken in een andere steen; rechthoeken schuiven naar de dichtstbijzijnde voeg."""
        for v in vakken: s.zones.append((box(v[0], s.laag(v[1]), v[2], max(s.laag(v[3]), s.laag(v[1])+s.h)) if len(v) == 4 and not hasattr(v[0], '__len__') else s.g.vorm(v), mat, uit))

    def spiegel(s, c, *vakken, **k): s.zone(*[w for x0, y0, x1, y1 in vakken for w in ((x0, y0, x1, y1), (2*c-x1, y0, 2*c-x0, y1))], **k)

    def los(s, x0, y, x1, mat=ZWART, uit=.5, n=1): y0 = s.laag(y); s.steen((x0+.3, y0+.4, x1-.3, y0+n*s.h-.4), uit, mat, 12)

    def patroon(s, cx, y, rijen_, mat=ZWART, uit=.5):
        """Een figuur van losse stenen om de as cx: per laag de halve breedte, of [(van, tot), …] vanaf de as."""
        for i, r in enumerate(rijen_):
            for a, e in ([(-r, r)] if not hasattr(r, '__len__') else r):
                if e > a: s.los(cx+a, y+i*s.h, cx+e, mat, uit)

    def ketting(s, x0, x1, y0, y1, n, mats=(ZWART, GEEL), uit=.8):
        """n stenen boven elkaar in wisselende kleur, als rand van een opening."""
        d = (y1-y0)/n; s.gat.append(box(x0-.4, y0, x1+.4, y1)); [s.g.vlak((x0+.2, y0+i*d+.3, x1-.2, y0+(i+1)*d-.3), uit, 14, mats[i % len(mats)]) for i in range(n)]; s.g.vlak((x0, y0, x1, y1), uit-1.2, 12, MORTEL)

    def kleurboog(s, cx, cy, r0, r1, n, mats, a0=180, a1=0, uit=.8, ry=1., rug=None):
        """Boog van n wigvormige stenen in wisselende kleur; een mat als (mat, r0, r1, uit) geeft een steen met een eigen maat."""
        vorm = Polygon([*cirkelboog(cx, cy, r1, a0, a1, r1*ry, 3), *cirkelboog(cx, cy, r0, a1, a0, r0*ry, 3)]).buffer(0); s.gat.append(vorm.buffer(.4))
        for i in range(n):
            t = mats[i % len(mats)]; t, p, q, u = t if hasattr(t, '__len__') else (t, r0, r1, uit); s.g.boogstenen(cx, cy, p, q, 1, u, a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n, .9, t, 14, ry=ry)
        s.g.vlak(vorm, uit-1.4, 12, MORTEL)

    def kleurstrek(s, x0, x1, y0, y1, n, mats, hel=.3, uit=.8):
        """Hanenkam van n stenen in wisselende kleur."""
        c = (x0+x1)/2; k = lambda x, y: x+(x-c)*hel*(y1-y)/(y1-y0); vorm = Polygon([(k(x0, y0), y0), (k(x1, y0), y0), (x1, y1), (x0, y1)]); s.gat.append(vorm.buffer(.4))
        for i in range(n):
            a, e = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n; s.g.vlak(Polygon([(k(a, y0), y0), (k(e, y0), y0), (e, y1), (a, y1)]).buffer(-.4, join_style=2), uit, 14, mats[i % len(mats)])
        s.g.vlak(vorm, uit-1.4, 12, MORTEL)

    def klaar(s, diep=16):
        g, gat = s.g, list(s.gat); x0, y0, x1, y1 = s.vak; heel = box(*s.vak)
        for v, mat, uit in reversed(s.zones):
            v = v.intersection(heel)
            if v.is_empty: continue
            a, b, c, d = v.bounds; b, d = y0+math.floor((b-y0)/s.h+.02)*s.h, y0+math.ceil((d-y0)/s.h-.02)*s.h; g.baksteen((a, b, c, d), round((d-b)/s.h), s.strek, gat, uit, .9, mat, diep+uit, v, rest=.02)
            gat.append(unary_union([affinity.translate(v, k) for k in (-.5, 0, .5)]))
        g.baksteen(s.vak, s.n, s.strek, gat, 0, .9, s.mat, diep, rest=.02)


def vleugel_(g, v, panelen, uit=-12, mat=HOUT, w=3, diep=6, veld=1.4, leden_=None, passend=False):
    """Schrijnwerk: een deurvleugel of beschot met panelen; elk paneel heeft een lijstje en een verhoogd veld; met passend krijgt een laag paneel een smaller lijstje."""
    vormen = [g.vorm(p) for p in panelen]; g.vlak(v, uit, diep, mat, vormen); breed = w
    for p in vormen:
        w = min(breed, int(2.5*min(p.bounds[2]-p.bounds[0], p.bounds[3]-p.bounds[1]))/10) if passend else breed; q = p.buffer(-w, join_style=2); g.vlak(p.buffer(.4, join_style=2), uit-3.2, diep-3.2, mat)
        for d in delen(q):
            d = d.simplify(.05); g.lijst(list(d.exterior.coords)[:-1] if not d.exterior.is_ccw else list(d.exterior.coords)[:-1][::-1], leden_ or f'o{w}+2.4', uit-2.6, 1, mat, 6-uit)
            if veld and d.buffer(-2.2, join_style=2).area > 8: g.vlak(d.buffer(-2.2, join_style=2), uit-3.2+veld, 2, mat)


def ruit_(g, v, roeden=(), regels=(), stijl=3.4, uit=-10, diep=8, r=1.6, mat=HOUT):
    """Raam in een opening van willekeurige vorm: kozijn, roeden op x, regels op y (of met een eigen dikte als (plaats, dikte))."""
    v = g.vorm(v); bin_ = v.buffer(-stijl, join_style=2); x0, y0, x1, y1 = v.bounds; g.vlak(v, uit, diep, mat, [bin_]); dik = lambda q: q if hasattr(q, '__len__') else (q, r)
    for x, d in map(dik, roeden): [g.vlak(q, uit-.6+(d > 3), diep-1, mat, klein=.5) for q in delen(box(x-d/2, y0, x+d/2, y1).intersection(bin_.buffer(.5)))]
    for y, d in map(dik, regels): [g.vlak(q, uit-.8+(d > 3)*1.2, diep-1, mat, klein=.5) for q in delen(box(x0, y-d/2, x1, y+d/2).intersection(bin_.buffer(.5)))]
    g.vlak(bin_.buffer(.6), uit-4, diep-4, GLAS)


def hek_(g, x0, x1, y0, y1, n, uit=-6, r=1.6, leden_='r2+.8 r2-1 r4 t2+.6 r4 r2+1', mat=HOUT):
    """Een laag hekje van gedraaide spijlen tussen twee regels."""
    g.balusters(x0, x1, n, y1, y0, r, leden_, uit, mat)


@blad('039L', 'Vensters en deuren in baksteenbouw: negentien voorbeelden in gele, rode en donkere steen', (18, -6), 1484)
def _(b, H):
    g = Gevel(b, H)
    # 1: deur met zware waterlijst, tablet en een rand van wisselende stenen.
    c = 161; m = Muur(g, (60, 98, 260, 424), 76); m.gat += [box(111, 208, 211, 424), box(110, 142, 210, 168)]
    g.kroon(96, 226, 141.5, 'r5+3 k8+8 r7+2 r4-2 r4+4', 2, links=2, rechts=2, diep=1, mat=BAK); g.vlak((110, 142, 210, 168), .8, 14, ZWART, [box(114, 146, 206, 163.5)]); g.vlak((114, 146, 206, 163.5), -4, 9)
    g.lijst([(81, 226), (96, 226), (96, 193), (226, 193), (226, 226), (241, 226)], 'r3+5 k3+3 r2+3', 0, 0, BAK, 1); m.steen((97, 193.5, 225, 200), 1); m.kleurstrek(111, 211, 200, 208, 23, (ZWART, GEEL), .1)
    for x in (102, 211): m.ketting(x, x+9, 200, 422, 51)
    def deur1():
        vleugel_(g, (111, 208, 157, 412), [(123, 262, 146, 272.6), (120, 277, 153, 361), (120, 373, 152, 408)], w=4, passend=True); g.vlak((157, 208, 161, 421), -9.5, 6, HOUT); g.vlak((159.6, 208, 161, 421), -8, 6, HOUT)
        g.kroon(114, 156, 260, 'r3+2 k4+3 r2.5+1', -12, links=2, rechts=0, mat=HOUT, diep=16); g.kroon(114, 156, 369, 'r2+1.5 k2+1.5', -12, links=2, rechts=0, mat=HOUT, diep=16); g.vlak((111, 412, 157, 421), -10.5, 6, HOUT)
        g.knop(135, 234, 13.5, 'r1.4+2.4 r2 r1-1.6 r2.4-.6 r5 r1+1.6', -12, HOUT); bloem(g, 135, 234, 6.5, 6, -10, HOUT, 1); g.kroon(114, 156, 218, 'r3+1.5 k3+2', -12, links=2, rechts=0, mat=HOUT, diep=16)
    beide(g, c, deur1); m.klaar(); g.vlak((60, 421, 260, 425), 3, 18)

    # 2: omlijsting van rode steen met getrapte kop en negblokken.
    c = 364; m = Muur(g, (281, 98, 446, 427), 76); m.gat.append(box(322, 183, 406, 357)); m.zone((281, 112, 446, 139), (353, 139, 376, 149), (333, 149, 395, 157), (314, 157, 414, 161), (281, 161, 446, 183))
    m.spiegel(c, (307, 183, 322, 357), *[(296, y, 322, y+22) for y in (205, 249, 292, 335)]); m.zone((281, 357, 446, 372), uit=2); m.zone((295, 372, 433, 418), uit=2); m.zone((291, 418, 437, 427), uit=4)
    g.kroon(281, 446, 127, 'r3+2 k3+2 r2.4', 2, links=0, rechts=0, diep=1, mat=BAK); m.gat.append(box(322, 174, 406, 183.4)); g.vlak((322, 174, 406, 183), -.4, 14, MORTEL); [g.vlak((322+84*i/20+.4, 174.4, 322+84*(i+1)/20-.4, 183), 1, 14, BAK) for i in range(20)]
    g.kroon(281, 446, 373, 'r3+2 k3+3 r3', 2, links=0, rechts=0, diep=1, mat=BAK); ruit_(g, (322, 183, 406, 357), [(364, 4)], [(222, 3)], 4)
    for i, (d, w) in enumerate((((-4.5, 4.5), ()), (((-15, -6.5), (6.5, 15)), (-6.5, 6.5)), (((-26, -20), (-4.5, 4.5), (20, 26)), ((-20, -4.5), (4.5, 20))), (((-15, -6.5), (6.5, 15)), (-6.5, 6.5)), ((-4.5, 4.5), ()))):
        for l, mat in ((d, ZWART), (w, N)):
            for a, e in ([l] if l and not hasattr(l[0], '__len__') else l): m.los(c+a, 379+i*m.h, c+e, mat, 2.6)
    m.klaar()

    # 3: dezelfde opzet met een rand van wisselende stenen en drie kantelen.
    c = 550; m = Muur(g, (467, 98, 632, 427), 76); m.gat.append(box(508.5, 183, 591.5, 357)); m.zone((467, 112, 632, 126), (501, 149, 519, 157), (540, 149, 561, 157), (581, 149, 600, 157), (501, 157, 600, 174), (482, 161, 500, 183), (600, 161, 618, 183))
    m.spiegel(c, (490, 183, 500, 357), *[(482, y, 500, y+22) for y in (205, 249, 292, 335)]); m.zone((467, 357, 632, 372), uit=2); m.zone((482, 372, 618, 418), uit=2); m.zone((478, 418, 622, 427), uit=4)
    g.kroon(467, 632, 132, 'r3+2 k3+2 r2.4', 0, links=0, rechts=0, diep=1, mat=BAK); g.kroon(467, 632, 373, 'r3+2 k3+3 r3', 2, links=0, rechts=0, diep=1, mat=BAK); m.kleurstrek(508.5, 591.5, 174, 183, 21, (GEEL, ZWART), .1)
    for x in (500, 591.7): m.ketting(x, x+8.3, 178, 357, 41)
    for x in (504, 596): m.patroon(x, 379, (4.5, 8.6, 4.5, 9, 4.5), uit=2.6)
    m.patroon(550.5, 383.4, (4.5, 9, 4.5), uit=2.6); ruit_(g, (508.5, 183, 591.5, 357), [(550, 4)], [(222, 3)], 4); m.klaar()

    # 4: venster met geveltop, makelaar en een doorgaande band.
    c = 743.5; m = Muur(g, (654, 98, 830, 427), 76); m.gat.append(box(698, 190, 789, 392)); m.zone([(676, 157), (c, 128), (811, 157)], uit=2); m.zone((678, 165, 809, 190), uit=2); m.zone((681, 190, 698, 218), (789, 190, 806, 218), uit=2)
    m.zone((654, 217, 698, 230), (789, 217, 830, 230)); m.zone((654, 230, 698, 236), (789, 230, 830, 236), mat=ZWART, uit=1); m.spiegel(c, *[(684 if i % 2 else 688, 236+i*m.h*2, 698, 236+(i+1)*m.h*2) for i in range(18)]); m.zone((654, 395, 830, 404))
    g.lijst([(663, 150), (c, 122.5), (824, 150)], 'r2+6 k3+4 r2', 2, 2, BAK, 1); g.kroon(681, 806, 165, 'r2+2 k4+5 r2.5', 2, links=2, rechts=2, diep=1, mat=BAK); g.vlak([(728, 141), (731, 120), (736, 109), (743.5, 105), (751, 109), (756, 120), (759, 141), (743.5, 148)], 11, 10, BAK)
    palmet(g, c, 134, 20, 25, 7, 11, BAK); krul(g, 737, 139, 4.6, -1, 0, 1.3, .24, uit=11, mat=BAK); krul(g, 750, 139, 4.6, 1, 0, 1.3, .24, uit=11, mat=BAK); m.gat.append(box(698, 181, 789, 190.4)); g.vlak((698, 181, 789, 190), 1.6, 14, MORTEL); [g.vlak((698+91*i/24+.4, 181.4, 698+91*(i+1)/24-.4, 190), 3, 14, BAK) for i in range(24)]
    g.kroon(654, 830, 408, 'r2+3 k2.4+2', 0, links=0, rechts=0, diep=1, mat=BAK); m.zone((654, 412, 830, 415.5), mat=ZWART); [g.vlak((654+i*9.78+1, 408, 654+i*9.78+6, 413), 3, 3, BAK) for i in range(18)]
    ruit_(g, (698, 190, 789, 352), [(c, 6)], [(232, 3.4)], 4.4); g.kroon(698, 789, 356, 'r2+1.4 r2.4+1', -9, links=0, rechts=0, mat=HOUT, diep=14); g.vlak((698, 355, 789, 392), -10, 7, HOUT, [box(702, 361, 739, 374), box(748, 361, 785, 374)]); g.vlak((699, 358, 788, 377), -14, 3, HOUT); g.vlak((740.5, 352, 746.5, 390), -7, 6, HOUT)
    [g.zet(HOUT, 7, x, round(H-367.5, 1), [6, 12, 6, 10, 4.2, 9.4, 4.2, 12]) for x in (708, 720.5, 733, 754, 766.5, 779)]; [g.vlak(v, -8.6, 4, HOUT) for v in ((702, 379.5, 739, 386), (748, 379.5, 785, 386))]; g.kroon(696, 791, 396, 'r2+4 r2.4+1', 0, links=2, rechts=2, diep=2); m.klaar()

    # 5: venster met toog, tandlijst en getrapte bekroning in een gestreepte muur.
    c = 941; m = Muur(g, (852, 98, 1028, 427), 76); cx, cy, r, a = m.segment(894, 988, 204, 200); op = Polygon([(988, 392), (894, 392), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=1.5)]); m.gat.append(op)
    for y, h in ((115, 6), (119.4, 18), (123.7, 28), (128, 40), (132.4, 52), (136.7, 64)): m.zone((c-h, y, c+h, y+4.3), uit=2)
    m.zone((880, 165, 1003, 203), uit=2); [m.spiegel(c, (852, y, 894.5, y+17.3)) for y in (204, 239, 273.6, 308.2, 343, 378)]; m.spiegel(c, (852, 217, 894.5, 221.5), (852, 252, 894.5, 256.3), mat=ZWART); m.zone((852, 413, 1028, 427), uit=2)
    m.kleurboog(cx, cy, r+.5, r+20, 24, (ZWART, GEEL), 90+a*1.03, 90-a*1.03, 2.8); g.kroon(880, 1002, 149, 'r3+7 k4+4 r2+1', 2, links=2, rechts=2, diep=1, mat=BAK); g.kroon(880, 1002, 165, 'r2.4+2.4 r3+1.6', 2, links=2, rechts=2, diep=1, mat=BAK); g.vlak((878, 148, 1004, 160), 3.4, 1, BAK); [g.vlak((875+i*12.95-4, 149, 875+i*12.95+4, 158), 10, 8, BAK) for i in range(1, 11)]
    boven = op.intersection(box(800, 100, 1100, 353)); ruit_(g, boven, [(c, 6)], [(240.5, 3.4)], 4.4); g.kroon(894, 988, 357, 'r2+1.4 r2.4+1', -9, links=0, rechts=0, mat=HOUT, diep=14); g.vlak((894, 356, 988, 392), -14, 3, HOUT); g.vlak((938, 352, 944, 391), -7, 6, HOUT); [g.vlak(v, -8.5, 4, HOUT) for v in ((894, 357, 988, 362), (894, 378, 988, 384))]; g.kroon(894, 988, 391, 'r3+1.6 r2.4+1', -9, links=0, rechts=0, mat=HOUT, diep=14)
    for x0, x1 in ((899, 937), (945, 983)): hek_(g, x0, x1, 362, 378, 5, -10)
    g.kroon(896, 986, 411, 'r3+3 k5+5 r3+1.4 p3-6', 2, links=2, rechts=2, diep=1); m.klaar()

    # 6: breed venster onder een kap van natuursteen op baksteen kraagstukken.
    c = 174; m = Muur(g, (63, 448, 282, 752), 71); cx, cy, r, a = m.segment(113, 235, 545, 535); op = Polygon([(235, 706), (113, 706), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=1.5)]); m.gat.append(op)
    m.kleurboog(cx, cy, r+.5, r+9, 26, (GEEL,), 90+a, 90-a, 1); m.kleurboog(cx, cy, r+9.4, r+17.6, 27, (GEEL,), 90+a, 90-a, 1); g.vlak([(164.5, 517.5), (183.5, 517.5), (182.5, 535.5), (165.5, 535.5)], 3, 4)
    g.lijst([(72, 514.5), (101, 514.5), (c, 485), (247, 514.5), (276, 514.5)], 'r9.6+13 r1.6+1.6 r1.6+1.6 r2+2', 0, 0, N, 1)
    def kraag6(): g.vlak((82, 514, 100, 520), 11, 12, BAK); g.vlak((82, 520, 100, 545), 9, 10, BAK); [g.vlak((82, 520.2+i*m.h, 100, 520.2+(i+1)*m.h-.9), 9.6, 2, BAK) for i in range(5)]; g.vlak((82, 545, 100, 549.6), 7.4, 8, BAK); g.vlak((83, 549.4, 99, 554), 5.2, 6, BAK); g.vlak((84, 553.8, 98, 558.4), 3, 4, BAK)
    beide(g, c, kraag6); ruit_(g, op, [(142, 4), (c, 9), (206, 4)], [(580, 7)], 4); g.kroon(100, 248, 723, 'r4+4 r3+2 k4+3 r3+1 p2-6', 0, links=2, rechts=2, diep=2)
    m.zone((104, 731, 244, 734), mat=BAK, uit=3); [g.vlak([(x-9, 734), (x+9, 734), (x+5.5, 740), (x-5.5, 740)], 3, 4, BAK) for x in (107, 140.5, 174, 207.5, 241)]; m.klaar()

    # 7: venster met toog en omlijsting van uitgemetselde koppen.
    c = 381; m = Muur(g, (303, 451, 457, 712), 60); cx, cy, r, a = m.segment(338, 424, 506, 496); op = Polygon([(424, 647), (338, 647), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=1.5)]); m.gat.append(op); m.kleurboog(cx, cy, r+.5, r+8, 19, (GEEL,), 90+a, 90-a, 1); m.kleurboog(cx, cy, r+8.4, r+16, 20, (GEEL,), 90+a, 90-a, 1)
    g.vlak((322, 471, 440, 479), 3, 4, BAK); [g.vlak((322+i*9.83+1.4, 471, 322+i*9.83+7, 477), 6, 6, GEEL) for i in range(12)]; g.kroon(322, 440, 471, 'r2+7 r2 r5+3', 0, links=2, rechts=2, diep=2, mat=BAK); [g.vlak(Point(c+i*18.4, 463).buffer(6.4, quad_segs=8).intersection(box(0, 0, 999, 463)), 9, 8, BAK) for i in range(-3, 4)]
    def strook7(): g.vlak((322, 479, 334.6, 689), .8, 2, ZWART); [g.vlak((322.4, 480+i*8.7, 334.2, 480+i*8.7+4), 4.4, 5, GEEL) for i in range(24)]; g.vlak((322, 484, 334.6, 515), 2.6, 3, BAK)
    beide(g, c, strook7); ruit_(g, op.buffer(-7, join_style=2).union(box(346, 600, 416, 646)), [(c, 4)], [(560, 3)], 4, -13); g.vlak(op, -9, 6, HOUT, [op.buffer(-7, join_style=2).union(box(345, 600, 417, 648))]); g.kroon(338, 424, 657, 'r3+4 k3+2 r3 p3-5', 0, links=2, rechts=2, diep=2); g.kroon(341, 421, 666, 'r3+2 k3+2 r2', 0, links=2, rechts=2, diep=2, mat=BAK)
    m.gat.append(box(338, 647, 424, 683)); g.vlak((338, 656, 424, 683), -6, 8, BAK); g.pijpen((346, 667, 417, 682), 7, -2, 4, .1, 1, BAK); g.kroon(303, 457, 711, 'r3+3 k3+2 p4-4', 0, links=0, rechts=0, diep=1, mat=BAK); m.klaar()

    # 8: venster met toog, kap op kraagstenen en een verdiept vak onder de dorpel.
    c = 553.5; m = Muur(g, (480, 451, 630, 712), 60); cx, cy, r, a = m.segment(519, 588, 511, 503); op = Polygon([(588, 644), (519, 644), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=1.5)]); m.gat.append(op); m.zone((480, 456, 630, 460.5), *[(x0, y, x1, y+4.4) for y in (634, 643, 674.6) for x0, x1 in ((480, 503), (603, 630))])
    m.kleurboog(cx, cy, r+.5, r+12.5, 15, (BAK, GEEL), 90+a*1.1, 90-a*1.1, 1)
    for x in (504, 588.6): m.ketting(x, x+14.4, 512, 644, 30, (BAK, GEEL))
    k = m.segment(505, 602, 497, 482); b = [q for q in cirkelboog(k[0], k[1], k[2], 90+k[3], 90-k[3], stap=2) if q[1] < 491.6]; o = math.sqrt(k[2]**2-(k[1]-493)**2); g.lijst([(488, 493), (k[0]-o, 493), *b, (k[0]+o, 493), (619, 493)], 'r1.6+5 r4.4+2 r1.4-2 r1.4+3', 0, 0, BAK, 1)
    def eind8(): g.vlak((495, 493, 508, 512), 5, 6, BAK); g.vlak((495, 512, 508, 517), 3, 4, BAK); g.knop(497, 489, 4.6, 'r1+2 t2+1 r1', 6, BAK)
    beide(g, c, eind8); palmet(g, c, 482, 17, 18, 5, 8, BAK); ruit_(g, op, [(c, 4)], [(556, 3)], 4); g.kroon(505, 602, 651, 'r2.4+4 r3 p2-3', 0, links=2, rechts=2, diep=2); g.kroon(505, 602, 657, 'r3+2 r2.6+2', 0, links=2, rechts=2, diep=2, mat=ZWART)
    m.gat.append(box(503.5, 656, 603.5, 671)); g.vlak((503, 656, 604, 671), -5, 8, BAK); g.vlak((525, 659.5, 582, 668), -3, 4, ZWART)
    def nis8(): g.vlak((504, 657.5, 514, 670.5), 1, 7, BAK); g.vlak([(515, 657.5), (524.5, 664), (515, 670.5)], -1.5, 5, GEEL)
    beide(g, c, nis8); g.kroon(480, 630, 698, 'r3+2 k3+2 r2+1 p4-3', 0, links=0, rechts=0, diep=1, mat=BAK); m.zone((480, 703, 630, 711.7), mat=ZWART); [g.vlak([(480+i*10+.6, 704), (480+i*10+8, 704), (480+i*10+5, 710.4), (480+i*10+.6, 708)], 3, 4, GEEL) for i in range(15)]; m.klaar()

    # 9: venster met toog en getande rand; onder de dorpel een fries en een vlechtwerk.
    c = 741; m = Muur(g, (654, 451, 826, 712), 60); cx, cy, r, a = m.segment(698, 784, 509, 499.5); op = Polygon([(784, 646), (698, 646), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=1.5)]); m.gat.append(op)
    m.zone((654, 460, 826, 465.5), (654, 695, 826, 704)); m.spiegel(c, *[(654, y, 669, y+4.4) for y in (497, 534.5, 571.5, 608, 644.5, 681.5)]); m.kleurboog(cx, cy, r+.5, r+8.4, 21, (BAK, GEEL), 90+a*1.04, 90-a*1.04, 1); m.kleurboog(cx, cy, r+8.8, r+13, 34, (GEEL, ZWART), 90+a*1.15, 90-a*1.15, 2)
    k = m.segment(676, 806, 497, 479); g.boog(k[0], k[1], k[2], 'r2.4+4 r2+1.4 r1.4-1.4 r2+2.6', 0, 90+k[3], 90-k[3], mat=BAK, zak=1)
    for x in (686, 784.6): m.ketting(x, x+11.4, 508, 646, 31, (BAK, GEEL))
    def rij9(): g.vlak((679, 508, 685.6, 646), .4, 1, ZWART); [g.vlak([(679, 509+i*9), (685.4, 509+i*9), (685.4, 513.6+i*9), (681, 513.6+i*9)], 3.4, 4, GEEL) for i in range(15)]
    beide(g, c, rij9); ruit_(g, op, [(c, 4)], [(556, 3)], 4); m.gat.append(box(677, 646, 805, 690)); g.vlak((677, 646, 805, 660), 0, 14, ZWART); g.vlak((696, 644.6, 786, 648), 4, 12); g.vlak((677, 648, 805, 650.4), 3, 4, GEEL); [g.vlak(poort(680.6+i*11.1, 688.6+i*11.1, 658.4, 654, 650), 2.4, 3, GEEL) for i in range(11)]; g.kroon(677, 805, 663, 'r2+2 r2+1', 0, links=2, rechts=2, diep=2, mat=ZWART)
    g.vlak((677, 662, 805, 690), -4, 8, GEEL); [ (g.vlak(LineString([(691.5+i*20, 662), (711.5+i*20, 686)] if s else [(711.5+i*20, 662), (691.5+i*20, 686)]).buffer(1.5, cap_style=2), -1+.5*s, 4, GEEL), g.vlak([(701.5+i*20, 667), (707.3+i*20, 674), (701.5+i*20, 681), (695.7+i*20, 674)], -2.4, 3, BAK)) for i in range(5) for s in (0, 1)]; g.vlak((677, 662, 690, 690), 0, 5, GEEL); g.vlak((792.5, 662, 805, 690), 0, 5, GEEL)
    g.kroon(654, 826, 698, 'r3+3 r2+1 p3-4', 0, links=0, rechts=0, diep=1, mat=ZWART); m.klaar()

    # 10: venster met toog, koordlijst en een borstwering met diamantblok.
    c = 937; m = Muur(g, (851, 451, 1024, 712), 60); cx, cy, r, a = m.segment(890, 984, 509, 497); op = Polygon([(984, 641), (890, 641), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=1.5)]); m.gat.append(op); m.kleurboog(cx, cy, r+.5, r+13, 23, (GEEL,), 90+a, 90-a, 1); m.kleurboog(cx, cy, r+13.4, r+20, 25, (GEEL, ZWART), 90+a, 90-a, 1.6)
    k = m.segment(886, 988, 489, 476); weg = [(868, 489.5), (886, 489.5), *cirkelboog(k[0], k[1], k[2], 90+k[3], 90-k[3], stap=2)[1:-1], (988, 489.5), (1006, 489.5)]; g.lijst(weg, 'r2.4+7 r3+1.4 r1.4-1', 0, 0, BAK, 1); L = LineString(weg); [bol(g, q.x, q.y-9, 5.4, 2.6, None, -34, 4, 5, mat=BAK) for q in (L.interpolate((i+.5)/19, normalized=True) for i in range(19))]
    def strook10(): [g.vlak((868.3, 506+i*4.35, 880.7, 506+i*4.35+3.6), 3, 4, BAK if i % 4 < 2 else GEEL) for i in range(31)]; g.vlak((868, 505, 881, 640.8), 1.6, 2, MORTEL); g.vlak((866, 500, 883, 505), 4, 5, BAK)
    beide(g, c, strook10); ruit_(g, op, [(c, 4)], [(556, 3)], 4); [g.vlak((890+94*i/24+.4, 640.8, 890+94*(i+1)/24-.4, 646), 2.4, 14, BAK) for i in range(24)]; g.kroon(884, 990, 651, 'r2+3 r2.4+1', 0, links=2, rechts=2, diep=2); m.gat.append(box(889, 641, 985, 688))
    g.vlak((889, 651, 985, 688), -6, 6, GEEL); g.kroon(889, 985, 656, 'r2.4+2 r2', -2, links=0, rechts=0, mat=ZWART, diep=12); g.vlak([(937, 654), (953, 670), (937, 686), (921, 670)], -2, 5, GEEL); g.vlak([(937, 661), (946, 670), (937, 679), (928, 670)], .6, 4, ZWART)
    def vlak10(): g.vlak((889, 655, 899, 688), 0, 6, BAK); g.vlak((900, 661, 905, 680), -2.4, 4, BAK); g.vlak([(909, 658), (913, 658), (919, 670), (913, 683), (909, 683)], -2.4, 4, GEEL)
    beide(g, c, vlak10); g.kroon(862, 1012, 697, 'r5+4 p3-3', 0, links=2, rechts=2, diep=2); g.kroon(851, 1024, 711.5, 'r3+3 r2+1 p3-4', 0, links=0, rechts=0, diep=1, mat=ZWART); m.klaar()

    # 11: deurtje met een rond bovenlicht, sluitsteen met bol en ruiten van rode en donkere steen.
    c = 173; m = Muur(g, (81, 778, 265, 1046), 62); cx, cy, r, a = m.segment(133, 213, 861, 853); op = Polygon([(213, 1007), (133, 1007), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=1.5)]); m.gat.append(op); m.zone((81, 778, 265, 795), (81, 889, 265, 902)); m.zone((81, 1000, 265, 1046), uit=3)
    m.gat.append(box(133, 1000, 213, 1046)); g.vlak((133, 1007, 213, 1046), -3, 16); g.kroon(133, 213, 1011, 'r3+2 r1', -3, links=0, rechts=0, diep=14)
    m.kleurboog(cx, cy, r+.5, r+16, 19, (BAK,), 90+a, 90-a, 1); m.kleurboog(cx, cy, r+16.4, r+25, 23, (BAK, ZWART), 90+a, 90-a, 1); g.vlak([(163.5, 828), (182.5, 828), (180.5, 853), (165.5, 853)], 5, 6); m.gat.append(box(158, 791, 191, 829)); g.vlak((158, 791, 191, 829), 0, 14)
    g.kroon(161, 185, 829, 'r3+2 k3+3 r3 p4-5', 5, links=2, rechts=2, diep=3); bol(g, 173, 804, 8, 8, None, 0, 8, 6); g.draai(173, 816, 4, 'r2+1 h3-2', 6)
    for y0, r_ in ((795, ((-9, 9), (-13, 13), (-8, 8))), (855, ((-7, 7), (-13, 13), (-15, 15), (-9, 9), (-5, 5))), (910, ((-5, 5), (-9, 9), (-13, 13), (-13, 13), (-9, 9), (-5, 5)))):
        for x in (98, 248): m.patroon(x, y0, [[u] for u in r_], BAK)
    for x in (98, 248): [m.los(x-4.6, y, x+4.6) for y in (812, 821, 830, 838.6, 847)]; m.los(x-4.6, 863.5, x+4.6, uit=1.6)
    m.spiegel(c, *[(x, y, x+9, y+4.3) for x in (81, 111, 126) for y in (885,)]); m.spiegel(c, (108, 991, 122, 995), (81, 995, 88, 1000), (104, 995, 124, 1000))
    g.vlak(op, -8, 8, HOUT, [Point(173, 875).buffer(15), box(141, 905, 166.5, 965), box(179.5, 905, 205, 965), box(141, 972, 166.5, 1001), box(179.5, 972, 205, 1001)]); g.kroon(133, 213, 900, 'r2.6+2 o6+4 r3+1', -8, links=0, rechts=0, mat=HOUT, diep=16); g.vlak((171, 900, 175, 1007), -6, 6, HOUT)
    g.boog(173, 875, 14, 'r1.6+1 t3+1.6 r1.4+1', -9, 450, 90, mat=HOUT); g.vlak(Point(173, 875).buffer(15), -13, 3, GLAS); [g.lijst(w, 'r1.4+1.6 r1', -8.4, 1, HOUT, 1) for w in ([(141, 868), (141, 884), (156, 884), (153, 868)], [(193, 868), (190, 884), (205, 884), (205, 868)])]
    for x0, x1 in ((141, 166.5), (179.5, 205)):
        for y0, y1 in ((905, 965), (972, 1001)): vleugel_(g, (x0-.4, y0-.4, x1+.4, y1+.4), [(x0, y0, x1, y1)], -8.6)
    for x in (153.5, 192.5): g.knop(x, 968.5, 7.6, 'r1.4+1.4 r1.2-1 k4+3 r1', -8, HOUT)
    m.klaar()

    # 12: groot korfboogvenster in een verdiept veld, met natuurstenen blokken en drie vakken onder de dorpel.
    c = 457; m = Muur(g, (300, 738, 615, 1108), 86); veld = lambda rx, ry, y1: Polygon([(c+rx, y1), (c-rx, y1), *cirkelboog(c, 857, rx, ry=ry, stap=3)]); m.gat.append(veld(115, 83, 1110)); B = 97; hoog = 65
    m.kleurboog(c, 857, 115.5, 128, 71, (GEEL,), uit=.6, ry=.745)
    def blok12(v): g.vlak(v, 3, 17); m.gat.append(Polygon(v))
    blok12([(447, 747), (467, 747), (464.5, 774.5), (449.5, 774.5)]); [blok12([(x if k == 1 else 2*c-x, y) for x, y in v]) for v in ([(401, 757), (421, 757), (428, 776.6), (407, 781.6), (401, 770)], [(364, 778), (384, 778), (393, 787), (375, 799), (364, 791)], [(327, 811), (352, 811), (362, 810.5), (349, 827), (344, 836), (327, 834)], [(327, 858), (342, 858), (342, 881), (327, 881)]) for k in (1, -1)]
    g.vlak(veld(115.4, 83.4, 881).difference(veld(B+7, hoog+7, 999)), -5, 14); g.boog(c, 857, B, 't3+1.6 r2+1 r2', -5, ry=hoog, zak=4); g.vlak(veld(B+7.4, hoog+7.4, 860).difference(veld(B, hoog, 999)), -5.4, 13)
    g.baksteen((342, 881, 358, 1060), 41, 17.2, (), -5, .9, GEEL, 12, rest=.02); g.baksteen((556, 881, 572, 1060), 41, 17.2, (), -5, .9, GEEL, 12, rest=.02); [g.vlak(v, -7, 10) for v in ((352, 857, 361, 881.4), (553, 857, 562, 881.4), (357, 881, 361, 1050), (553, 881, 557, 1050))]; g.kroon(348, 566, 1057.5, 'r2+2 r5+3 p2-3', -5, links=2, rechts=2, diep=12)
    vak12 = [(365, 1064, 413, 1093), (433, 1064, 481, 1093), (501, 1064, 549, 1093)]; g.baksteen((342, 1057.5, 572, 1108), 12, 17.2, [box(*v) for v in vak12], -5, .9, BAK, 12, rest=.02); [(g.vlak(v, -5.6, 10, ZWART, [box(v[0]+3.4, v[1]+3.4, v[2]-3.4, v[3]-3.4)]), g.vlak((v[0]+3, v[1]+3, v[2]-3, v[3]-3), -8, 7)) for v in vak12]
    op = veld(B, hoog, 1049); lat = [(424, 8), (491, 8), 391, 457, 523]; ruit_(g, op.intersection(box(0, 700, 999, 859)), [(424, 7), (491, 7), 376, 391, 406, 442, 457, 472, 508, 523, 538], (), 3.4, -13); ruit_(g, op.intersection(box(0, 872, 999, 1049)), lat, [928, 985], 3.4, -13); g.vlak((360, 858, 554, 873), -13, 8, HOUT)
    g.kroon(360, 554, 863, 'r2+2 k2+2 r1.6', -13, links=0, rechts=0, mat=HOUT, diep=14); g.kroon(360, 554, 873, 'r1.6+2 r1.4+1', -13, links=0, rechts=0, mat=HOUT, diep=14); [g.knop(x, 867.4, 2, 'r.6+1 r1.4', -13, HOUT) for x in (376, 406, 442, 472, 508, 538)]; [g.vlak((x-1.6, 873, x+1.6, 1047), -10, 5, HOUT) for x in (424, 491)]; m.klaar()

    # 13 en 14: nissen met een bekroning, geheel in gele steen gemetseld.
    c = 739; m = Muur(g, (651, 740, 823, 1160), 98); nis = Polygon([(772, 1100), (706, 1100), *cirkelboog(c, 950, 33, stap=4)]); m.gat.append(nis); m.kleurboog(c, 950, 33.5, 49, 27, (GEEL,), uit=3.4)
    m.zone((690, 950, 706, 1100), (772, 950, 788, 1100), mat=GEEL, uit=3); m.zone([(690, 823), (788, 823), (788, 868), (781, 872.5), (774, 866), (770, 861), (757, 861), (748, 871), (746, 879), (755, 893), (755, 895), (723, 895), (723, 893), (732, 879), (730, 871), (721, 861), (708, 861), (704, 866), (697, 872.5), (690, 868)], mat=GEEL, uit=6.5)
    m.zone([(690, 812), (690, 804), (702, 804), (702, 800), (714, 800), (714, 795.6), (724, 795.6), (724, 791.4), (732, 791.4), (732, 783), (726, 783), (726, 774), (735, 774), (735, 766), (743, 766), (743, 774), (752, 774), (752, 783), (746, 783), (746, 791.4), (754, 791.4), (754, 795.6), (764, 795.6), (764, 800), (776, 800), (776, 804), (788, 804), (788, 812)], mat=GEEL, uit=6.5)
    g.kroon(690, 788, 824, 'r3+2 k4+4 r3+2 r2-3', 6.5, links=2, rechts=2, diep=8, mat=GEEL); m.gat.append(box(697, 830, 781, 852)); g.vlak((697, 830, 781, 852), 5, 20); g.kroon(724, 754, 901, 'r2+2 r2.4+2', 4, links=2, rechts=2, diep=5, mat=GEEL); g.vlak([(730, 900), (748, 900), (745, 923), (733, 923)], 6, 8)
    [g.kroon(x0, x1, 969, 'r3+2 k3+2 r2', 0, links=l, rechts=r_, diep=1, mat=GEEL) for x0, x1, l, r_ in ((651, 690, 0, 0), (788, 823, 0, 0))]; [g.kroon(x0, x1, 969, 'r3+2 k3+2 r2', 3, links=2, rechts=2, diep=1, mat=GEEL) for x0, x1 in ((690, 706), (772, 788))]
    g.kroon(690, 788, 1114, 'r3+2 k4+4 r3+2 p3-6', 3, links=2, rechts=2, diep=4, mat=GEEL); g.vlak((706, 1094, 772, 1101), -4, 14); m.zone((690, 1114, 707, 1131), (771, 1114, 788, 1131), mat=GEEL, uit=5); m.zone((691.5, 1131, 705.5, 1138), (772.5, 1131, 786.5, 1138), mat=GEEL, uit=1.6)
    def nis_(cx, cy, r, y1, mat=GEEL):
        """Halfronde nis: een cilinder van gebogen lagen met een kwartbol als kap, in halfsteensverband."""
        q = Polygon([(cx+r, y1), (cx-r, y1), *cirkelboog(cx, cy, r, stap=5)]); g.vlak(q.buffer(1), -r*.72-1.4, 3, MORTEL); k = round((y1-cy)/4.3); h = (y1-cy)/k; n = 7; m_ = 5
        def laag(z0, z1, r0, r1, i):                                               # een laag stenen tussen de stralen r0 (binnen) en r1 (buiten)
            s = [0, *[180*(j+.5*(i % 2))/m_ for j in range(m_+1) if 0 < j+.5*(i % 2) < m_], 180]; p = lambda R, t: (cx+R*math.cos(math.radians(t)), .72*R*math.sin(math.radians(t)))
            for a, e in zip(s, s[1:]): a, e = a+1.1*(a > 0), e-1.1*(e < 180); w = [a+(e-a)*u/4 for u in range(5)]; g.zet(mat, 2, round(z0, 1), round(z1, 1), rond(Polygon([p(r1, t) for t in w]+[p(r0, t) for t in w[::-1]])))
            g.zet(MORTEL, 2, round(z0-.9, 1), round(z1, 1), rond(Polygon([p(r1, t) for t in range(0, 181, 12)]+[p(r0+.8, t) for t in range(180, -1, -12)])))
        for i in range(k): laag(H-cy-(i+1)*h, H-cy-i*h-.9, r, r+3, i)
        for i in range(n): a0, a1 = math.radians(90*i/n), math.radians(90*(i+1)/n-1.6); laag(H-cy+r*math.sin(a0), H-cy+r*math.sin(a1), max(r*math.cos(a1), 1), r*math.cos(a0)+2, i)
    nis_(c, 950, 33, 1094); m.klaar()
    c = 936.5; m = Muur(g, (848, 740, 1022, 1162), 98); nis = Polygon([(976, 1103), (897, 1103), *cirkelboog(c, 957, 39.5, stap=4)]); m.gat.append(nis); m.zone([(889, 803), (984, 803), (984, 855), (966, 855), (966, 849), (907, 849), (907, 855), (889, 855)], mat=GEEL, uit=4); m.zone([(890, 790), (c, 768), (983, 790)], mat=GEEL, uit=2)
    g.lijst([(886, 788.5), (c, 766), (987, 788.5)], 'r2+4 k3+2.4 r2-1 r2+2', 2, 2, GEEL, 1); g.kroon(889, 984, 804, 'r3+2 k4+4 r3+2 r2-3', 4, links=2, rechts=2, diep=5, mat=GEEL); m.gat.append(box(901, 811, 969, 841)); g.vlak((901, 811, 969, 841), 5, 20); m.kleurboog(c, 957, 46.5, 60, 35, (GEEL,), uit=3.4); g.boog(c, 957, 39.5, 't5+4 r2-2', 0, mat=GEEL, zak=10); g.boog(c, 957, 60, 'r1.6+5 r2+1.4', 0, mat=GEEL)
    m.gat.append(Polygon([*cirkelboog(c, 957, 47), *cirkelboog(c, 957, 39, 0, 180)])); g.vlak([(928, 890), (945, 890), (943, 921), (930, 921)], 7, 8); g.kroon(926, 947, 891, 'r2+3 r3+2', 4, links=2, rechts=2, diep=5, mat=GEEL); m.zone((929, 873.5, 944, 877.6), (925, 877.6, 948, 882), mat=GEEL, uit=5)
    for x0, x1 in ((872, 897), (976, 1001)): g.kroon(x0, x1, 966, 'r3+2 k2+2 r3', 3, links=2, rechts=2, diep=4, mat=GEEL); m.zone((x0+1, 966, x1-1, 974), mat=GEEL, uit=4); m.zone((x0+4, 974, x1-4, 979), mat=GEEL, uit=2)
    g.kroon(897, 976, 1117, 'r3+2 k5+5 r3+2 p4-7', 3, links=2, rechts=2, diep=4, mat=GEEL); g.vlak((897, 1097, 976, 1104), -4, 14); m.zone([(897, 1117), (976, 1117), (976, 1145), (972, 1153), (961, 1153), (957, 1145), (957, 1140), (916, 1140), (916, 1145), (912, 1153), (901, 1153), (897, 1145)], mat=GEEL, uit=5); nis_(c, 957, 39.5, 1097); m.klaar()

    # 15: portiek met rondboogdeur, tweelingvenster en hoeklisenen.
    c = 170; m = Muur(g, (58, 1086, 282, 1450), 84); op = Polygon([(211, 1427), (129, 1427), *cirkelboog(c, 1287, 41, stap=3)]); m.gat.append(op); m.zone((58, 1086, 282, 1097), uit=2); g.kroon(58, 282, 1106, 'r2+1.6 r2+1.4', 0, links=0, rechts=0, diep=1, mat=BAK); [g.vlak((64+i*17.2-4, 1105, 64+i*17.2+4, 1110), 2, 3, BAK) for i in range(13)]
    m.spiegel(c, (58, 1127, 100, 1133), uit=4); m.spiegel(c, (58, 1133, 97, 1138), uit=3); m.spiegel(c, (58, 1138, 86, 1163), uit=3); m.spiegel(c, (58, 1163, 77, 1184), uit=2); m.spiegel(c, *[(58, 1184+i*12.6, 77 if i % 2 else 68, 1184+(i+1)*12.6) for i in range(13)], uit=2)
    m.spiegel(c, (58, 1286, 129, 1299)); m.zone((58, 1393, 282, 1450), uit=3); m.gat += [box(129, 1390, 211, 1427), box(111, 1437, 229, 1450), box(130, 1426, 211, 1438)]; g.vlak((129, 1426, 211, 1438), 2, 18); g.vlak((111, 1437, 229, 1450), 9, 25); g.kroon(58, 111, 1398, 'r2+2 k2', 3, links=0, rechts=0, diep=1, mat=BAK); g.kroon(229, 282, 1398, 'r2+2 k2', 3, links=0, rechts=0, diep=1, mat=BAK)
    k = 180/11; [m.kleurboog(c, 1287, *((41.5, 58) if i % 2 else (41.5, 50)), 1, ((BAK,) if i % 2 else (ZWART,)), 180-i*k, 180-(i+1)*k, 1.4) for i in range(11) if i != 5]; [m.kleurboog(c, 1287, 50.4, 58, 3, (GEEL,), 180-i*k, 180-(i+1)*k, .8) for i in range(0, 11, 2)]
    m.spiegel(c, *[(121, 1299+i*25.4, 129, 1299+i*25.4+12.7) for i in range(4)], mat=ZWART, uit=1); m.spiegel(c, *[(112, 1311.7+i*25.4, 129, 1311.7+i*25.4+12.7) for i in range(4)], uit=1)
    c2 = 171; m.gat += [box(152, 1156, 164, 1198), box(178, 1156, 190, 1198), Polygon(poort(152, 164, 1158, 1156, 1150)), Polygon(poort(178, 190, 1158, 1156, 1150))]; m.zone([(141, 1130), (c2, 1117), (201, 1130), (201, 1158), (141, 1158)], uit=2); m.zone((141, 1158, 152, 1198), (190, 1158, 201, 1198), (141, 1198, 201, 1207)); m.zone([(147, 1207), (195, 1207), (190, 1216), (182, 1222), (180, 1231), (177, 1246.5), (165, 1246.5), (162, 1231), (160, 1222), (152, 1216)], uit=3)
    g.lijst([(137, 1131), (143, 1131), (c2, 1119), (199, 1131), (205, 1131)], 'r3+4 r2+2 r2.4+1.6', 0, 0, BAK, 1); g.kroon(144, 198, 1210, 'r2+2 r2.4+2', 2, links=2, rechts=2, diep=3, mat=BAK); [(g.vlak((x-.4, 1149, x+12.4, 1198.4), -9, 4, GLAS), g.vlak((x+5.2, 1149, x+6.8, 1198), -7.6, 3, HOUT)) for x in (152, 178)]
    g.vlak(op, -9, 7, HOUT, [box(137, 1303, 163, 1370), box(177, 1303, 203, 1370), box(137, 1378, 163, 1415), box(177, 1378, 203, 1415), op.buffer(-7, join_style=2).intersection(box(0, 1200, 167, 1283)), op.buffer(-7, join_style=2).intersection(box(173, 1200, 999, 1283))]); g.vlak((168.4, 1250, 171.6, 1427), -7, 5, HOUT); g.kroon(129, 211, 1297, 'r2.4+2 k4+3 r3+1', -9, links=0, rechts=0, mat=HOUT, diep=16)
    g.vlak(op.buffer(-6.6, join_style=2).intersection(box(0, 1200, 999, 1284)), -13.5, 3, GLAS); [vleugel_(g, (x0-.4, y0-.4, x0+26.4, y1+.4), [(x0, y0, x0+26, y1)], -9.6) for x0 in (137, 177) for y0, y1 in ((1303, 1370), (1378, 1415))]; g.kroon(129, 211, 1424, 'r2+1.6 r2+1', -9, links=0, rechts=0, mat=HOUT, diep=16); m.klaar()

    # 16: rondboogvenster met balustrade in een muur met rode en zwarte banden.
    c = 396.5; m = Muur(g, (298, 1150, 496, 1456), 71); op = Polygon([(440, 1424), (353, 1424), *cirkelboog(c, 1252, 43.5, stap=3)]); m.gat.append(op); m.zone((298, 1150, 496, 1163), uit=2); g.kroon(298, 496, 1172, 'r3+2 r2.4+2 r2+1', 0, links=0, rechts=0, diep=1, mat=ZWART); [g.vlak([(303+i*16.2-5, 1171.4), (303+i*16.2+5, 1171.4), (303+i*16.2+2.6, 1177), (303+i*16.2-2.6, 1177)], 3, 4, BAK) for i in range(12) if abs(303+i*16.2-c) > 14]
    m.kleurboog(c, 1252, 44, 52, 33, (BAK,), uit=1); m.kleurboog(c, 1252, 52.4, 61, 37, (BAK,), uit=1); g.vlak([(385.5, 1175), (407.5, 1175), (402.5, 1209), (390.5, 1209)], 5, 6); g.kroon(383, 410, 1177, 'r3+2 r2+1', 3, links=2, rechts=2, diep=4, mat=ZWART); m.spiegel(c, (335.5, 1252, 353, 1262))
    m.spiegel(c, (298, 1257, 353, 1266), (298, 1322, 353, 1335), (298, 1382, 353, 1393)); m.spiegel(c, (298, 1266, 353, 1270), (298, 1274, 353, 1279), (298, 1317, 353, 1322), (298, 1335, 353, 1339), (298, 1377, 353, 1382), (298, 1393, 353, 1398), mat=ZWART, uit=1); m.zone((298, 1398, 496, 1429)); m.zone((298, 1429, 496, 1433), mat=ZWART, uit=2); m.zone((298, 1433, 496, 1456), uit=2)
    for y in (1287, 1347):
        for x0, x1 in ((298.4, 309), (311, 333.5), (335.5, 351)): [(m.steen((u0, y+d, u1, y+d+8), .8, N, 10)) for d in (0, 12.6) for u0, u1 in ((x0, x1), (2*c-x1, 2*c-x0))]
        m.spiegel(c, (302, y+8, 318, y+12.6), (326, y+8, 342, y+12.6))
    for x in (310, 334): [m.patroon(u, 1407, (4.6, 8.6, 4.6)) for u in (x, 2*c-x)]
    boven = op.intersection(box(0, 1200, 999, 1381)); ruit_(g, boven, [(c, 8)], [(1262, 5)], 4); g.vlak((353, 1380, 440, 1424), -13, 3, HOUT); g.vlak((393.5, 1381, 399.5, 1424), -6, 6, HOUT); g.kroon(353, 440, 1388, 'r2+1.6 k3+2 r2.4', -9, links=0, rechts=0, mat=HOUT, diep=14); g.vlak((353, 1417, 440, 1425), -8, 5, HOUT)
    for x0, x1 in ((355, 392), (401, 438)): g.balusters(x0, x1, 4, 1417, 1388, 2.4, 'r2+.8 r2-1 r5 t2+1 r3 t2+1 r5 r2+1', -8, HOUT)
    m.klaar()

    # 17: dubbele deur onder een zware rode balk, in metselwerk met een ruitpatroon van donkere koppen.
    c = 593.5; m = Muur(g, (507, 1185, 674, 1457), 64); m.gat.append(box(555, 1287, 632, 1451)); m.zone((530, 1217, 657, 1236), uit=6); m.zone((536, 1236, 651, 1249), uit=4); m.zone((536, 1249, 651, 1287), uit=3); m.zone((536, 1287, 555, 1300), (632, 1287, 651, 1300), mat=ZWART, uit=4); m.zone((507, 1410, 674, 1457), uit=2)
    for i, y in enumerate(range(0, 13)):
        yy = m.laag(1197+y*16.6)
        for k in range(6):
            x = 515.5+33*k-(16.5 if i % 2 else 0)
            if 507 < x-4 and x+4 < 674 and not (522 < x < 666 and 1215 < yy < 1300) and not (548 < x < 640 and yy > 1280) and yy < 1405: m.los(x-4.4, yy, x+4.4)
    g.kroon(530, 657, 1222, 'r2.4+2 r2+1', 6, links=2, rechts=2, diep=7, mat=BAK); g.kroon(536, 651, 1254, 'r2+2 k3+3 r2', 3, links=2, rechts=2, diep=4, mat=BAK); [g.vlak((537.5+i*7.05, 1274, 537.5+i*7.05+5.6, 1287), 4.6, 6, BAK) for i in range(16)]; m.gat.append(box(537, 1274, 650, 1287)); g.vlak((536.4, 1274, 650.6, 1287), 2, 14, MORTEL)
    ruiten = [(561, 1290, 587, 1298), (600, 1290, 626, 1298)]; g.vlak((555, 1287, 632, 1451), -9, 8, HOUT, [box(*v) for v in ruiten]+[box(x, y0, x+26, y1) for x in (561, 600) for y0, y1 in ((1304, 1371), (1377, 1397), (1402, 1438))]); g.vlak((560, 1289, 627, 1372), -14, 3, GLAS); g.vlak((590.5, 1287, 596.5, 1451), -6, 6, HOUT); g.vlak((592.6, 1287, 594.4, 1451), -5, 3, HOUT)
    for x in (561, 600): vleugel_(g, (x-.4, 1376.6, x+26.4, 1397.4), [(x, 1377, x+26, 1397)], -9.6, w=2.4); vleugel_(g, (x-.4, 1401.6, x+26.4, 1438.4), [(x+1, 1403, x+12, 1437), (x+14, 1403, x+25, 1437)], -9.6, w=2); g.balusters(x+3, x+23, 2, 1371, 1304, 1.7, 'r3+1 r3-1 t2+1.4 r9 t2+1.4 r8 t2+1.4 r9 t2+1.4 r3 r3+1', -11, HOUT); [g.vlak((x, y, x+26, y+1.6), -10.4, 2, HOUT) for y in (1319.4, 1353.4)]; g.lijst([(x, 1304), (x, 1371), (x+26, 1371), (x+26, 1304)], 'r1.4+1 r1', -9.6, 1, HOUT, 2)
    g.kroon(555, 632, 1443, 'r2+1.6 r1.6+1', -9, links=0, rechts=0, mat=HOUT, diep=14); g.vlak((552, 1451, 635, 1457), 6, 20); m.gat.append(box(552, 1451, 635, 1457)); m.klaar()

    # 18: schuurdeur met schoren onder een geveltop van natuursteen.
    c = 767; m = Muur(g, (682, 1185, 852, 1458), 64); cx, cy, r, a = m.segment(725, 809, 1277, 1268); op = Polygon([(809, 1452), (725, 1452), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=1.5)]); m.gat.append(op)
    m.zone([(700, 1249), (717, 1249), (c, 1217), (817, 1249), (834, 1249), (834, 1262), (700, 1262)], uit=2); m.zone((700, 1262, 725, 1412), (809, 1262, 834, 1412), (700, 1249, 834, 1277), uit=2); [m.zone((700, y, 708, y+22), (826, y, 834, y+22), mat=GEEL, uit=0) for y in (1268, 1308, 1348, 1387)]; m.zone((682, 1409, 852, 1458), uit=3)
    for x, y in [(690, 1204), (720, 1204), (751, 1200), (783, 1200), (814, 1204), (844, 1204), (706, 1222), (828, 1222), *[(x, y) for y in (1277, 1317, 1357, 1396) for x in (690, 844)]]: m.patroon(x, y-4, (3.2, 5, 3.2) if y in (1222,) else (4.6, 4.6))
    g.lijst([(690, 1248), (717, 1248), (c, 1215), (817, 1248), (844, 1248)], 'r4+4 r1.4+2 r4.4+2 r1.4+1.4 r4+1.4', 0, 0, N, 1); m.kleurboog(cx, cy, r+.5, r+9, 21, (BAK,), 90+a, 90-a, 3); m.kleurboog(cx, cy, r+9.4, r+18, 23, (BAK,), 90+a, 90-a, 3); g.vlak((757.5, 1238, 776.5, 1267), 6, 8); g.kroon(757.5, 776.5, 1267, 'r1.4+1 r1.4+1', 6, links=2, rechts=2, diep=7)
    def deur18():
        H_ = lambda x0, y0, x1, y1, u=-8: g.vlak((x0, y0, x1, y1), u, 6, HOUT); H_(725, 1282, 736, 1452); H_(758, 1282, 766, 1452); H_(736, 1302, 758, 1311); H_(736, 1397, 758, 1405); H_(736, 1444, 758, 1452); [H_(x, 1286, x+4.6, 1303, -10) for x in (740.4, 749.2)]; g.vlak((735.6, 1309, 758.4, 1452), -13, 3, HOUT); [g.vlak((736+i*4.5+.15, 1310, 736+(i+1)*4.5-.15, 1451), -12, 2, HOUT) for i in range(5)]
        [g.vlak(q, -9, 4, HOUT) for q in delen(LineString([(735, 1399), (759, 1313)]).buffer(2.6, cap_style=2).intersection(box(736, 1311, 758, 1397)))]; [g.vlak(q, -9-.6*i, 4, HOUT) for i, w in enumerate(([(734, 1403), (760, 1446)], [(760, 1403), (734, 1446)])) for q in delen(LineString(w).buffer(2.2, cap_style=2).intersection(box(736, 1405, 758, 1444)))]
    beide(g, c, deur18); g.vlak(op.intersection(box(0, 1200, 999, 1284)), -6, 9, HOUT, [op.buffer(-4, join_style=2)]); g.vlak(op.intersection(box(0, 1200, 999, 1305)), -16, 2, ZWART); m.klaar()

    # 19: staldeur met visgraatbeschot onder een gemetselde geveltop.
    c = 943; m = Muur(g, (860, 1187, 1024, 1460), 64); cx, cy, r, a = m.segment(900, 986, 1277, 1268); op = Polygon([(986, 1455), (900, 1455), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=1.5)]); m.gat.append(op); m.zone([(879, 1236), (c, 1210), (1007, 1236), (1007, 1277), (879, 1277)], uit=2); m.zone((879, 1277, 900, 1402), (986, 1277, 1007, 1402), uit=2); m.zone((860, 1400, 1026, 1460), uit=4)
    g.lijst([(869, 1240), (c, 1209), (1017, 1240)], 'r5+5 r2+2 r4+2', 0, 0, BAK, 1); m.kleurboog(cx, cy, r+.5, r+9, 21, (BAK,), 90+a, 90-a, 3); m.kleurboog(cx, cy, r+9.4, r+18, 23, (BAK,), 90+a, 90-a, 3)
    for i, (d, w) in enumerate((((), (-5, 5)), ((-12, -5), (-5, 5)), ((-5, 5), ((-20, -5), (5, 20))), ((-12, -5), (-5, 5)), ((), (-5, 5)))):
        for l, mat in ((d, ZWART), (w, N)):
            for x0, x1 in ([l] if l and not hasattr(l[0], '__len__') else l): m.los(c+x0, 1223+i*m.h, c+x1, mat, 2.6); (m.los(c-x1, 1223+i*m.h, c-x0, mat, 2.6) if x0 == -12 else None)
    def deur19():
        H_ = lambda x0, y0, x1, y1, u=-8: g.vlak((x0, y0, x1, y1), u, 6, HOUT); H_(900, 1282, 906, 1455); H_(918, 1284, 923, 1452); H_(938, 1282, 943, 1455); H_(906, 1300, 938, 1308); H_(906, 1401, 938, 1410); H_(906, 1446, 938, 1455); g.vlak((905.6, 1307, 938.4, 1447), -13, 3, HOUT)
        for x0, x1, s in ((906, 918, 1), (923, 938, 1)):
            for j in range(-3, 24):
                y = 1306+j*5.2; w = [(x0-1, y+(x1-x0+1)*.8), (x1+1, y)]
                for q in delen(LineString(w).buffer(1.9, cap_style=2).intersection(box(x0, 1308, x1, 1401))): g.vlak(q, -10.4, 3, HOUT)
            vleugel_(g, (x0-.4, 1409.6, x1+.4, 1446.4), [(x0, 1410, x1, 1446)], -9.6, w=2)
    beide(g, c, deur19); g.vlak(op.intersection(box(0, 1200, 999, 1286)), -6, 9, HOUT, [op.buffer(-4, join_style=2)]); g.vlak(op.intersection(box(0, 1200, 999, 1303)), -16, 2, ZWART); m.klaar()
