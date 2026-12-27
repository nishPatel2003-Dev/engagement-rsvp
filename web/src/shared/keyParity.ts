export interface KeyParity {
  missingInA: string[]
  missingInB: string[]
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function leafPaths(value: object, prefix = ''): string[] {
  return Object.entries(value).flatMap(([key, child]) => {
    const path = prefix ? `${prefix}.${key}` : key
    return isRecord(child) && Object.keys(child).length > 0 ? leafPaths(child, path) : [path]
  })
}

function hasPath(paths: string[], path: string): boolean {
  return paths.some((candidate) => candidate === path || candidate.startsWith(`${path}.`))
}

export function keyParity(a: object, b: object): KeyParity {
  const pathsA = leafPaths(a)
  const pathsB = leafPaths(b)
  return {
    missingInA: pathsB.filter((path) => !hasPath(pathsA, path)),
    missingInB: pathsA.filter((path) => !hasPath(pathsB, path)),
  }
}
