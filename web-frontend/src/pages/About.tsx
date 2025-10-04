import React from 'react'
import { Image, Video, Download, Zap, Shield, Globe } from 'lucide-react'

const About: React.FC = () => {
  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">About Convert Any</h1>
        <p className="text-lg text-gray-600">
          A powerful, fast, and easy-to-use image and video converter for web and desktop.
        </p>
      </div>

      {/* Features */}
      <div className="card">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Features</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="flex items-start space-x-3">
            <div className="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Image className="w-5 h-5 text-primary-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Image Conversion</h3>
              <p className="text-gray-600 text-sm">
                Convert between JPG, PNG, WebP, TIFF, BMP, and more with quality control and optimization.
              </p>
            </div>
          </div>

          <div className="flex items-start space-x-3">
            <div className="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Video className="w-5 h-5 text-primary-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Video Conversion</h3>
              <p className="text-gray-600 text-sm">
                Convert between MP4, AVI, MOV, WebM, MKV with configurable quality and codec settings.
              </p>
            </div>
          </div>

          <div className="flex items-start space-x-3">
            <div className="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Download className="w-5 h-5 text-primary-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Batch Processing</h3>
              <p className="text-gray-600 text-sm">
                Process multiple files at once with progress tracking and batch download options.
              </p>
            </div>
          </div>

          <div className="flex items-start space-x-3">
            <div className="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Zap className="w-5 h-5 text-primary-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Fast Processing</h3>
              <p className="text-gray-600 text-sm">
                Optimized conversion engine powered by FFmpeg and Pillow for maximum performance.
              </p>
            </div>
          </div>

          <div className="flex items-start space-x-3">
            <div className="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Shield className="w-5 h-5 text-primary-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Privacy First</h3>
              <p className="text-gray-600 text-sm">
                Your files are processed locally and automatically deleted after conversion.
              </p>
            </div>
          </div>

          <div className="flex items-start space-x-3">
            <div className="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Globe className="w-5 h-5 text-primary-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Cross-Platform</h3>
              <p className="text-gray-600 text-sm">
                Available as both web application and desktop app for Windows, Mac, and Linux.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Technical Details */}
      <div className="card">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Technical Details</h2>
        <div className="space-y-4">
          <div>
            <h3 className="font-semibold text-gray-900 mb-2">Supported Formats</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <h4 className="font-medium text-gray-700 mb-1">Images</h4>
                <p className="text-sm text-gray-600">
                  JPG, JPEG, PNG, GIF, BMP, TIFF, TIF, WebP, ICO, HEIC, HEIF, AVIF
                </p>
              </div>
              <div>
                <h4 className="font-medium text-gray-700 mb-1">Videos</h4>
                <p className="text-sm text-gray-600">
                  MP4, AVI, MOV, WMV, FLV, WebM, MKV, M4V, 3GP, OGV, TS, MTS, M2TS
                </p>
              </div>
            </div>
          </div>

          <div>
            <h3 className="font-semibold text-gray-900 mb-2">Technology Stack</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <h4 className="font-medium text-gray-700 mb-1">Backend</h4>
                <p className="text-sm text-gray-600">
                  Python, FastAPI, FFmpeg, Pillow, PyVips
                </p>
              </div>
              <div>
                <h4 className="font-medium text-gray-700 mb-1">Frontend</h4>
                <p className="text-sm text-gray-600">
                  React, TypeScript, Vite, Tailwind CSS
                </p>
              </div>
            </div>
          </div>

          <div>
            <h3 className="font-semibold text-gray-900 mb-2">Desktop App</h3>
            <p className="text-sm text-gray-600">
              Built with PySide6 (Qt for Python) for native cross-platform desktop experience.
            </p>
          </div>
        </div>
      </div>

      {/* Usage Limits */}
      <div className="card">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Usage Limits</h2>
        <div className="space-y-3">
          <div className="flex justify-between items-center py-2 border-b border-gray-100">
            <span className="text-gray-700">Maximum file size</span>
            <span className="font-medium text-gray-900">100 MB</span>
          </div>
          <div className="flex justify-between items-center py-2 border-b border-gray-100">
            <span className="text-gray-700">Maximum files per batch</span>
            <span className="font-medium text-gray-900">50 files</span>
          </div>
          <div className="flex justify-between items-center py-2 border-b border-gray-100">
            <span className="text-gray-700">Processing timeout</span>
            <span className="font-medium text-gray-900">10 minutes</span>
          </div>
          <div className="flex justify-between items-center py-2">
            <span className="text-gray-700">File retention</span>
            <span className="font-medium text-gray-900">24 hours</span>
          </div>
        </div>
      </div>

      {/* Contact */}
      <div className="card text-center">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">Get in Touch</h2>
        <p className="text-gray-600 mb-6">
          Have questions, suggestions, or need support? We'd love to hear from you.
        </p>
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <a
            href="mailto:support@convertany.com"
            className="btn-primary"
          >
            Email Support
          </a>
          <a
            href="https://github.com/convertany/convertany"
            target="_blank"
            rel="noopener noreferrer"
            className="btn-secondary"
          >
            GitHub Repository
          </a>
        </div>
      </div>
    </div>
  )
}

export default About
