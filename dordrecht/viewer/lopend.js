// Een lopend mens: heup, knie en enkel bewegen, en de voet die neerstaat blijft op zijn plek op de grond terwijl het lichaam eroverheen gaat.
// Benen en schoenen zijn dezelfde netten als bij de fietser (dij, scheen, schoen uit bouw/fiets.py); romp en armen worden hier gemaakt.
import { doos, loft, vormNet } from './stadsrijden.js?v=304300';
const { min, max, abs, hypot, cos, sin, atan2, acos, PI } = Math, klem = (v, a, b) => min(max(v, a), b), TAU = 2 * PI;
export const DIJ = .455, SCHEEN = .47, NEER = .6, PAS = 1.32; // lengtes in m; zo'n deel van een pas staat een voet op de grond; een pas is links plus rechts
const TEEN = [.13, -.1], HIEL = [-.06, -.1], draai = ([x, z], a) => [x * cos(a) - z * sin(a), x * sin(a) + z * cos(a)], glad = q => q * q * (3 - 2 * q);

// enkel ten opzichte van de heup (x vooruit, z boven de grond) en de stand van de voet, op deel p van de pas (0 = de hiel komt neer)
export const voetStand = (p, pas = PAS) => {
  p -= Math.floor(p); const plat = q => NEER * pas / 2 - q * pas, neer = q => { const k = q < .08 ? .28 * (1 - q / .08) : q > .36 ? -.8 * ((q - .36) / (NEER - .36)) ** 1.5 : 0, s = k > 0 ? HIEL : TEEN, r = draai(s, k); return [plat(q) + s[0] - r[0], -r[1], k]; };
  if (p < NEER) return neer(p); const q = (p - NEER) / (1 - NEER), a = neer(NEER - 1e-9), b = neer(0), f = glad(q); return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f + .07 * sin(PI * q), a[2] + (b[2] - a[2]) * min(1, q * 1.35)]; };
// alle gewrichten van iemand die weg meter heeft gelopen met snelheid v; staat hij stil, dan staan de voeten onder het lichaam
export const houding = (weg, v, pas = PAS) => { const m = klem(v / .55, 0, 1), f = weg / pas, heup = 1.02 - m * (.078 + .016 * cos(4 * PI * (f - .05))), B = [-1, 1].map(g => { const [x, z, k] = voetStand(f + (g > 0 ? .5 : 0), pas), ex = x * m + (1 - m) * g * .03, ez = .1 + (z - .1) * m, dz = ez - heup, L = min(hypot(ex, dz), DIJ + SCHEEN - .004), dij = atan2(dz, ex) + acos(klem((DIJ * DIJ + L * L - SCHEEN * SCHEEN) / (2 * DIJ * L), -1, 1)), kx = DIJ * cos(dij), kz = heup + DIJ * sin(dij); return { g, dij, kx, kz, scheen: atan2(ez - kz, ex - kx), ex, ez, kantel: k * m }; });
  return { heup, B, armen: [-1, 1].map(g => { const s = cos(TAU * (f + (g > 0 ? 0 : .5))) * m; return { g, boven: -PI / 2 + .36 * s - .04, onder: -PI / 2 + .36 * s + .22 + .2 * m * (1 + s) }; }), draai: .05 * m * sin(TAU * f) }; };

const ring = (x, a, b, z, n = 10) => Array.from({ length: n }, (_, i) => [x + a * cos(i / n * TAU), b * sin(i / n * TAU), z]), om = (x, r, n = 7, y = 0, z = 0) => Array.from({ length: n }, (_, i) => [x, y + r * sin(i / n * TAU), z + r * cos(i / n * TAU)]);
export const mensNetten = G => { if (G.mensKlaar) return; G.mensKlaar = true; const S = G.MI('stof'), H = G.MI('huid'), R = G.MI('haar'), Z = G.MI('zwart') ?? G.MI('mast_zwart'), B = G.MI('broekstof');
  const romp = (soort) => { const T = [...loft([ring(0, .125, .17, -.1), ring(0, .12, .165, .02), ring(0, .105, .15, .2), ring(.01, .125, .19, .4), ring(0, .095, .17, .48), ring(0, .05, .06, .52)], S), ...loft([ring(.005, .045, .045, .5), ring(.015, .075, .065, .575), ring(.018, .097, .077, .66), ring(.008, .085, .068, .735), ring(0, .03, .03, .775)], H)];
    T.push(...loft([ring(-.02, .09, .08, .645), ring(-.014, .102, .084, .69), ring(-.002, .088, .073, .745), ring(0, .03, .03, .79)], soort === 2 ? Z : R)); if (soort === 1) T.push(...doos([-.125, -.085, .47], [-.05, .085, .7], R)); if (soort === 2) T.push(...doos([-.26, -.14, .1], [-.11, .14, .46], Z)); if (soort === 2) T.push(...doos([.06, -.06, .7], [.15, .06, .715], Z)); return T; };
  [0, 1, 2].forEach(i => vormNet(G, 'loop_r' + i, romp(i), .85)); vormNet(G, 'loop_b', loft([om(-.04, .03), om(0, .056), om(.14, .05), om(.29, .042), om(.31, .02)], S), .4);
  vormNet(G, 'loop_o', [...loft([om(-.02, .025), om(.01, .044), om(.14, .039), om(.235, .032)], S), ...loft([om(.23, .026), om(.27, .038), om(.33, .032), om(.345, .01)], H)], .4);
  vormNet(G, 'loop_been', [...loft([om(-.05, .05, 6), om(.05, .086, 6), om(.42, .058, 6), om(.55, .058, 6), om(.88, .045, 6)], B), ...doos([.87, -.045, -.07], [.95, .045, .18], Z)], 1); };

const hex = l => l.map(k => [1, 3, 5].map(i => parseInt(k.slice(i, i + 2), 16) / 255)), BROEK = hex(['#22304a', '#1b1d22', '#3a4657', '#6d6455', '#2a2f2b', '#4b4038', '#31343b']);
// o: { x, y, z, h, weg, v, k (kleur jas), i (nummer: bepaalt broek, kapsel en paslengte), hel }. fijn: met knieen en armen; anders twee rechte benen die meeswingen.
export const loper = (o, zet, fijn = true) => { const i = abs(o.i | 0), pas = PAS * (.94 + (i % 7) * .02), q = houding(o.weg + i * .37, o.v, pas), c = cos(o.h), s = sin(o.h), e = o.hel || 0, bk = BROEK[i * 3 % 7], D = (n, x, y, z, a, k, h = 0) => zet(n, o.x + c * x - s * y, o.y + s * x + c * y, o.z + z + x * e, o.h + h, k, a);
  D('loop_r' + i % 3, 0, 0, q.heup, -.035 * klem(o.v, 0, 1.4), o.k, q.draai);
  if (!fijn) { for (const b of q.B) D('loop_been', 0, b.g * .088, q.heup, atan2(b.ez - .1 - q.heup, b.ex), bk); return; }
  for (const b of q.B) { D('dij', 0, b.g * .085, q.heup, b.dij, bk); D('scheen', b.kx, b.g * .09, b.kz, b.scheen, bk); D('schoen', b.ex, b.g * .094, b.ez, b.kantel, bk, -b.g * -.06); }
  for (const a of q.armen) { const z = q.heup + .445; D('loop_b', 0, a.g * .215, z, a.boven, o.k); D('loop_o', .29 * cos(a.boven), a.g * .222, z + .29 * sin(a.boven), a.onder, o.k); } };
