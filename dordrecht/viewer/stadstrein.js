// Treinen buiten het stationsgebied: elke trein uit de dienstregeling (dienst.js) rijdt door naar Zwijndrecht, Dordrecht Zuid of Stadspolders.
// Bouwscript: bouw/stadsspoor.py (stad/ov/spoortrein.bin): de weg per uitgang, met haltes en maximumsnelheid, en per rit de haltes voor en na Dordrecht.
// Het deel zonder beeld (maakLoop) is apart te testen. Haltes en minuten zijn echt; de seconden, het optrekken en remmen en het gekozen spoor zijn geschat.
import { plek, STEL, LANG } from './dienst.js?v=304600';
const { hypot, min, max, abs, sqrt, atan2, cos, sin, PI } = Math, V0 = 22, REM = .6, TREK = .5, DOOR = 33, A = .5; // de eerste vier zijn die van dienst.js
// tijd en snelheid na d meter optrekken (of andersom: remmen) zoals dienst.js dat doet
const inhaal = (d, a) => d < V0 * V0 / (2 * a) ? [sqrt(2 * d / a), sqrt(2 * d * a)] : [d / V0 + V0 / (2 * a), V0];
const lijn = p => { const s = [0]; for (let i = 1; i < p.length; i++) s.push(s[i - 1] + hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); return { p, s, L: s[s.length - 1] }; };

// Rijden van s0 (snelheid v0) naar s1 (snelheid v1): optrekken of afremmen, vaste snelheid, en weer afremmen of optrekken.
// Zoekt de snelheid waarmee dat T seconden duurt; hooguit vm. Lukt dat niet, dan duurt het langer. traag = laagste kruissnelheid (dan is hij te vroeg).
export function been(s0, v0, s1, v1, T, vm, traag = 2) {
  const D = s1 - s0, rest = v => D - abs(v * v - v0 * v0) / (2 * A) - abs(v * v - v1 * v1) / (2 * A), tijd = v => abs(v - v0) / A + abs(v1 - v) / A + max(0, rest(v)) / v;
  let top = vm; if (rest(top) < 0) { let a = max(v0, v1, .5), b = vm; if (rest(a) < 0) top = a; else { for (let i = 0; i < 40; i++) { const m = (a + b) / 2; rest(m) < 0 ? b = m : a = m; } top = a; } }
  let v = top; if (tijd(top) < T) { let a = min(traag, top), b = top; if (tijd(a) <= T) v = a; else { for (let i = 0; i < 40; i++) { const m = (a + b) / 2; tijd(m) > T ? a = m : b = m; } v = b; } }
  const t1 = abs(v - v0) / A, d1 = abs(v * v - v0 * v0) / (2 * A), r = max(0, rest(v)), t2 = r / v, t3 = abs(v1 - v) / A;
  return { duur: t1 + t2 + t3, v, f: [[0, s0, v0, v > v0 ? A : -A], [t1, s0 + d1, v, 0], [t1 + t2, s0 + d1 + r, v, v1 > v ? A : -A]] };
}
const sleutel = (a, v, sp, l, so, van, naar, vor, vol, b, st) => [a, v, sp, l, so, van, naar, vor, vol, b, +st].join('|');

export function maakLoop(D, dienst, S) {
  const H = D.haltes, nr = new Map(); D.ritten.forEach((r, i) => { const k = sleutel(r[0], r[1], D.sporen[r[2]], D.lijnen[r[3]], D.soorten[r[4]], H[r[5]], H[r[6]], H[r[7]], H[r[8]], r[9], !!r[10]); if (!nr.has(k)) nr.set(k, i); });
  const haltes = r => { const i = r && nr.get(sleutel(r.a, r.v, r.sp, r.lijn, r.soort, r.van, r.naar, r.vor, r.vol, r.b, r.stopt)); return i === undefined || i === null ? [[], []] : S.haltes[i].map(l => l.map(([p, a, v]) => ({ naam: S.plaats[p], a, v }))); };
  const W = Object.entries(S.weg).map(([naam, w]) => { const l = lijn(w.p); let som = 0; w.v.forEach(([s, v], i) => { som += v * ((i + 1 < w.v.length ? w.v[i + 1][0] : l.L) - s); }); return { naam, ...w, l, vm: som / l.L / 3.6 * .96 }; });
  const uitgang = (q, soort) => W.find(w => hypot(w.p[0][0] - q[0], w.p[0][1] - q[1]) < 4 && !(w.naam.endsWith('uit') || w.naam.endsWith('in')) || w.naam.endsWith(soort) && hypot(w.p[0][0] - q[0], w.p[0][1] - q[1]) < 4);
  // een lijn uit dienst.js met aan beide kanten de rest van de weg eraan vast; off = waar de oude lijn begint
  const verlengd = new Map(), lang = l => { if (verlengd.has(l)) return verlengd.get(l); const a = uitgang(l.p[0], 'in'), b = uitgang(l.p[l.p.length - 1], 'uit'), p = [...(a ? [...a.p].reverse() : []), ...l.p, ...(b ? b.p : [])], e = { l: lijn(p), a, b }; e.off = a ? e.l.s[a.p.length] : 0; e.uit = b ? e.l.s[p.length - b.p.length] : e.l.L;
    e.van = a ? a.l.L - a.grens : 0; e.tot = b ? e.uit + b.grens : e.l.L; verlengd.set(l, e); return e; };
  const net = (b, k) => { const n = dienst.net[b.sp] || dienst.net[1]; return n[k] || n.W || n.O; }, plannen = new WeakMap();
  // het rijplan van een trein buiten het station: vakken [tijd, plek, snelheid, versnelling], aankomend (in) en vertrekkend (uit)
  function plan(b) { let p = plannen.get(b); if (p && p.sp === b.sp) return p; p = { in: null, uit: null, sp: b.sp }; plannen.set(b, p); const half = b.L / 2;
    const heen = b.door ? { l: dienst.net[b.net].l } : net(b, b.van), weg = b.door ? heen : net(b, b.naar === 'O' ? 'W' : 'O'), ei = lang(heen.l), eu = lang(weg.l);
    if (eu.b) { const rand = weg.l.L + 5 + half, d = b.door ? weg.l.L / 2 + 5 + half : rand - weg.s0, [T0, v0] = b.door ? [d / DOOR, DOOR] : inhaal(d, TREK); let t = b.t1 + T0, s = eu.off + rand, v = v0; const f = [], stop = [], ver = eu.tot + half, vm = eu.b.vm;
      for (const h of haltes(b.uit)[1]) { const x = eu.b.halte[h.naam]; if (x === undefined || eu.uit + x < s) { stop.push({ ...h }); break; } const doel = (h.a === h.v ? h.v * 60 - 35 : h.a * 60), q = been(s, v, eu.uit + x, 0, doel - t, vm, .6 * vm); f.push(...q.f.map(k => [t + k[0], ...k.slice(1)])); t += q.duur; s = eu.uit + x; v = 0; const weg_ = max(t + 20, h.v * 60); f.push([t, s, 0, 0]); stop.push({ ...h, s, tA: t, tV: weg_ }); t = weg_; }
      const top = max(v, vm); f.push([t, s, v, A], [t + (top - v) / A, s + (top * top - v * v) / (2 * A), top, 0]); const l = f[f.length - 1]; p.uit = { e: eu, f, t0: f[0][0], t1: l[0] + max(0, ver - l[1]) / top, stop }; }
    if (ei.a) { const s0 = b.door ? heen.l.L / 2 : heen.s0, d = s0 + 5 + half, [T0, v0] = b.door ? [d / DOOR, DOOR] : inhaal(d, REM); let t = b.t0 - T0, s = ei.off - 5 - half, v = v0; const f = [], stop = [], ver = ei.van - half, vm = ei.a.vm; p.in = { e: ei, f, t1: t, stop };
      for (const h of haltes(b.in)[0]) { const x = ei.a.halte[h.naam]; if (x === undefined || ei.a.l.L - x > s) { stop.push({ ...h }); break; } const van = ei.a.l.L - x, snel = been(van, 0, s, v, 0, vm), rustig = been(van, 0, s, v, 1e9, vm, .6 * vm); let weg_ = h.v * 60; if (t - weg_ > rustig.duur) weg_ = v ? min(weg_ + 45, t - rustig.duur) : weg_; if (t - weg_ < snel.duur) weg_ = t - snel.duur; // te krap: iets eerder weg
        const q = been(van, 0, s, v, t - weg_, vm, v ? 2 : .6 * vm); const aan = min(h.a === h.v ? h.v * 60 - 35 : h.a * 60, weg_ - 20); f.unshift([aan, van, 0, 0], ...q.f.map(k => [weg_ + k[0], ...k.slice(1)]), ...(weg_ + q.duur < t - .01 ? [[weg_ + q.duur, s, v, 0]] : [])); stop.push({ ...h, s: van, tA: aan, tV: weg_ }); t = aan; s = van; v = 0; }
      const top = max(v, vm), tr = (top - v) / A, dr = (top * top - v * v) / (2 * A), kr = max(0, s - dr - ver) / top; f.unshift([t - tr - kr, s - dr - kr * top, top, 0], [t - tr, s - dr, top, -A]); p.in.t0 = f[0][0]; }
    return p; }
  const staat = (k, t) => { let i = k.f.length - 1; while (i > 0 && k.f[i][0] > t) i--; const [t0, s, v, a] = k.f[i], d = max(0, t - t0); return { s: s + v * d + a * d * d / 2, v: max(0, v + a * d) }; };
  const kern = dienst.treinen; // de oorspronkelijke
  // de treinen die dienst.js zelf kent, op de verlengde lijn: zelfde plek, maar een trein die half buiten staat volgt de echte bocht
  const binnen = lok => kern(lok).map(q => { const e = lang(q.l); return { ...q, l: e.l, s: q.s + e.off, e }; });
  function buiten(lok) { const d = Math.floor((lok - dienst.begin) / 864e5), t = (lok - dienst.begin) / 1000 - d * 86400, uit = []; for (const [dd, tt_] of [[d, t], [d - 1, t + 86400], ...(t > 84000 ? [[d + 1, t - 86400]] : [])]) for (const b of dienst.dag(dd)) { const tt = tt_ - (b.d || 0); if (b.uitval || tt < b.t0 - 1500 || tt > b.t1 + 1500) continue; const p = plan(b); for (const k of [p.in, p.uit]) if (k && tt >= k.t0 && tt < k.t1) { const q = staat(k, tt); uit.push({ b, l: k.e.l, e: k.e, s: q.s, v: q.v, t: tt, kant: k === p.in ? 'in' : 'uit', staat: q.v ? 'onderweg' : 'staat stil' }); } }
    return uit; }
  const alle = lok => { const k = binnen(lok), ids = new Set(k.map(q => q.b.id)); return [...k, ...buiten(lok).filter(q => !ids.has(q.b.id))]; };
  // het eerstvolgende station waar hij stopt, met de tijd in minuten
  const volgende = (b, t) => { const p = plan(b); if (t < b.t0 && b.in) { const S_ = haltes(b.in)[0], P_ = p.in ? p.in.stop : []; for (let i = S_.length - 1; i >= 0; i--) { const x = P_[i] && P_[i].tV !== undefined ? P_[i].tV : S_[i].v * 60; if (x > t) return { naam: S_[i].naam, t: S_[i].a }; } return b.door ? null : { naam: 'Dordrecht', t: b.in.a }; }
    if (!b.uit) return null; const S_ = haltes(b.uit)[1], P_ = p.uit ? p.uit.stop : []; for (let i = 0; i < S_.length; i++) { const x = P_[i] && P_[i].tV !== undefined ? P_[i].tV : S_[i].v * 60; if (x > t) return { naam: S_[i].naam, t: S_[i].a }; } return null; };
  return { plan, binnen, buiten, alle, volgende, lang, W };
}
// de bakken van een trein: naam van het net, plek, richting en helling, zoals in stad.js
export const bakken = q => { const n = STEL[q.b.stel]; let s = q.s + q.b.L / 2; return n.map((k, i) => { const L = LANG[k], m = s - L / 2; s -= L; const om = i === n.length - 1 && k !== 'rijtuig' && n.length > 1, a = plek(q.l, m + L * .36), b = plek(q.l, m - L * .36), h = atan2(a[1] - b[1], a[0] - b[0]), he = atan2(a[2] - b[2], L * .72); return { k, i, n: n.length, L, m, om, h, he, x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, z: (a[2] + b[2]) / 2 }; }); };

export const maakLaag = async (G, U) => {
  const [S, D] = await Promise.all([G.haal(G.map + 'stad/ov/spoortrein.bin?v=304600'), fetch(G.map + 'treinen.json?v=1').then(a => a.json())]), M = U.M, [KX, KY] = G.KERN, loop = maakLoop(D, G.dienst, S.kop);
  G.dienst.treinen = loop.binnen; // zo tekent stad.js zijn deel van een trein op de rand op precies dezelfde plek als wij het onze
  const klok = lok => M.beweeg() ? lok : Math.floor(lok / 30000) * 30000, uur = m => `${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; let nu = [];
  const midden = id => () => { const q = loop.alle(klok(M.nu())).find(q => q.b.id === id); return q ? plek(q.l, q.s) : null; };
  // wie in het station op Meerijden drukt, rijdt na de rand gewoon mee
  const overnemen = () => { const v = M.volgt(); if (!v || !v.b) return; const p = midden(v.b)(); if (!p || abs(p[0]) < KX - 120) return; const { d, el } = M.doel; M.volg({ p: midden(v.b) }); M.doel.d = d; M.doel.el = el; };
  const los = (t, lok, dt, oog) => { overnemen(); const rij = {}, licht = [], vlek = []; nu = []; const ver = G.klein ? 3500 : 7000, k = klok(lok);
    for (const q of loop.alle(k)) { const c = plek(q.l, q.s); if (hypot(c[0] - oog[0], c[1] - oog[1]) > ver || abs(c[0]) < KX - 110 && abs(c[1]) < KY) continue;
      for (const w of bakken(q)) { if (w.m < q.e.van || w.m > q.e.tot || abs(w.x) + w.L / 2 < KX) continue; (rij[w.k] ||= []).push(w.x, w.y, w.z, w.om ? w.h + PI : w.h, 1, 1, 1, w.om ? -w.he : w.he); if (abs(w.x) < KX) continue; nu.push({ q, w }); vlek.push(w.x, w.y, w.z - .1, w.h, 0, 0, 0, .75, w.L / 2 + .5, 2.1);
        if (w.i === 0 || w.i === w.n - 1) { const r = w.i === 0 ? 1 : -1, kx = w.x + cos(w.h) * r * (w.L / 2 + .08), ky = w.y + sin(w.h) * r * (w.L / 2 + .08); for (const g of [-1, 1]) licht.push(kx - sin(w.h) * g * .82, ky + cos(w.h) * g * .82, w.z + 1.25 + w.he * r * w.L / 2, 0, ...(r > 0 ? [1, .93, .78, 1, 1.5, 1.5] : [1, .08, .05, .7, .8, .8])); } } }
    return { rij, licht, vlek }; };
  const kies = (o, r, tot) => { let best = null, bt = tot; for (const { q, w } of nu) for (const f of [-.35, 0, .35]) { const p = [w.x + cos(w.h) * w.L * f - o[0], w.y + sin(w.h) * w.L * f - o[1], w.z + 2 - o[2]], t = p[0] * r[0] + p[1] * r[1] + p[2] * r[2]; if (t > 0 && t - 4 < bt && hypot(p[0] - r[0] * t, p[1] - r[1] * t, p[2] - r[2] * t) < max(w.L * .2, t * .008)) { bt = t - 4; best = q; } }
    if (!best) return null; const b = best.b, rit = best.kant === 'in' ? b.in || b.uit : b.uit || b.in, soort = rit.soort === 'SPR' ? 'Sprinter' : rit.soort === 'ST' ? 'Stoptrein' : rit.soort === 'IC' ? 'Intercity' : 'Trein', v = loop.volgende(b, best.t), leeg = best.kant === 'in' ? !b.in : !b.uit;
    return { t: bt, titel: leeg ? 'Trein zonder reizigers' : soort + (rit.naar ? ' naar ' + rit.naar.replace(/ Centraal$/, '') : ''), tekst: [leeg ? 'Rijdt leeg ' + (best.kant === 'in' ? 'naar Dordrecht' : 'weg') : rit.lijn ? 'Lijn ' + rit.lijn : '', leeg || !v ? '' : best.v ? `Volgende station: ${v.naam}, ${uur(v.t)}` : `Staat in ${(loop.plan(b)[best.kant].stop.find(s => s.s !== undefined && abs(s.s - best.s) < 3) || v).naam}`, best.v ? `Rijdt ${Math.round(best.v * 3.6)} km per uur (schatting)` : '', 'Materieel (schatting): ' + G.dienst.naam(b.stel)].filter(Boolean).join('\n'), volg: midden(b.id) }; };
  return { laag: 'treinen', los, kies, loop };
};
