import { useState } from 'react'
import axios from 'axios'
import toast from 'react-hot-toast'
import { FileItem, ConversionSettings } from '../contexts/ConversionContext'

interface ConversionResult {
  success: boolean
  message: string
  downloadUrl?: string
  error?: string
}

export const useConversionService = () => {
  const [isConverting, setIsConverting] = useState(false)

  const convertFiles = async (files: FileItem[], settings: ConversionSettings) => {
    if (files.length === 0) return

    setIsConverting(true)

    try {
      // Group files by type
      const imageFiles = files.filter(file => file.type === 'image')
      const videoFiles = files.filter(file => file.type === 'video')

      const results: ConversionResult[] = []

      // Convert image files
      if (imageFiles.length > 0) {
        const imageResults = await convertImageFiles(imageFiles, settings)
        results.push(...imageResults)
      }

      // Convert video files
      if (videoFiles.length > 0) {
        const videoResults = await convertVideoFiles(videoFiles, settings)
        results.push(...videoResults)
      }

      // Handle results
      const successful = results.filter(r => r.success).length
      const failed = results.filter(r => !r.success).length

      if (successful > 0) {
        toast.success(`Successfully converted ${successful} file(s)`)
      }

      if (failed > 0) {
        toast.error(`Failed to convert ${failed} file(s)`)
      }

      return results

    } catch (error) {
      console.error('Conversion service error:', error)
      toast.error('Conversion failed. Please try again.')
      throw error
    } finally {
      setIsConverting(false)
    }
  }

  const convertImageFiles = async (files: FileItem[], settings: ConversionSettings): Promise<ConversionResult[]> => {
    const results: ConversionResult[] = []

    for (const file of files) {
      try {
        const formData = new FormData()
        formData.append('file', file.file)
        formData.append('settings', JSON.stringify({
          format: settings.imageFormat,
          quality: settings.imageQuality,
          optimize: settings.imageOptimize,
          progressive: settings.imageProgressive,
          resize: settings.imageResize ? {
            max_width: settings.imageMaxWidth,
            max_height: settings.imageMaxHeight
          } : undefined
        }))

        const response = await axios.post('/api/v1/convert/image', formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        })

        results.push(response.data)

      } catch (error) {
        console.error(`Error converting image ${file.name}:`, error)
        results.push({
          success: false,
          message: 'Conversion failed',
          error: error instanceof Error ? error.message : 'Unknown error'
        })
      }
    }

    return results
  }

  const convertVideoFiles = async (files: FileItem[], settings: ConversionSettings): Promise<ConversionResult[]> => {
    const results: ConversionResult[] = []

    for (const file of files) {
      try {
        const formData = new FormData()
        formData.append('file', file.file)
        formData.append('settings', JSON.stringify({
          format: settings.videoFormat,
          crf: settings.videoCrf,
          preset: settings.videoPreset,
          codec: settings.videoCodec,
          audio_codec: settings.videoAudioCodec,
          audio_bitrate: settings.videoAudioBitrate,
          resize: settings.videoResize ? {
            max_width: settings.videoMaxWidth,
            max_height: settings.videoMaxHeight
          } : undefined
        }))

        const response = await axios.post('/api/v1/convert/video', formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        })

        results.push(response.data)

      } catch (error) {
        console.error(`Error converting video ${file.name}:`, error)
        results.push({
          success: false,
          message: 'Conversion failed',
          error: error instanceof Error ? error.message : 'Unknown error'
        })
      }
    }

    return results
  }

  const convertBatch = async (files: FileItem[], settings: ConversionSettings) => {
    if (files.length === 0) return

    setIsConverting(true)

    try {
      const formData = new FormData()
      
      // Add all files
      files.forEach(file => {
        formData.append('files', file.file)
      })

      // Add settings
      const batchSettings = {
        format: settings.imageFormat, // Use image format as default
        quality: settings.imageQuality,
        optimize: settings.imageOptimize,
        progressive: settings.imageProgressive,
        crf: settings.videoCrf,
        preset: settings.videoPreset,
        codec: settings.videoCodec,
        audio_codec: settings.videoAudioCodec,
        audio_bitrate: settings.videoAudioBitrate,
        resize: (settings.imageResize || settings.videoResize) ? {
          max_width: settings.imageMaxWidth || settings.videoMaxWidth,
          max_height: settings.imageMaxHeight || settings.videoMaxHeight
        } : undefined
      }

      formData.append('settings', JSON.stringify(batchSettings))
      formData.append('output_format', 'zip')

      const response = await axios.post('/api/v1/convert/batch', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      const result = response.data

      if (result.success) {
        toast.success(result.message)
        
        // Download the zip file
        if (result.downloadUrl) {
          const link = document.createElement('a')
          link.href = result.downloadUrl
          link.download = 'converted_files.zip'
          document.body.appendChild(link)
          link.click()
          document.body.removeChild(link)
        }
      } else {
        toast.error(result.message || 'Batch conversion failed')
      }

      return result

    } catch (error) {
      console.error('Batch conversion error:', error)
      toast.error('Batch conversion failed. Please try again.')
      throw error
    } finally {
      setIsConverting(false)
    }
  }

  const createThumbnail = async (file: File, timeOffset: string = '00:00:01') => {
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('time_offset', timeOffset)
      formData.append('width', '320')
      formData.append('height', '240')

      const response = await axios.post('/api/v1/thumbnail', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      return response.data

    } catch (error) {
      console.error('Thumbnail creation error:', error)
      throw error
    }
  }

  const extractAudio = async (file: File, audioFormat: string = 'mp3', bitrate: string = '192k') => {
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('audio_format', audioFormat)
      formData.append('bitrate', bitrate)

      const response = await axios.post('/api/v1/extract-audio', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      return response.data

    } catch (error) {
      console.error('Audio extraction error:', error)
      throw error
    }
  }

  return {
    isConverting,
    convertFiles,
    convertBatch,
    createThumbnail,
    extractAudio,
  }
}
