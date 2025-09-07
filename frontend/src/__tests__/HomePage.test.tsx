import React from 'react'
import { render, screen } from '@testing-library/react'
import '@testing-library/jest-dom'
import { UIProvider } from '../contexts/UIContext'
import HomePage from '../pages/index'

// Mock react-dropzone to avoid complex file handling in tests
jest.mock('react-dropzone', () => ({
  useDropzone: () => ({
    getRootProps: () => ({ 'data-testid': 'dropzone' }),
    getInputProps: () => ({ 'data-testid': 'file-input' }),
    isDragActive: false,
    acceptedFiles: [],
    rejectedFiles: [],
  }),
}))

// Mock framer-motion to avoid animation issues
jest.mock('framer-motion', () => ({
  motion: {
    div: ({ children, ...props }: any) => <div {...props}>{children}</div>,
    button: ({ children, ...props }: any) => <button {...props}>{children}</button>,
    h1: ({ children, ...props }: any) => <h1 {...props}>{children}</h1>,
    p: ({ children, ...props }: any) => <p {...props}>{children}</p>,
  },
  AnimatePresence: ({ children }: any) => children,
}))

// Mock VoiceInterface component
jest.mock('../components/voice/VoiceInterface', () => ({
  VoiceInterface: () => <div data-testid="voice-interface">Voice Interface Mock</div>,
}))

const MockWrapper = ({ children }: { children: React.ReactNode }) => (
  <UIProvider>
    {children}
  </UIProvider>
)

describe('HomePage', () => {
  test('renders main heading', () => {
    render(
      <MockWrapper>
        <HomePage />
      </MockWrapper>
    )

    expect(screen.getByText('सत्यबोध')).toBeInTheDocument()
  })

  test('renders subtitle', () => {
    render(
      <MockWrapper>
        <HomePage />
      </MockWrapper>
    )

    expect(screen.getByText(/AI-powered platform to detect misinformation/)).toBeInTheDocument()
  })

  test('renders content analysis tabs', () => {
    render(
      <MockWrapper>
        <HomePage />
      </MockWrapper>
    )

    // Check for tab buttons
    expect(screen.getByText('Text')).toBeInTheDocument()
    expect(screen.getByText('Image')).toBeInTheDocument()
    expect(screen.getByText('Video')).toBeInTheDocument()
    expect(screen.getByText('Audio')).toBeInTheDocument()
  })

  test('renders text input area', () => {
    render(
      <MockWrapper>
        <HomePage />
      </MockWrapper>
    )

    const textarea = screen.getByPlaceholderText(/Paste text content here/i)
    expect(textarea).toBeInTheDocument()
  })

  test('renders analyze button', () => {
    render(
      <MockWrapper>
        <HomePage />
      </MockWrapper>
    )

    const analyzeButton = screen.getByText(/Analyze Content/i)
    expect(analyzeButton).toBeInTheDocument()
  })

  test('renders voice interface', () => {
    render(
      <MockWrapper>
        <HomePage />
      </MockWrapper>
    )

    expect(screen.getByTestId('voice-interface')).toBeInTheDocument()
  })

  test('renders file dropzone', () => {
    render(
      <MockWrapper>
        <HomePage />
      </MockWrapper>
    )

    expect(screen.getByTestId('dropzone')).toBeInTheDocument()
  })

  test('has proper structure with main sections', () => {
    render(
      <MockWrapper>
        <HomePage />
      </MockWrapper>
    )

    // Check that we have the main content structure
    const main = screen.getByRole('main')
    expect(main).toBeInTheDocument()
  })
})
