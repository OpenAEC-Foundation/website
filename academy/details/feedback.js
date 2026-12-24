// Feedback op een detail: schetsen op de tekening en een formulier ernaast. De schets hoort bij de
// tekening zelf en zoomt mee. Een melding gaat naar Open Feedback Studio, met de tekening als
// afbeelding, en wordt daar een openbaar issue in de repository van de website.
const API = 'https://open-feedback-studio.pages.dev/api/feedback';
const REPO = 'OpenAEC-Foundation/website';
const COLOURS = [['#D11A1A', 'Rood', 'Red'], ['#1456C8', 'Blauw', 'Blue'], ['#118044', 'Groen', 'Green']];
const LOOK = ['fill', 'fill-opacity', 'fill-rule', 'stroke', 'stroke-width', 'stroke-dasharray', 'stroke-linecap', 'stroke-linejoin', 'stroke-opacity', 'opacity', 'display', 'visibility', 'font-size', 'font-weight', 'font-style', 'letter-spacing', 'text-anchor', 'dominant-baseline', 'paint-order', 'vector-effect'];
const WIDTH = 2000;
const LIMIT = 950000;

/** De tekening als afbeelding. De opmaak uit de stylesheet gaat per element mee, want een losse afbeelding kent die niet. */
async function pictureOf(drawing) {
  const copy = drawing.cloneNode(true);
  const [from, to] = [drawing, copy].map((root) => [root, ...root.querySelectorAll('*')]);
  from.forEach((node, i) => {
    if (node.closest('defs') && node.tagName !== 'path' && node.tagName !== 'line' && node.tagName !== 'rect') return;
    const style = getComputedStyle(node);
    to[i].style.cssText = `${node.getAttribute('style') ?? ''};${LOOK.map((name) => `${name}:${style.getPropertyValue(name)}`).join(';')};font-family:Inter,Arial,sans-serif`;
  });
  const [, , w, h] = drawing.getAttribute('viewBox').split(' ').map(Number);
  copy.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
  copy.setAttribute('width', WIDTH);
  copy.setAttribute('height', Math.round((WIDTH * h) / w));
  copy.style.width = `${WIDTH}px`;
  copy.style.height = `${Math.round((WIDTH * h) / w)}px`;
  const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)], { type: 'image/svg+xml' }));
  try {
    const image = new Image();
    image.src = url;
    await image.decode();
    const canvas = document.createElement('canvas');
    canvas.width = WIDTH;
    canvas.height = Math.round((WIDTH * h) / w);
    const ink = canvas.getContext('2d');
    ink.fillStyle = '#fff';
    ink.fillRect(0, 0, canvas.width, canvas.height);
    ink.drawImage(image, 0, 0, canvas.width, canvas.height);
    const as = (type, quality) => new Promise((done) => { canvas.toBlob(done, type, quality); });
    const sharp = await as('image/png');
    if (sharp && sharp.size < LIMIT) return new File([sharp], 'detail.png', { type: 'image/png' });
    for (const quality of [0.85, 0.6, 0.4]) {
      const small = await as('image/jpeg', quality);
      if (small && small.size < LIMIT) return new File([small], 'detail.jpg', { type: 'image/jpeg' });
    }
    throw new Error('too large');
  } finally { URL.revokeObjectURL(url); }
}

/**
 * De feedback bij één detail. `about()` geeft de kop, het adres en de gekozen opties; `flat()` zorgt dat
 * de tekening te zien is; `shapes()` is de lijst schetsen bij dit aanzicht, die de pagina bewaart.
 */
export function feedbackOn({ el, svg, t, about, flat, shapes, sheet }) {
  let tool = 'pen';
  let colour = COLOURS[0][0];
  let busy = false;
  let now = null;
  let layer = null;
  let open = false;
  const drawing = () => sheet.querySelector('svg.dt-drawing');
  const unit = () => Number(drawing().getAttribute('viewBox').split(' ')[2]) / 420;
  const at = (e) => { const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(layer.getScreenCTM().inverse()); return [p.x, p.y].map((v) => Math.round(v * 10) / 10); };

  const shapeOf = (s) => {
    const u = unit();
    if (s.kind === 'text') { const n = svg('text', { x: s.at[0][0], y: s.at[0][1], style: `fill:${s.colour};font:700 ${5.5 * u}px Inter,Arial,sans-serif;stroke:#fff;stroke-width:${1.2 * u}px;paint-order:stroke` }); n.textContent = s.text; return n; }
    let d = `M${s.at.map((q) => q.join(',')).join('L')}`;
    if (s.kind === 'arrow') {
      const [a, b] = [s.at[0], s.at.at(-1)];
      const turn = Math.atan2(b[1] - a[1], b[0] - a[0]);
      const barb = (o) => [b[0] - 6 * u * Math.cos(turn + o), b[1] - 6 * u * Math.sin(turn + o)].join(',');
      d = `M${a}L${b}M${barb(0.45)}L${b}L${barb(-0.45)}`;
    }
    return svg('path', { d, style: `fill:none;stroke:${s.colour};stroke-width:${1.1 * u}px`, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
  };
  const paint = () => {
    if (!layer) return;
    layer.querySelectorAll('path, text').forEach((n) => n.remove());
    layer.append(...[...shapes(), ...(now ? [now] : [])].map(shapeOf));
    undo.disabled = clear.disabled = !shapes().length;
  };
  const write = (point, e) => {
    sheet.querySelector('.dt-write')?.remove();
    const input = el('input', { class: 'dt-write', type: 'text', maxlength: 120, placeholder: t('Typ en druk op Enter', 'Type and press Enter'), 'aria-label': t('Tekst op de tekening', 'Text on the drawing'), style: `left:${Math.max(8, Math.min(e.clientX, window.innerWidth - 270))}px;top:${e.clientY - 20}px` });
    let done = false;
    const end = (keep) => { if (done) return; done = true; const text = input.value.trim(); input.remove(); if (keep && text) { shapes().push({ kind: 'text', colour, at: [point], text }); paint(); } };
    input.addEventListener('keydown', (k) => { if (k.key === 'Enter') { k.preventDefault(); end(true); } if (k.key === 'Escape') end(false); });
    input.addEventListener('blur', () => end(true));
    sheet.append(input);
    input.focus({ preventScroll: true });
  };

  /** De laag waarop getekend wordt; na elke nieuwe tekening opnieuw. */
  const attach = () => {
    const root = drawing();
    layer = null;
    if (!root || (!open && !shapes().length)) return;
    const [x, y, width, height] = root.getAttribute('viewBox').split(' ');
    layer = svg('g', { class: 'dt-sketch' });
    if (open) {
      const pad = svg('rect', { class: 'dt-pad', x, y, width, height, fill: 'transparent' });
      pad.addEventListener('pointerdown', (e) => {
        if (!tool || e.button) return;
        e.stopPropagation();
        e.preventDefault();
        if (tool === 'text') return;
        now = { kind: tool, colour, at: [at(e)] };
        pad.setPointerCapture(e.pointerId);
      });
      pad.addEventListener('pointermove', (e) => { if (!now) return; if (now.kind === 'arrow') now.at[1] = at(e); else now.at.push(at(e)); paint(); });
      const stop = (keep) => { if (!now) return; if (keep && now.at.length > 1) shapes().push(now); now = null; paint(); };
      pad.addEventListener('pointerup', () => stop(true));
      pad.addEventListener('pointercancel', () => stop(false));
      pad.addEventListener('click', (e) => { if (tool !== 'text') return; e.stopPropagation(); write(at(e), e); });
      layer.append(pad);
    }
    root.append(layer);
    layer.querySelector('.dt-pad')?.setAttribute('pointer-events', tool ? 'all' : 'none');
    paint();
  };

  const tools = [['pen', t('Pen', 'Pen')], ['arrow', t('Pijl', 'Arrow')], ['text', t('Tekst', 'Text')], ['', t('Schuiven', 'Pan')]].map(([id, name]) => el('button', { type: 'button', 'data-tool': id, 'aria-pressed': String(id === tool), onclick: () => { tool = id; mark(); layer?.querySelector('.dt-pad')?.setAttribute('pointer-events', id ? 'all' : 'none'); } }, name));
  const inks = COLOURS.map(([value, nl, en]) => el('button', { type: 'button', class: 'dt-ink', 'data-ink': value, style: `background:${value}`, 'aria-label': t(nl, en), 'aria-pressed': String(value === colour), onclick: () => { colour = value; mark(); } }));
  const mark = () => {
    for (const b of tools) b.setAttribute('aria-pressed', String(b.dataset.tool === tool));
    for (const b of inks) b.setAttribute('aria-pressed', String(b.dataset.ink === colour));
    sheet.dataset.tool = open ? tool : '';
  };
  const undo = el('button', { type: 'button', onclick: () => { shapes().pop(); paint(); } }, t('Laatste weg', 'Undo'));
  const clear = el('button', { type: 'button', onclick: () => { shapes().length = 0; paint(); } }, t('Alles weg', 'Clear all'));
  const bar = el('div', { class: 'dt-bar dt-tools', role: 'group', 'aria-label': t('Tekenen op het detail', 'Draw on the detail'), hidden: '' }, el('strong', {}, t('Teken op het detail', 'Draw on the detail')), el('div', { class: 'dt-modes' }, tools), ...inks, undo, clear);

  const text = el('textarea', { id: 'dt-fb-text', rows: 5, maxlength: 3000, placeholder: t('Bijvoorbeeld: de folie moet hier doorlopen tot het kozijn.', 'For example: the foil has to run on to the window here.') });
  const mail = el('input', { id: 'dt-fb-mail', type: 'email', autocomplete: 'email' });
  const trap = el('input', { type: 'text', tabindex: '-1', autocomplete: 'off', 'aria-hidden': 'true', class: 'dt-trap' });
  const send = el('button', { type: 'submit', class: 'dt-send' }, t('Verstuur feedback', 'Send feedback'));
  const say = el('p', { class: 'dt-small dt-say', role: 'status' });
  const form = el('form', { class: 'dt-card dt-feedback', novalidate: '', onsubmit: (e) => { e.preventDefault(); submit(); } },
    el('h3', {}, t('Feedback op dit detail', 'Feedback on this detail')),
    el('label', { for: 'dt-fb-text' }, t('Wat klopt er niet of kan beter?', 'What is wrong or could be better?')), text,
    el('label', { for: 'dt-fb-mail' }, t('E-mailadres (niet verplicht, alleen voor een antwoord)', 'E-mail address (optional, only for a reply)')), mail, trap,
    el('p', { class: 'dt-small' }, t('Je tekst en de tekening met je schets komen openbaar op GitHub, bij ', 'Your text and the drawing with your sketch become public on GitHub, at '), el('code', {}, REPO), t('. Je e-mailadres niet.', '. Your e-mail address does not.')),
    el('div', { class: 'dt-row' }, send, el('button', { type: 'button', onclick: () => show(false) }, t('Sluiten', 'Close'))), say);
  form.hidden = true;

  const submit = async () => {
    if (busy || trap.value) return;
    const words = text.value.trim();
    if (words.length < 10) { say.textContent = t('Schrijf minstens 10 tekens.', 'Write at least 10 characters.'); text.focus(); return; }
    if (mail.value.trim() && !mail.checkValidity()) { say.textContent = t('Dit e-mailadres klopt niet.', 'This e-mail address is not valid.'); mail.focus(); return; }
    busy = send.disabled = true;
    say.textContent = t('Versturen…', 'Sending…');
    try {
      const { title, url, choices } = about();
      const body = new FormData();
      const fields = { app: 'website', category: 'general', appVersion: 'website', message: [`Detail ${title}`, words, `${t('Keuzes', 'Choices')}: ${choices || t('standaard', 'standard')}`, url].join('\n\n') };
      if (mail.value.trim()) fields.email = mail.value.trim();
      for (const [name, value] of Object.entries(fields)) body.append(name, value);
      body.append('images', await pictureOf(drawing()));
      const reply = await fetch(API, { method: 'POST', body });
      const answer = await reply.json().catch(() => ({}));
      if (!reply.ok || !answer.success) throw Object.assign(new Error(answer.error ?? reply.status), { status: reply.status });
      text.value = '';
      shapes().length = 0;
      paint();
      say.replaceChildren(t('Bedankt, je feedback is verstuurd. ', 'Thank you, your feedback has been sent. '), ...(/^https:\/\/github\.com\//.test(answer.githubIssueUrl ?? '') ? [el('a', { href: answer.githubIssueUrl, target: '_blank', rel: 'noopener' }, t('Bekijk de melding op GitHub', 'See the report on GitHub'))] : []));
    } catch (error) {
      console.error(error);
      say.textContent = error.status === 429 ? t('Je hebt veel meldingen kort na elkaar gestuurd. Probeer het over een uur opnieuw.', 'You have sent many reports in a short time. Try again in an hour.')
        : error.status === 409 ? t('Deze melding hebben we al ontvangen.', 'We have already received this report.')
        : t('Versturen is niet gelukt. Je tekst en schets staan er nog; probeer het opnieuw.', 'Sending failed. Your text and sketch are still here; try again.');
    }
    busy = send.disabled = false;
  };

  const button = el('button', { type: 'button', class: 'dt-give', 'aria-expanded': 'false', onclick: () => show(!open) }, t('Geef feedback op dit detail', 'Give feedback on this detail'));
  const show = (next) => {
    open = next;
    button.setAttribute('aria-expanded', String(open));
    bar.hidden = form.hidden = !open;
    sheet.querySelector('.dt-write')?.remove();
    if (open) flat();
    mark();
    sheet.querySelector('.dt-sketch')?.remove();
    attach();
    if (open) text.focus({ preventScroll: true }); else button.focus({ preventScroll: true });
  };
  return { button, bar, form, attach, picture: () => pictureOf(drawing()), close: () => { if (open) show(false); } };
}
