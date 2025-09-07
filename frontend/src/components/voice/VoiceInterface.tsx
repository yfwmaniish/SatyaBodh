import React, { useState, useEffect, useCallback, useRef } from 'react'
import { MicrophoneIcon, StopIcon, SpeakerWaveIcon } from '@heroicons/react/24/outline'
import { motion, AnimatePresence } from 'framer-motion'
import { useTranslation } from 'react-i18next'
import toast from 'react-hot-toast'

import { useUI } from '@/contexts/UIContext'
import { useSpeechRecognition } from '@/hooks/useSpeechRecognition'
import { useSpeechSynthesis } from '@/hooks/useSpeechSynthesis'

interface VoiceInterfaceProps {
  onTextReceived?: (text: string) => void
  disabled?: boolean
}

const VoiceInterface: React.FC<VoiceInterfaceProps> = ({
  onTextReceived,
  disabled = false
}) => {
  const { t } = useTranslation()
  const { state } = useUI()
  const [isListening, setIsListening] = useState(false)
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [transcript, setTranscript] = useState('')
  const [confidence, setConfidence] = useState(0)
  
  // Custom hooks for speech functionality
  const {
    isSupported: speechRecognitionSupported,
    startListening,
    stopListening,
    resetTranscript,
    browserSupportsSpeechRecognition,
  } = useSpeechRecognition({
    onResult: (result) => {
      setTranscript(result.transcript)
      setConfidence(result.confidence)
      if (result.isFinal) {
        handleFinalTranscript(result.transcript)
      }
    },
    onError: (error) => {
      console.error('Speech recognition error:', error)
      toast.error(t('voice.recognition.error'))
      setIsListening(false)
    },
    onStart: () => {
      setIsListening(true)
    },
    onEnd: () => {
      setIsListening(false)
    },
  })

  const {
    speak,
    cancel,
    supported: speechSynthesisSupported,
  } = useSpeechSynthesis({
    onStart: () => setIsSpeaking(true),
    onEnd: () => setIsSpeaking(false),
    onError: (error) => {
      console.error('Speech synthesis error:', error)
      toast.error(t('voice.synthesis.error'))
      setIsSpeaking(false)
    }
  })

  // Voice commands for navigation and control
  const voiceCommands = {
    // Analysis commands
    [t('voice.commands.analyze')]: () => {
      if (onTextReceived && transcript) {
        onTextReceived(transcript)
        speak(t('voice.responses.analyzing'))
      }
    },
    [t('voice.commands.clear')]: () => {
      resetTranscript()
      setTranscript('')
      speak(t('voice.responses.cleared'))
    },
    [t('voice.commands.repeat')]: () => {
      if (transcript) {
        speak(transcript)
      }
    },
    [t('voice.commands.help')]: () => {
      const helpText = t('voice.help.commands', {
        commands: [
          t('voice.commands.analyze'),
          t('voice.commands.clear'),
          t('voice.commands.repeat'),
          t('voice.commands.stop')
        ].join(', ')
      })
      speak(helpText)
    },
    [t('voice.commands.stop')]: () => {
      handleStopListening()
      speak(t('voice.responses.stopped'))
    }
  }

  const handleFinalTranscript = useCallback((finalTranscript: string) => {
    const lowercaseTranscript = finalTranscript.toLowerCase().trim()
    
    // Check for voice commands
    const matchedCommand = Object.keys(voiceCommands).find(command =>
      lowercaseTranscript.includes(command.toLowerCase())
    )

    if (matchedCommand) {
      voiceCommands[matchedCommand]()
    } else if (onTextReceived) {
      // No command found, treat as content input
      onTextReceived(finalTranscript)
    }
  }, [voiceCommands, onTextReceived])

  const handleStartListening = useCallback(() => {
    if (!speechRecognitionSupported || !browserSupportsSpeechRecognition) {
      toast.error(t('voice.not_supported'))
      return
    }

    if (disabled) {
      toast.error(t('voice.disabled'))
      return
    }

    resetTranscript()
    setTranscript('')
    setConfidence(0)
    startListening()
    
    // Provide audio feedback
    speak(t('voice.listening'))
  }, [
    speechRecognitionSupported,
    browserSupportsSpeechRecognition,
    disabled,
    startListening,
    resetTranscript,
    speak,
    t
  ])

  const handleStopListening = useCallback(() => {
    stopListening()
    setIsListening(false)
  }, [stopListening])

  const handleToggleListening = () => {
    if (isListening) {
      handleStopListening()
    } else {
      handleStartListening()
    }
  }

  // Auto-stop listening after timeout
  useEffect(() => {
    let timeout: NodeJS.Timeout
    if (isListening) {
      timeout = setTimeout(() => {
        handleStopListening()
        toast.info(t('voice.timeout'))
      }, 30000) // 30 seconds timeout
    }
    return () => {
      if (timeout) clearTimeout(timeout)
    }
  }, [isListening, handleStopListening, t])

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyPress = (event: KeyboardEvent) => {
      // Ctrl/Cmd + Shift + V to toggle voice
      if ((event.ctrlKey || event.metaKey) && event.shiftKey && event.key === 'V') {
        event.preventDefault()
        handleToggleListening()
      }
      
      // Escape to stop listening
      if (event.key === 'Escape' && isListening) {
        handleStopListening()
      }
    }

    document.addEventListener('keydown', handleKeyPress)
    return () => document.removeEventListener('keydown', handleKeyPress)
  }, [isListening, handleToggleListening, handleStopListening])

  // Don't render if voice is not supported
  if (!speechRecognitionSupported && !speechSynthesisSupported) {
    return null
  }

  return (
    <div className="voice-interface">
      {/* Main Voice Button */}
      <div className="relative">
        <motion.button
          onClick={handleToggleListening}
          disabled={disabled || isSpeaking}
          className={`
            relative p-3 rounded-full border-2 transition-all focus-ring
            ${isListening
              ? 'bg-error-500 border-error-500 text-white shadow-glow-error animate-pulse'
              : disabled || isSpeaking
              ? 'bg-neutral-300 border-neutral-300 text-neutral-500 cursor-not-allowed'
              : 'bg-primary-500 border-primary-500 text-white hover:bg-primary-600 hover:shadow-glow-primary'
            }
          `}
          whileTap={{ scale: 0.95 }}
          whileHover={!disabled && !isSpeaking ? { scale: 1.05 } : {}}
          title={t(isListening ? 'voice.stop' : 'voice.start')}
          aria-label={t(isListening ? 'voice.stop' : 'voice.start')}
        >
          <AnimatePresence mode="wait">
            {isListening ? (
              <motion.div
                key="stop"
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                exit={{ scale: 0 }}
              >
                <StopIcon className="w-6 h-6" />
              </motion.div>
            ) : isSpeaking ? (
              <motion.div
                key="speaking"
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                exit={{ scale: 0 }}
              >
                <SpeakerWaveIcon className="w-6 h-6 animate-pulse" />
              </motion.div>
            ) : (
              <motion.div
                key="mic"
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                exit={{ scale: 0 }}
              >
                <MicrophoneIcon className="w-6 h-6" />
              </motion.div>
            )}
          </AnimatePresence>

          {/* Listening animation ring */}
          {isListening && (
            <motion.div
              className="absolute inset-0 rounded-full border-2 border-error-300"
              initial={{ scale: 1, opacity: 1 }}
              animate={{ scale: 2, opacity: 0 }}
              transition={{
                duration: 2,
                repeat: Infinity,
                ease: "easeOut"
              }}
            />
          )}
        </motion.button>

        {/* Confidence indicator */}
        {isListening && confidence > 0 && (
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            className="absolute -bottom-2 -right-2 bg-white dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-full px-2 py-1"
          >
            <span className="text-xs font-medium text-neutral-600 dark:text-neutral-400">
              {Math.round(confidence * 100)}%
            </span>
          </motion.div>
        )}
      </div>

      {/* Live Transcript Display */}
      <AnimatePresence>
        {(isListening || transcript) && (
          <motion.div
            initial={{ opacity: 0, y: 10, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -10, scale: 0.95 }}
            className="absolute top-full right-0 mt-2 w-80 max-w-sm"
          >
            <div className="bg-white dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-lg shadow-medium p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-neutral-700 dark:text-neutral-300">
                  {isListening ? t('voice.listening') : t('voice.transcript')}
                </span>
                {isListening && (
                  <div className="flex space-x-1">
                    <div className="w-1 h-3 bg-primary-500 rounded-full animate-bounce"></div>
                    <div className="w-1 h-3 bg-primary-500 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                    <div className="w-1 h-3 bg-primary-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  </div>
                )}
              </div>
              
              <div className="text-sm text-neutral-900 dark:text-white min-h-[2rem]">
                {transcript || (
                  <span className="text-neutral-500 dark:text-neutral-400 italic">
                    {isListening ? t('voice.speak_now') : t('voice.no_text')}
                  </span>
                )}
              </div>

              {/* Voice Commands Help */}
              {isListening && (
                <div className="mt-3 pt-3 border-t border-neutral-200 dark:border-neutral-600">
                  <div className="text-xs text-neutral-500 dark:text-neutral-400">
                    <p className="font-medium mb-1">{t('voice.commands.title')}:</p>
                    <div className="space-y-0.5">
                      <p>"{t('voice.commands.analyze')}" - {t('voice.commands.analyze_desc')}</p>
                      <p>"{t('voice.commands.help')}" - {t('voice.commands.help_desc')}</p>
                      <p>"{t('voice.commands.stop')}" - {t('voice.commands.stop_desc')}</p>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Keyboard shortcut hint */}
      <div className="mt-2 text-xs text-neutral-500 dark:text-neutral-400 text-center">
        {t('voice.shortcut')}
      </div>
    </div>
  )
}

export default VoiceInterface
