import React from 'react'
import { useConversion } from '../contexts/ConversionContext'
import FileUpload from '../components/FileUpload'
import FileList from '../components/FileList'
import ConversionSettings from '../components/ConversionSettings'
import ConversionProgress from '../components/ConversionProgress'
import { useConversionService } from '../hooks/useConversionService'

const Home: React.FC = () => {
  const { state } = useConversion()
  const { convertFiles } = useConversionService()

  const handleStartConversion = async () => {
    if (state.files.length === 0) return
    
    try {
      await convertFiles(state.files, state.settings)
    } catch (error) {
      console.error('Conversion failed:', error)
    }
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Convert Images & Videos
        </h1>
        <p className="text-lg text-gray-600 max-w-2xl mx-auto">
          Upload your files and convert them to different formats with high quality and fast processing.
          Support for images (JPG, PNG, WebP, TIFF) and videos (MP4, AVI, MOV, WebM).
        </p>
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Left Column - Upload and Files */}
        <div className="space-y-6">
          {/* File Upload */}
          <FileUpload />
          
          {/* File List */}
          {state.files.length > 0 && (
            <FileList />
          )}
          
          {/* Conversion Progress */}
          {state.isConverting && (
            <ConversionProgress />
          )}
        </div>

        {/* Right Column - Settings */}
        <div className="space-y-6">
          <ConversionSettings />
          
          {/* Start Conversion Button */}
          {state.files.length > 0 && !state.isConverting && (
            <div className="card">
              <button
                onClick={handleStartConversion}
                className="w-full btn-primary py-3 text-lg font-semibold"
              >
                Start Conversion ({state.files.length} files)
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Features */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-12">
        <div className="card text-center">
          <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mx-auto mb-4">
            <svg className="w-6 h-6 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Fast Processing</h3>
          <p className="text-gray-600">
            Convert your files quickly with our optimized conversion engine powered by FFmpeg and Pillow.
          </p>
        </div>

        <div className="card text-center">
          <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mx-auto mb-4">
            <svg className="w-6 h-6 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">High Quality</h3>
          <p className="text-gray-600">
            Maintain the best quality with configurable settings and presets for different use cases.
          </p>
        </div>

        <div className="card text-center">
          <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mx-auto mb-4">
            <svg className="w-6 h-6 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M9 19l3 3m0 0l3-3m-3 3V10" />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Easy to Use</h3>
          <p className="text-gray-600">
            Simple drag-and-drop interface with batch processing and real-time progress tracking.
          </p>
        </div>
      </div>
    </div>
  )
}

export default Home
