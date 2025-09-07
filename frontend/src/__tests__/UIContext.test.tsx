import React from 'react'
import { render, screen, fireEvent } from '@testing-library/react'
import '@testing-library/jest-dom'
import { UIProvider, useUI } from '../contexts/UIContext'

// Test component to interact with UIContext
const TestComponent = () => {
  const {
    mode,
    theme,
    language,
    accessibility,
    setMode,
    setTheme,
    setLanguage,
    toggleAccessibility,
  } = useUI()

  return (
    <div>
      <div data-testid="mode">{mode}</div>
      <div data-testid="theme">{theme}</div>
      <div data-testid="language">{language}</div>
      <div data-testid="accessibility">{accessibility.highContrast ? 'high-contrast' : 'normal'}</div>
      
      <button onClick={() => setMode('expert')} data-testid="set-expert-mode">
        Set Expert Mode
      </button>
      <button onClick={() => setTheme('dark')} data-testid="set-dark-theme">
        Set Dark Theme
      </button>
      <button onClick={() => setLanguage('hi')} data-testid="set-hindi">
        Set Hindi
      </button>
      <button onClick={() => toggleAccessibility('highContrast')} data-testid="toggle-contrast">
        Toggle High Contrast
      </button>
    </div>
  )
}

describe('UIContext', () => {
  test('provides default values', () => {
    render(
      <UIProvider>
        <TestComponent />
      </UIProvider>
    )

    expect(screen.getByTestId('mode')).toHaveTextContent('standard')
    expect(screen.getByTestId('theme')).toHaveTextContent('light')
    expect(screen.getByTestId('language')).toHaveTextContent('en')
    expect(screen.getByTestId('accessibility')).toHaveTextContent('normal')
  })

  test('changes mode when setMode is called', () => {
    render(
      <UIProvider>
        <TestComponent />
      </UIProvider>
    )

    expect(screen.getByTestId('mode')).toHaveTextContent('standard')
    
    fireEvent.click(screen.getByTestId('set-expert-mode'))
    
    expect(screen.getByTestId('mode')).toHaveTextContent('expert')
  })

  test('changes theme when setTheme is called', () => {
    render(
      <UIProvider>
        <TestComponent />
      </UIProvider>
    )

    expect(screen.getByTestId('theme')).toHaveTextContent('light')
    
    fireEvent.click(screen.getByTestId('set-dark-theme'))
    
    expect(screen.getByTestId('theme')).toHaveTextContent('dark')
  })

  test('changes language when setLanguage is called', () => {
    render(
      <UIProvider>
        <TestComponent />
      </UIProvider>
    )

    expect(screen.getByTestId('language')).toHaveTextContent('en')
    
    fireEvent.click(screen.getByTestId('set-hindi'))
    
    expect(screen.getByTestId('language')).toHaveTextContent('hi')
  })

  test('toggles accessibility features', () => {
    render(
      <UIProvider>
        <TestComponent />
      </UIProvider>
    )

    expect(screen.getByTestId('accessibility')).toHaveTextContent('normal')
    
    fireEvent.click(screen.getByTestId('toggle-contrast'))
    
    expect(screen.getByTestId('accessibility')).toHaveTextContent('high-contrast')
  })

  test('throws error when used outside provider', () => {
    // Suppress console.error for this test
    const originalError = console.error
    console.error = jest.fn()

    expect(() => {
      render(<TestComponent />)
    }).toThrow('useUI must be used within a UIProvider')

    console.error = originalError
  })
})
