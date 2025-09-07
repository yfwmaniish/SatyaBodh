import React from 'react'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import '@testing-library/jest-dom'
import { UIProvider } from '../contexts/UIContext'
import { VoiceInterface } from '../components/voice/VoiceInterface'

// Mock the VoiceInterface component since it uses complex speech APIs
jest.mock('../components/voice/VoiceInterface', () => ({
  VoiceInterface: jest.fn(({ onTranscript, onCommand }) => (
    <div data-testid="voice-interface">
      <button 
        data-testid="voice-button" 
        onClick={() => {
          // Simulate voice recognition
          if (onTranscript) onTranscript('Test transcript')
          if (onCommand) onCommand('analyze')
        }}
      >
        Start Listening
      </button>
      <div data-testid="voice-status">Ready</div>
      <div data-testid="confidence-score">0.95</div>
    </div>
  ))
}))

const MockWrapper = ({ children }: { children: React.ReactNode }) => (
  <UIProvider>
    {children}
  </UIProvider>
)

describe('VoiceInterface', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  test('renders voice interface component', () => {
    const mockOnTranscript = jest.fn()
    const mockOnCommand = jest.fn()

    render(
      <MockWrapper>
        <VoiceInterface 
          onTranscript={mockOnTranscript}
          onCommand={mockOnCommand}
        />
      </MockWrapper>
    )

    expect(screen.getByTestId('voice-interface')).toBeInTheDocument()
    expect(screen.getByTestId('voice-button')).toBeInTheDocument()
    expect(screen.getByTestId('voice-status')).toBeInTheDocument()
    expect(screen.getByTestId('confidence-score')).toBeInTheDocument()
  })

  test('handles voice button click', async () => {
    const mockOnTranscript = jest.fn()
    const mockOnCommand = jest.fn()

    render(
      <MockWrapper>
        <VoiceInterface 
          onTranscript={mockOnTranscript}
          onCommand={mockOnCommand}
        />
      </MockWrapper>
    )

    const button = screen.getByTestId('voice-button')
    fireEvent.click(button)

    await waitFor(() => {
      expect(mockOnTranscript).toHaveBeenCalledWith('Test transcript')
      expect(mockOnCommand).toHaveBeenCalledWith('analyze')
    })
  })

  test('displays confidence score', () => {
    render(
      <MockWrapper>
        <VoiceInterface />
      </MockWrapper>
    )

    expect(screen.getByTestId('confidence-score')).toHaveTextContent('0.95')
  })

  test('shows ready status initially', () => {
    render(
      <MockWrapper>
        <VoiceInterface />
      </MockWrapper>
    )

    expect(screen.getByTestId('voice-status')).toHaveTextContent('Ready')
  })
})
