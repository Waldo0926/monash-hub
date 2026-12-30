import { describe, expect, it } from 'vitest'
import { sortFaculties } from '../utils/faculties'

describe('sortFaculties', () => {
  it('puts the main faculties first and keeps the rest in the order they came', () => {
    const sent = ['Faculty of Arts', 'An office', 'Faculty of Information Technology', 'An institute']
    expect(sortFaculties(sent)).toEqual([
      'Faculty of Information Technology', 'Faculty of Arts', 'An office', 'An institute'
    ])
    expect(sent[0]).toBe('Faculty of Arts')
  })
})
