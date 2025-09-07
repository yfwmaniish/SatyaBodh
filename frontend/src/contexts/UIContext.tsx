'use client'

import React, { createContext, useContext, useReducer, useEffect, ReactNode } from 'react'
import { useRouter } from 'next/router'

// Types for UI modes and user preferences
export type UIMode = 'beginner' | 'standard' | 'expert'
export type Theme = 'light' | 'dark' | 'auto'
export type Language = 'en' | 'hi' | 'pa' | 'te' | 'ta' | 'bn' | 'gu' | 'kn' | 'ml' | 'mr' | 'or' | 'as' | 'ur' | 'ne'
export type FontSize = 'small' | 'medium' | 'large' | 'xl'
export type HighContrast = boolean
export type ReducedMotion = boolean

export interface AccessibilitySettings {
  fontSize: FontSize
  highContrast: HighContrast
  reducedMotion: ReducedMotion
  screenReader: boolean
  keyboardNavigation: boolean
  voiceNavigation: boolean
}

export interface UIState {
  mode: UIMode
  theme: Theme
  language: Language
  accessibility: AccessibilitySettings
  isVoiceEnabled: boolean
  isMobile: boolean
  isOnline: boolean
  sidebarCollapsed: boolean
  showAnalysisTips: boolean
  showCulturalContext: boolean
  analyticsOptIn: boolean
}

export interface UIContextType {
  state: UIState
  setMode: (mode: UIMode) => void
  setTheme: (theme: Theme) => void
  setLanguage: (language: Language) => void
  updateAccessibility: (settings: Partial<AccessibilitySettings>) => void
  toggleVoice: () => void
  toggleSidebar: () => void
  toggleAnalysisTips: () => void
  toggleCulturalContext: () => void
  setAnalyticsOptIn: (value: boolean) => void
  resetToDefaults: () => void
  exportSettings: () => string
  importSettings: (settings: string) => boolean
}

// Action types for reducer
type UIAction =
  | { type: 'SET_MODE'; payload: UIMode }
  | { type: 'SET_THEME'; payload: Theme }
  | { type: 'SET_LANGUAGE'; payload: Language }
  | { type: 'UPDATE_ACCESSIBILITY'; payload: Partial<AccessibilitySettings> }
  | { type: 'TOGGLE_VOICE' }
  | { type: 'SET_MOBILE'; payload: boolean }
  | { type: 'SET_ONLINE'; payload: boolean }
  | { type: 'TOGGLE_SIDEBAR' }
  | { type: 'TOGGLE_ANALYSIS_TIPS' }
  | { type: 'TOGGLE_CULTURAL_CONTEXT' }
  | { type: 'SET_ANALYTICS_OPT_IN'; payload: boolean }
  | { type: 'RESET_TO_DEFAULTS' }
  | { type: 'LOAD_SETTINGS'; payload: Partial<UIState> }

// Default accessibility settings
const defaultAccessibilitySettings: AccessibilitySettings = {
  fontSize: 'medium',
  highContrast: false,
  reducedMotion: false,
  screenReader: false,
  keyboardNavigation: false,
  voiceNavigation: false,
}

// Default UI state
const defaultUIState: UIState = {
  mode: 'standard',
  theme: 'light',
  language: 'en',
  accessibility: defaultAccessibilitySettings,
  isVoiceEnabled: false,
  isMobile: false,
  isOnline: true,
  sidebarCollapsed: false,
  showAnalysisTips: true,
  showCulturalContext: true,
  analyticsOptIn: false,
}

// UI reducer
function uiReducer(state: UIState, action: UIAction): UIState {
  switch (action.type) {
    case 'SET_MODE':
      return { 
        ...state, 
        mode: action.payload,
        // Auto-adjust settings based on mode
        showAnalysisTips: action.payload === 'beginner',
        accessibility: {
          ...state.accessibility,
          // Beginner mode defaults to larger fonts
          fontSize: action.payload === 'beginner' ? 'large' : state.accessibility.fontSize,
        }
      }
    
    case 'SET_THEME':
      return { ...state, theme: action.payload }
    
    case 'SET_LANGUAGE':
      return { ...state, language: action.payload }
    
    case 'UPDATE_ACCESSIBILITY':
      return {
        ...state,
        accessibility: { ...state.accessibility, ...action.payload }
      }
    
    case 'TOGGLE_VOICE':
      return { ...state, isVoiceEnabled: !state.isVoiceEnabled }
    
    case 'SET_MOBILE':
      return { 
        ...state, 
        isMobile: action.payload,
        // Auto-collapse sidebar on mobile
        sidebarCollapsed: action.payload ? true : state.sidebarCollapsed
      }
    
    case 'SET_ONLINE':
      return { ...state, isOnline: action.payload }
    
    case 'TOGGLE_SIDEBAR':
      return { ...state, sidebarCollapsed: !state.sidebarCollapsed }
    
    case 'TOGGLE_ANALYSIS_TIPS':
      return { ...state, showAnalysisTips: !state.showAnalysisTips }
    
    case 'TOGGLE_CULTURAL_CONTEXT':
      return { ...state, showCulturalContext: !state.showCulturalContext }
    
    case 'SET_ANALYTICS_OPT_IN':
      return { ...state, analyticsOptIn: action.payload }
    
    case 'RESET_TO_DEFAULTS':
      return defaultUIState
    
    case 'LOAD_SETTINGS':
      return { ...state, ...action.payload }
    
    default:
      return state
  }
}

// Create context
const UIContext = createContext<UIContextType | null>(null)

// Custom hook to use UI context
export function useUI(): UIContextType {
  const context = useContext(UIContext)
  if (!context) {
    throw new Error('useUI must be used within a UIProvider')
  }
  return context
}

// UI Provider component
interface UIProviderProps {
  children: ReactNode
  initialMode?: UIMode
}

export function UIProvider({ children, initialMode }: UIProviderProps) {
  const [state, dispatch] = useReducer(uiReducer, {
    ...defaultUIState,
    mode: initialMode || defaultUIState.mode,
  })
  
  const router = useRouter()

  // Initialize state from localStorage and system preferences
  useEffect(() => {
    try {
      // Load saved settings
      const savedSettings = localStorage.getItem('satyabodh-ui-settings')
      if (savedSettings) {
        const parsed = JSON.parse(savedSettings)
        dispatch({ type: 'LOAD_SETTINGS', payload: parsed })
      }

      // Detect system preferences
      const prefersDarkMode = window.matchMedia('(prefers-color-scheme: dark)').matches
      const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
      const prefersHighContrast = window.matchMedia('(prefers-contrast: high)').matches

      // Apply system preferences if not overridden
      dispatch({ 
        type: 'UPDATE_ACCESSIBILITY', 
        payload: { 
          reducedMotion: prefersReducedMotion,
          highContrast: prefersHighContrast,
        } 
      })

      if (state.theme === 'auto') {
        dispatch({ type: 'SET_THEME', payload: prefersDarkMode ? 'dark' : 'light' })
      }

      // Detect mobile
      const checkMobile = () => {
        dispatch({ type: 'SET_MOBILE', payload: window.innerWidth < 768 })
      }
      checkMobile()
      window.addEventListener('resize', checkMobile)

      // Monitor online status
      const handleOnline = () => dispatch({ type: 'SET_ONLINE', payload: true })
      const handleOffline = () => dispatch({ type: 'SET_ONLINE', payload: false })
      
      window.addEventListener('online', handleOnline)
      window.addEventListener('offline', handleOffline)

      return () => {
        window.removeEventListener('resize', checkMobile)
        window.removeEventListener('online', handleOnline)
        window.removeEventListener('offline', handleOffline)
      }
    } catch (error) {
      console.warn('Failed to load UI settings:', error)
    }
  }, [])

  // Save settings to localStorage whenever state changes
  useEffect(() => {
    try {
      const settingsToSave = {
        mode: state.mode,
        theme: state.theme,
        language: state.language,
        accessibility: state.accessibility,
        isVoiceEnabled: state.isVoiceEnabled,
        sidebarCollapsed: state.sidebarCollapsed,
        showAnalysisTips: state.showAnalysisTips,
        showCulturalContext: state.showCulturalContext,
        analyticsOptIn: state.analyticsOptIn,
      }
      localStorage.setItem('satyabodh-ui-settings', JSON.stringify(settingsToSave))
    } catch (error) {
      console.warn('Failed to save UI settings:', error)
    }
  }, [state])

  // Apply theme class to document
  useEffect(() => {
    const root = document.documentElement
    
    if (state.theme === 'dark') {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }
    
    // Apply accessibility classes
    if (state.accessibility.highContrast) {
      root.classList.add('high-contrast')
    } else {
      root.classList.remove('high-contrast')
    }
    
    if (state.accessibility.reducedMotion) {
      root.classList.add('reduce-motion')
    } else {
      root.classList.remove('reduce-motion')
    }

    // Apply font size
    root.classList.remove('text-small', 'text-medium', 'text-large', 'text-xl')
    root.classList.add(`text-${state.accessibility.fontSize}`)
  }, [state.theme, state.accessibility])

  // Language change handler
  useEffect(() => {
    if (router.locale !== state.language) {
      router.push(router.pathname, router.asPath, { locale: state.language })
    }
  }, [state.language, router])

  // Context value
  const contextValue: UIContextType = {
    state,
    
    setMode: (mode: UIMode) => {
      dispatch({ type: 'SET_MODE', payload: mode })
    },
    
    setTheme: (theme: Theme) => {
      dispatch({ type: 'SET_THEME', payload: theme })
    },
    
    setLanguage: (language: Language) => {
      dispatch({ type: 'SET_LANGUAGE', payload: language })
    },
    
    updateAccessibility: (settings: Partial<AccessibilitySettings>) => {
      dispatch({ type: 'UPDATE_ACCESSIBILITY', payload: settings })
    },
    
    toggleVoice: () => {
      dispatch({ type: 'TOGGLE_VOICE' })
    },
    
    toggleSidebar: () => {
      dispatch({ type: 'TOGGLE_SIDEBAR' })
    },
    
    toggleAnalysisTips: () => {
      dispatch({ type: 'TOGGLE_ANALYSIS_TIPS' })
    },
    
    toggleCulturalContext: () => {
      dispatch({ type: 'TOGGLE_CULTURAL_CONTEXT' })
    },
    
    setAnalyticsOptIn: (value: boolean) => {
      dispatch({ type: 'SET_ANALYTICS_OPT_IN', payload: value })
    },
    
    resetToDefaults: () => {
      dispatch({ type: 'RESET_TO_DEFAULTS' })
    },
    
    exportSettings: () => {
      return JSON.stringify(state, null, 2)
    },
    
    importSettings: (settings: string) => {
      try {
        const parsed = JSON.parse(settings)
        dispatch({ type: 'LOAD_SETTINGS', payload: parsed })
        return true
      } catch {
        return false
      }
    },
  }

  return (
    <UIContext.Provider value={contextValue}>
      {children}
    </UIContext.Provider>
  )
}

// Hook for mode-specific styling
export function useModeClasses() {
  const { state } = useUI()
  
  const modeClasses = {
    beginner: 'bg-beginner-light text-beginner-dark border-beginner-main',
    standard: 'bg-standard-light text-standard-dark border-standard-main',
    expert: 'bg-expert-light text-expert-dark border-expert-main',
  }
  
  const containerClasses = {
    beginner: 'spacing-spacious',
    standard: 'spacing-comfortable', 
    expert: 'spacing-compact',
  }
  
  return {
    mode: state.mode,
    modeClass: modeClasses[state.mode],
    containerClass: containerClasses[state.mode],
    isBeginnerMode: state.mode === 'beginner',
    isStandardMode: state.mode === 'standard',
    isExpertMode: state.mode === 'expert',
  }
}

// Hook for accessibility features
export function useAccessibility() {
  const { state, updateAccessibility } = useUI()
  
  return {
    settings: state.accessibility,
    updateSettings: updateAccessibility,
    isHighContrast: state.accessibility.highContrast,
    isReducedMotion: state.accessibility.reducedMotion,
    fontSize: state.accessibility.fontSize,
    isScreenReader: state.accessibility.screenReader,
    isKeyboardNavigation: state.accessibility.keyboardNavigation,
  }
}

export default UIProvider
