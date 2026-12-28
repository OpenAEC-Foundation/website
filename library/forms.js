// A section, and the beam and the column that are made of it, are one component for the reader:
// the section stands in the overview, and its page leads to the other two.
export const ONE_KIND = { beams: 'profiles', columns: 'profiles' };
export const kindOf = (item) => ONE_KIND[item.category] ?? item.category;
// The list holds thousands of components, so each is looked up once: which are other forms of a section, and of which.
const known = new WeakMap();
function shapesOf(list) {
  if (known.has(list)) return known.get(list);
  const sections = new Map(list.families.filter((f) => f.category === 'profiles').map((f) => [f.id, f])); const base = new Map(); const forms = new Map();
  for (const item of list.families) {
    if (!ONE_KIND[item.category]) continue;
    const id = item.id === 'nl-hoedligger-gelast' ? 'hoedligger' : /^nl-(?:ligger|kolom)-(.+)$/.exec(item.id)?.[1]; const section = sections.get(id);
    if (section) { base.set(item, section); forms.set(section, [...(forms.get(section) ?? []), item]); }
  }
  // Beams come before columns.
  for (const [section, others] of forms) forms.set(section, ['beams', 'columns'].flatMap((kind) => others.filter((f) => f.category === kind)));
  known.set(list, { base, forms }); return known.get(list);
}
/** The section that a beam or column is made of, if it is one. */
export const baseOf = (list, item) => shapesOf(list).base.get(item);
/** A component with the other forms that it comes in. */
export const formsOf = (list, base) => [base, ...(shapesOf(list).forms.get(base) ?? [])];
/** The components, each once: a section stands for its beam and its column. */
export const componentsOf = (list) => list.families.filter((f) => !baseOf(list, f));
