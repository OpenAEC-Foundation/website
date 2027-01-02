// Dubbeldekker om zelf mee te vliegen: een klassiek lesvliegtuig met open zitjes, stervormige motor en spandraden. Het toestel is
// verzonnen en heeft geen registratie of merk. stadsrijden.js bewaart toetsen, camera en scherm; hier staan het vliegmodel, de vorm en de meters.
// Maten en snelheden horen bij een licht toestel uit de jaren dertig, maar zijn geschat: het draait en klimt vlotter dan echt, zodat je tussen de gebouwen uit de voeten kunt.
const { min, max, abs, hypot, sin, cos, tan, sign, round, exp, PI } = Math, klem = (v, a, b) => min(max(v, a), b), naar = (a, b, s) => a + klem(b - a, -s, s);
// snelheden in m/s. traag: daaronder valt de lift weg. max: recht vooruit met vol gas
export const DUBBEL = { naam: 'Dubbeldekker', max: 42, traag: 13, start: 27, hardst: 30, zak: 4, voor: 2.9, breed: 4.6, d: 17, el: 9, z: .9,
  tip: 'W en S neus op en neer, A en D draaien. E of Shift meer gas, Q of spatie minder gas en remmen. Landen: gas dicht en laten zakken boven een weg of weiland. C: in de cockpit.',
  tipraak: '▲ ▼ neus op en neer, ◀ ▶ draaien. » meer gas, « minder gas en remmen. Landen: gas dicht en laten zakken boven een weg of weiland.' };
export const OOG = [-1.16, 0, 1.13]; // waar de vlieger kijkt: achter het windscherm van het achterste zitje
export const WIEL = 1.05; // hoogte van het midden van het toestel boven de grond als het op zijn wielen staat
const STAART = .156, TREK = 7, TOP = 90, WA = .00208, WB = 173, G0 = 9.81, NEUS = .38; // trekkracht, luchtweerstand en stijghoek, per kilo
const WEER = ' Druk op W of ▲ om weer op te stijgen.';

export const begin = p => ({ x: p.x, y: p.y, z: p.z, h: p.h, v: DUBBEL.start, p: 0, s: 0, b: 0, k: 0, g: .45, hg: -99, grond: false, over: false, eind: '', t: 0, vrij: false, zeg: '' });
const af = (q, reden) => ({ ...q, v: 0, b: 0, over: false, grond: false, eind: reden, t: 0, vrij: false, zeg: reden + WEER });

// Een stap. q = { x, y, z, h richting, v snelheid, p stand van de neus, b hoek van de baan, k helling in radialen, s roer, g gas 0..1, grond, over, eind }
// i = { gas: knuppel -1..1 (omhoog +), stuur: -1..1 (links +), meer, minder }; omg(x, y, z) = { h grond, dak, water, vlak, ruw }
export const stapDubbel = (q, i, omg, dt) => { const D = DUBBEL, VS = D.traag; let g = klem(q.g + ((i.meer ? 1 : 0) - (i.minder ? 1 : 0)) * .5 * dt, 0, 1); const s = naar(q.s, i.stuur, 3 * dt);
  if (q.eind) { // zacht tot rust komen, en pas weer weg als de knop opnieuw wordt ingedrukt
    const o = omg(q.x, q.y, q.z), op = i.meer || i.gas > 0, vloer = (o.dak > o.h + 1.5 && q.z - WIEL > o.dak - 1.5 ? o.dak : o.h) + WIEL - (o.water ? .45 : 0), t = q.t + dt;
    if (op && q.vrij && t > 1) return { ...begin(q), z: max(o.h, o.dak) + 70, h: q.h, zeg: 'Je vliegt weer.' };
    return { ...q, t, vrij: q.vrij || !op, g: max(0, q.g - dt), k: q.k * exp(-3 * dt), p: q.p + ((o.water ? -.06 : STAART) - q.p) * min(1, 2 * dt), s: q.s * exp(-3 * dt), z: q.z > vloer ? max(vloer, q.z - 3.5 * dt) : naar(q.z, vloer, 2 * dt), zeg: '' }; }
  const trek = v => g * TREK * (1 - v / TOP);
  if (q.grond) { // uitrollen, taxien en opstijgen
    const rem = i.minder || i.gas < 0, v = max(0, q.v + (trek(q.v) - WA * q.v * q.v) * dt - min(q.v + trek(q.v) * dt, ((q.ruw ? .6 : .25) + (rem ? 4 : 0)) * dt)), h = q.h + s * (.35 + .55 * klem(v / 3, 0, 1)) / (1 + v * .06) * dt;
    if (v > VS * 1.12 && i.gas > 0 || v > VS * 1.45 && g > .5) return { ...q, v, g, s, h, x: q.x + cos(h) * v * dt, y: q.y + sin(h) * v * dt, z: q.z + .06, b: .06, grond: false, zeg: 'Je bent los.' };
    const x = q.x + cos(h) * v * dt, y = q.y + sin(h) * v * dt, o = omg(x, y, q.z), stuit = o.dak > o.h + 1.5 && q.z - WIEL < o.dak - .5 || o.h + WIEL - q.z > .9;
    if (stuit) return v > 6 ? af({ ...q, g: 0 }, 'Je rolt ergens tegenaan.') : { ...q, v: 0, g, s, h, zeg: v > .3 ? 'Hier kun je niet door. Draai met A en D.' : '' };
    if (o.water) return af({ ...q, x, y }, 'Je rolt het water in.');
    const p = naar(q.p, STAART * (1 - klem((v - 5) / 5, 0, 1)), .35 * dt); return { ...q, x, y, h, v, g, s, p, k: naar(q.k, 0, dt), b: 0, hg: o.h, ruw: o.ruw, z: naar(q.z, o.h + WIEL, 5 * dt), zeg: '' }; }
  // in de lucht. Hoe langzamer, hoe minder ver het toestel overhelt: een bocht brengt je dus niet in een overtrek
  const k = naar(q.k, i.stuur * klem((q.v / VS - 1.05) * 1.5, .12, .87), 1.7 * dt), over = q.v < VS * (q.over ? 1.15 : 1), hoog = q.z - q.hg - WIEL, f = max(q.v, VS * .8);
  // laat je de knuppel los, dan blijft het toestel op hoogte, of zakt het net genoeg om snelheid te houden. Alleen wie blijft trekken overtrekt
  const rust = klem((q.v - VS * 1.22) * .12, -.4, 0); let wil = over ? -.42 : i.gas > 0 ? i.gas * NEUS + (1 - i.gas) * rust : min(i.gas * .5, rust);
  if (!over && wil < 0 && i.gas >= 0 && hoog < 3) wil *= .35 + .65 * max(0, hoog) / 3; // vlak boven de grond draagt de lucht beter
  const b = naar(q.b, wil, (over ? .9 : .7) * dt), v = max(4, q.v + (trek(q.v) - WA * f * f - WB / (f * f * cos(k) ** 2) - G0 * sin(b)) * dt), zak = v < VS ? (1 - (v / VS) ** 2) * 6 : 0, vz = sin(b) * v - zak;
  const h = q.h + klem(1.5 * G0 * tan(k) / max(v, VS), -.85, .85) * dt, x = q.x + cos(h) * cos(b) * v * dt, y = q.y + sin(h) * cos(b) * v * dt; let z = q.z + vz * dt; if (z > 900) z = 900;
  const o = omg(x, y, z), n = { ...q, x, y, z, h, v, g, s, k, b, over, hg: o.h, p: naar(q.p, over ? b : b + klem(.24 * (VS / v) ** 2 - .03, 0, .2), 1.1 * dt), zeg: over && !q.over ? 'Te langzaam: de vleugels dragen niet meer. Laat de neus zakken en geef gas.' : '' };
  if (o.dak > o.h + 1.5 && z - WIEL < o.dak) return af({ ...n, x: q.x, y: q.y, z: q.z }, 'Je raakt een gebouw.');
  const vl = o.h + WIEL; if (z > vl) return n; if (z < vl - 2.5) return af({ ...n, x: q.x, y: q.y, z: q.z }, 'Je raakt een brug of een helling.');
  if (o.water) return af({ ...n, z: vl }, 'Je ligt in het water. Landen kan op een weg of weiland.');
  const fout = v > D.hardst ? 'Te snel geland: haal eerder het gas weg.' : -vz > D.zak ? 'Te hard geland: trek vlak boven de grond de neus iets op.' : abs(k) > .4 ? 'Een vleugel raakt de grond: land met de vleugels recht.' : !o.vlak ? 'Hier is het te schuin om te landen.' : '';
  return fout ? af({ ...n, z: vl }, fout) : { ...n, z: vl, grond: true, over: false, b: 0, ruw: o.ruw, zeg: `${-vz < 1.3 ? 'Zachte landing!' : 'Geland.'} Remmen met Q of «. Weer weg: vol gas en dan W of ▲.` }; };

// ---- vorm: x naar voren, y links, z omhoog, meters. Losse driehoeken [punten, stof, deel, nummer van het onderdeel] ----
export const DEEL = { romp: 0, schroef: 1, klepL: 2, klepR: 3, hoogte: 4, richting: 5 };
// waar elk bewegend deel om draait: [punt, as]
const SPIL = [null, [[0, 0, .25], 0], [[-.3, 0, .02], 1], [[-.3, 0, .02], 1], [[-3.72, 0, .5], 1], [[-3.78, 0, 0], 2]];
export const dubbeldekker = K => { const T = []; let deel = 0, nr = 0;
  const min3 = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], kruis = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], mid = L => L.reduce((a, p) => [a[0] + p[0] / L.length, a[1] + p[1] / L.length, a[2] + p[2] / L.length], [0, 0, 0]), een = a => { const l = hypot(...a) || 1; return a.map(v => v / l); };
  const vlak = (P, m, uit) => { const N = kruis(min3(P[1], P[0]), min3(P[2], P[0])); if (hypot(...N) < 1e-9) return; T.push([dot(N, uit) < 0 ? [P[0], P[2], P[1]] : P, m, deel, nr]); };
  // ringen aan elkaar; m mag per stuk verschillen, sla(i, j) laat een vak open, binnen draait de buitenkant om
  const loft = (S, m, { dicht = true, sla, binnen } = {}) => { nr++; S.slice(1).forEach((B, i) => { const A = S[i], c = mid([...A, ...B]), st = Array.isArray(m) ? m[i] : m; A.forEach((a, j) => { if (sla && sla(i, j)) return; const q = (j + 1) % A.length; for (const P of [[a, A[q], B[q]], [a, B[q], B[j]]]) { const u = min3(mid(P), c); vlak(P, st, binnen ? u.map(v => -v) : u); } }); });
    if (dicht) for (const [R, Q] of [[S[0], S[1]], [S.at(-1), S.at(-2)]]) { nr++; const c = mid(R), u = min3(c, mid(Q)); R.forEach((a, j) => vlak([c, a, R[(j + 1) % R.length]], Array.isArray(m) ? m[R === S[0] ? 0 : m.length - 1] : m, u)); } };
  const ring = (x, ry, rz, z, n = 16, y = 0) => Array.from({ length: n }, (_, i) => { const a = i / n * 2 * PI; return [x, y + ry * sin(a), z + rz * cos(a)]; }); // punt 0 zit bovenop
  const staaf = (a, b, r, m, n = 4, r2 = r) => { const d = een(min3(b, a)), e = abs(d[0]) > .8 ? [0, 0, 1] : [1, 0, 0], u = een(min3(e, d.map(v => v * dot(e, d)))), w = kruis(d, u); loft([a, b].map(p => Array.from({ length: n }, (_, i) => { const h = (i + .5) / n * 2 * PI; return p.map((v, k) => v + u[k] * cos(h) * r + w[k] * sin(h) * r2); })), m); };
  const bol = (c, r, m, n = 10) => loft([-.97, -.7, -.25, .25, .7, .97].map(h => { const k = Math.sqrt(1 - h * h); return Array.from({ length: n }, (_, i) => [c[0] + r[0] * k * cos(i / n * 2 * PI), c[1] + r[1] * k * sin(i / n * 2 * PI), c[2] + r[2] * h]); }), m);
  const plaat = (R, zet, d, m) => loft([R.map(p => zet(...p, -d)), R.map(p => zet(...p, d))], m);
  const draad = (a, b) => staaf(a, b, .012, K.draad, 3), beide = f => [1, -1].forEach(f);
  // romp met twee open zitjes: de bovenkant is daar echt open, met een donkere bak erin
  const X = [[-4, .03, .1, .44], [-3.2, .14, .22, .4], [-2.4, .25, .33, .36], [-1.68, .35, .42, .32], [-1.08, .41, .48, .3], [-.5, .44, .5, .29], [.1, .46, .51, .28], [1, .48, .51, .26], [1.55, .5, .5, .25], [1.78, .42, .42, .25]], open = [3, 5], R = X.map(a => ring(...a));
  loft(R, K.romp, { sla: (i, j) => open.includes(i) && (j < 2 || j > 13) });
  for (const i of open) { const A = X[i], B = X[i + 1], krimp = (a, x) => ring(x, a[1] * .9, a[2] * .9, a[3]); loft([krimp(A, A[0]), krimp(B, B[0])], K.donker, { binnen: true, dicht: false, sla: (_, j) => j < 2 || j > 13 }); for (const a of [A, B]) { nr++; const P = krimp(a, a[0]), c = [a[0], 0, a[3]]; P.forEach((p, j) => vlak([c, p, P[(j + 1) % 16]], K.donker, [a === A ? 1 : -1, 0, 0])); }
    const rand = [14, 15, 0, 1, 2].map(j => R[i][j]).concat([2, 1, 0, 15, 14].map(j => R[i + 1][j])); rand.forEach((p, j) => staaf(p, rand[(j + 1) % rand.length], .028, K.leer, 5));
    const v = B[0] + .05, t = B[3] + B[2]; const H = [[-.24, -.06], [.24, -.06], [.2, .2], [-.2, .2]].map(([y, z]) => [v - z * .45, y, t + z]); H.forEach((p, j) => staaf(p, H[(j + 1) % 4], .011, K.draad, 4)); } // windscherm: alleen de lijst, want glas is hier niet doorzichtig en de vlieger moet er doorheen kijken
  // vlieger met leren kap, bril en sjaal; geen echt persoon
  bol([-1.4, 0, .74], [.15, .24, .2], K.leer); bol([-1.38, 0, 1.06], [.125, .11, .145], K.kap); bol([-1.3, 0, 1.03], [.07, .075, .095], K.huid, 8); staaf([-1.25, -.085, 1.07], [-1.25, .085, 1.07], .03, K.donker, 6); bol([-1.39, 0, .92], [.12, .12, .055], K.sjaal, 8);
  // vleugels met een bol profiel en ronde punten; de bovenste staat naar voren
  const PROF = [[0, .012], [.06, .055], [.28, .09], [.6, .062], [1, .008], [1, -.006], [.55, -.016], [.08, -.018]], vleugel = (x0, z0, half, koorde, op, va) => beide(k => { const st = [[va, 1], [half - 1.25, 1], [half - .8, 1], [half - .42, .96], [half - .16, .8], [half, .42]]; loft(st.map(([y, c]) => PROF.map(([f, d]) => [x0 - koorde * (.42 + (f - .42) * c), k * y, z0 + op * y + d * koorde * (.55 + .45 * c)])), [K.doek, K.romp, K.doek, K.doek, K.doek], { dicht: true }); });
  const boven = (x, y) => [x, y, 1.42 + .025 * abs(y) + .02], onder = (x, y) => [x, y, -.12 + .045 * abs(y) + .06]; vleugel(1.35, 1.42, 4.6, 1.35, .025, 0); vleugel(.95, -.12, 4.35, 1.3, .045, .38);
  beide(k => { const y = 3 * k, w = .52 * k, r = .46 * k; for (const [a, b] of [[1.08, .68], [.3, -.1]]) { staaf(boven(a, y), onder(b, y), .055, K.hout, 8, .022); staaf([b + .1, .36 * k, .6], boven(a, w), .045, K.hout, 8, .02); draad([b, r, .02], boven(a, y)); draad([b + .03, r, .02], boven(a + .03, y)); draad(boven(a, w), onder(b, y)); }
    draad(boven(1.08, y), onder(-.1, y)); draad(boven(.3, y), onder(.68, y)); draad(boven(1.08, w), [0, .36 * k, .6]);
    deel = k > 0 ? 2 : 3; plaat([[-.16, 2], [-.16, 3.75], [-.46, 3.68], [-.48, 2]], (x, t, d) => [x, k * t, -.095 + .045 * t + d], .014, K.romp); deel = 0; });
  // staart
  const STAB = [[-3.05, 0], [-3.12, .7], [-3.38, 1.3], [-3.6, 1.42], [-3.72, 1.42]]; beide(k => { plaat([...STAB, [-3.72, 0]], (x, y, d) => [x, k * y, .5 + d], .025, K.doek); draad([-3.6, .9 * k, .52], [-3.6, 0, 1.2]); draad([-3.6, .9 * k, .48], [-3.6, .04 * k, .3]); deel = 4; plaat([[-3.74, .08], [-3.74, 1.42], [-3.98, 1.3], [-4.14, .95], [-4.16, .3], [-4.02, .08]], (x, y, d) => [x, k * y, .5 + d], .02, K.romp); deel = 0; });
  plaat([[-3.02, .55], [-3.76, .5], [-3.76, 1.34], [-3.6, 1.3], [-3.3, .98]], (x, z, d) => [x, d, z], .025, K.romp); deel = 5; plaat([[-3.79, .26], [-3.79, 1.36], [-3.98, 1.36], [-4.24, 1.1], [-4.3, .7], [-4.16, .36]], (x, z, d) => [x, d, z], .02, K.doek); deel = 0;
  staaf([-3.45, 0, .22], [-3.72, 0, -.33], .03, K.hout, 6);
  // motor met zeven cilinders in een ster, uitlaat langs de romp
  loft([ring(1.76, .3, .3, .25, 12), ring(2.02, .25, .25, .25, 12), ring(2.2, .14, .14, .25, 12)], K.motor); for (let i = 0; i < 7; i++) { const a = i / 7 * 2 * PI, p = r => [1.95, sin(a) * r, .25 + cos(a) * r]; staaf(p(.2), p(.57), .085, K.donker, 8); for (const r of [.3, .38, .46, .54]) staaf(p(r), p(r + .035), .115, K.motor, 8); }
  staaf([1.8, -.42, -.05], [.9, -.52, -.1], .045, K.donker, 8); staaf([.9, -.52, -.1], [-.1, -.5, -.12], .045, K.donker, 8);
  // onderstel
  beide(k => { const w = [.95, .8 * k, -.72]; for (const x of [.45, 1.35]) staaf([x, .36 * k, -.1], [.95, .7 * k, -.72], .035, K.hout, 8, .02); const schijf = (y, r) => Array.from({ length: 18 }, (_, i) => [w[0] + r * cos(i / 9 * PI), y * k, w[2] + r * sin(i / 9 * PI)]); loft([schijf(.73, .27), schijf(.755, .33), schijf(.845, .33), schijf(.87, .27)], K.band); loft([schijf(.72, .235), schijf(.88, .235)], K.doek); loft([schijf(.7, .05), schijf(.9, .05)], K.motor); draad([1.35, .36 * k, -.1], [.95, -.68 * k, -.7]); });
  staaf([.95, -.75, -.72], [.95, .75, -.72], .03, K.motor, 6);
  // schroef van hout, met een slag erin
  deel = 1; loft([ring(2.18, .1, .1, .25, 10), ring(2.42, .09, .09, .25, 10), ring(2.52, .03, .03, .25, 10)], K.motor); beide(k => loft([[.05, .07, .9], [.3, .1, .7], [.6, .1, .45], [.88, .075, .32], [1, .03, .28]].map(([r, b, h]) => Array.from({ length: 6 }, (_, i) => { const a = i / 3 * PI, u = b * cos(a), v = .018 * sin(a); return [2.32 + u * sin(h) + v * cos(h), k * (u * cos(h) - v * sin(h)), .25 + k * r]; })), K.hout)); deel = 0;
  return T.sort((a, b) => (a[2] === 1) - (b[2] === 1)); }; // de schroef achteraan: die draait elk beeld

// punten en gladde normalen: gemiddeld over vlakken van hetzelfde onderdeel die minder dan 50 graden schelen
export const punten = T => { const n = T.length * 3, P = new Float32Array(n * 3), N = new Float32Array(n * 3), M = new Uint16Array(n), D = new Uint8Array(n), FN = [], bak = new Map(), sl = (p, nr) => nr + ':' + p.map(v => round(v * 1e4)).join();
  T.forEach(([V, m, d, nr], i) => { const a = V[0], u = V[1].map((v, k) => v - a[k]), w = V[2].map((v, k) => v - a[k]), f = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; FN.push(f); V.forEach((p, q) => { P.set(p, (i * 3 + q) * 3); M[i * 3 + q] = m; D[i * 3 + q] = d; const k = sl(p, nr), b = bak.get(k); if (b) b.push(i); else bak.set(k, [i]); }); });
  T.forEach(([V, , , nr], i) => { const f = FN[i], l = hypot(...f); V.forEach((p, q) => { const s = [0, 0, 0]; for (const j of bak.get(sl(p, nr))) { const g = FN[j]; if ((f[0] * g[0] + f[1] * g[1] + f[2] * g[2]) / l / hypot(...g) > .64) for (let k = 0; k < 3; k++) s[k] += g[k]; } const e = hypot(...s) || 1; N.set(s.map(v => v / e), (i * 3 + q) * 3); }); });
  return { n, P, N, M, D, vast: T.filter(t => t[2] !== 1).length * 3 }; };

const MAAT = 6; // punten liggen binnen 6 m van het midden
// punten van de stand in de buffer: eerst de bewegende delen om hun spil, dan het hele toestel rollen. hoek = draaiing per deel, rol = helling
export const zetStand = (B, uit, hoek, rol, van = 0) => { const f = 65535 / (2 * MAAT), a = hoek.map(h => [cos(h), sin(h)]), c = cos(rol), s = -sin(rol), v = [0, 0, 0], w = [0, 0, 0];
  for (let i = van; i < B.n; i++) { const d = B.D[i], S = SPIL[d]; for (let k = 0; k < 3; k++) { v[k] = B.P[i * 3 + k]; w[k] = B.N[i * 3 + k]; }
    if (S) { const [o, as] = S, [C, Z] = a[d], j = (as + 1) % 3, k = (as + 2) % 3, p = v[j] - o[j], q = v[k] - o[k], m = w[j], r = w[k]; v[j] = o[j] + p * C - q * Z; v[k] = o[k] + p * Z + q * C; w[j] = m * C - r * Z; w[k] = m * Z + r * C; }
    const o = i * 12, y = v[1] * c - v[2] * s, z = v[1] * s + v[2] * c, ny = w[1] * c - w[2] * s, nz = w[1] * s + w[2] * c;
    uit.setUint16(o, round((v[0] + MAAT) * f), true); uit.setUint16(o + 2, round((y + MAAT) * f), true); uit.setUint16(o + 4, round((z + MAAT) * f), true); uit.setUint16(o + 6, B.M[i], true); uit.setInt8(o + 8, w[0] * 127); uit.setInt8(o + 9, ny * 127); uit.setInt8(o + 10, nz * 127); } };

// Alles wat stadsrijden.js nodig heeft. hulp = { onder(x, y, z), soortOp(x, y, z), grens(), LO, toets(code) }
export const maakDubbel = (G, M, hulp) => { const { gl } = G, { onder, soortOp, grens, LO, toets = () => false } = hulp; let net = null, uit = null, as = 0, vorig = 0, oud = [9, 9, 9, 9, 9], wielen = 0;
  if (typeof matchMedia === 'function' && matchMedia('(pointer:coarse)').matches) DUBBEL.tip = DUBBEL.tipraak;
  const stof = (...n) => { for (const k of n) { const i = G.MI(k); if (i >= 0) return i; } return G.LAKM; };
  const bouw = () => { const B = net = punten(dubbeldekker({ romp: G.LAKM, doek: stof('kozijn_creme', 'markering'), hout: stof('tafelblad', 'hout'), draad: stof('staalgrijs', 'mast'), donker: stof('mast_zwart'), leer: stof('f_schoen', 'kerkhout', 'mast_zwart'), kap: stof('f_schoen', 'mast_zwart'), huid: stof('huid', 'markering'), sjaal: stof('markering'), ruit: stof('glasplaat', 'mast_wit'), motor: stof('f_staal', 'mast'), band: stof('band', 'mast_zwart') }));
    uit = new DataView(new ArrayBuffer(B.n * 12)); zetStand(B, uit, [0, 0, 0, 0, 0, 0], 0); G.V.eigen_dubbeldekker = { vb: G.buffer(uit.buffer, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW), ib: G.buffer(Uint32Array.from({ length: B.n }, (_, i) => i), gl.ELEMENT_ARRAY_BUFFER), t: B.n, los: [-MAAT, -MAAT, -MAAT, 2 * MAAT / 65535] }; };
  const stand = (q, t) => { const dt = klem(t - vorig, 0, .1); vorig = t; as = (as + (q.eind && q.g < .05 ? 0 : 5 + 15 * q.g) * dt) % (2 * PI); wielen += ((q.grond ? 1 : 0) - wielen) * min(1, dt * 5); // de schroef draait zichtbaar langzamer dan echt: anders lijkt hij stil te staan
    const nu = [q.k, q.s * .35, (q.stok || 0) * .3], anders = nu.some((v, i) => abs(v - oud[i]) > .003), van = anders ? 0 : net.vast; if (anders) oud = nu; zetStand(net, uit, [0, as, nu[1], -nu[1], nu[2], -nu[1]], q.k, van);
    gl.bindBuffer(gl.ARRAY_BUFFER, G.V.eigen_dubbeldekker.vb); gl.bufferSubData(gl.ARRAY_BUFFER, van * 12, new Uint8Array(uit.buffer, van * 12)); };
  const stap = (q, in_, dt) => { const g = grens(), i = { gas: in_.gas, stuur: in_.stuur, meer: in_.snel || toets('KeyE'), minder: in_.langzaam || toets('KeyQ') }; let rand = false;
    if (!q.eind && (q.x < g.x0 + 60 || q.x > g.x1 - 60 || q.y < g.y0 + 60 || q.y > g.y1 - 60)) { const d = Math.atan2((g.y0 + g.y1) / 2 - q.y, (g.x0 + g.x1) / 2 - q.x) - q.h; i.stuur = klem(Math.atan2(sin(d), cos(d)) * 2, -1, 1); rand = true; }
    const c = cos(q.h), s = sin(q.h), omg = (x, y, z) => { const o = onder(x, y, z), laag = z - o.h; let { dak } = o, vlak = true; if (laag < 90) for (const [a, b] of [[2.5, 0], [.5, 4.3], [.5, -4.3]]) dak = max(dak, onder(x + c * a - s * b, y + s * a + c * b, z).dak);
      if (laag < 5) { const H = [[4, 0], [-4, 0], [0, 3], [0, -3]].map(([a, b]) => LO.vloer(x + c * a - s * b, y + s * a + c * b, z)); vlak = max(...H) - min(...H) < 1.3; } const st = laag < 5 || q.eind ? soortOp(x, y, o.h) : 0; return { h: o.h, dak, vlak, water: st === 5, ruw: st === 4 || st === 8 }; };
    const n = stapDubbel(q, i, omg, dt); n.stok = naar(q.stok || 0, i.gas, 4 * dt); n.x = klem(n.x, g.x0 + 20, g.x1 - 20); n.y = klem(n.y, g.y0 + 20, g.y1 - 20); if (rand && !n.zeg) n.zeg = 'Hier houdt de kaart op, je draait terug.'; return n; };
  // meters: snelheid, hoogte en gas
  const meter = document.createElement('div'); meter.style.cssText = 'clear:both;display:none;grid-template-columns:repeat(3,1fr);gap:8px;padding-top:8px;font-variant-numeric:tabular-nums'; const vak = n => { const d = document.createElement('div'), a = document.createElement('span'), b = document.createElement('b'); a.textContent = n; a.style.cssText = 'display:block;font-size:.75rem'; b.style.cssText = 'font-size:1.125rem;white-space:nowrap'; d.append(a, b); meter.append(d); return b; }, [mS, mH, mG] = ['Snelheid', 'Hoogte', 'Gas'].map(vak);
  const balk = document.createElement('i'); balk.style.cssText = 'display:block;height:5px;border-radius:3px;margin-top:3px'; mG.parentNode.append(balk); let tekst = ''; const schrijf = (e, t) => { if (e.textContent !== t) e.textContent = t; };
  const toon = q => { const p = round(q.g * 100), s = `${round(q.v * 3.6)}|${max(0, round(q.z - WIEL - LO.vloer(q.x, q.y, 99)))}|${p}`; if (s === tekst) return; tekst = s; const [a, b] = s.split('|'); schrijf(mS, a + ' km/u'); schrijf(mH, b + ' m'); schrijf(mG, p + '%'); mS.style.color = q.over || !q.grond && !q.eind && q.v < DUBBEL.traag * 1.1 ? '#B91C1C' : ''; balk.style.background = `linear-gradient(90deg,#F08C0A ${p}%,#E7E5E4 ${p}%)`; };
  const los = (q, t, nacht) => { if (!net) bouw(); stand(q, t); const c = cos(q.h), s = sin(q.h), g = LO.vloer(q.x, q.y, 99), hoog = q.z - g, z = q.z - .95 * sin(q.p) * wielen, licht = []; if (nacht) for (const [b, kl] of [[4.5, [1, .1, .08]], [-4.5, [.1, 1, .3]]]) { const u = b * cos(q.k); licht.push(q.x - s * u, q.y + c * u, z + 1.5 - b * sin(q.k), 0, ...kl, .9, .7, 0); }
    return { rij: { eigen_dubbeldekker: [q.x, q.y, z, q.h, .62, .05, .035, q.p] }, vlek: hoog < 160 ? [q.x, q.y, g + .08, q.h, 0, 0, 0, .55 * (1 - hoog / 160), DUBBEL.voor + .4, DUBBEL.breed * max(.5, cos(q.k)) + .2] : [], licht, plas: [] }; };
  return { begin, stap, los, meter, toon, get driehoeken() { return net ? net.n / 3 : 0; } }; };
