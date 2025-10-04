import React, { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, Image, Video, File } from 'lucide-react'
import { useConversion } from '../contexts/ConversionContext'

const FileUpload: React.FC = () => {
  const { addFiles } = useConversion()

  const onDrop = useCallback((acceptedFiles: File[]) => {
    addFiles(acceptedFiles)
  }, [addFiles])

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', '.webp', '.ico', '.heic', '.heif', '.avif'],
      'video/*': ['.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', '.m4v', '.3gp', '.ogv', '.ts', '.mts', '.m2ts']
    },
    multiple: true,
    maxSize: 100 * 1024 * 1024, // 100MB
  })

  return (
    <div className="card">
      <h2 className="text-xl font-semibold text-gray-900 mb-4">Upload Files</h2>
      
      <div
        {...getRootProps()}
        className={`
          border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors
          ${isDragActive && !isDragReject ? 'border-primary-500 bg-primary-50' : ''}
          ${isDragReject ? 'border-red-500 bg-red-50' : ''}
          ${!isDragActive && !isDragReject ? 'border-gray-300 hover:border-gray-400' : ''}
        `}
      >
        <input {...getInputProps()} />
        
        <div className="space-y-4">
          <div className="mx-auto w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center">
            {isDragActive ? (
              <Upload className="w-8 h-8 text-primary-600" />
            ) : (
              <File className="w-8 h-8 text-gray-600" />
            )}
          </div>
          
          <div>
            {isDragActive ? (
              <p className="text-lg font-medium text-primary-600">
                Drop files here...
              </p>
            ) : (
              <div>
                <p className="text-lg font-medium text-gray-900 mb-2">
                  Drag & drop files here, or click to select
                </p>
                <p className="text-sm text-gray-600">
                  Support for images and videos up to 100MB each
                </p>
              </div>
            )}
          </div>
          
          {!isDragActive && (
            <div className="flex items-center justify-center space-x-6 text-sm text-gray-500">
              <div className="flex items-center space-x-2">
                <Image className="w-4 h-4" />
                <span>Images</span>
              </div>
              <div className="flex items-center space-x-2">
                <Video className="w-4 h-4" />
                <span>Videos</span>
              </div>
            </div>
          )}
        </div>
      </div>
      
      <div className="mt-4 text-xs text-gray-500">
        <p>Supported formats: JPG, PNG, WebP, TIFF, GIF, BMP, MP4, AVI, MOV, WebM, MKV, and more</p>
      </div>
    </div>
  )
}

export default FileUpload
