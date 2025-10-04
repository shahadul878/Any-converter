import React from 'react'
import { useConversion } from '../contexts/ConversionContext'

const ConversionSettings: React.FC = () => {
  const { state, updateSettings } = useConversion()

  const handleImageSettingChange = (key: string, value: any) => {
    updateSettings({ [key]: value })
  }

  const handleVideoSettingChange = (key: string, value: any) => {
    updateSettings({ [key]: value })
  }

  return (
    <div className="card">
      <h2 className="text-xl font-semibold text-gray-900 mb-4">Conversion Settings</h2>
      
      <div className="space-y-6">
        {/* Image Settings */}
        <div>
          <h3 className="text-lg font-medium text-gray-900 mb-3">Image Settings</h3>
          <div className="space-y-4">
            {/* Format */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Output Format
              </label>
              <select
                value={state.settings.imageFormat}
                onChange={(e) => handleImageSettingChange('imageFormat', e.target.value)}
                className="select w-full"
              >
                <option value="webp">WebP</option>
                <option value="jpg">JPEG</option>
                <option value="png">PNG</option>
                <option value="tiff">TIFF</option>
                <option value="bmp">BMP</option>
                <option value="gif">GIF</option>
              </select>
            </div>

            {/* Quality */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Quality: {state.settings.imageQuality}%
              </label>
              <input
                type="range"
                min="1"
                max="100"
                value={state.settings.imageQuality}
                onChange={(e) => handleImageSettingChange('imageQuality', parseInt(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
              <div className="flex justify-between text-xs text-gray-500 mt-1">
                <span>Low</span>
                <span>High</span>
              </div>
            </div>

            {/* Options */}
            <div className="space-y-2">
              <label className="flex items-center">
                <input
                  type="checkbox"
                  checked={state.settings.imageOptimize}
                  onChange={(e) => handleImageSettingChange('imageOptimize', e.target.checked)}
                  className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
                <span className="ml-2 text-sm text-gray-700">Optimize</span>
              </label>
              
              <label className="flex items-center">
                <input
                  type="checkbox"
                  checked={state.settings.imageProgressive}
                  onChange={(e) => handleImageSettingChange('imageProgressive', e.target.checked)}
                  className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
                <span className="ml-2 text-sm text-gray-700">Progressive</span>
              </label>
            </div>

            {/* Resize */}
            <div>
              <label className="flex items-center mb-2">
                <input
                  type="checkbox"
                  checked={state.settings.imageResize}
                  onChange={(e) => handleImageSettingChange('imageResize', e.target.checked)}
                  className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
                <span className="ml-2 text-sm font-medium text-gray-700">Enable Resize</span>
              </label>
              
              {state.settings.imageResize && (
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs text-gray-600 mb-1">Max Width</label>
                    <input
                      type="number"
                      value={state.settings.imageMaxWidth}
                      onChange={(e) => handleImageSettingChange('imageMaxWidth', parseInt(e.target.value))}
                      className="input w-full text-sm"
                      placeholder="1920"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-600 mb-1">Max Height</label>
                    <input
                      type="number"
                      value={state.settings.imageMaxHeight}
                      onChange={(e) => handleImageSettingChange('imageMaxHeight', parseInt(e.target.value))}
                      className="input w-full text-sm"
                      placeholder="1080"
                    />
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Video Settings */}
        <div>
          <h3 className="text-lg font-medium text-gray-900 mb-3">Video Settings</h3>
          <div className="space-y-4">
            {/* Format */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Output Format
              </label>
              <select
                value={state.settings.videoFormat}
                onChange={(e) => handleVideoSettingChange('videoFormat', e.target.value)}
                className="select w-full"
              >
                <option value="mp4">MP4</option>
                <option value="avi">AVI</option>
                <option value="mov">MOV</option>
                <option value="webm">WebM</option>
                <option value="mkv">MKV</option>
              </select>
            </div>

            {/* CRF */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Quality (CRF): {state.settings.videoCrf}
              </label>
              <input
                type="range"
                min="0"
                max="51"
                value={state.settings.videoCrf}
                onChange={(e) => handleVideoSettingChange('videoCrf', parseInt(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
              <div className="flex justify-between text-xs text-gray-500 mt-1">
                <span>High Quality</span>
                <span>Small File</span>
              </div>
            </div>

            {/* Preset */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Encoding Preset
              </label>
              <select
                value={state.settings.videoPreset}
                onChange={(e) => handleVideoSettingChange('videoPreset', e.target.value)}
                className="select w-full"
              >
                <option value="ultrafast">Ultrafast</option>
                <option value="superfast">Superfast</option>
                <option value="veryfast">Veryfast</option>
                <option value="faster">Faster</option>
                <option value="fast">Fast</option>
                <option value="medium">Medium</option>
                <option value="slow">Slow</option>
                <option value="slower">Slower</option>
                <option value="veryslow">Veryslow</option>
              </select>
            </div>

            {/* Audio Codec */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Audio Codec
              </label>
              <select
                value={state.settings.videoAudioCodec}
                onChange={(e) => handleVideoSettingChange('videoAudioCodec', e.target.value)}
                className="select w-full"
              >
                <option value="aac">AAC</option>
                <option value="mp3">MP3</option>
                <option value="copy">Copy</option>
              </select>
            </div>

            {/* Audio Bitrate */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Audio Bitrate
              </label>
              <select
                value={state.settings.videoAudioBitrate}
                onChange={(e) => handleVideoSettingChange('videoAudioBitrate', e.target.value)}
                className="select w-full"
              >
                <option value="64k">64 kbps</option>
                <option value="96k">96 kbps</option>
                <option value="128k">128 kbps</option>
                <option value="192k">192 kbps</option>
                <option value="256k">256 kbps</option>
                <option value="320k">320 kbps</option>
              </select>
            </div>

            {/* Resize */}
            <div>
              <label className="flex items-center mb-2">
                <input
                  type="checkbox"
                  checked={state.settings.videoResize}
                  onChange={(e) => handleVideoSettingChange('videoResize', e.target.checked)}
                  className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
                <span className="ml-2 text-sm font-medium text-gray-700">Enable Resize</span>
              </label>
              
              {state.settings.videoResize && (
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs text-gray-600 mb-1">Max Width</label>
                    <input
                      type="number"
                      value={state.settings.videoMaxWidth}
                      onChange={(e) => handleVideoSettingChange('videoMaxWidth', parseInt(e.target.value))}
                      className="input w-full text-sm"
                      placeholder="1920"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-600 mb-1">Max Height</label>
                    <input
                      type="number"
                      value={state.settings.videoMaxHeight}
                      onChange={(e) => handleVideoSettingChange('videoMaxHeight', parseInt(e.target.value))}
                      className="input w-full text-sm"
                      placeholder="1080"
                    />
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ConversionSettings
