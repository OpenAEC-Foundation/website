/**
 * build-academy-iconen.js
 *
 * Tekent de iconen van de OpenAEC Academy als isometrische blokjes en schrijft ze naar
 * /shared/assets/academy/<naam>.svg. Eén hoek, één lichtrichting en één set kleuren, dus
 * elke nieuwe tekening past bij de rest. Volgorde van tekenen: achter eerst, voor laatst.
 *
 * Assen: x loopt naar rechtsvoor, y naar linksvoor, z omhoog.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const DIR = path.join(__dirname, '..', 'shared', 'assets', 'academy');

/* [boven, links, rechts] */
const K = {
  amber: ['#F8B545', '#E58E12', '#BF6A05'],
  licht: ['#FEEBC8', '#F9D595', '#EDBB6A'],
  wit: ['#FFFFFF', '#F1EEE8', '#DDD8CF'],
  grijs: ['#DAD6CF', '#BEB9B0', '#9D978D'],
  donker: ['#62626E', '#484852', '#33333B'],
};
const INKT = '#36363E', ORANJE = '#D97706';

class Tekening {
  constructor() { this.uit = []; this.b = [1e9, 1e9, -1e9, -1e9]; }
  p(x, y, z = 0) {
    const s = [(x - y) * 0.866, (x + y) * 0.5 - z];
    this.b = [Math.min(this.b[0], s[0]), Math.min(this.b[1], s[1]), Math.max(this.b[2], s[0]), Math.max(this.b[3], s[1])];
    return `${+s[0].toFixed(1)} ${+s[1].toFixed(1)}`;
  }
  vlak(punten, kleur, rand) {
    this.uit.push(`<path d="M${punten.map((q) => this.p(...q)).join('L')}z" fill="${kleur}" stroke="${rand || kleur}" stroke-width="${rand ? 1.4 : 0.7}" stroke-linejoin="round"/>`);
    return this;
  }
  lijn(punten, kleur = INKT, dik = 1.8, extra = '') {
    this.uit.push(`<path d="M${punten.map((q) => this.p(...q)).join('L')}" fill="none" stroke="${kleur}" stroke-width="${dik}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`);
    return this;
  }
  /** Blok op (x,y,z) met maat w (x), d (y) en h (z). */
  blok(x, y, z, w, d, h, k = K.wit) {
    this.vlak([[x, y + d, z], [x + w, y + d, z], [x + w, y + d, z + h], [x, y + d, z + h]], k[1]);
    this.vlak([[x + w, y, z], [x + w, y + d, z], [x + w, y + d, z + h], [x + w, y, z + h]], k[2]);
    return this.vlak([[x, y, z + h], [x + w, y, z + h], [x + w, y + d, z + h], [x, y + d, z + h]], k[0]);
  }
  /** Zadeldak met de nok in de x-richting. */
  dak(x, y, z, w, d, h, k = K.amber, gevel = K.wit) {
    const m = y + d / 2;
    this.vlak([[x, y, z], [x + w, y, z], [x + w, m, z + h], [x, m, z + h]], k[0]);
    this.vlak([[x, y + d, z], [x + w, y + d, z], [x + w, m, z + h], [x, m, z + h]], k[1]);
    return this.vlak([[x + w, y, z], [x + w, y + d, z], [x + w, m, z + h]], gevel[2]);
  }
  /** Rechthoek op het linkervlak (y vast), rechtervlak (x vast) of bovenvlak (z vast). */
  links(x, y, z, w, h, kleur) { return this.vlak([[x, y, z], [x + w, y, z], [x + w, y, z + h], [x, y, z + h]], kleur); }
  rechts(x, y, z, d, h, kleur) { return this.vlak([[x, y, z], [x, y + d, z], [x, y + d, z + h], [x, y, z + h]], kleur); }
  boven(x, y, z, w, d, kleur) { return this.vlak([[x, y, z], [x + w, y, z], [x + w, y + d, z], [x, y + d, z]], kleur); }
  cirkel(x, y, z, r, kleur, vlak = 'boven') {
    const q = Array.from({ length: 24 }, (_, i) => { const a = (i / 24) * 2 * Math.PI, c = r * Math.cos(a), s = r * Math.sin(a); return vlak === 'boven' ? [x + c, y + s, z] : vlak === 'links' ? [x + c, y, z + s] : [x, y + c, z + s]; });
    return this.vlak(q, kleur);
  }
  pijl(x, y, van, tot, kleur = ORANJE) { // recht omlaag
    this.lijn([[x, y, van], [x, y, tot + 3]], kleur, 3);
    const [sx, sy] = this.p(x, y, tot).split(' ').map(Number);
    this.uit.push(`<path d="M${sx - 5} ${sy - 8}L${sx} ${sy}L${sx + 5} ${sy - 8}z" fill="${kleur}" stroke="${kleur}" stroke-linejoin="round"/>`);
    return this;
  }
  /** Zachte schaduw op de grond. */
  schaduw(x, y, w, d) { return this.boven(x, y, 0, w, d, '#EAE6DF'); }
  svg() {
    const m = 3, [a, b, c, d] = this.b;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${[a - m, b - m, c - a + 2 * m, d - b + 2 * m].map((v) => +v.toFixed(1)).join(' ')}">${this.uit.join('')}</svg>\n`;
  }
}

/* ---- bouwstenen ---- */
function boek(t, x, y, z, w, d, h, k) { // liggend boek, rug links voor
  t.blok(x, y, z, w, d, 2.5, k).blok(x, y + 1, z + 2.5, w - 3, d - 3, h - 5, K.wit).blok(x, y, z + h - 2.5, w, d, 2.5, k);
  t.links(x, y + d, z, w, h, k[1]);
  return t;
}
function huis(t, x, y, z, w, d, h, r, k = K.amber) {
  t.blok(x, y, z, w, d, h, K.wit).dak(x, y, z + h, w, d, r, k, K.wit);
  t.vlak([[x + w, y, z + h], [x + w, y + d, z + h], [x + w, y + d / 2, z + h + r]], K.wit[2]);
  return t;
}
function plattegrond(t, z, open) { // wanden van een klein plan, 80 bij 60
  const h = open;
  t.blok(8, 8, z, 64, 4, h, K.donker).blok(8, 12, z, 4, 40, h, K.donker);
  t.blok(40, 12, z, 4, 16, h, K.donker);
  t.blok(68, 12, z, 4, 40, h, K.donker).blok(12, 48, z, 20, 4, h, K.donker).blok(46, 48, z, 22, 4, h, K.donker);
  return t;
}

const iconen = {
  /* bouwkundige basis */
  tekening(t) {
    t.schaduw(-2, 4, 92, 70).blok(0, 0, 0, 88, 66, 3, K.wit);
    t.lijn([[10, 10, 3], [64, 10, 3], [64, 48, 3], [10, 48, 3], [10, 10, 3]], INKT, 3.2);
    t.lijn([[38, 10, 3], [38, 26, 3]], INKT, 3.2).lijn([[38, 38, 3], [38, 48, 3]], INKT, 3.2);
    t.vlak([[38, 26, 3], ...Array.from({ length: 9 }, (_, i) => { const a = (i / 8) * Math.PI / 2; return [38 + 12 * Math.cos(a), 26 + 12 * Math.sin(a), 3]; }).reverse()], K.licht[0], ORANJE);
    t.lijn([[10, 57, 3], [64, 57, 3]], ORANJE, 2).lijn([[10, 54, 3], [10, 60, 3]], ORANJE, 2).lijn([[64, 54, 3], [64, 60, 3]], ORANJE, 2);
    for (const y of [10, 17]) t.lijn([[72, y, 3], [82, y, 3]], '#A8A29E', 2);
    t.blok(76, 24, 3, 6, 34, 5, K.amber); t.vlak([[76, 58, 8], [82, 58, 8], [82, 58, 3], [79, 68, 3.5], [76, 58, 3]], K.licht[1]).vlak([[78, 64.5, 4], [80, 64.5, 4], [79, 68, 3.5]], INKT);
  },
  detail(t) { // gevel in lagen, op fundering
    t.blok(0, 0, 0, 96, 60, 10, K.grijs);
    t.blok(4, 4, 10, 14, 52, 74, K.grijs);
    t.blok(22, 4, 10, 16, 52, 58, K.licht);
    for (let z = 20; z < 66; z += 9) t.lijn([[22, 56, z], [38, 56, z - 6]], K.licht[2], 1.6);
    t.blok(48, 4, 10, 12, 52, 40, K.amber);
    for (let z = 18; z < 50; z += 8) t.lijn([[48, 56, z], [60, 56, z], [60, 4, z]], '#FFE3B0', 1.3);
    for (let i = 0; i < 4; i++) for (const o of [0]) t.lijn([[60, 14 + i * 13, 18 + (i % 2) * 8], [60, 14 + i * 13, 26 + (i % 2) * 8]], '#FFE3B0', 1.3);
    t.blok(60, 4, 10, 30, 52, 5, K.wit);
  },
  bouwmethoden(t) {
    t.schaduw(-2, -2, 122, 62);
    t.blok(0, 6, 0, 28, 30, 78, K.donker);
    for (let z = 10; z < 74; z += 14) for (const x of [4, 16]) t.links(x, 36, z, 8, 8, '#F8B545');
    for (let z = 10; z < 74; z += 14) for (const y of [10, 22]) t.rechts(28, y, z, 8, 8, '#8A8A96');
    huis(t, 40, 6, 0, 26, 34, 26, 18, K.amber); t.links(48, 40, 0, 9, 16, K.donker[1]);
    t.blok(78, 2, 0, 40, 50, 24, K.licht); t.links(84, 52, 0, 12, 17, K.donker[1]).links(100, 52, 0, 12, 17, K.donker[1]);
    t.blok(77, 1, 24, 42, 52, 3, K.wit);
  },
  materialen(t) {
    t.blok(0, 0, 0, 34, 34, 34, K.grijs); for (const [x, z] of [[8, 8], [26, 8], [8, 26], [26, 26]]) t.cirkel(x, 34, z, 3, INKT, 'links');
    // stalen ligger
    t.blok(48, 0, 0, 24, 62, 4, K.donker).blok(58, 0, 4, 4, 62, 24, K.donker).blok(48, 0, 28, 24, 62, 4, K.donker);
    // houten balken
    t.blok(-2, 48, 0, 16, 46, 14, K.licht).blok(18, 48, 0, 16, 46, 14, K.licht).blok(8, 48, 14, 16, 46, 14, K.licht);
    for (const [x, z] of [[6, 7], [26, 7], [16, 21]]) { t.cirkel(x, 94, z, 4.4, K.licht[2], 'links'); t.cirkel(x, 94, z, 2, K.licht[0], 'links'); }
    // stenen
    t.blok(86, 30, 0, 14, 28, 9, K.amber).blok(86, 60, 0, 14, 28, 9, K.amber).blok(86, 44, 9, 14, 28, 9, K.amber);
  },
  kracht(t) {
    t.schaduw(-2, 2, 116, 30);
    t.blok(6, 0, 0, 14, 26, 30, K.grijs).blok(92, 0, 0, 14, 26, 30, K.grijs);
    t.blok(0, 0, 30, 112, 26, 11, K.amber);
    t.blok(42, 3, 41, 28, 20, 24, K.donker); t.lijn([[51, 23, 58], [51, 23, 48], [61, 23, 48]], '#fff', 0.01);
    for (const x of [16, 30, 82, 96]) t.pijl(x, 13, 66, 42);
    t.lijn([[20, 26, 26], [38, 26, 19], [56, 26, 17], [74, 26, 19], [92, 26, 26]], INKT, 2, ' stroke-dasharray="4 4"');
  },
  regels(t) { // wetboek met paragraafteken
    boek(t, 0, 0, 0, 66, 84, 16, K.donker);
    boek(t, 4, 2, 16, 60, 78, 18, K.amber);
    t.boven(12, 12, 34, 44, 56, K.wit[0]);
    for (const y of [20, 28, 36]) t.lijn([[18, y, 34], [50, y, 34]], '#A8A29E', 2);
    t.lijn([[20, 52, 34], [28, 60, 34], [46, 46, 34]], ORANJE, 4.5);
  },
  proces(t) { // van fundering naar huis
    t.blok(0, 0, 0, 34, 40, 5, K.grijs);
    t.blok(48, 0, 0, 34, 40, 5, K.grijs).blok(48, 0, 5, 34, 4, 22, K.wit).blok(48, 4, 5, 4, 36, 22, K.wit).blok(78, 4, 5, 4, 32, 22, K.wit);
    t.blok(52, 36, 5, 30, 4, 22, K.wit);
    t.blok(96, 0, 0, 34, 40, 5, K.grijs); huis(t, 96, 0, 5, 34, 40, 22, 20, K.amber); t.links(107, 40, 5, 10, 15, K.donker[1]);
    for (const x of [28, 78]) t.lijn([[x, 56, 0], [x + 24, 56, 0]], ORANJE, 3).lijn([[x + 18, 50, 0], [x + 24, 56, 0], [x + 18, 62, 0]], ORANJE, 3);
  },
  overleg(t) { // twee tekstballonnen, staand
    t.blok(0, 0, 18, 66, 9, 44, K.donker); t.vlak([[12, 9, 18], [28, 9, 18], [12, 9, 4]], K.donker[1]);
    for (const [z, w] of [[50, 44], [40, 50], [30, 30]]) t.lijn([[9, 9, z], [9 + w, 9, z]], '#E7E5E4', 3);
    t.blok(62, 14, 22, 62, 9, 40, K.amber); t.vlak([[100, 23, 22], [114, 23, 22], [114, 23, 8]], K.amber[1]);
    t.lijn([[80, 23, 42], [89, 23, 32], [106, 23, 52]], '#fff', 5);
  },

  /* cursussen */
  bouwtekening(t) { // plattegrond die omhoog komt
    t.schaduw(-2, 3, 86, 64).blok(0, 0, 0, 82, 62, 3, K.wit);
    for (const v of [16, 32, 48, 64]) t.lijn([[v, 0, 3], [v, 62, 3]], '#ECE8E1', 1);
    for (const v of [16, 32, 48]) t.lijn([[0, v, 3], [82, v, 3]], '#ECE8E1', 1);
    t.boven(12, 12, 3, 56, 36, K.licht[0]); plattegrond(t, 3, 20);
  },
  constructietekening(t) { // betonskelet op poeren
    const kol = [[4, 4], [50, 4], [96, 4], [4, 50], [50, 50], [96, 50]];
    t.schaduw(-6, -6, 126, 80);
    for (const [x, y] of kol) t.blok(x - 5, y - 5, 0, 20, 20, 6, K.grijs);
    for (const [x, y] of kol.slice(0, 3)) t.blok(x, y, 6, 10, 10, 44, K.wit);
    t.blok(4, 4, 50, 102, 10, 9, K.amber);
    for (const x of [4, 50]) { t.blok(x, 50, 6, 10, 10, 44, K.wit); }
    t.blok(96, 50, 6, 10, 10, 44, K.wit);
    for (const x of [4, 50, 96]) t.blok(x, 14, 50, 10, 36, 9, K.amber);
    t.blok(4, 50, 50, 102, 10, 9, K.amber);
  },
  rekenrapport(t) {
    t.schaduw(-2, 4, 78, 92);
    for (let i = 0; i < 4; i++) t.blok(i % 2 ? 1.5 : 0, i % 2 ? 0 : 1, i * 4, 72, 88, 4, i === 1 ? K.licht : K.wit);
    t.lijn([[10, 12, 16], [46, 12, 16]], INKT, 4);
    for (const y of [22, 30]) t.lijn([[10, y, 16], [62, y, 16]], '#A8A29E', 2);
    t.vlak([[12, 58, 16], ...Array.from({ length: 13 }, (_, i) => [12 + 48 * i / 12, 58 - 18 * Math.sin(Math.PI * i / 12), 16])], K.licht[0], ORANJE);
    t.lijn([[8, 58, 16], [64, 58, 16]], INKT, 3);
    for (const y of [68, 76]) t.lijn([[10, y, 16], [40, y, 16]], '#A8A29E', 2);
    t.lijn([[48, 72, 16], [53, 77, 16], [63, 66, 16]], ORANJE, 4);
  },
  bouwbesluit(t) { // wetboek als fundering van een huis
    t.schaduw(-2, 4, 92, 82); boek(t, 0, 0, 0, 88, 78, 18, K.donker);
    t.boven(6, 6, 18, 76, 66, K.donker[0]);
    huis(t, 22, 16, 18, 42, 42, 28, 22, K.amber); t.links(37, 58, 18, 12, 18, K.donker[1]);
    t.rechts(64, 24, 28, 9, 10, '#FEEBC8').rechts(64, 41, 28, 9, 10, '#FEEBC8');
  },
  brand(t) { // twee compartimenten, een met vuur
    t.schaduw(-2, -2, 114, 66).blok(0, 0, 0, 108, 60, 4, K.grijs);
    t.boven(4, 4, 4, 46, 52, K.licht[0]).boven(56, 4, 4, 48, 52, K.wit[0]);
    t.blok(0, 0, 4, 108, 4, 40, K.wit).blok(0, 4, 4, 4, 56, 40, K.wit);
    const [x, y] = t.p(20, 38, 4).split(' ').map(Number);
    t.uit.push(`<path d="M${x} ${y}c-14 0-19-9-17-19 2-8 9-10 9-20 9 4 12 10 12 16 2-2 3-4 3-7 8 7 11 13 10 19-1 7-7 11-17 11z" fill="#E58E12"/><path d="M${x} ${y}c-7 0-9-5-8-10 1-5 6-7 7-13 6 5 10 9 9 15-1 5-4 8-8 8z" fill="#FEEBC8"/>`);
    t.blok(50, 4, 4, 6, 56, 40, K.donker);
    t.lijn([[70, 16, 4], [84, 16, 4], [84, 52, 4]], ORANJE, 3.4, ' stroke-dasharray="6 5"').lijn([[78, 46, 4], [84, 53, 4], [90, 46, 4]], ORANJE, 3.4);
  },
  staalhal(t) { // drie spanten
    t.schaduw(-4, -6, 104, 92).blok(0, 0, 0, 96, 80, 3, K.grijs);
    const spant = (x, k) => {
      t.blok(x, 2, 3, 6, 6, 40, k);
      t.vlak([[x, 2, 43], [x, 40, 60], [x, 40, 66], [x, 2, 50]], k[1]);
      t.vlak([[x + 6, 2, 43], [x + 6, 40, 60], [x + 6, 40, 67], [x + 6, 2, 50]], k[2]).vlak([[x + 6, 78, 43], [x + 6, 40, 60], [x + 6, 40, 67], [x + 6, 78, 50]], k[2]);
      t.vlak([[x, 2, 50], [x + 6, 2, 50], [x + 6, 40, 67], [x, 40, 67]], k[0]).vlak([[x, 78, 50], [x + 6, 78, 50], [x + 6, 40, 67], [x, 40, 67]], k[1]);
      t.blok(x, 72, 3, 6, 6, 40, k);
    };
    spant(4, K.donker); t.lijn([[10, 40, 65], [44, 40, 65]], INKT, 3).lijn([[10, 4, 48], [44, 4, 48]], INKT, 3).lijn([[10, 76, 48], [44, 76, 48]], INKT, 3);
    spant(44, K.donker); t.lijn([[50, 40, 65], [84, 40, 65]], INKT, 3).lijn([[50, 4, 48], [84, 4, 48]], INKT, 3).lijn([[50, 76, 48], [84, 76, 48]], INKT, 3);
    spant(84, K.amber);
  },

  /* opleidingen */
  consultant(t) { // trap met vlag
    t.schaduw(-2, 2, 106, 42);
    for (let i = 3; i >= 0; i--) t.blok(75 - i * 25, 0, 0, 25, 40, 14 + (3 - i) * 15, 3 - i === 3 ? K.amber : 3 - i === 2 ? K.licht : K.wit);
    t.lijn([[88, 20, 59], [88, 20, 100]], INKT, 3.4); t.vlak([[88, 20, 100], [62, 20, 92], [88, 20, 82]], ORANJE);
  },
  supercloud(t) { // eigen server met diensten eromheen
    t.schaduw(20, 14, 58, 58);
    t.lijn([[0, 45, 0], [50, 45, 0], [50, 100, 0]], ORANJE, 3, ' stroke-dasharray="5 5"').lijn([[50, 45, 0], [108, 45, 0]], ORANJE, 3, ' stroke-dasharray="5 5"');
    t.blok(-14, 34, 0, 20, 20, 14, K.licht);
    for (let i = 0; i < 4; i++) { t.blok(24, 18, i * 17, 48, 48, 14, i === 3 ? K.amber : K.donker); t.cirkel(32, 66, i * 17 + 7, 2.4, i === 3 ? '#fff' : '#F8B545', 'links').cirkel(40, 66, i * 17 + 7, 2.4, i === 3 ? '#fff' : '#F8B545', 'links'); t.lijn([[50, 66, i * 17 + 7], [66, 66, i * 17 + 7]], i === 3 ? '#fff' : '#8A8A96', 2.4); }
    t.blok(98, 34, 0, 20, 20, 14, K.licht).blok(40, 94, 0, 20, 20, 14, K.licht);
  },

  leren(t) { // afstudeerhoed op een stapel boeken
    boek(t, 0, 4, 0, 62, 76, 15, K.donker); boek(t, 4, 6, 15, 56, 70, 14, K.licht);
    t.blok(18, 26, 29, 30, 30, 14, K.donker).blok(0, 8, 43, 66, 66, 4, K.donker);
    t.lijn([[33, 41, 47], [66, 60, 47], [66, 60, 22]], ORANJE, 3.4); t.blok(63, 58, 12, 5, 5, 12, K.amber);
  },

  /* opzoeken */
  wiki(t) { // kaartenbak met een kaart eruit
    t.schaduw(-2, 2, 76, 64).blok(0, 0, 0, 72, 58, 32, K.donker);
    t.links(6, 58, 5, 28, 22, K.donker[0]).links(38, 58, 5, 28, 22, K.donker[0]);
    for (const x of [15, 47]) t.links(x, 58, 14, 10, 4, '#F8B545');
    t.boven(5, 5, 32, 62, 48, INKT);
    for (let i = 0; i < 5; i++) { const y = 9 + i * 10, h = i === 2 ? 34 : 10; t.blok(8, y, 30, 56, 2.5, 6 + h, i === 2 ? K.amber : i % 2 ? K.licht : K.wit); if (i === 2) for (const [z, w] of [[60, 34], [52, 42]]) t.lijn([[14, y + 2.5, z], [14 + w, y + 2.5, z]], '#fff', 3); }
  },
  bibliotheek(t) { // boeken op een plank
    t.schaduw(-4, 0, 112, 46).blok(-4, 0, 0, 108, 40, 5, K.donker);
    let x = 0;
    for (const [w, h, k] of [[13, 62, K.amber], [10, 54, K.wit], [16, 68, K.donker], [11, 58, K.licht], [13, 64, K.grijs], [10, 52, K.amber], [14, 60, K.wit]]) {
      t.blok(x, 5, 5, w, 30, h, k); t.links(x + 2.5, 35, 5 + h * 0.72, w - 5, 5, k === K.wit || k === K.licht ? ORANJE : '#FEEBC8').links(x + 2.5, 35, 14, w - 5, 2, k === K.wit || k === K.licht ? '#A8A29E' : '#FEEBC8'); x += w + 0.6;
    }
  },
  regelgeving(t) { // map met tabbladen
    t.schaduw(-2, 4, 72, 92).blok(0, 0, 0, 68, 88, 4, K.donker).blok(3, 3, 4, 60, 80, 12, K.wit);
    [[8, K.amber], [28, K.licht], [48, K.grijs]].forEach(([y, k], i) => t.blok(63, y, 6 + i * 3, 9, 16, 2.5, k));
    t.blok(0, 0, 16, 68, 88, 4, K.amber);
    t.boven(12, 14, 20, 40, 26, '#fff');
    t.lijn([[18, 23, 20], [46, 23, 20]], INKT, 3.4).lijn([[18, 31, 20], [38, 31, 20]], '#A8A29E', 2.4);
    for (const y of [56, 66]) t.lijn([[14, y, 20], [50, y, 20]], '#FEEBC8', 2.6);
  },
  bouwdetail(t) { // vloer op spouwmuur
    t.blok(0, 0, 0, 14, 56, 30, K.grijs).blok(14, 0, 30, 0.1, 56, 0.1, K.grijs);
    t.blok(0, 0, 30, 92, 56, 12, K.wit).blok(14, 0, 42, 78, 56, 5, K.licht);
    t.blok(0, 0, 42, 14, 56, 36, K.grijs);
    t.links(0, 56, 30, 92, 12, '#E9E5DD'); for (const x of [12, 28, 44, 60, 76]) t.cirkel(x, 56, 36, 3, INKT, 'links');
    const o = -30; t.blok(o, 0, 0, 14, 56, 78, K.amber);
    for (let z = 9; z < 78; z += 9) t.lijn([[o, 56, z], [o + 14, 56, z], [o + 14, 0, z]], '#FFE3B0', 1.2);
    t.blok(o + 14, 0, 0, 16, 56, 70, K.licht); t.blok(0, 0, 0, 14, 56, 30, K.grijs); t.blok(0, 0, 42, 14, 56, 36, K.grijs); t.blok(0, 0, 30, 92, 56, 12, K.wit).blok(14, 0, 42, 78, 56, 5, K.licht).blok(0, 0, 42, 14, 56, 36, K.grijs);
    for (const x of [12, 28, 44, 60, 76]) t.cirkel(x, 56, 36, 3, INKT, 'links');
  },
  ai(t) { // chip met een huis erop
    for (const v of [16, 32, 48, 64, 80]) t.lijn([[v, -10, 2], [v, 106, 2]], '#A8A29E', 4).lijn([[-10, v, 2], [106, v, 2]], '#A8A29E', 4);
    t.blok(0, 0, 0, 96, 96, 10, K.donker).blok(16, 16, 10, 64, 64, 4, K.amber);
    huis(t, 31, 31, 14, 34, 34, 22, 18, K.licht); t.links(43, 65, 14, 10, 14, K.donker[1]);
  },
};

/** Het huis in de kop: vier losse lagen, elk een deel van de Academy. */
function huisInLagen() {
  const t = new Tekening(), ank = [];
  const hoek = (z1, z2) => { for (const [x, y] of [[0, 90], [120, 90], [120, 0]]) t.lijn([[x, y, z1], [x, y, z2]], '#A8A29E', 1.4, ' stroke-dasharray="3 5"'); };
  // fundering
  for (const [x, y] of [[6, 6], [54, 6], [102, 6], [6, 72], [54, 72], [102, 72]]) t.blok(x, y, -26, 12, 12, 26, K.grijs);
  t.blok(0, 0, 0, 120, 90, 10, K.grijs); ank.push([120, 45, 0]);
  hoek(10, 40);
  // begane grond
  const z1 = 40;
  t.blok(0, 0, z1, 120, 90, 5, K.licht).blok(0, 0, z1 + 5, 120, 6, 34, K.wit).blok(0, 6, z1 + 5, 6, 84, 34, K.wit).blok(56, 6, z1 + 5, 5, 40, 34, K.wit);
  t.blok(114, 6, z1 + 5, 6, 84, 34, K.wit).blok(6, 84, z1 + 5, 108, 6, 34, K.wit);
  t.links(16, 90, z1 + 5, 16, 27, K.donker[1]).links(46, 90, z1 + 14, 24, 17, K.donker[2]).links(82, 90, z1 + 14, 24, 17, K.donker[2]); t.rechts(120, 22, z1 + 14, 20, 17, K.donker[2]).rechts(120, 52, z1 + 14, 20, 17, K.donker[2]);
  ank.push([120, 45, z1 + 22]); hoek(z1 + 39, z1 + 69);
  // verdieping
  const z2 = z1 + 69;
  t.blok(0, 0, z2, 120, 90, 6, K.donker).blok(0, 0, z2 + 6, 120, 6, 30, K.wit).blok(0, 6, z2 + 6, 6, 84, 30, K.wit).blok(70, 6, z2 + 6, 5, 78, 30, K.wit);
  t.blok(114, 6, z2 + 6, 6, 84, 30, K.wit).blok(6, 84, z2 + 6, 108, 6, 30, K.wit);
  t.links(16, 90, z2 + 14, 24, 15, K.donker[2]).links(48, 90, z2 + 14, 24, 15, K.donker[2]).links(82, 90, z2 + 14, 24, 15, K.donker[2]); t.rechts(120, 22, z2 + 14, 20, 15, K.donker[2]).rechts(120, 52, z2 + 14, 20, 15, K.donker[2]);
  ank.push([120, 45, z2 + 22]); hoek(z2 + 36, z2 + 62);
  // dak
  const z3 = z2 + 62;
  t.dak(-6, -6, z3, 132, 102, 52, K.amber, K.licht); t.vlak([[126, -6, z3], [126, 96, z3], [126, 45, z3 + 52]], K.licht[2]);
  t.rechts(126, 36, z3 + 12, 18, 16, K.donker[2]);
  for (const v of [0.25, 0.5, 0.75]) t.lijn([[-6, 96 - 51 * v, z3 + 52 * v], [126, 96 - 51 * v, z3 + 52 * v]], '#C97A0C', 1.3);
  ank.push([126, 45, z3 + 24]);
  const lagen = ank.map((q) => t.p(...q).split(' ').map(Number));
  return { inhoud: t.uit.join(''), lagen, b: t.b };
}

const LAGEN = [ // van fundering naar dak
  { url: '#basis', t: ['Bouwkundige basis', 'Building basics'], d: ['Voor iedereen, acht onderdelen', 'For everyone, eight parts'] },
  { url: '#cursussen', t: ['Cursussen', 'Courses'], d: ['Kort, met een opdracht', 'Short, with an assignment'] },
  { url: '#leerplan', t: ['Jouw functie', 'Your role'], d: ['Leerplan en groeiplan', 'Learning and growth plan'] },
  { url: '#opleidingen', t: ['Opleidingen', 'Training'], d: ['Met een certificaat', 'With a certificate'] },
];
function huisSvg(i) {
  const h = huisInLagen(), x = h.b[2] + 26, b = h.b;
  const links = h.lagen.map(([lx, ly], n) => {
    const g = LAGEN[n];
    return `<a href="${g.url}"><rect class="raak" x="${(x - 8).toFixed(0)}" y="${(ly - 26).toFixed(0)}" width="226" height="54" rx="6"/><path d="M${lx + 4} ${ly}H${(x - 4).toFixed(1)}" stroke="#F59E0B" stroke-width="2" fill="none"/><circle cx="${lx + 2}" cy="${ly}" r="4" fill="#F59E0B"/><text x="${(x + 4).toFixed(0)}" y="${(ly - 2).toFixed(1)}">${g.t[i]}</text><text x="${(x + 4).toFixed(0)}" y="${(ly + 17).toFixed(1)}">${g.d[i]}</text></a>`;
  }).reverse().join('');
  const vb = [b[0] - 4, b[1] - 4, b[2] - b[0] + 250, b[3] - b[1] + 8].map((v) => v.toFixed(0)).join(' ');
  return `<nav class="ac-huis" aria-label="${['De Academy als gebouw', 'The Academy as a building'][i]}"><svg viewBox="${vb}"><g aria-hidden="true">${h.inhoud}</g>${links}</svg></nav>`;
}
/** De trap van leerling naar adviseur, met de naam op elke trede. */
function trapSvg(i) {
  const t = new Tekening(), naam = [['Leerling', 'Junior', 'Tekenaar', 'Projectleider', 'Adviseur'], ['Trainee', 'Junior', 'Drafter', 'Project lead', 'Adviser']][i];
  const k = [K.wit, K.licht, ['#FBCB74', '#F3B24C', '#D9922B'], K.amber, K.donker], w = 112, tekst = [];
  for (let n = 4; n >= 0; n--) t.blok(0, (4 - n) * w, 0, 92, w, 34 + n * 30, k[n]);
  naam.forEach((s, n) => { const [x, y] = t.p(92, (5 - n) * w - 9, 34 + n * 30 - 23).split(' '); tekst.push(`<text transform="matrix(.866 -.5 0 1 ${x} ${y})" fill="${n > 3 ? '#fff' : '#292930'}">${s}</text>`); });
  const b = t.b;
  return `<svg class="ac-trap" viewBox="${[b[0] - 4, b[1] - 4, b[2] - b[0] + 8, b[3] - b[1] + 8].map((v) => v.toFixed(0)).join(' ')}" role="img" aria-label="${['Een trap van leerling naar adviseur', 'A staircase from trainee to adviser'][i]}">${t.uit.join('')}${tekst.join('')}</svg>`;
}

/** <img> voor in een pagina. Decoratief: de tekst ernaast zegt wat het is. */
const V = '20261223a';
const img = (naam) => {
  if (!iconen[naam]) throw new Error(`Onbekend Academy-icoon: ${naam}`);
  return `<img src="/shared/assets/academy/${naam}.svg?v=${V}" alt="" width="200" height="150" loading="lazy" decoding="async">`;
};
module.exports = { iconen, img, huisInLagen };

if (require.main === module) {
  fs.mkdirSync(DIR, { recursive: true });
  let n = 0;
  for (const [naam, teken] of Object.entries(iconen)) {
    const t = new Tekening(); teken(t);
    const f = path.join(DIR, `${naam}.svg`), svg = t.svg();
    if (fs.existsSync(f) && fs.readFileSync(f, 'utf8').replace(/\r\n/g, '\n') === svg) continue;
    fs.writeFileSync(f, svg); n++;
  }
  ['academy/leren/index.html', 'en/academy/leren/index.html', 'academy/index.html', 'en/academy/index.html'].forEach((rel, n4) => { // de twee tekeningen met tekst, tussen markeringen
    const i = n4 % 2;
    const f = path.join(__dirname, '..', rel), oud = fs.readFileSync(f, 'utf8');
    let h = oud;
    for (const [naam, svg] of [['huis', huisSvg(i)], ['trap', trapSvg(i)]].slice(n4 > 1 ? 1 : 0)) { // het huis staat alleen op Leren
      const re = new RegExp(`<!-- ${naam}:start -->[\\s\\S]*?<!-- ${naam}:end -->`);
      if (!re.test(h)) throw new Error(`${rel}: markering ${naam} ontbreekt`);
      h = h.replace(re, () => `<!-- ${naam}:start -->${svg}<!-- ${naam}:end -->`);
    }
    if (h !== oud) { fs.writeFileSync(f, h); n++; }
  });
  console.log(`Academy-iconen: ${Object.keys(iconen).length} tekeningen, ${n} geschreven`);
}
