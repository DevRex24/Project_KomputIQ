from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import whisper
from werkzeug.utils import secure_filename
import json
import re
from datetime import datetime
import logging
import subprocess
import tempfile
import uuid
import signal
import gc
import google.generativeai as genai
import mimetypes
import time

# Create Flask app
app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'm4a', 'flac', 'ogg', 'mp4', 'avi', 'mov', 'mkv', 'webm'}
MAX_FILE_SIZE = 200 * 1024 * 1024  # 200MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")

# Gemini configuration
GEMINI_API_KEY = ""
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    try:
        gemini_model = genai.GenerativeModel("gemini-1.5-flash")
    except Exception:
        gemini_model = None
else:
    gemini_model = None

# Ensure upload directory exists

# Setup logging first
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set FFmpeg path for Windows compatibility
if os.name == 'nt':  # Windows
    ffmpeg_path = os.path.join(os.environ.get('LOCALAPPDATA', ''), 
                               'Microsoft', 'WinGet', 'Packages',
                               'Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe',
                               'ffmpeg-8.0-full_build', 'bin')
    if os.path.exists(ffmpeg_path):
        os.environ['PATH'] = ffmpeg_path + os.pathsep + os.environ.get('PATH', '')
        logger.info(f"FFmpeg path added: {ffmpeg_path}")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize Whisper model (lazy loading)
whisper_model = None

def get_whisper_model():
    """Get or load the Whisper model"""
    global whisper_model
    if whisper_model is None:
        try:
            logger.info("Loading Whisper model...")
            # Use tiny model for better memory efficiency
            whisper_model = whisper.load_model("tiny")
            logger.info("Whisper model loaded successfully!")
        except Exception as e:
            logger.error(f"Error loading Whisper model: {str(e)}")
            # Don't raise, just return None to indicate Whisper is unavailable
            whisper_model = None
    return whisper_model

def allowed_file(filename):
    """Check if the file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def is_video_file(filename):
    """Check if the file is a video file"""
    video_extensions = {'mp4', 'avi', 'mov', 'mkv', 'webm'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in video_extensions

def extract_audio_from_video(video_path):
    """Extract audio from video file using FFmpeg"""
    try:
        # Check if FFmpeg is available
        try:
            subprocess.run(['ffmpeg', '-version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.error("FFmpeg not found. Please install FFmpeg to process video files.")
            return None

        # Create a temporary file for the extracted audio
        temp_dir = tempfile.gettempdir()
        output_audio_path = os.path.join(temp_dir, f"audio_extract_{uuid.uuid4().hex}.wav")
        
        # Run FFmpeg command to extract audio
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-vn',  # No video
            '-acodec', 'pcm_s16le',  # Audio codec
            '-ar', '16000',  # Sample rate
            '-ac', '1',  # Mono
            output_audio_path,
            '-y'  # Overwrite output file if it exists
        ]
        
        logger.info(f"Extracting audio from video: {video_path}")
        process = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        if process.returncode != 0:
            logger.error(f"FFmpeg error: {process.stderr}")
            return None
            
        if not os.path.exists(output_audio_path):
            logger.error("Audio extraction failed - output file not created")
            return None
            
        logger.info(f"Audio extracted successfully to: {output_audio_path}")
        return output_audio_path
        
    except Exception as e:
        logger.error(f"Error extracting audio: {str(e)}")
        return None

def _guess_mime_type(file_path):
    """Best-effort MIME type for audio/video files."""
    mime_type, _ = mimetypes.guess_type(file_path)
    # Default to wav if unknown; Gemini can often infer
    return mime_type or 'audio/wav'


def _transcribe_with_gemini(file_path):
    """Try transcribing with Gemini via File API."""
    if not (gemini_model and GEMINI_API_KEY):
        return None
    try:
        logger.info("Uploading file to Gemini for transcription...")
        mime_type = _guess_mime_type(file_path)
        uploaded = genai.upload_file(path=file_path, mime_type=mime_type)

        # Some files may need brief processing time
        for _ in range(20):  # up to ~10s
            f = genai.get_file(uploaded.name)
            if getattr(f, 'state', None) == 'ACTIVE':
                break
            time.sleep(0.5)

        prompt = (
            "Transcribe this audio exactly and return plain text only. "
            "No timestamps, no speaker labels, no extra commentary."
        )
        response = gemini_model.generate_content([prompt, uploaded])
        text = (response.text or "").strip()
        if not text:
            return {'success': True, 'text': "No speech detected in the audio file.", 'segments': [], 'method': 'gemini-1.5-flash'}
        return {'success': True, 'text': text, 'segments': [], 'method': 'gemini-1.5-flash'}
    except Exception as e:
        logger.warning(f"Gemini transcription failed: {str(e)}")
        return None


def transcribe_audio(file_path):
    """Transcribe audio file using Gemini first, then local Whisper fallback."""
    try:
        # Normalize file path for cross-platform compatibility
        file_path = os.path.normpath(file_path)
        logger.info(f"Starting transcription for: {file_path}")
        
        # Validate file exists and is accessible
        if not os.path.exists(file_path):
            error_msg = f"File not found: {file_path}"
            logger.error(error_msg)
            return {'success': False, 'error': error_msg}
        
        if not os.access(file_path, os.R_OK):
            error_msg = f"File not readable: {file_path}"
            logger.error(error_msg)
            return {'success': False, 'error': error_msg}
        
        # Get file size for logging
        file_size = os.path.getsize(file_path)
        logger.info(f"File size: {file_size} bytes")
        
        # Try Gemini first regardless of file size
        gemini_result = _transcribe_with_gemini(file_path)
        if gemini_result is not None:
            return gemini_result

        # Fallback: Use local Whisper only for small files to be memory-friendly
        if file_size <= 5 * 1024 * 1024:  # 5MB
            try:
                logger.info("Attempting local Whisper transcription for small file...")
                model = get_whisper_model()
                
                if model is None:
                    return {
                        'success': False,
                        'error': "Whisper model not available. Please install required dependencies: pip install openai-whisper torch torchaudio"
                    }
                
                # Use most minimal settings possible
                result = model.transcribe(
                    file_path, 
                    language=None,
                    task="transcribe",
                    fp16=False,
                    beam_size=1,
                    best_of=1,
                    temperature=0.0
                )
                
                gc.collect()  # Force cleanup
                
                transcript_text = result.get('text', '').strip()
                if not transcript_text:
                    return {
                        'success': True,
                        'text': "No speech detected in the audio file.",
                        'segments': []
                    }
                
                logger.info(f"Local transcription completed. Text length: {len(transcript_text)} characters")
                
                return {
                    'success': True,
                    'text': transcript_text,
                    'segments': result.get('segments', []),
                    'method': 'whisper-tiny-local'
                }
                
            except Exception as local_error:
                logger.error(f"Local Whisper failed: {str(local_error)}")
                return {
                    'success': False,
                    'error': "Transcription failed. Try a smaller audio file (<=5MB) or ensure Whisper dependencies are available."
                }
        else:
            return {
                'success': False,
                'error': "File too large for local processing. Reduce file size to under 5MB."
            }
        
    except Exception as e:
        error_msg = f"Transcription error: {str(e)}"
        logger.error(error_msg)
        return {'success': False, 'error': error_msg}

def summarize_text(text):
    """Create a summary using Gemini or fallback to simple text processing"""
    try:
        if not text or len(text.strip()) < 50:
            return {
                'success': True,
                'summary': text or "Content too short to summarize.",
                'key_points': [],
                'method': 'direct'
            }
        
        # Try Gemini first if available
        if gemini_model and GEMINI_API_KEY:
            try:
                logger.info("Using Gemini for summarization...")
                prompt = (
                    "You are an expert at summarizing transcribed audio content. "
                    "Provide a concise summary and extract key points. "
                    "Respond ONLY with JSON in this format: {\n"
                    "  'summary': 'brief summary',\n"
                    "  'key_points': ['point1', 'point2', 'point3']\n"
                    "}\n\n"
                    f"Content to summarize:\n\n{text}"
                )
                response = gemini_model.generate_content(
                    prompt,
                    generation_config={
                        "temperature": 0.2,
                        "max_output_tokens": 800,
                        "response_mime_type": "application/json"
                    }
                )
                result_text = (response.text or "").strip()
                result = json.loads(result_text or "{}")
                logger.info("Gemini summarization completed successfully")
                return {
                    'success': True,
                    'summary': result.get('summary', text[:200] + '...'),
                    'key_points': result.get('key_points', []),
                    'method': 'gemini'
                }
            except Exception as gemini_error:
                logger.warning(f"Gemini summarization failed: {str(gemini_error)}, falling back to simple method")
        
        # Fallback to simple text processing
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        if len(sentences) == 0:
            return {
                'success': True,
                'summary': "No clear sentences found for summarization.",
                'key_points': [],
                'method': 'fallback'
            }
        
        # Create summary by taking key sentences
        if len(sentences) <= 3:
            summary = '. '.join(sentences) + '.'
            key_points = sentences
        else:
            # Take first 2 and last 1 sentences for summary
            summary_sentences = sentences[:2] + sentences[-1:]
            summary = '. '.join(summary_sentences) + '.'
            key_points = sentences[:5]  # First 5 sentences as key points
        
        logger.info(f"Summary generated. Original: {len(sentences)} sentences, Summary: {len(summary)} chars")
        
        return {
            'success': True,
            'summary': summary,
            'key_points': key_points,
            'method': 'extractive'
        }
        
    except Exception as e:
        error_msg = f"Summarization error: {str(e)}"
        logger.error(error_msg)
        return {
            'success': False,
            'error': error_msg,
            'summary': 'Error generating summary.',
            'key_points': [],
            'method': 'error'
        }

def extract_action_items(text):
    """Extract action items using Gemini or fallback to pattern matching"""
    try:
        if not text:
            return {'success': True, 'action_items': []}
        
        # Try Gemini first if available
        if gemini_model and GEMINI_API_KEY:
            try:
                logger.info("Using Gemini for action item extraction...")
                prompt = (
                    "You are an expert at extracting action items from transcribed meeting or audio content. "
                    "Identify concrete tasks, follow-ups, deadlines, and commitments. "
                    "Respond ONLY with JSON in this exact format: {\n"
                    "  'action_items': [\n"
                    "    {'item': 'description', 'priority': 'high|medium|low', 'assigned_to': 'person or unassigned', 'due_date': 'YYYY-MM-DD or null'}\n"
                    "  ]\n"
                    "}\n\n"
                    f"Content:\n\n{text}"
                )
                response = gemini_model.generate_content(
                    prompt,
                    generation_config={
                        "temperature": 0.2,
                        "max_output_tokens": 800,
                        "response_mime_type": "application/json"
                    }
                )
                result_text = (response.text or "").strip()
                result = json.loads(result_text or "{}")
                action_items = result.get('action_items', [])
                
                # Ensure proper format and limit to 10 items
                formatted_items = []
                for item in action_items[:10]:
                    formatted_items.append({
                        'item': item.get('item', ''),
                        'priority': item.get('priority', 'medium'),
                        'assigned_to': item.get('assigned_to', 'unassigned'),
                        'due_date': item.get('due_date')
                    })
                
                logger.info(f"Gemini extracted {len(formatted_items)} action items")
                return {
                    'success': True,
                    'action_items': formatted_items
                }
            except Exception as gemini_error:
                logger.warning(f"Gemini action item extraction failed: {str(gemini_error)}, falling back to pattern matching")
        
        # Fallback to pattern matching
        text_lower = text.lower()
        action_items = []
        
        # Define patterns for action items
        action_patterns = [
            (r'(?:need to|needs to|have to|must|should|will|gonna|going to)\s+([^.!?\n]+)', 'medium'),
            (r'(?:action item|action|todo|task):\s*([^.!?\n]+)', 'high'),
            (r'(?:follow up|followup|follow-up)\s+(?:with|on)?\s*([^.!?\n]+)', 'medium'),
            (r'(?:next step|next steps|next)\s*:?\s*([^.!?\n]+)', 'high'),
            (r'(?:remember to|don\'t forget to|make sure to)\s+([^.!?\n]+)', 'high'),
            (r'(?:assign|assigned|delegate)\s+([^.!?\n]+)', 'medium'),
            (r'(?:deadline|due|by)\s+([^.!?\n]*(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|tomorrow|next week|next month)[^.!?\n]*)', 'high'),
            (r'(?:schedule|set up|arrange)\s+([^.!?\n]+)', 'medium'),
            (r'(?:call|email|contact|reach out)\s+([^.!?\n]+)', 'medium'),
        ]
        
        for pattern, default_priority in action_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                cleaned_match = match.strip()
                if len(cleaned_match) > 10 and not cleaned_match.startswith(('the ', 'a ', 'an ')):
                    # Clean up the action item
                    cleaned_match = re.sub(r'\s+', ' ', cleaned_match)
                    cleaned_match = cleaned_match.capitalize()
                    
                    # Determine priority based on keywords
                    priority = default_priority
                    if any(word in cleaned_match.lower() for word in ['urgent', 'asap', 'immediately', 'critical']):
                        priority = 'high'
                    elif any(word in cleaned_match.lower() for word in ['later', 'eventually', 'sometime']):
                        priority = 'low'
                    
                    action_items.append({
                        'item': cleaned_match,
                        'priority': priority,
                        'assigned_to': 'unassigned',
                        'due_date': None
                    })
        
        # Remove duplicates
        unique_items = []
        seen_items = set()
        for item in action_items:
            item_key = item['item'].lower()
            if item_key not in seen_items:
                unique_items.append(item)
                seen_items.add(item_key)
        
        # Limit to 10 items and sort by priority
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        unique_items.sort(key=lambda x: priority_order.get(x['priority'], 1))
        unique_items = unique_items[:10]
        
        logger.info(f"Pattern matching extracted {len(unique_items)} action items")
        
        return {
            'success': True,
            'action_items': unique_items
        }
        
    except Exception as e:
        error_msg = f"Action item extraction error: {str(e)}"
        logger.error(error_msg)
        return {
            'success': False,
            'error': error_msg,
            'action_items': []
        }

# Routes
@app.route('/')
def index():
    """Serve the main page"""
    try:
        return send_from_directory('.', 'index.html')
    except Exception as e:
        logger.error(f"Error serving index.html: {str(e)}")
        return jsonify({'error': 'Frontend not found. Please ensure index.html exists.'}), 404

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    try:
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({
                'error': f'File type not supported. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Secure filename
        if not file.filename:
            return jsonify({'error': 'Invalid filename'}), 400
        filename = secure_filename(file.filename)
        if not filename:
            return jsonify({'error': 'Invalid filename'}), 400
        
        # Add timestamp to avoid conflicts
        name, ext = os.path.splitext(filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{name}_{timestamp}{ext}"
        
        # Save file
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Get file info
        file_size = os.path.getsize(file_path)
        
        logger.info(f"File uploaded successfully: {filename} ({file_size} bytes)")
        
        return jsonify({
            'success': True,
            'filename': filename,
            'size': file_size,
            'message': 'File uploaded successfully'
        })
        
    except Exception as e:
        error_msg = f"Upload error: {str(e)}"
        logger.error(error_msg)
        return jsonify({'error': error_msg}), 500

@app.route('/api/process/<filename>', methods=['GET'])
def process_file(filename):
    """Process uploaded file and return transcription, summary, and action items"""
    try:
        # Validate filename
        filename = secure_filename(filename)
        if not filename:
            return jsonify({'error': 'Invalid filename'}), 400
        
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Check if file exists
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        logger.info(f"Processing file: {filename}")
        
        # Determine processing path based on file type
        audio_path = file_path
        temp_audio_path = None
        
        # Extract audio from video if needed
        if is_video_file(filename):
            logger.info("Video file detected, extracting audio...")
            temp_audio_path = extract_audio_from_video(file_path)
            if temp_audio_path is None:
                return jsonify({
                    'error': 'Failed to extract audio from video. Please ensure FFmpeg is installed.'
                }), 500
            audio_path = temp_audio_path
        
        try:
            # Transcribe audio
            logger.info("Starting transcription...")
            transcription_result = transcribe_audio(audio_path)
            
            if not transcription_result['success']:
                return jsonify({
                    'error': f"Transcription failed: {transcription_result['error']}"
                }), 500
            
            transcript_text = transcription_result['text']
            
            # Generate summary
            logger.info("Generating summary...")
            summary_result = summarize_text(transcript_text)
            
            # Extract action items
            logger.info("Extracting action items...")
            action_items_result = extract_action_items(transcript_text)
            
            # Prepare response
            response_data = {
                'success': True,
                'filename': filename,
                'transcription': {
                    'text': transcript_text,
                    'segments': transcription_result.get('segments', []),
                    'length': len(transcript_text)
                },
                'summary': summary_result,
                'action_items': action_items_result,
                'processing_info': {
                    'file_type': 'video' if is_video_file(filename) else 'audio',
                    'processed_at': datetime.now().isoformat(),
                    'model_used': 'whisper-base'
                }
            }
            
            logger.info(f"Processing completed successfully for: {filename}")
            return jsonify(response_data)
            
        finally:
            # Clean up temporary audio file if created
            if temp_audio_path and os.path.exists(temp_audio_path):
                try:
                    os.remove(temp_audio_path)
                    logger.info(f"Cleaned up temporary file: {temp_audio_path}")
                except Exception as cleanup_error:
                    logger.warning(f"Failed to cleanup temp file: {cleanup_error}")
        
    except Exception as e:
        error_msg = f"Processing error: {str(e)}"
        logger.error(error_msg)
        return jsonify({'error': error_msg}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Check if upload directory exists and is writable
        upload_dir_status = os.path.exists(app.config['UPLOAD_FOLDER']) and os.access(app.config['UPLOAD_FOLDER'], os.W_OK)
        
        # Check FFmpeg availability
        ffmpeg_available = True
        try:
            subprocess.run(['ffmpeg', '-version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            ffmpeg_available = False
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'services': {
                'upload_directory': 'ok' if upload_dir_status else 'error',
                'ffmpeg': 'available' if ffmpeg_available else 'not_found',
                'whisper_model': 'not_loaded' if whisper_model is None else 'loaded'
            },
            'supported_formats': {
                'audio': ['wav', 'mp3', 'm4a', 'flac', 'ogg'],
                'video': ['mp4', 'avi', 'mov', 'mkv', 'webm']
            },
            'limits': {
                'max_file_size_mb': MAX_FILE_SIZE // (1024 * 1024)
            }
        })
        
    except Exception as e:
        error_msg = f"Health check error: {str(e)}"
        logger.error(error_msg)
        return jsonify({'status': 'unhealthy', 'error': error_msg}), 500

@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory('static', filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
