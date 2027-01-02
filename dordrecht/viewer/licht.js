// Zon, maan en weer: rekent uit hoe het licht op een bepaald moment is. Geen tekenwerk, dus los te testen (licht.test.mjs).
const { sin, cos, asin, atan2, PI, min, max, floor, round, abs } = Math, graad = PI / 180;
const klem = (v, a = 0, b = 1) => max(a, min(b, v)), zacht = (a, b, v) => { v = klem((v - a) / (b - a)); return v * v * (3 - 2 * v); }, tussen = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
// station Dordrecht; het rijksdriehoeksnet staat hier 0,56 graad gedraaid ten opzichte van het ware noorden
export const PLEK = { lat: 51.8075, lon: 4.6686, draai: .56 };
const dagen = utc => utc / 864e5 - 10957.5; // sinds 1 januari 2000, 12 uur

const naarHemel = (d, ra, dec) => { // rechte klimming en declinatie naar hoogte en richting (graden, richting met de klok mee vanaf kaartnoord)
  const st = (280.46061837 + 360.98564736629 * d + PLEK.lon) * graad, u = st - ra, f = PLEK.lat * graad;
  const el = asin(sin(f) * sin(dec) + cos(f) * cos(dec) * cos(u)), az = atan2(-sin(u) * cos(dec), sin(dec) * cos(f) - cos(dec) * cos(u) * sin(f));
  return { el: el / graad, az: ((az / graad + PLEK.draai) % 360 + 360) % 360 }; };
const zonLengte = d => { const g = (357.529 + .98560028 * d) * graad; return (280.459 + .98564736 * d + 1.915 * sin(g) + .02 * sin(2 * g)) * graad; };
export const zonstand = utc => { const d = dagen(utc), l = zonLengte(d), e = (23.439 - 3.6e-7 * d) * graad; return naarHemel(d, atan2(cos(e) * sin(l), cos(l)), asin(sin(e) * sin(l))); };
export const maanstand = utc => { const d = dagen(utc), L = 218.316 + 13.176396 * d, M = (134.963 + 13.064993 * d) * graad, F = (93.272 + 13.22935 * d) * graad, D = (297.85 + 12.190749 * d) * graad;
  const l = (L + 6.289 * sin(M) + 1.274 * sin(2 * D - M) + .658 * sin(2 * D)) * graad, b = 5.128 * sin(F) * graad, e = 23.439 * graad;
  const s = naarHemel(d, atan2(sin(l) * cos(e) - Math.tan(b) * sin(e), cos(l)), asin(sin(b) * cos(e) + cos(b) * sin(e) * sin(l))), hoek = l - zonLengte(d);
  return { ...s, deel: (1 - cos(hoek) * cos(b)) / 2, wassend: sin(hoek) > 0 }; };
// tijd van opkomst en ondergang van de zon op de dag die begint op `van` (ms UTC); bovenrand van de zon, met de breking van de lucht
export const opOnder = van => { const h = t => zonstand(t).el + .833, uit = { op: null, onder: null }; for (let t = van, a = h(t); t < van + 864e5; t += 6e5) { const b = h(t + 6e5); if (a < 0 !== b < 0) { let p = t, q = t + 6e5; for (let i = 0; i < 12; i++) { const m = (p + q) / 2; h(m) < 0 === a < 0 ? p = m : q = m; } uit[a < 0 ? 'op' : 'onder'] = p; } a = b; } return uit; };

// kleuren per zonshoogte: direct zonlicht, licht van de hemel, licht van de grond, hemel boven, horizon, gloed bij de zon
const TRAP = [
  [-18, [0, 0, 0], [.05, .068, .115], [.018, .018, .022], [.006, .009, .024], [.017, .021, .038], [.017, .021, .038]],
  [-9, [0, 0, 0], [.07, .092, .155], [.022, .022, .028], [.016, .026, .068], [.06, .062, .095], [.12, .075, .07]],
  [-4, [0, 0, 0], [.15, .185, .28], [.045, .042, .046], [.05, .078, .165], [.19, .155, .17], [.46, .2, .1]],
  [-.6, [0, 0, 0], [.23, .265, .37], [.08, .07, .062], [.08, .118, .225], [.31, .235, .22], [.68, .31, .12]],
  [2, [1.7, .72, .24], [.27, .31, .42], [.1, .083, .066], [.1, .15, .28], [.35, .275, .25], [.76, .39, .16]],
  [8, [3.6, 2.15, 1.02], [.31, .37, .49], [.15, .12, .088], [.12, .19, .34], [.36, .31, .3], [.72, .43, .2]],
  [16, [4.6, 3.3, 2.0], [.34, .41, .55], [.18, .145, .105], [.11, .21, .44], [.35, .38, .44], [.6, .46, .32]],
  [30, [5.2, 4.3, 3.2], [.38, .47, .62], [.22, .185, .14], [.1, .235, .53], [.33, .435, .56], [.46, .5, .52]],
  [62, [5.5, 4.9, 4.1], [.42, .52, .69], [.25, .215, .17], [.095, .25, .59], [.33, .46, .62], [.39, .49, .62]]];
const opTrap = el => { el = klem(el, -18, 62); let i = 0; while (TRAP[i + 1][0] < el && i < TRAP.length - 2) i++; const a = TRAP[i], b = TRAP[i + 1], t = (el - a[0]) / (b[0] - a[0]); return [1, 2, 3, 4, 5, 6].map(k => tussen(a[k], b[k], t)); };
const licht_ = k => k[0] * .25 + k[1] * .6 + k[2] * .15, richting = ({ az, el }) => [sin(az * graad) * cos(el * graad), cos(az * graad) * cos(el * graad), sin(el * graad)];

// weer: wolk 0-1, regen mm/uur, val (sneeuwval) 0-1, dek (sneeuw op de grond) 0-1, nat 0-1, zicht m, wind m/s, uit graden
export const WEER = {
  helder: { naam: 'Helder', wolk: .08, regen: 0, val: 0, dek: 0, nat: 0, zicht: 40000, wind: 3, uit: 230 },
  bewolkt: { naam: 'Bewolkt', wolk: .85, regen: 0, val: 0, dek: 0, nat: 0, zicht: 18000, wind: 5, uit: 240 },
  regen: { naam: 'Regen', wolk: 1, regen: 5, val: 0, dek: 0, nat: 1, zicht: 5000, wind: 8, uit: 230 },
  mist: { naam: 'Mist', wolk: .7, regen: 0, val: 0, dek: 0, nat: .35, zicht: 160, wind: 1, uit: 90 },
  sneeuw: { naam: 'Sneeuw', wolk: .95, regen: 0, val: .8, dek: 1, nat: .2, zicht: 1800, wind: 3, uit: 40 },
  storm: { naam: 'Storm', wolk: .9, regen: 2.5, val: 0, dek: 0, nat: .8, zicht: 9000, wind: 22, uit: 250 } };

// loofbomen: 1 = vol in blad, 0 = kaal; herfst = hoe geel en bruin
export const boomstand = utc => { const d = (utc - Date.UTC(new Date(utc).getUTCFullYear(), 0, 1)) / 864e5; return { blad: zacht(98, 128, d) * (1 - zacht(305, 335, d)), herfst: zacht(272, 312, d) }; };
// alles wat de viewer nodig heeft om dit moment te tekenen
export const lichtstaat = (utc, uur, w) => {
  const z = zonstand(utc), m = maanstand(utc), [zk, he, gr, zen, hor, gloed] = opTrap(z.el), dicht = zacht(.3, 1, w.wolk), zwaar = klem(w.regen / 8 + w.val * .1, 0, .45), grijs = (k, d, f = 1) => { const l = licht_(k) * f; return tussen(k, [l * .97, l, l * 1.06], d); };
  const mist = klem(1 - w.zicht / 1500, 0, 1), dim = (1 - .97 * dicht) * (1 - .8 * mist), maanop = z.el < -7 && m.el > 4;
  const zon = maanop ? { az: m.az, el: max(m.el, 8) } : { az: z.az, el: max(z.el, 2.2) }, kz = maanop ? [.13, .165, .24].map(v => v * m.deel * dim * zacht(-7, -11, z.el) * zacht(4, 12, m.el)) : zk.map(v => v * dim);
  const donker = 1 - zwaar * .6, nacht = 1 - zacht(-5, 3, z.el), duister = klem(nacht + (1 - nacht) * dicht * .35 * (1 - zacht(4, 14, z.el)) + mist * .15);
  const hem = grijs(he, dicht * .8, 1 + .15 * dicht).map(v => v * donker), aan = uur < 5.5 ? .07 : uur < 7 ? .07 + (uur - 5.5) * .25 : uur < 9 ? .42 : uur < 17 ? .2 : uur < 22.5 ? .52 : .52 - (uur - 22.5) * .28;
  return { ...boomstand(utc), zonEl: z.el, zonAz: z.az, maan: m, richting: richting(zon), zonR: richting(z), maanR: richting(m), zonK: kz, hemK: hem, grK: grijs(gr, dicht, 1 - .45 * dicht).map(v => v * donker),
    zenit: grijs(zen, dicht * .92, 1 + 1.1 * dicht).map(v => v * donker), horizon: grijs(hor, dicht * .9, 1 - .12 * dicht).map(v => v * donker), gloed: tussen(gloed, grijs(hor, 1), klem(dicht * .96 + mist)).map(v => v * donker),
    lamp: zacht(.25, .7, duister), raam: .55 + .75 * nacht, aan, nacht, dag: klem((licht_(hem) + licht_(kz) * .12) / .82, .05, 1.25), bel: (1.3 + .35 * nacht) * (1 + (.22 * w.dek + .38 * dicht) * (1 - nacht)), wolk: w.wolk,
    mist: 3 / max(w.zicht, 60), nat: w.nat, dek: w.dek, regen: klem(w.regen / 5, 0, 1.6), val: w.val, wind: w.wind, windR: [-sin(w.uit * graad), -cos(w.uit * graad)] }; };

// ---- weer van nu: uurwaarden van een open weerdienst ----
export const WEERBRON = `https://api.open-meteo.com/v1/forecast?latitude=51.81&longitude=4.67&hourly=temperature_2m,rain,showers,snowfall,snow_depth,cloud_cover,visibility,wind_speed_10m,wind_direction_10m&past_days=7&forecast_days=7&timeformat=unixtime&wind_speed_unit=ms&timezone=GMT`;
export const weerOp = (d, utc) => { // tussen twee uren in; null buiten de periode
  const h = d && d.hourly, t = h && h.time; if (!t) return null; const i = floor((utc / 1000 - t[0]) / 3600); if (i < 0 || i + 1 >= t.length) return null; const f = (utc / 1000 - t[i]) / 3600, g = (n, anders = 0) => { const a = h[n]?.[i] ?? anders, b = h[n]?.[i + 1] ?? a; return a + (b - a) * f; }, uur_ = k => h.rain[k] || h.showers[k] ? (h.rain[k] || 0) + (h.showers[k] || 0) : 0;
  // regen en sneeuwval zijn de som van het afgelopen uur; het blijft een paar uur nat, korter bij wind
  const regen = uur_(i + 1), val = h.snowfall[i + 1] || 0; let nat = 0; for (let k = max(0, i - 3); k <= i + 1; k++) nat = max(nat, klem(uur_(k) / .4) * (1 - (i + 1 - k) * .28)); const dek = klem(g('snow_depth') / .03);
  const a = h.wind_direction_10m[i] ?? 230, b = h.wind_direction_10m[i + 1] ?? a, dr = ((b - a) % 360 + 540) % 360 - 180;
  return { wolk: klem(g('cloud_cover') / 100), regen, val: klem(val / 1.2), dek, nat: max(nat, val ? .3 : 0), zicht: max(60, g('visibility', 20000)), wind: g('wind_speed_10m'), uit: ((a + dr * f) % 360 + 360) % 360, temp: g('temperature_2m') }; };
export const bft = v => [.3, 1.6, 3.4, 5.5, 8, 10.8, 13.9, 17.2, 20.8, 24.5, 28.5, 32.7].filter(g => v >= g).length;
// zelf gekozen wind: richting in graden waar hij vandaan komt en kracht in Beaufort; null = de wind van het weer laten staan. m/s is het midden van de klasse
export const BFT_MS = [0, 1, 2.5, 4.4, 6.7, 9.4, 12.3, 15.5, 19, 22.6, 26.4, 30.5, 35];
export const metWind = (w, zelf) => !w || !zelf ? w : { ...w, ...(zelf.uit == null ? {} : { uit: (zelf.uit % 360 + 360) % 360 }), ...(zelf.bft == null ? {} : { wind: BFT_MS[Math.min(12, Math.max(0, Math.round(zelf.bft)))] }) };
export const streek = uit => ['noord', 'noordoost', 'oost', 'zuidoost', 'zuid', 'zuidwest', 'west', 'noordwest'][round(((uit % 360) + 360) % 360 / 45) % 8];
export const omschrijf = w => { const lucht = w.val > .02 ? 'sneeuw' : w.regen > 2.5 ? 'veel regen' : w.regen > .1 ? 'regen' : w.zicht < 1000 ? 'mist' : w.wolk > .85 ? 'bewolkt' : w.wolk > .4 ? 'half bewolkt' : 'helder', uit = ['noord', 'noordoost', 'oost', 'zuidoost', 'zuid', 'zuidwest', 'west', 'noordwest'][round(w.uit / 45) % 8];
  return `${w.temp === undefined ? '' : `${round(w.temp) || 0} °C, `}${lucht}${w.dek > .3 && w.val <= .02 ? ', er ligt sneeuw' : ''}, wind ${uit} ${bft(w.wind)}`; };
