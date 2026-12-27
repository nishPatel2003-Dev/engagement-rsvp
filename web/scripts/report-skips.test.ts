import { describe, expect, it } from 'vitest'
// @ts-expect-error plain .mjs script without type declarations
import { collectSkips, toTsv } from './report-skips.mjs'

const vitestReport = {
  testResults: [
    {
      name: '/w/a.test.ts',
      assertionResults: [
        { status: 'passed', fullName: 'a ok' },
        { status: 'skipped', fullName: 'a skipped' },
        { status: 'todo', fullName: 'a todo' },
      ],
    },
  ],
}

const playwrightReport = {
  suites: [
    {
      title: 'x.spec.ts',
      specs: [{ title: 'ran', tests: [{ status: 'expected' }] }],
      suites: [
        {
          title: 'inner',
          specs: [
            {
              title: 'skipped one',
              tests: [{ status: 'skipped', annotations: [{ type: 'skip', description: 'why' }] }],
            },
          ],
        },
      ],
    },
  ],
}

describe('report-skips', () => {
  it('lists skipped and todo Vitest tests', () => {
    expect(toTsv(collectSkips(vitestReport))).toBe(
      'test_id\treason\n/w/a.test.ts > a skipped\tskipped\n/w/a.test.ts > a todo\ttodo\n',
    )
  })

  it('lists skipped Playwright tests with their reason', () => {
    expect(toTsv(collectSkips(playwrightReport))).toBe(
      'test_id\treason\nx.spec.ts > inner > skipped one\twhy\n',
    )
  })

  it('writes only the header when nothing is skipped', () => {
    expect(toTsv(collectSkips({ testResults: [] }))).toBe('test_id\treason\n')
  })

  it('rejects an unrecognised report', () => {
    expect(() => collectSkips({})).toThrow('not a Vitest JSON report')
  })
})
