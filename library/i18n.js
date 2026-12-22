// Dutch and English. The pages are written in Dutch; every text that enters a page
// goes through tr(), which looks up its English. The choice is the one of the whole
// website: any language other than Dutch gets English.
import { EN } from './en.js';

const KEY = 'openaec-lang';
const chosen = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
export const lang = /^nl\b/i.test(chosen() ?? navigator.language ?? 'en') ? 'nl' : 'en';
export const locale = lang === 'nl' ? 'nl-NL' : 'en-GB';

const plain = new Map(Object.entries(EN).filter(([key]) => !key.includes('{}')));
// "{} maten" stands for any text before "maten"; the English takes the parts in the same order.
const patterns = Object.entries(EN).filter(([key]) => key.includes('{}')).sort((a, b) => b[0].length - a[0].length)
  .map(([key, value]) => ({ test: new RegExp(`^${key.split('{}').map((part) => part.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('(.*?)')}$`, 's'), parts: value.split('{}') }));
/** Texts without English, to find what still has to be translated. */
export const missing = new Set();

/** Take the English from a library document: names of nodes, and texts that carry their translation. */
export function learn(document_) {
  if (lang === 'nl') return document_;
  for (const { attributes = {} } of document_.data) {
    const names = attributes['openaec::library::names'];
    const english = Array.isArray(names) && names.find((n) => n.language === 'en')?.text;
    if (english) plain.set(attributes['openaec::label'], english).set(names.find((n) => n.language === 'nl')?.text, english);
    for (const { from, to } of attributes['openaec::library::translation']?.texts ?? []) plain.set(from, to);
  }
  return document_;
}

// Words in the lists that a note sums up.
const inner = (text) => text.replaceAll('half walsprofiel', 'half rolled section').replaceAll('walsprofiel', 'rolled section').replaceAll('(tabel ', '(table ');
const lookUp = (core) => {
  if (plain.has(core)) return plain.get(core);
  for (const { test, parts } of patterns) {
    const found = test.exec(core);
    if (found) return parts.map((part, i) => part + (i < parts.length - 1 ? lookUp(found[i + 1]) ?? inner(found[i + 1]) : '')).join('');
  }
  return null;
};
/** The text in the language of the page. */
export function tr(text) {
  if (lang === 'nl' || typeof text !== 'string' || text.length > 4000 || !/\p{L}{2}/u.test(text) || /^\s*[{[]/.test(text)) return text;
  const [, before, core, after] = /^(\s*)(.*?)(\s*)$/s.exec(text);
  let found = plain.get(core);
  // A note of several sentences goes one sentence at a time, since notes share most of theirs.
  const sentences = core.split(/(?<=\.) (?=[\p{Lu}])/u);
  if (found === undefined && sentences.length > 1 && sentences.some((s) => plain.has(s))) {
    found = sentences.map((s) => { const one = lookUp(s); if (one === null) missing.add(s); return one ?? s; }).join(' ');
  }
  found ??= lookUp(core);
  if (found === null) { missing.add(core); return text; }
  return before + found + after;
}
/** A name or description that the library holds in both languages; Dutch when it has no other. */
export const named = (texts) => (Array.isArray(texts)
  ? (texts.find((t) => t.language === lang) ?? texts.find((t) => t.language === 'nl'))?.text
  : texts?.[lang] ?? texts?.nl) ?? '';

/** Attributes that people read or hear. */
export const SPOKEN = new Set(['title', 'placeholder', 'aria-label', 'alt', 'label']);

function page() {
  document.documentElement.lang = lang;
  if (lang !== 'nl') {
    document.title = tr(document.title);
    const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let node = walk.nextNode(); node; node = walk.nextNode()) if (!node.parentElement.closest('script, style, noscript, pre, code, [translate="no"]')) node.data = tr(node.data);
    for (const name of SPOKEN) for (const element of document.querySelectorAll(`body [${name}]`)) element.setAttribute(name, tr(element.getAttribute(name)));
  }
  const bar = document.querySelector('.bar');
  if (!bar) return;
  const box = document.createElement('div');
  box.className = 'languages';
  box.setAttribute('role', 'group');
  box.setAttribute('aria-label', lang === 'nl' ? 'Taal' : 'Language');
  for (const [code, name] of [['nl', 'Nederlands'], ['en', 'English']]) {
    const button = document.createElement('button');
    button.type = 'button';
    button.lang = code;
    button.textContent = code.toUpperCase();
    button.setAttribute('aria-label', name);
    button.setAttribute('aria-pressed', String(code === lang));
    button.addEventListener('click', () => { try { localStorage.setItem(KEY, code); } catch { /* the choice then holds for no longer than the page */ } window.location.reload(); });
    box.append(button);
  }
  bar.append(box);
}
page();
window.openaecMissing = missing;
