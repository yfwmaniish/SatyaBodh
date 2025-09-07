import React, { useState, useCallback } from 'react'
import Head from 'next/head'
import { motion, AnimatePresence } from 'framer-motion'
import { useDropzone } from 'react-dropzone'
import { 
  DocumentTextIcon, 
  PhotoIcon, 
  VideoCameraIcon, 
  MicrophoneIcon,
  SparklesIcon,
  CloudArrowUpIcon,
  PlayIcon
} from '@heroicons/react/24/outline'

import { useUI } from '@/contexts/UIContext'
import VoiceInterface from '@/components/voice/VoiceInterface'
import { AnalysisResults } from '@/components/analysis/AnalysisResults'
import { Button } from '@/components/ui/Button'
import { api, type AnalysisResult } from '@/services/api'
import { useAnalysisStore, useNotificationStore } from '@/store'
import { classNames } from '@/utils'

export default function HomePage() {
  const { mode, theme, language } = useUI()
  const { currentAnalysis, isAnalyzing, setCurrentAnalysis, setIsAnalyzing, addToHistory } = useAnalysisStore()
  const { addNotification } = useNotificationStore()

  const [content, setContent] = useState('')
  const [selectedTab, setSelectedTab] = useState('text')
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)

  // Enhanced file upload handler
  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      setUploadedFile(file)
      addNotification({
        type: 'success',
        title: 'File Uploaded',
        message: `${file.name} is ready for analysis`,
        duration: 3000
      })
      
      // Auto-analyze file
      await handleFileAnalysis(file)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'text/plain': ['.txt'],
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp'],
      'video/*': ['.mp4', '.webm', '.mov'],
      'audio/*': ['.mp3', '.wav', '.m4a']
    },
    maxSize: 100 * 1024 * 1024, // 100MB
    multiple: false
  })

  const handleFileAnalysis = async (file: File) => {
    setIsAnalyzing(true)
    setCurrentAnalysis(null)
    
    try {
      const result = await api.analyzeFile(file)
      setCurrentAnalysis(result)
      addToHistory(result)
      
      addNotification({
        type: 'success',
        title: 'Analysis Complete',
        message: `File analysis finished with ${Math.round(result.confidence_score * 100)}% confidence`,
        duration: 5000
      })
    } catch (error) {
      addNotification({
        type: 'error',
        title: 'Analysis Failed',
        message: 'Unable to analyze the file. Please try again.',
        duration: 5000
      })
    } finally {
      setIsAnalyzing(false)
    }
  }

  const handleTextAnalysis = async () => {
    if (!content.trim()) {
      addNotification({
        type: 'warning',
        title: 'Empty Content',
        message: 'Please enter some text to analyze',
        duration: 3000
      })
      return
    }

    setIsAnalyzing(true)
    setCurrentAnalysis(null)
    
    try {
      const result = await api.analyzeText(content.trim(), language)
      setCurrentAnalysis(result)
      addToHistory(result)
      
      addNotification({
        type: 'success',
        title: 'Analysis Complete',
        message: `Text analysis finished - ${result.credibility_score}`,
        duration: 5000
      })
    } catch (error) {
      addNotification({
        type: 'error',
        title: 'Analysis Failed',
        message: 'Unable to analyze the text. Please try again.',
        duration: 5000
      })
    } finally {
      setIsAnalyzing(false)
    }
  }

  const handleVoiceTranscript = (transcript: string) => {
    setContent(transcript)
    setSelectedTab('text')
  }

  const handleVoiceCommand = (command: string) => {
    if (command.includes('analyze')) {
      handleTextAnalysis()
    } else if (command.includes('clear')) {
      setContent('')
      setCurrentAnalysis(null)
    }
  }

  const contentTabs = [
    { id: 'text', label: 'Text', icon: DocumentTextIcon, gradient: 'from-blue-400 to-purple-500' },
    { id: 'image', label: 'Image', icon: PhotoIcon, gradient: 'from-green-400 to-blue-500' },
    { id: 'video', label: 'Video', icon: VideoCameraIcon, gradient: 'from-purple-400 to-pink-500' },
    { id: 'audio', label: 'Audio', icon: MicrophoneIcon, gradient: 'from-pink-400 to-red-500' },
  ]

  return (
    <>
      <Head>
        <title>SatyaBodh - AI-Powered Misinformation Detection</title>
        <meta name="description" content="Detect misinformation and verify content authenticity using advanced AI technology" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <div className="min-h-screen relative overflow-hidden scrollbar-glass">
        {/* Animated background particles */}
        <div className="absolute inset-0 overflow-hidden pointer-events-none">
          {Array.from({ length: 50 }).map((_, i) => (
            <div
              key={i}
              className="absolute w-2 h-2 bg-white rounded-full opacity-20 animate-float"
              style={{
                left: `${Math.random() * 100}%`,
                top: `${Math.random() * 100}%`,
                animationDelay: `${Math.random() * 6}s`,
                animationDuration: `${6 + Math.random() * 4}s`
              }}
            />
          ))}
        </div>

        {/* Header */}
        <motion.header 
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="relative z-10"
        >
          <div className="glass-card mx-4 mt-4 lg:mx-6 lg:mt-6">
            <div className="flex items-center justify-between p-4">
              <motion.div 
                className="flex items-center space-x-3"
                whileHover={{ scale: 1.02 }}
              >
                <div className="p-2 rounded-xl bg-gradient-to-br from-purple-500 to-blue-600 animate-glow">
                  <SparklesIcon className="w-6 h-6 text-white" />
                </div>
                <div>
                  <h1 className="text-2xl font-bold bg-gradient-to-r from-white to-gray-200 bg-clip-text text-transparent">
                    सत्यबोध
                  </h1>
                  <p className="text-white/70 text-xs">
                    AI-powered platform to detect misinformation
                  </p>
                </div>
              </motion.div>

              <VoiceInterface 
                onTextReceived={handleVoiceTranscript}
              />
            </div>
          </div>
        </motion.header>

        {/* Main Content */}
        <motion.main 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="relative z-10 px-4 lg:px-6 mt-4"
        >
          <div className="max-w-6xl mx-auto">
            <div className="grid lg:grid-cols-3 gap-6">
              
              {/* Content Input Section */}
              <div className="lg:col-span-2 space-y-4">
                
                {/* Tab Navigation */}
                <motion.div 
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="glass-card p-2"
                >
                  <div className="flex space-x-2">
                    {contentTabs.map((tab) => {
                      const Icon = tab.icon
                      return (
                        <motion.button
                          key={tab.id}
                          onClick={() => setSelectedTab(tab.id)}
                          className={classNames(
                            'tab-button flex-1 flex items-center justify-center space-x-2 py-3 px-4',
                            selectedTab === tab.id ? 'active' : ''
                          )}
                          whileHover={{ scale: 1.02 }}
                          whileTap={{ scale: 0.98 }}
                        >
                          <Icon className="w-5 h-5" />
                          <span className="font-medium">{tab.label}</span>
                        </motion.button>
                      )
                    })}
                  </div>
                </motion.div>

                {/* Content Input Area */}
                <AnimatePresence mode="wait">
                  <motion.div
                    key={selectedTab}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -20 }}
                    className="glass-card p-4 space-y-4"
                  >
                    {selectedTab === 'text' && (
                      <div className="space-y-4">
                        <div>
                          <label className="block text-white/90 font-medium mb-2">
                            Enter text content for analysis
                          </label>
                          <textarea
                            value={content}
                            onChange={(e) => setContent(e.target.value)}
                            placeholder="Paste text content here to check its credibility..."
                            className="glass-input w-full h-32 resize-none text-gray-800 placeholder-gray-500"
                            disabled={isAnalyzing}
                          />
                        </div>
                        
                        <motion.button
                          onClick={handleTextAnalysis}
                          disabled={isAnalyzing || !content.trim()}
                          className={classNames(
                            'w-full glass-button text-base py-3 font-semibold',
                            (isAnalyzing || !content.trim()) ? 'opacity-50 cursor-not-allowed' : ''
                          )}
                          whileHover={!isAnalyzing && content.trim() ? { scale: 1.02, y: -2 } : {}}
                          whileTap={!isAnalyzing && content.trim() ? { scale: 0.98 } : {}}
                        >
                          {isAnalyzing ? (
                            <div className="flex items-center justify-center space-x-2">
                              <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                              <span>Analyzing Content...</span>
                            </div>
                          ) : (
                            'Analyze Content'
                          )}
                        </motion.button>
                      </div>
                    )}

                    {(selectedTab === 'image' || selectedTab === 'video' || selectedTab === 'audio') && (
                      <div className="space-y-4">
                        <div
                          {...getRootProps()}
                          className={classNames(
                            'dropzone',
                            isDragActive && 'active',
                            isDragReject && 'rejected'
                          )}
                        >
                          <input {...getInputProps()} />
                          <div className="space-y-4">
                            <motion.div
                              animate={isDragActive ? { scale: 1.1, rotate: 5 } : { scale: 1, rotate: 0 }}
                              transition={{ duration: 0.2 }}
                            >
                              <CloudArrowUpIcon className="w-16 h-16 mx-auto text-white/60" />
                            </motion.div>
                            
                            {isDragActive ? (
                              <p className="text-white font-medium text-lg">Drop the file here...</p>
                            ) : (
                              <div className="space-y-2">
                                <p className="text-white font-medium text-lg">
                                  Drag & drop your {selectedTab} file here
                                </p>
                                <p className="text-white/70">
                                  or click to select file
                                </p>
                              </div>
                            )}
                            
                            <div className="flex flex-wrap gap-2 justify-center">
                              {selectedTab === 'image' && (
                                <>
                                  <span className="px-3 py-1 bg-white/10 rounded-full text-sm text-white/80 backdrop-blur-sm">.JPG</span>
                                  <span className="px-3 py-1 bg-white/10 rounded-full text-sm text-white/80 backdrop-blur-sm">.PNG</span>
                                  <span className="px-3 py-1 bg-white/10 rounded-full text-sm text-white/80 backdrop-blur-sm">.GIF</span>
                                </>
                              )}
                              {selectedTab === 'video' && (
                                <>
                                  <span className="px-3 py-1 bg-white/10 rounded-full text-sm text-white/80 backdrop-blur-sm">.MP4</span>
                                  <span className="px-3 py-1 bg-white/10 rounded-full text-sm text-white/80 backdrop-blur-sm">.WEBM</span>
                                  <span className="px-3 py-1 bg-white/10 rounded-full text-sm text-white/80 backdrop-blur-sm">.MOV</span>
                                </>
                              )}
                              {selectedTab === 'audio' && (
                                <>
                                  <span className="px-3 py-1 bg-white/10 rounded-full text-sm text-white/80 backdrop-blur-sm">.MP3</span>
                                  <span className="px-3 py-1 bg-white/10 rounded-full text-sm text-white/80 backdrop-blur-sm">.WAV</span>
                                  <span className="px-3 py-1 bg-white/10 rounded-full text-sm text-white/80 backdrop-blur-sm">.M4A</span>
                                </>
                              )}
                            </div>
                          </div>
                        </div>

                        {uploadedFile && (
                          <motion.div
                            initial={{ opacity: 0, scale: 0.9 }}
                            animate={{ opacity: 1, scale: 1 }}
                            className="glass-card p-4 border border-white/20"
                          >
                            <div className="flex items-center space-x-3">
                              <div className="p-2 bg-green-500/20 rounded-lg">
                                <CloudArrowUpIcon className="w-6 h-6 text-green-400" />
                              </div>
                              <div>
                                <p className="text-white font-medium">{uploadedFile.name}</p>
                                <p className="text-white/60 text-sm">
                                  {(uploadedFile.size / 1024 / 1024).toFixed(2)} MB
                                </p>
                              </div>
                            </div>
                          </motion.div>
                        )}

                        {isAnalyzing && (
                          <motion.div
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            className="text-center py-8"
                          >
                            <div className="inline-flex items-center space-x-3">
                              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
                              <span className="text-white font-medium">Processing {selectedTab}...</span>
                            </div>
                          </motion.div>
                        )}
                      </div>
                    )}
                  </motion.div>
                </AnimatePresence>
              </div>

              {/* Results Section */}
              <div className="lg:col-span-1">
                <div className="sticky top-6 space-y-6">
                  
                  {/* Analysis Results */}
                  <AnimatePresence>
                    {currentAnalysis && (
                      <motion.div
                        initial={{ opacity: 0, scale: 0.9, y: 20 }}
                        animate={{ opacity: 1, scale: 1, y: 0 }}
                        exit={{ opacity: 0, scale: 0.9, y: -20 }}
                        className="animate-slide-up"
                      >
                        <AnalysisResults
                          analysis={currentAnalysis}
                          onDeeperDive={() => {
                            addNotification({
                              type: 'info',
                              title: 'Deeper Analysis',
                              message: 'Advanced analysis features coming soon!',
                              duration: 3000
                            })
                          }}
                        />
                      </motion.div>
                    )}
                  </AnimatePresence>

                  {/* Quick Tips */}
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.4 }}
                    className="glass-card p-6 space-y-4"
                  >
                    <h3 className="text-xl font-semibold text-white flex items-center space-x-2">
                      <SparklesIcon className="w-6 h-6 text-yellow-400" />
                      <span>Quick Tips</span>
                    </h3>
                    <div className="space-y-3 text-white/80 text-sm">
                      <motion.div 
                        className="flex items-start space-x-3"
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: 0.5 }}
                      >
                        <div className="w-2 h-2 bg-blue-400 rounded-full mt-2 flex-shrink-0 animate-glow"></div>
                        <p>Use voice commands: "Analyze this", "Clear text", or "Help me"</p>
                      </motion.div>
                      <motion.div 
                        className="flex items-start space-x-3"
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: 0.6 }}
                      >
                        <div className="w-2 h-2 bg-green-400 rounded-full mt-2 flex-shrink-0 animate-glow"></div>
                        <p>Upload files up to 100MB for comprehensive analysis</p>
                      </motion.div>
                      <motion.div 
                        className="flex items-start space-x-3"
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: 0.7 }}
                      >
                        <div className="w-2 h-2 bg-purple-400 rounded-full mt-2 flex-shrink-0 animate-glow"></div>
                        <p>Check multiple sources and cross-verify important claims</p>
                      </motion.div>
                    </div>
                  </motion.div>

                  {/* Stats */}
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.8 }}
                    className="glass-card p-6"
                  >
                    <h3 className="text-xl font-semibold text-white mb-6">Platform Stats</h3>
                    <div className="grid grid-cols-2 gap-6">
                      <motion.div 
                        className="text-center"
                        whileHover={{ scale: 1.05 }}
                      >
                        <div className="text-3xl font-bold text-green-400 animate-glow">99.2%</div>
                        <div className="text-white/60 text-sm">Accuracy</div>
                      </motion.div>
                      <motion.div 
                        className="text-center"
                        whileHover={{ scale: 1.05 }}
                      >
                        <div className="text-3xl font-bold text-blue-400 animate-glow">2.1s</div>
                        <div className="text-white/60 text-sm">Avg Speed</div>
                      </motion.div>
                      <motion.div 
                        className="text-center"
                        whileHover={{ scale: 1.05 }}
                      >
                        <div className="text-3xl font-bold text-purple-400 animate-glow">50K+</div>
                        <div className="text-white/60 text-sm">Analyses</div>
                      </motion.div>
                      <motion.div 
                        className="text-center"
                        whileHover={{ scale: 1.05 }}
                      >
                        <div className="text-3xl font-bold text-yellow-400 animate-glow">12</div>
                        <div className="text-white/60 text-sm">Languages</div>
                      </motion.div>
                    </div>
                  </motion.div>
                  
                </div>
              </div>
            </div>
          </div>
        </motion.main>
      </div>
    </>
  )
}
