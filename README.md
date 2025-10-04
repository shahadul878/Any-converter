# 🖼🎬 Convert Any - Image & Video Converter

A powerful, fast, and easy-to-use image and video converter available as both a web application and desktop app. Built with Python, React, and modern web technologies.

## ✨ Features

### 🖼 Image Conversion
- **Supported Formats**: JPG, JPEG, PNG, GIF, BMP, TIFF, WebP, ICO, HEIC, HEIF, AVIF
- **Quality Control**: Adjustable quality settings (1-100%)
- **Optimization**: Built-in optimization for web use
- **Resize**: Flexible resizing with aspect ratio preservation
- **Batch Processing**: Convert multiple images at once

### 🎬 Video Conversion
- **Supported Formats**: MP4, AVI, MOV, WMV, FLV, WebM, MKV, M4V, 3GP, OGV, TS, MTS, M2TS
- **Quality Control**: CRF-based quality settings (0-51)
- **Encoding Presets**: From ultrafast to veryslow for different use cases
- **Audio Options**: Configurable audio codec and bitrate
- **Resize**: Video resizing with quality preservation
- **Batch Processing**: Convert multiple videos simultaneously

### 🚀 Additional Features
- **Drag & Drop**: Intuitive file upload interface
- **Progress Tracking**: Real-time conversion progress
- **Presets**: Pre-configured settings for common use cases
- **Thumbnail Generation**: Create thumbnails from videos
- **Audio Extraction**: Extract audio from video files
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **Privacy-First**: Files processed locally, automatically deleted after conversion

## 🏗️ Architecture

### Core Engine (Python)
- **Image Processing**: Pillow + PyVips for high-performance image conversion
- **Video Processing**: FFmpeg integration for professional video conversion
- **Shared Logic**: Reusable conversion functions for both web and desktop

### Web Application
- **Backend**: FastAPI with async processing
- **Frontend**: React + TypeScript + Tailwind CSS
- **Deployment**: Dockerized with Nginx reverse proxy

### Desktop Application
- **GUI**: PySide6 (Qt for Python) for native cross-platform experience
- **Packaging**: PyInstaller for standalone executables
- **Features**: Drag-drop, batch processing, progress tracking

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+ (for web frontend)
- FFmpeg (for video processing)
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/convert-any.git
   cd convert-any
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install FFmpeg**
   
   **Windows:**
   ```bash
   # Using Chocolatey
   choco install ffmpeg
   
   # Or download from https://ffmpeg.org/download.html
   ```
   
   **macOS:**
   ```bash
   brew install ffmpeg
   ```
   
   **Linux (Ubuntu/Debian):**
   ```bash
   sudo apt update
   sudo apt install ffmpeg
   ```

### Running the Applications

#### Desktop Application
```bash
# Run directly
python -m converter.desktop.main

# Or use the entry point
convert-any-desktop
```

#### Web Application
```bash
# Install frontend dependencies
cd web-frontend
npm install
npm run build
cd ..

# Run the web server
python -m converter.web.main
```

The web application will be available at `http://localhost:8000`

#### Using Docker
```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build manually
docker build -t convert-any .
docker run -p 8000:8000 convert-any
```

## 📦 Building & Packaging

### Desktop Application
```bash
# Build with PyInstaller
python build_desktop.py desktop

# Or manually
pyinstaller --onefile --windowed converter/desktop/main.py
```

### Web Application
```bash
# Build frontend
python build_desktop.py web

# Or manually
cd web-frontend
npm run build
```

### Docker Image
```bash
# Build Docker image
python build_desktop.py docker

# Or manually
docker build -t convert-any .
```

## 🎯 Usage

### Web Application
1. Open your browser and navigate to the application
2. Drag and drop files or click to select files
3. Choose your conversion settings
4. Click "Start Conversion"
5. Download the converted files

### Desktop Application
1. Launch the desktop application
2. Add files using the "Add Files" button or drag and drop
3. Configure conversion settings in the tabs
4. Click "Start Conversion"
5. Find converted files in the output directory

### API Usage
```bash
# Convert an image
curl -X POST "http://localhost:8000/api/v1/convert/image" \
  -F "file=@image.jpg" \
  -F "settings={\"format\":\"webp\",\"quality\":85}"

# Convert a video
curl -X POST "http://localhost:8000/api/v1/convert/video" \
  -F "file=@video.mp4" \
  -F "settings={\"crf\":23,\"preset\":\"medium\"}"

# Batch convert
curl -X POST "http://localhost:8000/api/v1/convert/batch" \
  -F "files=@file1.jpg" \
  -F "files=@file2.mp4" \
  -F "settings={\"format\":\"webp\"}"
```

## ⚙️ Configuration

### Image Settings
- **Format**: Output image format
- **Quality**: Compression quality (1-100%)
- **Optimize**: Enable optimization
- **Progressive**: Progressive JPEG encoding
- **Resize**: Enable resizing with max dimensions

### Video Settings
- **Format**: Output video format
- **CRF**: Constant Rate Factor (0-51, lower = higher quality)
- **Preset**: Encoding preset (ultrafast to veryslow)
- **Audio Codec**: Audio encoding codec
- **Audio Bitrate**: Audio bitrate
- **Resize**: Enable resizing with max dimensions

### Presets
- **Web Friendly**: Optimized for web use
- **High Quality**: Maximum quality for archival
- **Social Media**: Optimized for social platforms
- **Mobile Friendly**: Optimized for mobile devices
- **Archive**: Lossless compression
- **Streaming**: Optimized for live streaming

## 🔧 Development

### Project Structure
```
convert-any/
├── converter/
│   ├── core/           # Core conversion engine
│   │   ├── image.py    # Image conversion
│   │   ├── video.py    # Video conversion
│   │   ├── presets.py  # Conversion presets
│   │   └── utils.py    # Utility functions
│   ├── desktop/        # Desktop application
│   │   ├── main.py     # Main window
│   │   ├── preview.py  # Preview widget
│   │   └── conversion_worker.py
│   └── web/            # Web application
│       ├── main.py     # FastAPI app
│       └── api.py      # API routes
├── web-frontend/       # React frontend
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   └── contexts/
│   └── package.json
├── requirements.txt    # Python dependencies
├── Dockerfile         # Docker configuration
├── docker-compose.yml # Docker Compose setup
└── README.md
```

### Running Tests
```bash
# Python tests
pytest tests/

# Frontend tests
cd web-frontend
npm test
```

### Code Quality
```bash
# Python formatting
black converter/
flake8 converter/

# Frontend formatting
cd web-frontend
npm run lint
npm run lint:fix
```

## 🚀 Deployment

### Production Deployment
1. **Set up a server** (Ubuntu 20.04+ recommended)
2. **Install Docker and Docker Compose**
3. **Clone the repository**
4. **Configure environment variables**
5. **Run with Docker Compose**
   ```bash
   docker-compose --profile production up -d
   ```

### Environment Variables
```bash
# Optional environment variables
PYTHONUNBUFFERED=1
LOG_LEVEL=INFO
MAX_FILE_SIZE=100MB
UPLOAD_TIMEOUT=600
```

### Nginx Configuration
The included `nginx.conf` provides:
- Reverse proxy to the FastAPI backend
- Static file serving
- Rate limiting
- Security headers
- SSL termination (configure for production)

## 📊 Performance

### Benchmarks
- **Image Conversion**: ~100 images/minute (1080p WebP)
- **Video Conversion**: ~10 minutes of video/minute (1080p MP4)
- **Memory Usage**: ~200MB base + 50MB per concurrent conversion
- **File Size Reduction**: 30-80% depending on format and quality

### Optimization Tips
- Use appropriate presets for your use case
- Enable optimization for web images
- Use CRF 18-23 for high-quality video
- Batch process multiple files for efficiency

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup
```bash
# Clone your fork
git clone https://github.com/yourusername/convert-any.git
cd convert-any

# Install dependencies
pip install -r requirements.txt
cd web-frontend && npm install && cd ..

# Run tests
pytest tests/
cd web-frontend && npm test && cd ..
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [FFmpeg](https://ffmpeg.org/) for video processing
- [Pillow](https://pillow.readthedocs.io/) for image processing
- [PyVips](https://libvips.github.io/pyvips/) for high-performance image processing
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [React](https://reactjs.org/) for the frontend framework
- [PySide6](https://pypi.org/project/PySide6/) for the desktop GUI

## 📞 Support

- **Documentation**: [Wiki](https://github.com/yourusername/convert-any/wiki)
- **Issues**: [GitHub Issues](https://github.com/yourusername/convert-any/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/convert-any/discussions)
- **Email**: support@convertany.com

## 🗺️ Roadmap

### Version 1.1
- [ ] Cloud storage integration (Google Drive, Dropbox)
- [ ] Advanced video filters and effects
- [ ] Batch processing with custom naming patterns
- [ ] Plugin system for custom formats

### Version 1.2
- [ ] Real-time collaboration features
- [ ] Advanced image editing tools
- [ ] Video trimming and merging
- [ ] Mobile app (React Native)

### Version 2.0
- [ ] AI-powered optimization
- [ ] Custom format support
- [ ] Enterprise features
- [ ] API rate limiting and authentication

---

**Convert Any** - Making file conversion simple, fast, and accessible for everyone! 🚀
