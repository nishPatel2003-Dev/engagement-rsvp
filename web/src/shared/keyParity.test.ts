import { describe, expect, it } from 'vitest'
import en from '../../content/en.json'
import gu from '../../content/gu.json'
import { keyParity } from './keyParity'

describe('keyParity', () => {
  it('reports a key missing in b by dotted path', () => {
    expect(keyParity({ guest: { title: 'x' } }, { guest: {} })).toEqual({
      missingInA: [],
      missingInB: ['guest.title'],
    })
  })

  it('reports a key missing in a by dotted path', () => {
    expect(keyParity({ guest: {} }, { guest: { title: 'x' } }).missingInA).toEqual(['guest.title'])
  })

  it('returns empty arrays for identical nested shapes', () => {
    expect(keyParity({ a: { b: { c: 1 } } }, { a: { b: { c: 2 } } })).toEqual({ missingInA: [], missingInB: [] })
  })

  it('catches differences only at depth', () => {
    expect(keyParity({ a: { b: { c: 1, d: 2 } } }, { a: { b: { c: 1 } } }).missingInB).toEqual(['a.b.d'])
  })

  it('treats an empty object as a leaf path', () => {
    expect(keyParity({ a: {} }, {}).missingInB).toEqual(['a'])
  })

  it('has identical keys in en.json and gu.json', () => {
    expect(keyParity(en, gu)).toEqual({ missingInA: [], missingInB: [] })
  })

  it('marks both content files as placeholder', () => {
    expect(en.meta.placeholder).toBe(true)
    expect(gu.meta.placeholder).toBe(true)
  })
})
