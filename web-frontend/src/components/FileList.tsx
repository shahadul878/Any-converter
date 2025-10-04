import React from 'react'
import { X, Download, AlertCircle, CheckCircle, Clock } from 'lucide-react'
import { useConversion } from '../contexts/ConversionContext'
import { FileItem } from '../contexts/ConversionContext'

const FileList: React.FC = () => {
  const { state, removeFile } = useConversion()

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 B'
    const k = 1024
    const sizes = ['B', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const getStatusIcon = (status: FileItem['status']) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-600" />
      case 'error':
        return <AlertCircle className="w-5 h-5 text-red-600" />
      case 'converting':
        return <Clock className="w-5 h-5 text-blue-600 animate-spin" />
      default:
        return <Clock className="w-5 h-5 text-gray-400" />
    }
  }

  const getStatusText = (status: FileItem['status']) => {
    switch (status) {
      case 'completed':
        return 'Completed'
      case 'error':
        return 'Error'
      case 'converting':
        return 'Converting...'
      default:
        return 'Pending'
    }
  }

  const getStatusColor = (status: FileItem['status']) => {
    switch (status) {
      case 'completed':
        return 'text-green-600'
      case 'error':
        return 'text-red-600'
      case 'converting':
        return 'text-blue-600'
      default:
        return 'text-gray-500'
    }
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold text-gray-900">
          Files ({state.files.length})
        </h2>
        {state.files.length > 0 && (
          <button
            onClick={() => state.files.forEach(file => removeFile(file.id))}
            className="text-sm text-gray-500 hover:text-gray-700"
          >
            Clear all
          </button>
        )}
      </div>

      <div className="space-y-3">
        {state.files.map((file) => (
          <div key={file.id} className="file-item">
            <div className="flex items-center space-x-3 flex-1 min-w-0">
              {/* File Icon */}
              <div className="flex-shrink-0">
                {file.type === 'image' ? (
                  <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                    <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                  </div>
                ) : (
                  <div className="w-8 h-8 bg-purple-100 rounded-lg flex items-center justify-center">
                    <svg className="w-4 h-4 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                  </div>
                )}
              </div>

              {/* File Info */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center space-x-2">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {file.name}
                  </p>
                  <span className="text-xs text-gray-500">
                    {formatFileSize(file.size)}
                  </span>
                </div>
                
                {/* Progress Bar */}
                {file.status === 'converting' && (
                  <div className="mt-2">
                    <div className="progress-container h-1">
                      <div 
                        className="progress-bar-fill"
                        style={{ width: `${file.progress}%` }}
                      />
                    </div>
                  </div>
                )}
                
                {/* Error Message */}
                {file.status === 'error' && file.error && (
                  <p className="text-xs text-red-600 mt-1">
                    {file.error}
                  </p>
                )}
              </div>

              {/* Status */}
              <div className="flex items-center space-x-2 flex-shrink-0">
                <div className="flex items-center space-x-1">
                  {getStatusIcon(file.status)}
                  <span className={`text-xs font-medium ${getStatusColor(file.status)}`}>
                    {getStatusText(file.status)}
                  </span>
                </div>

                {/* Download Button */}
                {file.status === 'completed' && file.result && (
                  <a
                    href={file.result.downloadUrl}
                    download
                    className="p-1 text-green-600 hover:text-green-700"
                    title="Download converted file"
                  >
                    <Download className="w-4 h-4" />
                  </a>
                )}

                {/* Remove Button */}
                {file.status !== 'converting' && (
                  <button
                    onClick={() => removeFile(file.id)}
                    className="p-1 text-gray-400 hover:text-gray-600"
                    title="Remove file"
                  >
                    <X className="w-4 h-4" />
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {state.files.length === 0 && (
        <div className="text-center py-8 text-gray-500">
          <p>No files uploaded yet</p>
        </div>
      )}
    </div>
  )
}

export default FileList
