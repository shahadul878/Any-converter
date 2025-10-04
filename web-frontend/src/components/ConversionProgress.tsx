import React from 'react'
import { useConversion } from '../contexts/ConversionContext'

const ConversionProgress: React.FC = () => {
  const { state } = useConversion()

  const totalFiles = state.files.length
  const completedFiles = state.files.filter(file => file.status === 'completed').length
  const errorFiles = state.files.filter(file => file.status === 'error').length
  const convertingFiles = state.files.filter(file => file.status === 'converting').length

  const overallProgress = totalFiles > 0 ? (completedFiles / totalFiles) * 100 : 0

  return (
    <div className="card">
      <h2 className="text-xl font-semibold text-gray-900 mb-4">Conversion Progress</h2>
      
      <div className="space-y-4">
        {/* Overall Progress */}
        <div>
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium text-gray-700">Overall Progress</span>
            <span className="text-sm text-gray-600">
              {completedFiles} / {totalFiles} files
            </span>
          </div>
          
          <div className="progress-container h-3">
            <div 
              className="progress-bar-fill"
              style={{ width: `${overallProgress}%` }}
            />
          </div>
          
          <div className="flex justify-between text-xs text-gray-500 mt-1">
            <span>{Math.round(overallProgress)}%</span>
            <span>
              {completedFiles} completed, {errorFiles} errors, {convertingFiles} converting
            </span>
          </div>
        </div>

        {/* Current File Progress */}
        {convertingFiles > 0 && (
          <div>
            <div className="flex justify-between items-center mb-2">
              <span className="text-sm font-medium text-gray-700">Current File</span>
              <span className="text-sm text-gray-600">
                {convertingFiles} file(s) converting
              </span>
            </div>
            
            {state.files
              .filter(file => file.status === 'converting')
              .map(file => (
                <div key={file.id} className="mb-2">
                  <div className="flex justify-between items-center mb-1">
                    <span className="text-xs text-gray-600 truncate">
                      {file.name}
                    </span>
                    <span className="text-xs text-gray-500">
                      {file.progress}%
                    </span>
                  </div>
                  
                  <div className="progress-container h-2">
                    <div 
                      className="progress-bar-fill"
                      style={{ width: `${file.progress}%` }}
                    />
                  </div>
                </div>
              ))}
          </div>
        )}

        {/* Status Summary */}
        <div className="grid grid-cols-3 gap-4 pt-4 border-t border-gray-200">
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">{completedFiles}</div>
            <div className="text-xs text-gray-600">Completed</div>
          </div>
          
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-600">{convertingFiles}</div>
            <div className="text-xs text-gray-600">Converting</div>
          </div>
          
          <div className="text-center">
            <div className="text-2xl font-bold text-red-600">{errorFiles}</div>
            <div className="text-xs text-gray-600">Errors</div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ConversionProgress
