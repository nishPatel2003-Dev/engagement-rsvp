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
    return isRecord(child) ? leafPaths(child, path) : [path]
  })
}

export function keyParity(a: object, b: object): KeyParity {
  const pathsA = leafPaths(a)
  const pathsB = new Set(leafPaths(b))
  const setA = new Set(pathsA)
  return {
    missingInA: [...pathsB].filter((path) => !setA.has(path)),
    missingInB: pathsA.filter((path) => !pathsB.has(path)),
  }
}
