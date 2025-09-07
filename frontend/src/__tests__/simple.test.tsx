import React from 'react'
import { render, screen } from '@testing-library/react'
import '@testing-library/jest-dom'

// Simple test component
const SimpleComponent = () => {
  return <div data-testid="simple">Hello SatyaBodh!</div>
}

describe('Simple Test', () => {
  test('renders simple component', () => {
    render(<SimpleComponent />)
    expect(screen.getByTestId('simple')).toBeInTheDocument()
    expect(screen.getByText('Hello SatyaBodh!')).toBeInTheDocument()
  })
})
