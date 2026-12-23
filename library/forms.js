// A section, and the beam and the column that are made of it, are one component for the reader:
// the section stands in the overview, and its page leads to the other two.
export const ONE_KIND = { beams: 'profiles', columns: 'profiles' };
export const kindOf = (item) => ONE_KIND[item.category] ?? item.category;
export const baseOf = (list, item) => {
  const id = item.id === 'nl-hoedligger-gelast' ? 'hoedligger' : /^nl-(?:ligger|kolom)-(.+)$/.exec(item.id)?.[1];
  return ONE_KIND[item.category] && list.families.find((f) => f.id === id && f.category === 'profiles');
};
export const formsOf = (list, base) => [base, ...['beams', 'columns'].flatMap((kind) => list.families.filter((f) => f.category === kind && baseOf(list, f) === base))];
export const componentsOf = (list) => list.families.filter((f) => !baseOf(list, f));
