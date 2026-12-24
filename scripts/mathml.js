// Zet een kleine deelverzameling van LaTeX om naar MathML, zodat formules zonder bibliotheek in de pagina staan.
// Kent: \frac \sqrt[n]{} \bar ^ _ ' \left( \right) \sum \sin \cos \tan \sinh \exp en dergelijke, Griekse letters, \cdot \le \ge en \, ; stopt bij iets onbekends.
const TEKEN = { alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', epsilon: 'ε', eta: 'η', theta: 'θ', kappa: 'κ', lambda: 'λ', mu: 'μ', nu: 'ν', pi: 'π', rho: 'ρ', sigma: 'σ', tau: 'τ', phi: 'φ', chi: 'χ', psi: 'ψ', omega: 'ω', xi: 'ξ', zeta: 'ζ', vartheta: 'ϑ', varphi: 'φ', infty: '∞', partial: '∂', Gamma: 'Γ', Theta: 'Θ', Lambda: 'Λ', Psi: 'Ψ', Omega: 'Ω', Delta: 'Δ', Sigma: 'Σ', Phi: 'Φ' };
const OP = { cdot: '·', le: '≤', ge: '≥', approx: '≈', pm: '±', sum: '∑', int: '∫', prod: '∏', times: '×', ne: '≠', ll: '≪', gg: '≫', mp: '∓', to: '→', dots: '…' }, NAAM = ['sin', 'cos', 'tan', 'cot', 'ln', 'log', 'exp', 'sinh', 'cosh', 'tanh', 'coth', 'arctan', 'arcsin', 'arccos', 'max', 'min'];
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
function mathml(tex, blok = true) {
  const t = tex.match(/\\[A-Za-z]+|\\,|\{,\}|\d+(?:(?:\{,\}|\.)\d+)?|\S/g) || []; let i = 0;
  const rij = a => a.length === 1 ? a[0] : `<mrow>${a.join('')}</mrow>`;
  const groep = () => { if (t[i] !== '{') return deel(); i++; const a = lees('}'); i++; return rij(a); };
  function deel() {
    const s = t[i++]; if (s === undefined) throw new Error('Formule onaf: ' + tex);
    if (/^\d/.test(s)) return `<mn>${s.replace('{,}', ',')}</mn>`;
    if (/^[A-Za-z]$/.test(s)) return `<mi>${s}</mi>`;
    if (s === '\\,') return '<mspace width="0.17em"></mspace>';
    if (s === '{') { i--; return groep(); }
    if (s === '\\frac') { const a = groep(); return `<mfrac>${a}${groep()}</mfrac>`; }
    if (s === '\\sqrt') { if (t[i] !== '[') return `<msqrt>${groep()}</msqrt>`; i++; const n = lees(']'); i++; return `<mroot>${groep()}${rij(n)}</mroot>`; }
    if (s === '\\bar') return `<mover accent="true">${groep()}<mo stretchy="false">¯</mo></mover>`;
    if (s === '\\left' || s === '\\right') return `<mo stretchy="true">${esc(t[i++])}</mo>`;
    const n = s.slice(1); if (s[0] === '\\') { if (TEKEN[n]) return `<mi>${TEKEN[n]}</mi>`; if (OP[n]) return `<mo>${OP[n]}</mo>`; if (NAAM.includes(n)) return `<mi>${n}</mi>`; }
    if (/^[=+\-/()<>:;,|[\]]$/.test(s)) return `<mo${/[()[\]|]/.test(s) ? ' stretchy="false"' : ''}>${s === '-' ? '−' : esc(s)}</mo>`;
    throw new Error(`Onbekend teken ${s} in ${tex}`);
  }
  // Index van meer letters (min, max, toel) staat rechtop.
  const index = () => { if (t[i] !== '{') return deel(); let k = i + 1, w = ''; while (t[k] !== '}') w += t[k++]; if (/^[A-Za-z]{2,}$/.test(w)) { i = k + 1; return `<mi mathvariant="normal">${w}</mi>`; } return groep(); };
  function lees(eind) {
    const uit = [];
    while (i < t.length && t[i] !== eind) {
      const naam = NAAM.includes((t[i] || '').slice(1)); let x = deel(), op, onder;
      for (;;) { if (t[i] === "'") { i++; op = op ? op.replace('</mo>', '′</mo>') : '<mo>′</mo>'; } else if (t[i] === '^') { i++; const g = groep(); op = op ? `<mrow>${op}${g}</mrow>` : g; } else if (t[i] === '_') { i++; onder = index(); } else break; }
      if (op && onder) x = `<msubsup>${x}${onder}${op}</msubsup>`; else if (op) x = `<msup>${x}${op}</msup>`; else if (onder) x = `<msub>${x}${onder}</msub>`;
      uit.push(x); if (naam) uit.push('<mo>&#x2061;</mo>');
    }
    if (eind && t[i] !== eind) throw new Error('Sluithaak mist: ' + tex);
    return uit;
  }
  return `<math${blok ? ' display="block"' : ''}>${rij(lees())}</math>`;
}
module.exports = { mathml };
