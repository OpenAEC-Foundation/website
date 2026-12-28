/** Alle functies en onderwerpen uit de functieprofielen, voor scripts die ernaar verwijzen. */
'use strict';
const data = require('../content/functieprofielen.js');
const { details } = require('../content/functieprofielen-details.js');
const { kennis } = require('../content/functieprofielen-kennis.js');
const { meet } = require('../content/functieprofielen-meetpunten.js');
const { codeOf, addDomain } = require('../content/functieprofielen-domeinen.js');
if (!data.routes.some((r) => r.slug === 'bouw-en-ict')) require('../content/functieprofielen-plan.js')({ data, details, meet, kennis });
if (!data.routes.some((r) => r.slug === 'architect')) require('../content/functieprofielen-beroepen.js')({ data, details, meet, kennis }, addDomain);
const functies = {}, onderwerpen = {};
for (const r of data.routes) for (const l of [...r.levels, ...(r.side ? r.side.levels : [])]) functies[l[0]] = { route: r.slug, t: l[1] };
for (const [rol, rijen] of Object.entries(kennis)) for (const k of rijen) onderwerpen[codeOf(rol, k.t[0])] = k.t;
const pak = (o, wat) => (c) => { if (!o[c]) throw new Error(`Onbekend ${wat}: ${c}`); return o[c]; };
module.exports = { functie: pak(functies, 'functie'), onderwerp: pak(onderwerpen, 'onderwerp') };
