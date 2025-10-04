import React, { createContext, useContext, useReducer, ReactNode } from 'react'
import toast from 'react-hot-toast'

export interface FileItem {
  id: string
  file: File
  name: string
  size: number
  type: 'image' | 'video'
  status: 'pending' | 'converting' | 'completed' | 'error'
  progress: number
  result?: {
    downloadUrl: string
    outputSize: number
  }
  error?: string
}

export interface ConversionSettings {
  // Image settings
  imageFormat: string
  imageQuality: number
  imageOptimize: boolean
  imageProgressive: boolean
  imageResize: boolean
  imageMaxWidth: number
  imageMaxHeight: number
  
  // Video settings
  videoFormat: string
  videoCrf: number
  videoPreset: string
  videoCodec: string
  videoAudioCodec: string
  videoAudioBitrate: string
  videoResize: boolean
  videoMaxWidth: number
  videoMaxHeight: number
}

interface ConversionState {
  files: FileItem[]
  settings: ConversionSettings
  isConverting: boolean
  currentFile: string | null
}

type ConversionAction =
  | { type: 'ADD_FILES'; payload: File[] }
  | { type: 'REMOVE_FILE'; payload: string }
  | { type: 'CLEAR_FILES' }
  | { type: 'UPDATE_SETTINGS'; payload: Partial<ConversionSettings> }
  | { type: 'START_CONVERSION' }
  | { type: 'UPDATE_FILE_STATUS'; payload: { id: string; status: FileItem['status']; progress?: number } }
  | { type: 'SET_FILE_RESULT'; payload: { id: string; result: FileItem['result'] } }
  | { type: 'SET_FILE_ERROR'; payload: { id: string; error: string } }
  | { type: 'FINISH_CONVERSION' }

const initialState: ConversionState = {
  files: [],
  settings: {
    // Image defaults
    imageFormat: 'webp',
    imageQuality: 85,
    imageOptimize: true,
    imageProgressive: false,
    imageResize: false,
    imageMaxWidth: 1920,
    imageMaxHeight: 1080,
    
    // Video defaults
    videoFormat: 'mp4',
    videoCrf: 23,
    videoPreset: 'medium',
    videoCodec: 'h264',
    videoAudioCodec: 'aac',
    videoAudioBitrate: '128k',
    videoResize: false,
    videoMaxWidth: 1920,
    videoMaxHeight: 1080,
  },
  isConverting: false,
  currentFile: null,
}

function conversionReducer(state: ConversionState, action: ConversionAction): ConversionState {
  switch (action.type) {
    case 'ADD_FILES':
      const newFiles: FileItem[] = action.payload.map(file => ({
        id: Math.random().toString(36).substr(2, 9),
        file,
        name: file.name,
        size: file.size,
        type: file.type.startsWith('image/') ? 'image' : 'video',
        status: 'pending',
        progress: 0,
      }))
      
      return {
        ...state,
        files: [...state.files, ...newFiles],
      }
    
    case 'REMOVE_FILE':
      return {
        ...state,
        files: state.files.filter(file => file.id !== action.payload),
      }
    
    case 'CLEAR_FILES':
      return {
        ...state,
        files: [],
      }
    
    case 'UPDATE_SETTINGS':
      return {
        ...state,
        settings: { ...state.settings, ...action.payload },
      }
    
    case 'START_CONVERSION':
      return {
        ...state,
        isConverting: true,
        currentFile: null,
      }
    
    case 'UPDATE_FILE_STATUS':
      return {
        ...state,
        files: state.files.map(file =>
          file.id === action.payload.id
            ? { ...file, status: action.payload.status, progress: action.payload.progress || 0 }
            : file
        ),
      }
    
    case 'SET_FILE_RESULT':
      return {
        ...state,
        files: state.files.map(file =>
          file.id === action.payload.id
            ? { ...file, status: 'completed', result: action.payload.result, progress: 100 }
            : file
        ),
      }
    
    case 'SET_FILE_ERROR':
      return {
        ...state,
        files: state.files.map(file =>
          file.id === action.payload.id
            ? { ...file, status: 'error', error: action.payload.error, progress: 0 }
            : file
        ),
      }
    
    case 'FINISH_CONVERSION':
      return {
        ...state,
        isConverting: false,
        currentFile: null,
      }
    
    default:
      return state
  }
}

interface ConversionContextType {
  state: ConversionState
  dispatch: React.Dispatch<ConversionAction>
  addFiles: (files: File[]) => void
  removeFile: (id: string) => void
  clearFiles: () => void
  updateSettings: (settings: Partial<ConversionSettings>) => void
  startConversion: () => void
}

const ConversionContext = createContext<ConversionContextType | undefined>(undefined)

export const useConversion = () => {
  const context = useContext(ConversionContext)
  if (context === undefined) {
    throw new Error('useConversion must be used within a ConversionProvider')
  }
  return context
}

interface ConversionProviderProps {
  children: ReactNode
}

export const ConversionProvider: React.FC<ConversionProviderProps> = ({ children }) => {
  const [state, dispatch] = useReducer(conversionReducer, initialState)

  const addFiles = (files: File[]) => {
    const validFiles = files.filter(file => {
      const isImage = file.type.startsWith('image/')
      const isVideo = file.type.startsWith('video/')
      
      if (!isImage && !isVideo) {
        toast.error(`Unsupported file type: ${file.name}`)
        return false
      }
      
      // Check file size (100MB limit)
      if (file.size > 100 * 1024 * 1024) {
        toast.error(`File too large: ${file.name} (max 100MB)`)
        return false
      }
      
      return true
    })
    
    if (validFiles.length > 0) {
      dispatch({ type: 'ADD_FILES', payload: validFiles })
      toast.success(`Added ${validFiles.length} file(s)`)
    }
  }

  const removeFile = (id: string) => {
    dispatch({ type: 'REMOVE_FILE', payload: id })
    toast.success('File removed')
  }

  const clearFiles = () => {
    dispatch({ type: 'CLEAR_FILES' })
    toast.success('All files cleared')
  }

  const updateSettings = (settings: Partial<ConversionSettings>) => {
    dispatch({ type: 'UPDATE_SETTINGS', payload: settings })
  }

  const startConversion = () => {
    if (state.files.length === 0) {
      toast.error('No files to convert')
      return
    }
    
    dispatch({ type: 'START_CONVERSION' })
    toast.success('Conversion started')
  }

  const value: ConversionContextType = {
    state,
    dispatch,
    addFiles,
    removeFile,
    clearFiles,
    updateSettings,
    startConversion,
  }

  return (
    <ConversionContext.Provider value={value}>
      {children}
    </ConversionContext.Provider>
  )
}
