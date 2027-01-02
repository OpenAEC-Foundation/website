// Een fietser die echt fietst: de wielen rollen, de benen volgen de trappers, het stuur draait mee en in een bocht helt alles naar binnen.
// Laat iemand de trappers stil (remmen, uitrijden), dan blijven de voeten staan; bij stilstand gaat er een voet aan de grond.
// Modellen: bouw/fiets.py. Gebruikt door stad.js, stadsverkeer.js en stadsrijden.js. Maten in meters, hoeken in radialen; x vooruit, y links, z omhoog.
const { min, max, abs, hypot, cos, sin, atan2, atan, asin, sqrt, round, exp, sign, PI } = Math, TAU = 2 * PI, klem = (v, a, b) => min(max(v, a), b), glad = q => q * q * (3 - 2 * q);
export const WIEL = .345, TRAPAS = [-.08, .29], KRUK = .17, HEUP = [-.24, 1], DIJ = .455, SCHEEN = .47, ARM = [.285, .255], DRAAI = .4, VERZET = 2.4, WB = 1.1;
const GREEP = [.118, .278, 1.098], SCHOUDER = [.085, .196, .382]; // greep op het stuur; schouder gerekend vanaf de heup

const hex = l => l.map(k => [1, 3, 5].map(i => parseInt(k.slice(i, i + 2), 16) / 255));
const LAK = hex(['#15171a', '#1b1e22', '#23262b', '#1d3a57', '#5b1f22', '#3d4a3a', '#8b9094', '#c9c7bf', '#2b5d63', '#16181b', '#7a5a3a']), BROEK = hex(['#22304a', '#1b1d22', '#3a4657', '#6d6455', '#2a2f2b', '#4b4038', '#31466b']);
export const JAS = hex(['#35506e', '#7b2f2a', '#2e2e33', '#8a7a5c', '#4f6b58', '#b9b3a6', '#b8642f', '#5b4a6e', '#20303f', '#a8852f', '#6f7f86', '#3d5a4c']);
const HUID = hex(['#c99a7c', '#d9ad90', '#7a5138', '#d2a487', '#b98a6a']), HANDSCHOEN = hex(['#1c1d20'])[0]; // bij rijder a tot en met e

// helling (h) en overhellen (k, positief = naar rechts) in een getal, zoals VOER_V in stad.js het uitpakt: stappen van een honderdste radiaal
export const inEen = (h, k = 0) => { h = h % TAU; if (h > PI) h -= TAU; else if (h < -PI) h += TAU; return h + 200 * round(k * 100); };
export const uitEen = p => { const n = Math.floor((p + 50) / 200), h = p - 200 * n; return { h: h > 50 ? h - 100 : h, k: n / 100, bestuurder: h > 50 }; };

// tussengewricht van twee botten l1 en l2 van A naar B; het buigt naar de kant van wijs. Te ver weg: bijna gestrekt
export const gewricht = (A, B, l1, l2, wijs) => { const d = [0, 1, 2].map(i => B[i] - A[i]), L = hypot(...d) || 1e-6, u = d.map(v => v / L), l = klem(L, abs(l1 - l2) + .01, l1 + l2 - .002), a = (l1 * l1 - l2 * l2 + l * l) / (2 * l), h = sqrt(max(0, l1 * l1 - a * a)), s = wijs[0] * u[0] + wijs[1] * u[1] + wijs[2] * u[2], p = wijs.map((v, i) => v - u[i] * s), n = hypot(...p) || 1; return [0, 1, 2].map(i => A[i] + u[i] * a + p[i] / n * h); };
// stand van de pedalen: enkel en voet bij kruk h
const pedaal = h => { const k = -.1 - .2 * cos(h) + .05 * sin(h); return { voet: k, x: TRAPAS[0] + KRUK * cos(h) - .1 * cos(k) - .108 * sin(k), z: TRAPAS[1] + KRUK * sin(h) - .1 * sin(k) + .108 * cos(k) }; };

// alle gewrichten in de maten van de fiets zelf. o: { kruk, stuur, aan: 0..1 rechtervoet aan de grond, inspan: 0..1, sportief: 0..1 }
export const houding = ({ kruk = 0, stuur = 0, aan = 0, inspan = 1, sportief = 0 }) => {
  const a = glad(klem(aan, 0, 1)), wieg = .012 * inspan * sin(kruk), voor = -.02 - .3 * sportief - .05 * inspan + .05 * a, heup = [HEUP[0] + .02 * sportief, wieg * .5 - .02 * a, HEUP[1]], rol = .03 * inspan * sin(kruk);
  const opRomp = ([x, y, z]) => { const X = x * cos(voor) - z * sin(voor), Z = x * sin(voor) + z * cos(voor); return [heup[0] + X, heup[1] + y * cos(rol) - Z * sin(rol), heup[2] + y * sin(rol) + Z * cos(rol)]; };
  const benen = [-1, 1].map(g => { const p = pedaal(kruk + (g > 0 ? PI : 0)); let E = [p.x, g * .118, p.z], voet = p.voet; if (g < 0 && a) { const B = [-.1, -.27, .108]; E = E.map((v, i) => v + (B[i] - v) * a + (i === 2 ? .05 * sin(PI * a) : 0)); voet *= 1 - a; } const H = [heup[0], heup[1] + g * .092, heup[2]], K = gewricht(H, E, DIJ, SCHEEN, [1, g * (g < 0 ? .1 + .25 * a : .1), .25]); return { g, heup: H, knie: K, enkel: E, voet }; });
  const c = cos(stuur), s = sin(stuur), armen = [-1, 1].map(g => { const x = GREEP[0] - DRAAI, y = g * GREEP[1], hand = [DRAAI + c * x - s * y, s * x + c * y, GREEP[2]], S = opRomp([SCHOUDER[0], g * SCHOUDER[1], SCHOUDER[2]]); return { g, schouder: S, elleboog: gewricht(S, hand, ...ARM, [-.45, g * .7, -.75]), hand }; });
  return { heup, romp: { h: voor, k: rol }, benen, armen, stuur, wielen: [[-.53, 0, WIEL], [DRAAI + .17 * c, .17 * s, WIEL]] }; };

// per fietser wat er onthouden wordt: kruk, stuur, overhellen en of hij trapt. dt is de tijd sinds de vorige keer
export const nieuw = (i = 0) => ({ kruk: (i * 1.7) % TAU, stuur: 0, kantel: 0, trapt: 1, aan: 0, weg: null, h: 0 });
export const beweeg = (s, { weg, v, h, i = 0, stuur = null, trapt = null }, dt) => {
  if (s.weg === null || abs(weg - s.weg) > 4 || dt > 1) { s.weg = weg; s.h = h; s.v = v; s.aan = v < .2 ? 1 : 0; return s; } if (dt <= 0) return s;
  const ds = weg - s.weg, dh = atan2(sin(h - s.h), cos(h - s.h)), f = 1 - exp(-dt * 7), rem = (v - s.v) / dt < -.7, rust = sin(weg * .045 + i * 1.3) > .86; // af en toe even uitrijden
  const wil = trapt ?? (v > .5 && !rem && !rust ? 1 : 0); s.trapt += (wil - s.trapt) * (1 - exp(-dt * 5)); s.kruk = (s.kruk - max(0, ds) / WIEL / VERZET * s.trapt) % TAU;
  const bocht = abs(ds) > .004 ? klem(dh / ds, -.5, .5) : 0, st = stuur ?? klem(atan(bocht * WB), -.5, .5); s.stuur += (st - s.stuur) * f; s.kantel += (klem(-atan(v * v * Math.tan(stuur ?? st) / WB / 9.81), -.32, .32) - s.kantel) * (1 - exp(-dt * 4)); s.aan = klem(s.aan + (v < .25 ? 2.6 : -4) * dt, 0, 1); s.weg = weg; s.h = h; s.v = v; return s; };

const STAND = new WeakMap();
// tekenen. wie: het voorwerp van deze fietser, o: { x, y, z, h, hel, weg, v, i, k (kleur jas), stuur, trapt }, t: tijd in seconden
export const tekenFietser = (wie, o, zet, t) => {
  let s = STAND.get(wie); if (!s) STAND.set(wie, s = nieuw(abs(o.i | 0))); beweeg(s, o, s.t === undefined ? 0 : t - s.t); s.t = t;
  const i = abs(o.i | 0), r = i * 7 % 5, e = o.hel || 0, sport = i % 11 === 4 ? .7 : 0, q = houding({ kruk: s.kruk, stuur: s.stuur, aan: s.aan, inspan: s.trapt * klem(o.v / 4, 0, 1), sportief: sport }), kan = s.kantel + .07 * glad(s.aan);
  const ch = cos(o.h), sh = sin(o.h), ck = cos(kan), sk = sin(kan), ce = cos(e), se = sin(e), lak = LAK[i * 5 % 11], bk = BROEK[i * 3 % 7], jas = o.k || JAS[i * 7 % 12], heer = i % 5 > 2;
  const om = ([x, y, z]) => { const X = x * ce - z * se, Z = x * se + z * ce; return [X, y * ck - Z * sk, y * sk + Z * ck]; }, D = (n, p, h, k, kl, dh = 0) => { const [x, y, z] = om(p); zet(n, o.x + ch * x - sh * y, o.y + sh * x + ch * y, o.z + z, o.h + dh, kl, inEen(h, k)); };
  const bot = (n, A, B, kl) => { const d = om([B[0] - A[0], B[1] - A[1], B[2] - A[2]]), zij = hypot(d[1], d[2]), op = d[2] > 0 ? 1 : -1; D(n, A, atan2(zij * op, d[0]), atan2(-d[1] * op, d[2] * op), kl); };
  const rol = -(o.weg / WIEL) % TAU; D(heer ? 'fiets_h' : 'fiets_b', [0, 0, 0], e, kan, lak); D(heer ? 'stuur_h' : 'stuur_b', [DRAAI, 0, 0], e, kan, lak, s.stuur); D('fiets_w', q.wielen[0], rol, kan, lak); D('fiets_w', q.wielen[1], rol + .3, kan, lak, s.stuur); D('fiets_k', [TRAPAS[0], 0, TRAPAS[1]], s.kruk + e, kan, lak);
  if (r !== 1) D('heup', q.heup, e, kan, bk); /* b draagt een lange jas */ D('rijder_' + 'abcde'[r], q.heup, e + q.romp.h, kan + q.romp.k, jas);
  for (const b of q.benen) { bot('dij', b.heup, b.knie, bk); bot('scheen', b.knie, b.enkel, bk); D('schoen', b.enkel, b.voet + e, kan, bk); }
  for (const a of q.armen) { bot('arm_b', a.schouder, a.elleboog, jas); bot('arm_o', a.elleboog, a.hand, jas); D('hand', a.hand, e - .12, kan, r === 1 || i % 4 === 0 ? HANDSCHOEN : HUID[r], s.stuur); } };

// ---- routekeuze ----
// de rijrichtingen van straten waar een fietspad naast ligt (stad/verkeer/fiets_naast.json, bouw/fiets_naast.mjs); voor sluit() van de stroom fietsers in stadsverkeer.js
export const straatMetPad = (net, naast) => naast && naast.n === net.E.length ? naast.e.flatMap(i => net.E[i].twee ? [i * 2, i * 2 + 1] : [i * 2]) : [];
