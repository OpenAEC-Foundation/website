// The form with which a maker asks to have its products in the library. The request goes to the private
// inbox of OpenAEC and nothing of it becomes public. Files go along when the service takes them; until
// then the form asks for a link.
import { lang, locale } from '../i18n.js';
import { checkFile, messageOf, problemsOf } from './request.js';

const SERVICE = 'https://open-feedback-studio.pages.dev/api/';
const L = (nl, en) => (lang === 'nl' ? nl : en);
const size = (bytes) => `${new Intl.NumberFormat(locale, { maximumFractionDigits: 1 }).format(bytes / 1e6)} MB`;

function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith('on')) element.addEventListener(name.slice(2), value);
    else if (name in element && typeof value !== 'string') element[name] = value;
    else element.setAttribute(name, value);
  }
  element.append(...children.filter((c) => c !== null && c !== undefined));
  return element;
}

/** What the service takes, or null when it takes no files (yet). */
async function uploads() {
  try {
    const answer = await fetch(`${SERVICE}library-submission`, { signal: AbortSignal.timeout(6000) });
    if (!answer.ok || !answer.headers.get('content-type')?.includes('json')) return null;
    const { open, maxFiles, maxFileSize, types } = await answer.json();
    return open === true && Array.isArray(types) ? { maxFiles, maxFileSize, types } : null;
  } catch { return null; }
}

const TEXT = {
  company: L('Vul de naam van het bedrijf in.', 'Fill in the name of the company.'),
  person: L('Vul je naam in.', 'Fill in your name.'),
  email: L('Vul een geldig e-mailadres in.', 'Fill in a valid e-mail address.'),
  products: L('Noem de producten die erin moeten.', 'Name the products to include.'),
  link: L('Begin de link met https://', 'Start the link with https://'),
  models: L('Voeg een bestand of een link toe.', 'Add a file or a link.'),
  rights: L('Zonder dit akkoord kunnen we de producten niet opnemen.', 'Without this we cannot include the products.'),
  long: L('De tekst is te lang. Kort de beschrijving in.', 'The text is too long. Shorten the description.'),
};
const REFUSED = {
  type: (f) => L(`${f.name}: dit soort bestand nemen we niet aan.`, `${f.name}: we do not accept this kind of file.`),
  size: (f, m) => L(`${f.name} is te groot. Een bestand mag ${size(m.maxFileSize)} zijn.`, `${f.name} is too large. A file can be ${size(m.maxFileSize)}.`),
  empty: (f) => L(`${f.name} is leeg.`, `${f.name} is empty.`),
  many: (f, m) => L(`Er kunnen ${m.maxFiles} bestanden mee. Doe de rest in een zip.`, `You can add ${m.maxFiles} files. Put the rest in a zip.`),
};

const main = document.querySelector('#main');
document.title = L('Producten aanleveren | OpenAEC Library', 'Submit products | OpenAEC Library');

function start(limits) {
  const files = [];
  const fields = {};
  const field = (name, label, options = {}, tag = 'input') => {
    const wrong = el('p', { class: 'wrong', id: `wrong-${name}`, hidden: true });
    fields[name] = { wrong, input: el(tag, { id: name, name, 'aria-describedby': `wrong-${name}`, ...options }) };
    return el('div', { class: options.wide ? 'full' : '' }, el('label', { for: name }, el('span', {}, label), fields[name].input), wrong);
  };
  const agree = (name, text) => {
    const wrong = el('p', { class: 'wrong', id: `wrong-${name}`, hidden: true });
    fields[name] = { wrong, input: el('input', { type: 'checkbox', id: name, name, 'aria-describedby': `wrong-${name}` }) };
    return el('div', { class: 'full' }, el('label', { class: 'agree', for: name }, fields[name].input, el('span', {}, text)), wrong);
  };
  const trap = el('input', { type: 'text', name: 'website', tabindex: '-1', autocomplete: 'off' });

  // The files that go along.
  const chosen = el('ul', { class: 'chosen' });
  const said = el('p', { class: 'wrong', role: 'alert', hidden: true });
  const show = () => chosen.replaceChildren(...files.map((f) => el('li', {}, el('span', { class: 'name' }, f.name), el('span', {}, size(f.size)),
    el('button', { type: 'button', 'aria-label': L(`${f.name} weghalen`, `Remove ${f.name}`), onclick: () => { files.splice(files.indexOf(f), 1); show(); } }, L('Weghalen', 'Remove')))));
  const take = (list) => {
    const refused = [];
    for (const f of list) {
      const problem = checkFile(f, files, limits);
      if (problem === 'twice') continue;
      if (problem) refused.push(REFUSED[problem](f, limits)); else files.push(f);
    }
    said.textContent = [...new Set(refused)].join(' ');
    said.hidden = !refused.length;
    show();
  };
  const picker = limits && el('input', { type: 'file', id: 'files', multiple: true, hidden: true, accept: limits.types.map((t) => `.${t}`).join(','), onchange: () => { take(picker.files); picker.value = ''; } });
  const drop = limits && el('div', {
    class: 'drop',
    ondragover: (e) => { e.preventDefault(); drop.classList.add('over'); },
    ondragleave: () => drop.classList.remove('over'),
    ondrop: (e) => { e.preventDefault(); drop.classList.remove('over'); take(e.dataTransfer.files); },
  }, el('p', {}, L('Sleep de bestanden hierheen, of kies ze.', 'Drag the files here, or choose them.')), el('button', { type: 'button', onclick: () => picker.click() }, L('Bestanden kiezen', 'Choose files')), picker,
  el('p', { class: 'small' }, `${limits.types.map((t) => t.toUpperCase()).join(', ')}. ${L(`Hoogstens ${limits.maxFiles} bestanden van ${size(limits.maxFileSize)}.`, `At most ${limits.maxFiles} files of ${size(limits.maxFileSize)}.`)}`));

  const outcome = el('p', { class: 'outcome', role: 'status' });
  const send = el('button', { type: 'submit', class: 'send' }, L('Verzoek versturen', 'Send request'));
  const say = (text, bad = false) => { outcome.textContent = text; outcome.classList.toggle('bad', bad); };

  async function deliver(request) {
    const { company, person, email } = request;
    const about = { app: 'OpenAEC Library', category: 'general', message: messageOf(request), email, fullname: `${person}, ${company}`.slice(0, 200), website: trap.value };
    const post = async (path, body) => {
      const answer = await fetch(SERVICE + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
      if (!answer.ok) throw Object.assign(new Error('refused'), { status: answer.status });
      return answer.json();
    };
    if (!files.length) { await post('private-feedback', about); return; }
    const { id, token } = await post('library-submission', { ...about, files: files.map((f) => ({ name: f.name, size: f.size })) });
    for (const [i, f] of files.entries()) {
      say(L(`Bestand ${i + 1} van ${files.length} versturen: ${f.name}`, `Sending file ${i + 1} of ${files.length}: ${f.name}`));
      const answer = await fetch(`${SERVICE}library-submission?id=${encodeURIComponent(id)}&file=${i}`, { method: 'PUT', headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/octet-stream' }, body: f });
      if (!answer.ok) throw Object.assign(new Error('refused'), { status: answer.status, file: f.name });
    }
  }

  const form = el('form', { class: 'submit-form', novalidate: true, onsubmit: async (e) => {
    e.preventDefault();
    const request = { ...Object.fromEntries(Object.entries(fields).map(([name, { input }]) => [name, input.type === 'checkbox' ? input.checked : input.value.trim()])), files, limits };
    const problems = problemsOf(request);
    for (const [name, { input, wrong }] of Object.entries(fields)) {
      const problem = problems[name];
      input.setAttribute('aria-invalid', String(Boolean(problem)));
      wrong.textContent = problem ? TEXT[problem] : '';
      wrong.hidden = !problem;
    }
    const first = Object.keys(fields).find((name) => problems[name]);
    if (first) { say(''); fields[first].input.focus(); return; }
    send.disabled = true;
    say(L('Versturen…', 'Sending…'));
    try {
      await deliver(request);
      main.replaceChildren(el('h1', { tabindex: '-1' }, L('Je verzoek is verstuurd', 'Your request has been sent')),
        el('p', { class: 'intro' }, L(`We bekijken de producten en reageren via ${request.email}. Ze komen pas in de bibliotheek als ze zijn nagekeken.`, `We will look at the products and reply to ${request.email}. They enter the library only after they have been checked.`)),
        el('p', {}, el('a', { href: '../#/leverancier' }, L('Naar de fabrikanten en leveranciers', 'To the makers and suppliers'))));
      main.querySelector('h1').focus();
    } catch (error) {
      send.disabled = false;
      say(error.status === 429 ? L('Er zijn te veel verzoeken vanaf dit adres. Probeer het over een uur opnieuw.', 'There are too many requests from this address. Try again in an hour.')
        : error.status === 409 ? L('Dit verzoek is al verstuurd.', 'This request has already been sent.')
        : error.file ? L(`${error.file} is niet aangekomen. Probeer het opnieuw, of geef een link naar het bestand.`, `${error.file} did not arrive. Try again, or give a link to the file.`)
        : L('Het verzoek is niet verstuurd. Controleer de verbinding en probeer het opnieuw.', 'The request was not sent. Check the connection and try again.'), true);
    }
  } },
  el('fieldset', {}, el('legend', {}, L('Bedrijf', 'Company')),
    field('company', L('Bedrijfsnaam', 'Company name'), { type: 'text', autocomplete: 'organization', maxLength: 120 }),
    field('site', L('Website (mag leeg)', 'Website (optional)'), { type: 'url', placeholder: 'https://', maxLength: 200 }),
    field('person', L('Je naam', 'Your name'), { type: 'text', autocomplete: 'name', maxLength: 80 }),
    field('email', L('E-mailadres', 'E-mail address'), { type: 'email', autocomplete: 'email', maxLength: 254 })),
  el('fieldset', {}, el('legend', {}, L('Producten', 'Products')),
    field('products', L('Welke producten wil je erin hebben?', 'Which products do you want to include?'), { maxLength: 2500, wide: true, placeholder: L('Bijvoorbeeld: vloerluiken, 12 maten, met artikelnummers', 'For example: floor hatches, 12 sizes, with article numbers') }, 'textarea'),
    limits ? el('div', { class: 'full' }, el('span', { class: 'label' }, L('Modellen en tekeningen', 'Models and drawings')), drop, said, chosen) : null,
    field('link', limits ? L('Of een link naar de bestanden', 'Or a link to the files') : L('Link naar de modellen en tekeningen', 'Link to the models and drawings'), { type: 'url', placeholder: 'https://', maxLength: 500, wide: true })),
  el('fieldset', {}, el('legend', {}, L('Akkoord', 'Permission')),
    agree('rights', L('Ik mag deze modellen namens het bedrijf delen. Ze mogen in de bibliotheek komen onder CC BY 4.0: iedereen mag ze gebruiken en aanpassen, met bronvermelding.', 'I may share these models on behalf of the company. They can enter the library under CC BY 4.0: everyone can use and adapt them, with attribution.')),
    agree('logo', L('Het logo van het bedrijf mag bij de producten staan. Het logo zelf valt niet onder CC BY 4.0.', 'The company logo can be shown with the products. The logo itself does not fall under CC BY 4.0.'))),
  el('div', { class: 'trap', 'aria-hidden': 'true' }, trap), outcome, send);

  main.replaceChildren(
    el('a', { class: 'back', href: '../#/leverancier' }, L('Naar de fabrikanten en leveranciers', 'To the makers and suppliers')),
    el('h1', {}, L('Producten aanleveren', 'Submit products')),
    el('p', { class: 'intro' }, L('Voor fabrikanten en leveranciers. Vraag hier om je producten op te nemen in de bibliotheek. Opname is gratis.', 'For makers and suppliers. Ask here to have your products included in the library. Inclusion is free.')),
    el('div', { class: 'submit-grid' }, form, el('aside', { class: 'submit-side' },
      el('h2', {}, L('Wat helpt', 'What helps')),
      el('ul', {}, el('li', {}, L('3D-modellen: IFC, IFCX, STEP, DWG of SKP', '3D models: IFC, IFCX, STEP, DWG or SKP')), el('li', {}, L('Doorsneden en aanzichten: DWG, DXF of pdf', 'Sections and views: DWG, DXF or PDF')), el('li', {}, L('Een lijst met maten, artikelnummers en gewichten', 'A list with sizes, article numbers and weights')), el('li', {}, L('Productbladen en prestatieverklaringen', 'Product sheets and declarations of performance'))),
      el('h2', {}, L('Wat we ermee doen', 'What we do with it')),
      el('ul', {}, el('li', {}, L('We tekenen de producten na als parametrisch onderdeel, met elke maat als type.', 'We redraw the products as parametric components, with every size as a type.')), el('li', {}, L('We kijken de maten na en vermelden de bron en de datum.', 'We check the sizes and state the source and the date.')), el('li', {}, L('Je gegevens en bestanden zijn alleen zichtbaar voor de beheerders. We gebruiken je e-mailadres alleen voor dit verzoek.', 'Your details and files are only visible to the administrators. We use your e-mail address only for this request.'))))),
  );
}

start(await uploads());
