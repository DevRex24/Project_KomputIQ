# AI Audio Analyzer

A powerful web application that uses AI to transcribe, summarize, and extract action items from audio and video files. Built with Flask, Whisper, and Gemini AI.

## 🚀 Features

### Core Functionality
- **Audio/Video Transcription**: Convert speech to text using OpenAI Whisper and Google Gemini AI
- **Intelligent Summarization**: Generate concise summaries of transcribed content
- **Action Item Extraction**: Automatically identify tasks, deadlines, and follow-ups
- **Multi-format Support**: Process audio (WAV, MP3, M4A, FLAC, OGG) and video (MP4, AVI, MOV, MKV, WEBM) files
- **Video Processing**: Extract audio from video files using FFmpeg

### Technical Features
- **Dual AI Processing**: Uses Gemini AI for high-quality transcription and falls back to local Whisper for smaller files
- **Memory Efficient**: Optimized for processing large files with smart memory management
- **Cross-platform**: Works on Windows, macOS, and Linux
- **Modern UI**: Responsive web interface with Bootstrap and dark theme
- **Real-time Processing**: Progress indicators and status updates

## 📋 Prerequisites

- **Python 3.11+**
- **FFmpeg** (for video processing)
- **Google Gemini API Key** (optional, for enhanced transcription)

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd AI-AUDIO-ANALYZER1/AppCreator
```

### 2. Install Dependencies
```bash
# Using pip
pip install -r requirements.txt

# Or using uv (recommended)
uv sync
```

### 3. Install FFmpeg

#### Windows (using winget)
```bash
winget install Gyan.FFmpeg
```

#### macOS (using Homebrew)
```bash
brew install ffmpeg
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install ffmpeg
```

### 4. Configure Gemini API (Optional)
For enhanced transcription quality, add your Gemini API key to `app.py`:
```python
GEMINI_API_KEY = "your-api-key-here"
```



## 📖 Usage Guide

### 1. Upload Files
- Navigate to the web interface
- Click "Choose File" to select an audio or video file
- Supported formats: WAV, MP3, M4A, FLAC, OGG, MP4, AVI, MOV, MKV, WEBM
- Maximum file size: 200MB

### 2. Process Content
- Click "Upload File" to upload your file
- Click "Process File" to start AI analysis
- Monitor progress with the real-time progress bar

### 3. View Results
The application provides three main outputs:

#### Transcription
- Full text transcript of the audio/video
- Timestamped segments (when available)
- Processing method used (Gemini or Whisper)

#### Summary
- Concise summary of the content
- Key points extracted from the text
- Generated using AI or extractive methods

#### Action Items
- Identified tasks and follow-ups
- Priority levels (High, Medium, Low)
- Assigned responsibilities and due dates


## 🔧 Configuration

### Environment Variables
- `SESSION_SECRET`: Flask session secret (defaults to development key)
- `GEMINI_API_KEY`: Google Gemini API key for enhanced transcription

### File Limits
- Maximum file size: 200MB
- Local processing limit: 5MB (for Whisper fallback)
- Supported formats: Audio (WAV, MP3, M4A, FLAC, OGG), Video (MP4, AVI, MOV, MKV, WEBM)

## 🧠 AI Models Used

### Transcription
- **Primary**: Google Gemini 1.5 Flash (when API key provided)
- **Fallback**: OpenAI Whisper Tiny (local processing)
- **Video Processing**: FFmpeg for audio extraction

### Analysis
- **Summarization**: Gemini AI with extractive fallback
- **Action Item Extraction**: Pattern matching with AI enhancement

## 🔍 API Endpoints

- `GET /` - Main web interface
- `POST /api/upload` - File upload endpoint
- `GET /api/process/<filename>` - Process uploaded file
- `GET /api/health` - Health check endpoint
- `GET /static/<path>` - Static file serving

## 🛡️ Security Features

- Secure filename handling
- File type validation
- Size limits enforcement
- CORS configuration
- Input sanitization

```

#### Memory Issues
- Reduce file size to under 5MB for local processing
- Ensure sufficient RAM for Whisper model loading
- Use Gemini API for larger files

#### Transcription Failures
- Check audio quality and clarity
- Ensure file format is supported
- Verify Gemini API key if using cloud processing

### Debug Mode
Enable debug logging by setting the logging level in `app.py`:
```python
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for Whisper speech recognition
- Google for Gemini AI capabilities
- FFmpeg for video processing
- Flask for the web framework
- Bootstrap for the UI components

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Open an issue on GitHub

---

**Note**: This application requires an internet connection for Gemini AI features. Local processing is available for smaller files without internet access.
