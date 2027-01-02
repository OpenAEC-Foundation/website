// Busdienstregeling: welke bus staat of rijdt waar op welk moment. Losse module zonder beeld, zodat hij apart te testen is.
// Halte A en B liggen aan de noordkant van de kap (richting het oosten), C en D aan de zuidkant (richting het centrum).
export const PAAL = { A: 248, B: 290, C: 247, D: 202 }; // plek van de haltepaal langs de as van het station, uit de dienstregeling
const REM = 1, T0 = 9.5, LANGS = 45, LEEG = 150; // m/s², s: rem- en optrektijd, stilstand bij het eindpunt, hoe lang voor vertrek een lege bus klaarstaat
const tussen = (X, Y, x) => { let a = 0, b = X.length - 1; if (x <= X[0]) return Y[0] - (X[0] - x) * 9; if (x >= X[b]) return Y[b] + (x - X[b]) * 9; while (b - a > 1) { const m = a + b >> 1; if (X[m] <= x) a = m; else b = m; } return Y[a] + (Y[b] - Y[a]) * (x - X[a]) / (X[b] - X[a] || 1); };
export function maakBussen(D, ritten) {
  const E = [.9818, -.1899], wegen = ritten.map(r => { const S = r.l.s, v = r.v.map(q => Math.min(q, 9.5)), t = [0]; for (let i = 1; i < S.length; i++) t.push(t[i - 1] + (S[i] - S[i - 1]) / ((v[i] + v[i - 1]) / 2)); const u = r.p.map(q => q[0] * E[0] + q[1] * E[1]), langs = r.p.map((q, i) => u[i] > 170 && u[i] < 320 && q[0] * -E[1] + q[1] * E[0] > 12 && q[0] * -E[1] + q[1] * E[0] < 40); return { ...r, t, u, langs }; });
  const weg = (perron, van, naar) => wegen.findIndex(w => w.perron === perron && (!van || w.van === van) && (!naar || w.naar === naar));
  const halteS = (w, u) => { let b = -1; w.u.forEach((q, i) => { if (w.langs[i] && (b < 0 || Math.abs(q - u) < Math.abs(w.u[b] - u))) b = i; }); return b < 0 ? w.l.L / 2 : w.l.s[b]; };
  // plek langs de rit op tijdstip t: op tijd bij de halte, met remmen en optrekken
  function plaats(r, t) { const w = wegen[r.w], S = w.l.s, T = t < r.t0 ? r.t0 - t : t > r.t1 ? t - r.t1 : 0, k = t < r.t0 ? -1 : 1; if (!T) return r.sh; const af = T < T0 ? .5 * REM * T * T : null; return af !== null ? r.sh + k * af : k * Math.max(k * r.sh, k * tussen(w.t, S, tussen(S, w.t, r.sh) + k * (T - T0 / 2))); }
  const klaar = b => { b.w = b.halte < 'C' ? weg('voor', 'noord', b.naarO) : weg('achter', b.vanO, 'noord'); b.sh = halteS(wegen[b.w], PAAL[b.halte] + (b.halte < 'C' ? -1 : 1) * (5 + 14 * b.vak)); return b; };
  if (!D || !wegen.length) return { wegen, plaats, klaar, dag: () => [], nu: () => [], vertrek: () => [], begin: 0 };
  const bits = D.patronen.map(p => Uint8Array.from(atob(p), c => c.charCodeAt(0))), begin = Date.UTC(...D.begin.split('-').map((v, i) => i === 1 ? v - 1 : +v)), dagen = new Map();
  const R = D.ritten.map(r => ({ a: r[0], v: r[1], lijn: r[2], naar: D.namen[r[3]], halte: r[4], van: D.namen[r[5]], vol: D.namen[r[6]], pv: r[7], pn: r[8], b: r[9] }));
  function dag(d) { if (dagen.has(d)) return dagen.get(d); const oud = d < 0 || d >= D.dagen, i = oud ? ((d % 7) + 7) % 7 + 28 : d, uit = [];
    for (const r of R) { if (!(bits[r.b][i >> 3] >> (7 - (i & 7)) & 1)) continue; const begint = r.a == null, eindigt = r.v == null; uit.push({ ...r, begint, eindigt, t0: begint ? r.v * 60 - LEEG : r.a * 60, t1: eindigt ? r.a * 60 + LANGS : Math.max(r.v * 60, r.a == null ? 0 : r.a * 60 + 25), naarO: !eindigt && r.pn && r.pn[1] > 0 ? 'toulon' : 'oost', vanO: !begint && r.pv && r.pv[1] > 0 ? 'oranjepark' : 'oost' }); }
    uit.sort((a, b) => a.t0 - b.t0); const bezet = {}; for (const b of uit) { const q = bezet[b.halte] ||= []; b.vak = 0; while (b.vak < 2 && q[b.vak] > b.t0 - 14) b.vak++; q[b.vak] = b.t1; klaar(b); } // staat er al een bus, dan sluit de volgende erachter aan
    uit.forEach((b, i) => { b.id = 'b' + d + '-' + i; }); uit.oud = oud; dagen.set(d, uit); if (dagen.size > 6) dagen.delete(dagen.keys().next().value); return uit; }
  const knip = lok => { const d = Math.floor((lok - begin) / 864e5); return [d, (lok - begin) / 1000 - d * 86400]; };
  function nu(lok) { const [d, t] = knip(lok), uit = []; for (const [dd, tt] of [[d, t], [d - 1, t + 86400]]) for (const b of dag(dd)) { const u = tt - (b.d || 0); /* vertraging, zie actueel.js */ if (!b.uitval && u > (b.vanaf ?? b.t0 - 150) && u < b.t1 + 150) { const s = plaats(b, u); if (s > -14 && s < wegen[b.w].l.L + 14) uit.push({ b, s, t: u, staat: u < b.t0 ? 'komt aan' : u <= b.t1 ? 'staat stil' : 'vertrekt' }); } } return uit; }
  function vertrek(lok, n) { const [d, t] = knip(lok), uit = []; for (const [dd, bij] of [[d - 1, -86400], [d, 0], [d + 1, 86400]]) for (const b of dag(dd)) { const v = b.t1 + bij + (b.d || 0); if (!b.eindigt && v > t - 5) uit.push({ b, t: v, over: v - t }); } return uit.sort((a, b) => a.t - b.t).slice(0, n); }
  return { wegen, plaats, klaar, dag, nu, vertrek, begin, kanVanaf: true };
}
