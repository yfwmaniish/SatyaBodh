import { create } from 'zustand'
import { AnalysisResult } from '@/services/api'

interface AnalysisState {
  currentAnalysis: AnalysisResult | null
  isAnalyzing: boolean
  analysisHistory: AnalysisResult[]
  setCurrentAnalysis: (analysis: AnalysisResult | null) => void
  setIsAnalyzing: (analyzing: boolean) => void
  addToHistory: (analysis: AnalysisResult) => void
  clearHistory: () => void
}

export const useAnalysisStore = create<AnalysisState>((set) => ({
  currentAnalysis: null,
  isAnalyzing: false,
  analysisHistory: [],
  
  setCurrentAnalysis: (analysis) => set({ currentAnalysis: analysis }),
  setIsAnalyzing: (analyzing) => set({ isAnalyzing: analyzing }),
  
  addToHistory: (analysis) => set((state) => ({
    analysisHistory: [analysis, ...state.analysisHistory.slice(0, 9)] // Keep last 10
  })),
  
  clearHistory: () => set({ analysisHistory: [] }),
}))

// Simple notification store
interface NotificationState {
  notifications: Array<{
    id: string
    type: 'success' | 'error' | 'warning' | 'info'
    title: string
    message: string
    duration?: number
  }>
  addNotification: (notification: Omit<NotificationState['notifications'][0], 'id'>) => void
  removeNotification: (id: string) => void
  clearNotifications: () => void
}

export const useNotificationStore = create<NotificationState>((set) => ({
  notifications: [],
  
  addNotification: (notification) => set((state) => ({
    notifications: [
      ...state.notifications,
      { ...notification, id: Math.random().toString(36).substr(2, 9) }
    ]
  })),
  
  removeNotification: (id) => set((state) => ({
    notifications: state.notifications.filter(n => n.id !== id)
  })),
  
  clearNotifications: () => set({ notifications: [] }),
}))
