import { useState, useEffect, useCallback, useRef } from 'react'

interface Voice {
  name: string
  lang: string
  localService: boolean
  default: boolean
  voiceURI: string
}

interface UseSpeechSynthesisProps {
  lang?: string
  rate?: number
  pitch?: number
  volume?: number
  voice?: string
  onStart?: () => void
  onEnd?: () => void
  onError?: (error: string) => void
}

interface SpeechSynthesisReturn {
  speak: (text: string) => void
  cancel: () => void
  pause: () => void
  resume: () => void
  speaking: boolean
  supported: boolean
  voices: Voice[]
  voice: Voice | null
  setVoice: (voice: Voice) => void
}

export const useSpeechSynthesis = ({
  lang = 'en-US',
  rate = 1,
  pitch = 1,
  volume = 1,
  voice = '',
  onStart,
  onEnd,
  onError,
}: UseSpeechSynthesisProps = {}): SpeechSynthesisReturn => {
  const [speaking, setSpeaking] = useState(false)
  const [supported, setSupported] = useState(false)
  const [voices, setVoices] = useState<Voice[]>([])
  const [selectedVoice, setSelectedVoice] = useState<Voice | null>(null)

  const utteranceRef = useRef<SpeechSynthesisUtterance | null>(null)

  // Check if speech synthesis is supported
  useEffect(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      setSupported(true)
      
      // Load voices
      const loadVoices = () => {
        const availableVoices = speechSynthesis.getVoices().map(v => ({
          name: v.name,
          lang: v.lang,
          localService: v.localService,
          default: v.default,
          voiceURI: v.voiceURI,
        }))
        setVoices(availableVoices)

        // Set default voice
        if (!selectedVoice && availableVoices.length > 0) {
          const preferredVoice = availableVoices.find(v => 
            v.lang.startsWith(lang.split('-')[0]) || v.default
          ) || availableVoices[0]
          setSelectedVoice(preferredVoice)
        }
      }

      // Load voices immediately
      loadVoices()
      
      // Also load when voices change (some browsers load voices asynchronously)
      speechSynthesis.onvoiceschanged = loadVoices
    } else {
      setSupported(false)
    }
  }, [lang, selectedVoice])

  // Update selected voice when voice prop changes
  useEffect(() => {
    if (voice && voices.length > 0) {
      const foundVoice = voices.find(v => 
        v.name === voice || v.voiceURI === voice || v.lang === voice
      )
      if (foundVoice) {
        setSelectedVoice(foundVoice)
      }
    }
  }, [voice, voices])

  const speak = useCallback((text: string) => {
    if (!supported) {
      if (onError) {
        onError('Speech synthesis is not supported')
      }
      return
    }

    // Cancel any ongoing speech
    speechSynthesis.cancel()

    const utterance = new SpeechSynthesisUtterance(text)
    utteranceRef.current = utterance

    // Set utterance properties
    utterance.lang = lang
    utterance.rate = rate
    utterance.pitch = pitch
    utterance.volume = volume

    // Set voice if available
    if (selectedVoice) {
      const voice = speechSynthesis.getVoices().find(v => v.name === selectedVoice.name)
      if (voice) {
        utterance.voice = voice
      }
    }

    // Set event handlers
    utterance.onstart = () => {
      setSpeaking(true)
      if (onStart) {
        onStart()
      }
    }

    utterance.onend = () => {
      setSpeaking(false)
      utteranceRef.current = null
      if (onEnd) {
        onEnd()
      }
    }

    utterance.onerror = (event) => {
      setSpeaking(false)
      utteranceRef.current = null
      const errorMessage = `Speech synthesis error: ${event.error}`
      console.error(errorMessage)
      if (onError) {
        onError(errorMessage)
      }
    }

    utterance.onpause = () => {
      setSpeaking(false)
    }

    utterance.onresume = () => {
      setSpeaking(true)
    }

    // Start speaking
    speechSynthesis.speak(utterance)
  }, [supported, lang, rate, pitch, volume, selectedVoice, onStart, onEnd, onError])

  const cancel = useCallback(() => {
    if (supported && speechSynthesis.speaking) {
      speechSynthesis.cancel()
      setSpeaking(false)
      utteranceRef.current = null
    }
  }, [supported])

  const pause = useCallback(() => {
    if (supported && speechSynthesis.speaking && !speechSynthesis.paused) {
      speechSynthesis.pause()
    }
  }, [supported])

  const resume = useCallback(() => {
    if (supported && speechSynthesis.paused) {
      speechSynthesis.resume()
    }
  }, [supported])

  const setVoice = useCallback((voice: Voice) => {
    setSelectedVoice(voice)
  }, [])

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (supported) {
        speechSynthesis.cancel()
      }
    }
  }, [supported])

  return {
    speak,
    cancel,
    pause,
    resume,
    speaking,
    supported,
    voices,
    voice: selectedVoice,
    setVoice,
  }
}
