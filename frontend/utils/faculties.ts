/** The ten faculties, most asked for first. The 马莫百科 App uses the same order. */
const ORDER = [
  'Faculty of Information Technology',
  'Faculty of Business and Economics',
  'Faculty of Engineering',
  'Faculty of Science',
  'Faculty of Arts',
  'Faculty of Pharmacy and Pharmaceutical Sciences',
  'Faculty of Medicine, Nursing and Health Sciences',
  'Faculty of Law',
  'Faculty of Education',
  'Faculty of Art, Design and Architecture'
]

/** Faculties in that order. Institutes and offices keep their place after them. */
export function sortFaculties(names: string[]): string[] {
  const rank = (name: string) => (ORDER.includes(name) ? ORDER.indexOf(name) : ORDER.length)
  return [...names].sort((a, b) => rank(a) - rank(b))
}
