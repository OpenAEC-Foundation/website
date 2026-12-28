// One line icon per kind of thing in the library, drawn on a 32 grid.
// Each icon is a list of SVG path data; `fill` paths are filled, the rest stroked.
const ICONS = {
  all: ['M5 5h9v9H5z', 'M18 5h9v9h-9z', 'M5 18h9v9H5z', 'M18 18h9v9h-9z'],
  profiles: ['M7 5h18v4h-7v14h7v4H7v-4h7V9H7z'],
  timber: ['M4 11h20v13H4z', 'M4 15.300h20', 'M4 19.600h20', 'M4 11l5-5h20l-5 5', 'M24 24l5-5V6'],
  foundations: ['M6 5h20v6H6z', 'M9 11h4v14l-2 3-2-3z', 'M19 11h4v14l-2 3-2-3z'],
  systems: ['M4 5h24v22H4z', 'M4 10h24', 'M4 22h24', 'M10 10v12', 'M16 10v12', 'M22 10v12', 'M10 10l6 12', 'M16 10l6 12'],
  track: ['M10 4L6 28', 'M22 4l4 24', 'M7 8h18', 'M6 14h20', 'M5 20h22', 'M4 26h24'],
  paving: ['M3 8h26v17H3z', 'M3 13.700h26', 'M3 19.300h26', 'M11 8v5.700', 'M21 8v5.700', 'M7 13.700v5.600', 'M16 13.700v5.600', 'M25 13.700v5.600', 'M11 19.300V25', 'M21 19.300V25'],
  sewer: ['M9 9h14v19H9z', 'M6 5h20v4H6z', 'M13 5v4', 'M19 5v4', 'M3 18h6v7H3', 'M29 18h-6v7h6'],
  traffic: ['M10 3h12v20H10z', 'M16 5.500a2 2 0 1 0 .01 0z', 'M16 11a2 2 0 1 0 .01 0z', 'M16 16.500a2 2 0 1 0 .01 0z', 'M16 23v6', 'M11 29h10'],
  street: ['M4 9h24v3H4z', 'M4 14h24v3H4z', 'M3 19h26v3H3z', 'M7 22v6', 'M25 22v6', 'M7 9V6', 'M25 9V6'],
  landscape: ['M16 28V15', 'M16 21l-5-4', 'M16 18l4-3', 'M16 3a7 7 0 0 0-6.500 4.500a6 6 0 0 0 0 11.500h13a6 6 0 0 0 0-11.500a7 7 0 0 0-6.500-4.500', 'M8 28h16'],
  masonry: ['M3 7h26v18H3z', 'M3 13h26', 'M3 19h26', 'M12 7v6', 'M21 7v6', 'M8 13v6', 'M17 13v6', 'M25 13v6', 'M12 19v6', 'M21 19v6'],
  stairs: ['M4 27h6v-6h6v-6h6V9h6', 'M4 17L22 3', 'M10 21v-8', 'M16 15V8'],
  castin: ['M4 12h24v16H4z', 'M12 5h8v4h-8z', 'M16 9v13', 'M11 22h10'],
  fasteners: ['M5 9h5v14H5z', 'M10 13h17v6H10z', 'M14 13l2 6', 'M18 13l2 6', 'M22 13l2 6'],
  services: ['M5 5h22v22H5z', 'M16 5v22', 'M10 13l-2 3h4z', 'M22 19l-2-3h4z'],
  ventilation: ['M4 7h13a9 9 0 0 1 9 9v10H16V18a1 1 0 0 0-1-1H4z', 'M4 7v10', 'M16 26h10', 'M8 7v10', 'M16 22h10'],
  plumbing: ['M5 10h4v8H5z', 'M9 12h11a5 5 0 0 1 5 5v2h-4v-2a1 1 0 0 0-1-1H9', 'M14 12V7', 'M10 7h8', 'M23 23c-2 3-2 5 0 5s2-2 0-5'],
  electrical: ['M5 5h22v22H5z', 'M16 8a8 8 0 1 0 0 16a8 8 0 1 0 0-16', 'M13 16h.1', 'M19 16h.1', 'M16 8v3', 'M16 21v3'],
  site: ['M8 28V8', 'M3 28h10', 'M8 4 3 8h26L8 4z', 'M8 12l4-4', 'M23 8v7', 'M20 15h6v5h-6z'],
  furniture: ['M6 15V9a3 3 0 0 1 3-3h14a3 3 0 0 1 3 3v6', 'M3 15h4v5h18v-5h4v10H3z', 'M6 25v3', 'M26 25v3', 'M16 6v14'],
  sheetpiles: ['M3 22h4l3-12h5l3 12h4l3-12h4'],
  floors: ['M3 12h26v9H3z', 'M8.500 16.500m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0', 'M16 16.500m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0', 'M23.500 16.500m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0'],
  roofs: ['M2 24h4l3-13h6l3 13h4l3-13h6', 'M2 8h28'],
  worldprofiles: ['M16 4a12 12 0 1 0 0 24a12 12 0 1 0 0-24', 'M4 16h24', 'M16 4c-7 7-7 17 0 24', 'M16 4c7 7 7 17 0 24'],
  symbols: ['M16 4l13 23H3z', 'M16 12v8', 'M16 23v1'],
  components: ['M5 27V6h2v21z', 'M7 6a20 20 0 0 1 20 20', 'M25 26h4', 'M12 27h13', 'M12 25v4', 'M25 24v4'],
  walls: ['M5 6h22v20H5z', 'M5 11h22', 'M5 16h22', 'M5 21h22', 'M12 6v5', 'M20 6v5', 'M16 11v5', 'M9 16v5', 'M23 16v5', 'M16 21v5'],
  precast: ['M4 24V13l24-5v16z', 'M4 13h6v11', 'M10 13l18-5'],
  parts: ['M5 5h5v22H5z', 'M10 5h9v22h-9z', 'M10 5l9 7', 'M10 12l9 7', 'M10 19l9 7', 'M19 5h3v22h-3z', 'M22 14h6v5h-6z'],
  windows: ['M6 5h20v22H6z', 'M9 8h14v16H9z', 'M16 8v16', 'M9 16h14'],
  reinforcement: ['M4 9h24', 'M4 16h24', 'M4 23h24', 'M9 5v22', 'M16 5v22', 'M23 5v22'],
  connections: ['M4 5h9v22H4z', 'M4 12h14v8H4z', 'M18 16h11', 'M8 12v8', 'M12 12v8'],
  co2: ['M26 6C13 6 6 12 6 20c0 3 2 6 6 6 9 0 14-8 14-20z', 'M4 29c3-8 8-13 15-16'],
  materials: ['M16 4l11 6-11 6L5 10z', 'M5 16l11 6 11-6', 'M5 22l11 6 11-6'],
  buildup: ['M4 6h24v5H4z', 'M4 11h24v10H4z', 'M4 21h24v5H4z', 'M7 21l3-10', 'M12 21l3-10', 'M17 21l3-10', 'M22 21l3-10'],
  hatches: ['M5 5h22v22H5z', 'M5 13l8-8', 'M5 21L21 5', 'M7 27L27 7', 'M15 27l12-12', 'M23 27l4-4'],
  standards: ['M5 8h22', 'M5 14h4m3 0h4m3 0h4m3 0h1', 'M5 20h8m3 0h1m3 0h7', 'M5 26h22'],
  suppliers: ['M4 27V13l8 5v-5l8 5v-5l8 5v9z', 'M9 27v-4h4v4', 'M19 22h4'],
  cad: ['M4 6h24v17H4z', 'M11 28h10', 'M16 23v5', 'M9 18l5-7 4 4 5-6'],
  codes: ['M4 9h18l6 7-6 7H4z', 'M21 16h.1', 'M8 14h8', 'M8 18h6'],
  api: ['M12 8l-7 8 7 8', 'M20 8l7 8-7 8', 'M18 6l-4 20'],
  techniques: ['M16 4v6', 'M6 10h20l-3 5H9z', 'M11 15v11', 'M21 15v11', 'M6 26h20', 'M16 15v6'],
  specifications: ['M8 4h12l5 5v19H8z', 'M20 4v5h5', 'M12 14h9', 'M12 18h9', 'M12 22h6'],
  norms: ['M6 9h20', 'M10 9c0 8-3 12-5 16', 'M22 9c0 9 1 14 4 16', 'M12 17h8'],
};

export function icon(name, title = '') {
  const NS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', '0 0 32 32');
  svg.setAttribute('class', 'icon');
  svg.setAttribute('fill', 'none');
  svg.setAttribute('stroke', 'currentColor');
  svg.setAttribute('stroke-width', '1.6');
  svg.setAttribute('stroke-linecap', 'round');
  svg.setAttribute('stroke-linejoin', 'round');
  if (title) svg.setAttribute('aria-label', title); else svg.setAttribute('aria-hidden', 'true');
  for (const d of ICONS[name] ?? ICONS.all) {
    const path = document.createElementNS(NS, 'path');
    path.setAttribute('d', d);
    svg.append(path);
  }
  return svg;
}
