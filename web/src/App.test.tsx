import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { describe, expect, it } from 'vitest'
import { AppRoutes } from './App'

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AppRoutes />
    </MemoryRouter>,
  )
}

describe('AppRoutes', () => {
  it('renders guest area at /', async () => {
    renderAt('/')
    expect(await screen.findByTestId('guest-app')).toBeInTheDocument()
  })

  it('renders admin area at /admin/households', async () => {
    renderAt('/admin/households')
    expect(await screen.findByTestId('admin-app')).toBeInTheDocument()
  })
})
