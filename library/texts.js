// Shared by the pages of texts: loading, and building elements from text only.
import { readPacked } from './packed.js';
import { SPOKEN, learn, locale, tr } from './i18n.js';

export const API = '../api/v1/';

export function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith('on')) element.addEventListener(name.slice(2), value);
    else element.setAttribute(name, SPOKEN.has(name) ? tr(value) : value);
  }
  element.append(...children.filter((child) => child !== null && child !== undefined).map(tr));
  return element;
}
export const link = (uri, text) => (/^https:\/\//.test(uri ?? '') ? el('a', { href: uri }, text) : text);
export const date = (iso) => new Date(`${iso}T00:00:00`).toLocaleDateString(locale, { day: 'numeric', month: 'long', year: 'numeric' });

/** The document of one kind of text ("bestek" or "uitvoering"), with the list it came from. */
export async function loadTexts(kind) {
  const json = async (address) => { const response = await fetch(address); if (!response.ok) throw new Error(String(response.status)); return response.json(); };
  const list = await readPacked(`${API}nl/index.json`);
  const file = (list.texts ?? []).find((t) => t.kind === kind);
  if (!file) throw new Error('niet in de bibliotheek');
  return { list, file, document: learn(await json(API + file.url)) };
}
export const sourcesOf = (sources) => el('ul', { class: 'sources' }, ...sources.map((s) => el('li', {}, link(s.url, s.name), `, geraadpleegd op ${date(s.consulted)}`, s.use ? `. ${tr(s.use)}.` : '.')));
export const fail = (error) => document.getElementById('content').replaceChildren(el('p', { class: 'notice problem' }, `De teksten kunnen niet geladen worden (${error.message}).`));
