// Dienstregeling: welke trein staat of rijdt waar op welk moment. Losse module zonder beeld, zodat hij apart te testen is.
// Tijd t is in seconden sinds middernacht (plaatselijke tijd) van de dienstdag.
const V0 = 22, REM = .6, TREK = .5, DOOR = 33; // m/s en m/s²; schatting
const lijn = p => { const s = [0]; for (let i = 1; i < p.length; i++) s.push(s[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); return { p, s, L: s[s.length - 1] }; };
export function plek(l, s) { // punt op een lijn; voorbij de einden rechtdoor
  const { p, s: S } = l; let a = 0, b = S.length - 1; while (b - a > 1) { const m = a + b >> 1; if (S[m] <= s) a = m; else b = m; }
  const f = (s - S[a]) / (S[b] - S[a] || 1), q = p[a], r = p[b]; return [q[0] + (r[0] - q[0]) * f, q[1] + (r[1] - q[1]) * f, q[2] + (r[2] - q[2]) * (f < 0 || f > 1 ? 0 : f)]; }
export const STEL = { ic6: ['ic_kop', 'ic_mid', 'ic_mid', 'ic_mid', 'ic_mid', 'ic_kop'], ic4: ['ic_kop', 'ic_mid', 'ic_mid', 'ic_kop'], spr4: ['spr_kop', 'spr_mid', 'spr_mid', 'spr_kop'], spr3: ['spr_kop', 'spr_mid', 'spr_kop'], gtw: ['gtw_kop', 'gtw_mid', 'gtw_kop'], nacht: ['loc', ...Array(8).fill('rijtuig')] };
export const LANG = { ic_kop: 27.4, ic_mid: 26.9, spr_kop: 21.1, spr_mid: 16.8, gtw_kop: 18.1, gtw_mid: 4.5, loc: 18.9, rijtuig: 26.4 };
const NAAM = { ic6: 'dubbeldekker, 6 bakken', ic4: 'dubbeldekker, 4 bakken', spr4: 'sprinter, 4 bakken', spr3: 'sprinter, 3 bakken', gtw: 'lichte trein naar Gorinchem', nacht: 'locomotief met rijtuigen' };
export function maakDienst(D, spoor) {
  const bits = D.patronen.map(p => Uint8Array.from(atob(p), c => c.charCodeAt(0))), rijdt = (b, d) => bits[b][d >> 3] >> (7 - (d & 7)) & 1;
  const begin = Date.UTC(...D.begin.split('-').map((v, i) => i === 1 ? v - 1 : +v)), H = D.haltes, W = /Zwijndrecht|Rotterdam|Barendrecht/;
  const R = D.ritten.map(r => ({ a: r[0], v: r[1], sp: D.sporen[r[2]], lijn: D.lijnen[r[3]], soort: D.soorten[r[4]], van: H[r[5]], naar: H[r[6]], vor: H[r[7]], vol: H[r[8]], b: r[9], stopt: !!r[10] }));
  const net = {}; for (const [k, v] of Object.entries(spoor)) { if (v.door) { net[k] = { l: lijn(v.door) }; continue; }
    const we = v.Win && { l: lijn([...v.Win, ...(v.Ouit || []).slice(1)]), s0: lijn(v.Win).L }, ow = v.Oin && { l: lijn([...v.Oin, ...(v.Wuit || []).slice(1)]), s0: lijn(v.Oin).L }; // spoor met één kant: rechtdoor voorbij de halte
    const w2 = !v.Win && v.Ouit ? { l: lijn(v.Ouit), s0: 0 } : we, o2 = !v.Oin && v.Wuit ? { l: lijn(v.Wuit), s0: 0 } : ow; net[k] = { W: w2, O: o2, doodW: !v.Win, doodO: !v.Oin }; }
  const stel = r => { const t = r.a ?? r.v, spits = t > 390 && t < 555 || t > 945 && t < 1110; return r.lijn === 'RS41' ? 'gtw' : r.lijn[0] === 'S' ? (r.lijn === 'S59' ? 'spr3' : 'spr4') : /ES|GV|BST/.test(r.soort) || /^$/.test(r.lijn) && r.soort !== 'SPR' && !r.stopt ? 'nacht' : r.soort === 'SPR' || r.soort === 'ST' ? 'spr4' : spits || /IC2/.test(r.lijn) ? 'ic6' : 'ic4'; };
  const lengte = s => STEL[s].reduce((a, n) => a + LANG[n], 0), dagen = new Map();
  function dag(d) { // alle bezoeken van één dienstdag
    if (dagen.has(d)) return dagen.get(d); let i = d, oud = false; if (i < 0 || i >= D.dagen) { oud = true; i = ((d % 7) + 7) % 7 + 21; }
    const rit = R.filter(r => rijdt(r.b, i)), uit = [], kop = [], eind = [];
    for (const r of rit) { const S = stel(r), b = { sp: r.sp || '1', stel: S, L: lengte(S), in: r, uit: r, van: W.test(r.vor || '') ? 'W' : 'O', naar: W.test(r.vol || '') ? 'W' : 'O' };
      if (!r.stopt) { uit.push({ ...b, door: true, t0: (r.v ?? r.a) * 60, t1: (r.v ?? r.a) * 60, net: b.van === 'W' ? 'door_o' : 'door_w' }); continue; }
      if (r.a != null && r.v != null && r.vor && r.vol) uit.push({ ...b, t0: r.a * 60, t1: Math.max(r.v * 60, r.a * 60 + 25) }); else if (r.vor) eind.push(b); else kop.push(b); }
    const bezet = (sp, a, b) => uit.some(u => !u.door && u.sp === sp && u.t0 < b && u.t1 > a) || eind.some(u => u.sp === sp && u.in.a * 60 > a && u.in.a * 60 < b);
    kop.sort((a, b) => a.uit.v - b.uit.v); eind.sort((a, b) => a.in.a - b.in.a); const ander = q => q === 'W' ? 'O' : 'W', weg = n => net[n.sp] || net[1];
    for (const e of eind) { const a = e.in.a * 60, k = kop.find(k => !k.weg && k.sp === e.sp && k.uit.v >= e.in.a + 2 && k.uit.v - e.in.a < 100 && k.stel.slice(0, 2) === e.stel.slice(0, 2) && !bezet(e.sp, a, k.uit.v * 60));
      if (k) { k.weg = true; uit.push({ ...e, uit: k.uit, naar: k.naar, t0: a, t1: k.uit.v * 60 }); } else { const n = weg(e), nr = n.doodW ? 'O' : n.doodO ? 'W' : ander(e.van); uit.push({ ...e, uit: null, naar: nr, t0: a, t1: a + 180 }); } }
    for (const k of kop) if (!k.weg) { const n = weg(k), va = n.doodW ? 'O' : n.doodO ? 'W' : ander(k.naar); uit.push({ ...k, in: null, van: va, t0: k.uit.v * 60 - 240, t1: k.uit.v * 60 }); }
    uit.sort((a, b) => a.t0 - b.t0); uit.oud = oud; uit.forEach((u, i) => u.id = d + '-' + i); dagen.set(d, uit); if (dagen.size > 6) dagen.delete(dagen.keys().next().value); return uit; }
  const af = (T, a) => T < V0 / a ? .5 * a * T * T : V0 * V0 / (2 * a) + V0 * (T - V0 / a);
  // alle treinen in beeld op tijdstip lokaal (ms alsof het UTC is)
  function treinen(lokaal) { const d = Math.floor((lokaal - begin) / 864e5), t = (lokaal - begin) / 1000 - d * 86400, uit = [];
    for (const [dd, tt_] of [[d, t], [d - 1, t + 86400]]) for (const b of dag(dd)) { const tt = tt_ - (b.d || 0); /* b.d = vertraging in s, b.uitval = rijdt niet; zie actueel.js */ if (b.uitval || tt < b.t0 - 130 || tt > b.t1 + 130) continue; let l, s, v;
      if (b.door) { l = net[b.net].l; s = l.L / 2 + DOOR * (tt - b.t0); v = DOOR; }
      else { const n = net[b.sp] || net[1]; if (tt < b.t0) { const q = n[b.van] || n.W || n.O, T = b.t0 - tt; l = q.l; s = q.s0 - af(T, REM); v = Math.min(V0, REM * T); } else { const q = n[b.naar === 'O' ? 'W' : 'O'] || n.W || n.O, T = Math.max(0, tt - b.t1); l = q.l; s = q.s0 + af(T, TREK); v = Math.min(V0, TREK * T); } }
      if (s + b.L / 2 < -5 || s - b.L / 2 > l.L + 5) continue; uit.push({ b, l, s, v, staat: b.door ? 'rijdt door' : tt < b.t0 ? 'komt aan' : tt <= b.t1 ? 'staat stil' : 'vertrekt', t: tt }); }
    return uit; }
  function vertrek(lokaal, n) { const d = Math.floor((lokaal - begin) / 864e5), t = (lokaal - begin) / 1000 - d * 86400, uit = []; for (const [dd, bij] of [[d - 1, -86400], [d, 0], [d + 1, 86400]]) for (const b of dag(dd)) if (!b.door && b.uit && b.uit.v != null && b.t1 + bij + (b.d || 0) > t - 5) uit.push({ b, t: b.t1 + bij + (b.d || 0) }); uit.sort((a, b) => a.t - b.t); return uit.slice(0, n).map(u => ({ ...u, over: u.t - t })); }
  function volgende(lokaal) { const d = Math.floor((lokaal - begin) / 864e5), t = (lokaal - begin) / 1000 - d * 86400; let best = Infinity; for (const [dd, bij] of [[d, 0], [d + 1, 86400]]) for (const b of dag(dd)) { const q = b.t0 + bij - 28; if (!b.door && q > t + 5 && q < best) best = q; } return begin + (d * 86400 + best) * 1000; }
  return { dag, treinen, vertrek, volgende, begin, net, naam: s => NAAM[s], verlopen: l => !!dag(Math.floor((l - begin) / 864e5)).oud };
}
