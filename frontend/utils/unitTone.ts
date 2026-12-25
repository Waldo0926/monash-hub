/** The colour block a unit gets: its year level is the first digit of the code. */
export type Tone = 'lime' | 'sky' | 'pink' | 'butter' | 'peach'

const TONES: Record<string, Tone> = { 1: 'lime', 2: 'sky', 3: 'pink', 4: 'butter' }

export function unitTone(code: string): Tone {
  const level = /\d/.exec(code)?.[0] ?? ''
  return TONES[level] ?? 'peach'
}
