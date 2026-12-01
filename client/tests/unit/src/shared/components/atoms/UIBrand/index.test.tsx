import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { UIBrand } from '@/shared/components/atoms/UIBrand'

describe('UIBrand (spec 040)', () => {
  it('muestra el nombre y deja el medidor fuera del árbol accesible', () => {
    const { container } = render(<UIBrand name="Content Studio" />)

    expect(screen.getByRole('heading', { level: 1, name: 'Content Studio' })).toBeTruthy()
    expect(container.querySelector('[aria-hidden="true"] svg')).not.toBeNull()
    expect(container.querySelectorAll('rect')).toHaveLength(5)
  })
})
