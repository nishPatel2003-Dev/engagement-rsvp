// Reads a Vitest or Playwright JSON report and writes the gate's skip TSV
// (test_id<TAB>reason) to GATE_SKIPS_OUT. No-op when GATE_SKIPS_OUT is unset.
import { readFileSync, writeFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const oneLine = (text) => String(text ?? '').replace(/\s+/g, ' ').trim()

function vitestSkips(report) {
  if (!Array.isArray(report.testResults)) throw new Error('not a Vitest JSON report')
  const skips = []
  for (const file of report.testResults) {
    for (const test of file.assertionResults ?? []) {
      if (test.status === 'skipped' || test.status === 'pending' || test.status === 'todo') {
        skips.push([`${file.name} > ${test.fullName ?? test.title}`, test.status])
      }
    }
  }
  return skips
}

function playwrightSkips(report) {
  if (!Array.isArray(report.suites)) throw new Error('not a Playwright JSON report')
  const skips = []
  const walk = (suite, titles) => {
    const path = suite.title ? [...titles, suite.title] : titles
    for (const spec of suite.specs ?? []) {
      for (const test of spec.tests ?? []) {
        if (test.status === 'skipped') {
          const reason = (test.annotations ?? []).find((a) => a.type === 'skip')?.description
          skips.push([[...path, spec.title].join(' > '), reason ?? 'skipped'])
        }
      }
    }
    for (const child of suite.suites ?? []) walk(child, path)
  }
  for (const suite of report.suites) walk(suite, [])
  return skips
}

export function collectSkips(report) {
  return Array.isArray(report.suites) ? playwrightSkips(report) : vitestSkips(report)
}

export function toTsv(skips) {
  const rows = skips.map(([id, reason]) => `${oneLine(id)}\t${oneLine(reason)}`)
  return ['test_id\treason', ...rows].join('\n') + '\n'
}

function main(reportPath) {
  if (!reportPath) throw new Error('usage: report-skips.mjs <report.json>')
  const out = process.env.GATE_SKIPS_OUT
  const skips = collectSkips(JSON.parse(readFileSync(reportPath, 'utf8')))
  if (out) writeFileSync(out, toTsv(skips), 'utf8')
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  try {
    main(process.argv[2])
  } catch (error) {
    console.error(`report-skips: ${error.message}`)
    process.exit(1)
  }
}
