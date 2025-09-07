import React from 'react'
import { AnalysisResult } from '@/services/api'
import { formatTime, classNames } from '@/utils'

interface AnalysisResultsProps {
  analysis: AnalysisResult
  onDeeperDive?: () => void
}

export const AnalysisResults: React.FC<AnalysisResultsProps> = ({
  analysis,
  onDeeperDive,
}) => {
  const getTrafficLightClasses = (color: string) => {
    switch (color) {
      case 'green':
        return 'traffic-light-green'
      case 'yellow':
        return 'traffic-light-yellow'
      case 'red':
        return 'traffic-light-red'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const getScoreText = (score: string) => {
    switch (score) {
      case 'credible':
        return 'Credible'
      case 'questionable':
        return 'Questionable'
      case 'not_credible':
        return 'Not Credible'
      default:
        return 'Unknown'
    }
  }

  return (
    <div className="analysis-card">
      <div className="analysis-card-header">
        <div className="flex items-center space-x-3">
          <div
            className={classNames(
              'inline-flex items-center px-3 py-1 rounded-full text-sm font-medium',
              getTrafficLightClasses(analysis.traffic_light_color)
            )}
          >
            <div
              className={classNames(
                'w-2 h-2 rounded-full mr-2',
                analysis.traffic_light_color === 'green' && 'bg-green-500',
                analysis.traffic_light_color === 'yellow' && 'bg-yellow-500',
                analysis.traffic_light_color === 'red' && 'bg-red-500'
              )}
            />
            {getScoreText(analysis.credibility_score)}
          </div>
          <div className="text-sm text-gray-500">
            Confidence: {Math.round(analysis.confidence_score * 100)}%
          </div>
        </div>
        <div className="text-sm text-gray-400">
          {formatTime(analysis.processing_time_ms)}
        </div>
      </div>

      <div className="analysis-explanation mb-4">
        {analysis.brief_explanation}
      </div>

      {analysis.key_concerns && analysis.key_concerns.length > 0 && (
        <div className="mb-4">
          <h4 className="text-sm font-medium text-gray-900 mb-2">Key Concerns:</h4>
          <ul className="list-disc list-inside space-y-1">
            {analysis.key_concerns.map((concern, index) => (
              <li key={index} className="text-sm text-gray-600">
                {concern}
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="flex items-center justify-between pt-4 border-t border-gray-200">
        <div className="text-xs text-gray-500">
          Analysis ID: {analysis.analysis_id}
        </div>
        {analysis.can_dive_deeper && onDeeperDive && (
          <button
            onClick={onDeeperDive}
            className="text-sm text-orange-600 hover:text-orange-700 font-medium"
          >
            Dive Deeper →
          </button>
        )}
      </div>
    </div>
  )
}
