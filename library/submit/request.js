// What a request to include products needs, and the text of it for the inbox. Without a page, so that it can be tested.

/** The service takes a message of 5000 signs at most. */
export const MAX_MESSAGE = 4800;
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const web = (text) => { try { return ['http:', 'https:'].includes(new URL(text).protocol); } catch { return false; } };
export const kindOf = (name) => (/\.([a-z0-9]+)$/i.exec(name)?.[1] ?? '').toLowerCase();

/** Why a file cannot go along: type, size, empty, many, or twice when it is there already. Null when it can. */
export function checkFile(file, files, { maxFiles, maxFileSize, types }) {
  if (files.some((f) => f.name === file.name && f.size === file.size)) return 'twice';
  if (!types.includes(kindOf(file.name))) return 'type';
  if (!file.size) return 'empty';
  if (file.size > maxFileSize) return 'size';
  return files.length >= maxFiles ? 'many' : null;
}

/** The text that the administrators read. */
export const messageOf = ({ company, site, person, products, link, logo, files }) => [
  `Verzoek om producten op te nemen: ${company}`, '',
  products, '',
  `Bedrijf: ${company}`, `Contact: ${person}`,
  site ? `Website: ${site}` : null, link ? `Bestanden: ${link}` : null,
  files.length ? `Meegestuurd: ${files.map((f) => f.name).join(', ')}` : null,
  'Akkoord met CC BY 4.0: ja', `Logo mag erbij: ${logo ? 'ja' : 'nee'}`,
].filter((line) => line !== null).join('\n');

/** The fields that are not right, each with what is wrong. */
export function problemsOf(request) {
  const { company, site, person, email, products, link, rights, files } = request;
  const problems = {};
  if (!company) problems.company = 'company';
  if (site && !web(site)) problems.site = 'link';
  if (!person) problems.person = 'person';
  if (!EMAIL.test(email)) problems.email = 'email';
  if (products.length < 10) problems.products = 'products';
  if (link && !web(link)) problems.link = 'link';
  else if (!link && !files.length) problems.link = 'models';
  if (!rights) problems.rights = 'rights';
  if (messageOf(request).length > MAX_MESSAGE) problems.products = 'long';
  return problems;
}
