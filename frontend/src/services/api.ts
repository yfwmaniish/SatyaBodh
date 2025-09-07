// Simple API service for development
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api/v1'

export interface AnalysisResult {
  analysis_id: number
  credibility_score: 'credible' | 'questionable' | 'not_credible'
  confidence_score: number
  traffic_light_color: 'green' | 'yellow' | 'red'
  brief_explanation: string
  processing_time_ms: number
  can_dive_deeper: boolean
  key_concerns: string[]
  created_at: string
}

export interface ApiError {
  error: {
    code: string
    message: string
    details?: string
  }
}

// Mock API service for development
export const api = {
  async analyzeText(text: string, language = 'en'): Promise<AnalysisResult> {
    // Mock response for development
    await new Promise(resolve => setTimeout(resolve, 2000)) // Simulate processing time
    
    // Simple mock analysis based on text content
    const hasExclamation = text.includes('!')
    const hasSensational = /breaking|urgent|shocking|amazing|unbelievable/i.test(text)
    const hasNumbers = /\d+/.test(text)
    
    let credibility_score: AnalysisResult['credibility_score'] = 'credible'
    let confidence_score = 0.8
    let traffic_light_color: AnalysisResult['traffic_light_color'] = 'green'
    let key_concerns: string[] = []
    
    if (hasSensational && hasExclamation) {
      credibility_score = 'not_credible'
      traffic_light_color = 'red'
      confidence_score = 0.9
      key_concerns = ['Sensational language detected', 'Excessive punctuation', 'No source verification']
    } else if (hasSensational || hasExclamation) {
      credibility_score = 'questionable'
      traffic_light_color = 'yellow'
      confidence_score = 0.75
      key_concerns = ['Potentially misleading language', 'Verification recommended']
    }
    
    return {
      analysis_id: Math.floor(Math.random() * 100000),
      credibility_score,
      confidence_score,
      traffic_light_color,
      brief_explanation: `Analysis complete. ${key_concerns.length > 0 ? 'Some concerns identified.' : 'Content appears reliable.'} This is a mock response for development.`,
      processing_time_ms: 2000,
      can_dive_deeper: true,
      key_concerns,
      created_at: new Date().toISOString()
    }
  },

  async analyzeFile(file: File): Promise<AnalysisResult> {
    // Mock file analysis
    await new Promise(resolve => setTimeout(resolve, 5000)) // Longer processing time
    
    return {
      analysis_id: Math.floor(Math.random() * 100000),
      credibility_score: 'questionable',
      confidence_score: 0.7,
      traffic_light_color: 'yellow',
      brief_explanation: `File analysis complete for ${file.name}. This is a mock response for development.`,
      processing_time_ms: 5000,
      can_dive_deeper: true,
      key_concerns: ['File verification in progress', 'Metadata analysis pending'],
      created_at: new Date().toISOString()
    }
  }
}

export default api
