// Rekent het warmteverlies van een detail uit, los van de pagina zodat die vlot blijft.
import { readFamily } from '/library/core/engine.js';
import { compose, heatOf, readDetail } from '/library/core/detail.js';

self.onmessage = ({ data: { key, detail, families, properties } }) => {
  try {
    const d = readDetail(detail);
    const parts = compose(d, new Map(families.map((f) => { const family = readFamily(f); return [family.path, family]; })));
    const { run, ...result } = heatOf(d, parts, new Map(properties));
    self.postMessage({ key, result });
  } catch (error) { self.postMessage({ key, error: error.message }); }
};
