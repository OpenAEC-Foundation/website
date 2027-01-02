// Bewaart wat al geladen is, zodat het model de volgende keer snel opent en ook bij slecht bereik werkt. Wordt aangemeld door app.js.
// Een bestand met een nummer erachter (?v=) verandert niet: dat komt uit de bewaarplaats. De pagina zelf komt van het net als dat lukt. Actuele gegevens worden nooit bewaard.
const V = 'dordrecht-304240', MEEST = 1500;
const soort = (u, scope) => { if (u.origin !== scope.origin) return 'door'; if (/\/(p2000|schepen|files|sensoren|ov)\.json$/.test(u.pathname)) return 'door'; if (u.pathname.endsWith('/sw.js')) return 'door'; if (u.searchParams.has('v')) return 'vast'; if (u.pathname.endsWith('/') || u.pathname.endsWith('.html')) return 'pagina'; return u.pathname.startsWith(new URL(scope.pathname, scope).pathname) || u.pathname.includes('/gedeeld/') ? 'vers' : 'door'; };
if (typeof self !== 'undefined' && self.registration) {
  const scope = new URL(self.registration.scope), erin = async (q, r) => { if (!r || r.status !== 200 || r.type === 'opaque') return; const c = await caches.open(V); try { await c.put(q, r); } catch { const k = await c.keys(); await Promise.all(k.slice(0, k.length >> 1).map(e => c.delete(e))); } };
  let sinds = 0; const snoei = async () => { if (++sinds % 200) return; const c = await caches.open(V), k = await c.keys(); if (k.length > MEEST) await Promise.all(k.slice(0, k.length - MEEST).map(e => c.delete(e))); };
  self.addEventListener('install', () => self.skipWaiting());
  self.addEventListener('activate', e => e.waitUntil((async () => { for (const n of await caches.keys()) if (n.startsWith('dordrecht-') && n !== V) await caches.delete(n); await self.clients.claim(); })()));
  self.addEventListener('fetch', e => { const q = e.request; if (q.method !== 'GET' || q.headers.has('range')) return; const s = soort(new URL(q.url), scope); if (s === 'door') return;
    e.respondWith((async () => { const c = await caches.open(V);
      if (s === 'pagina') { const sleutel = new URL(q.url); sleutel.search = ''; try { const r = await Promise.race([fetch(q), new Promise((_, nee) => setTimeout(() => nee(new Error('traag')), 4000))]); e.waitUntil(erin(sleutel.href, r.clone())); return r; } catch { return await c.match(sleutel.href) || fetch(q); } }
      const oud = await c.match(q); if (s === 'vast' && oud) return oud; const net = fetch(q).then(r => { e.waitUntil(erin(q, r.clone()).then(snoei)); return r; }); if (oud) { net.catch(() => {}); return oud; } return net; })()); });
}
if (typeof module !== 'undefined') module.exports = { soort };
