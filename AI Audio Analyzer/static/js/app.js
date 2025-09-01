class AudioSummaryApp {
    constructor() {
        this.uploadedFileName = null;
        this.currentResults = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.checkHealth();
    }

    bindEvents() {
        const uploadForm = document.getElementById('uploadForm');
        const processBtn = document.getElementById('processBtn');
        const downloadBtn = document.getElementById('downloadBtn');
        const fileInput = document.getElementById('fileInput');

        uploadForm.addEventListener('submit', (e) => this.handleUpload(e));
        processBtn.addEventListener('click', () => this.handleProcess());
        downloadBtn.addEventListener('click', () => this.downloadResults());
        
        fileInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (file) {
                this.validateFile(file);
            }
        });
    }

    validateFile(file) {
        const maxSize = 200 * 1024 * 1024; // 200MB
        const allowedTypes = [
            'audio/wav', 'audio/mpeg', 'audio/mp4', 'audio/flac', 'audio/ogg',
            'video/mp4', 'video/avi', 'video/quicktime', 'video/x-msvideo', 'video/webm'
        ];
        
        const allowedExtensions = ['wav', 'mp3', 'm4a', 'flac', 'ogg', 'mp4', 'avi', 'mov', 'mkv', 'webm'];
        const fileExtension = file.name.split('.').pop().toLowerCase();

        if (file.size > maxSize) {
            this.showAlert('File size exceeds 200MB limit. Please choose a smaller file.', 'warning');
            return false;
        }

        if (!allowedExtensions.includes(fileExtension)) {
            this.showAlert('File type not supported. Please choose an audio or video file.', 'warning');
            return false;
        }

        return true;
    }

    async handleUpload(e) {
        e.preventDefault();
        
        const fileInput = document.getElementById('fileInput');
        const file = fileInput.files[0];
        
        if (!file) {
            this.showAlert('Please select a file to upload.', 'warning');
            return;
        }

        if (!this.validateFile(file)) {
            return;
        }

        const uploadBtn = document.getElementById('uploadBtn');
        const processBtn = document.getElementById('processBtn');
        
        // Show progress
        this.showProgress('Uploading file...', 10);
        uploadBtn.disabled = true;

        try {
            const formData = new FormData();
            formData.append('file', file);

            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok && result.success) {
                this.uploadedFileName = result.filename;
                this.showAlert(`File uploaded successfully: ${result.filename}`, 'success');
                this.showFileInfo(result);
                processBtn.disabled = false;
                this.hideProgress();
            } else {
                throw new Error(result.error || 'Upload failed');
            }
        } catch (error) {
            console.error('Upload error:', error);
            this.showAlert(`Upload failed: ${error.message}`, 'danger');
            this.hideProgress();
        } finally {
            uploadBtn.disabled = false;
        }
    }

    async handleProcess() {
        if (!this.uploadedFileName) {
            this.showAlert('No file to process. Please upload a file first.', 'warning');
            return;
        }

        const processBtn = document.getElementById('processBtn');
        processBtn.disabled = true;
        
        // Show processing progress
        this.showProgress('Processing file...', 20);
        
        try {
            // Update progress during processing
            setTimeout(() => this.updateProgress('Extracting audio...', 40), 1000);
            setTimeout(() => this.updateProgress('Transcribing with AI...', 60), 3000);
            setTimeout(() => this.updateProgress('Generating summary...', 80), 8000);
            setTimeout(() => this.updateProgress('Extracting action items...', 90), 10000);

            const response = await fetch(`/api/process/${this.uploadedFileName}`);
            const result = await response.json();

            if (response.ok && result.success) {
                this.currentResults = result;
                this.displayResults(result);
                this.showAlert('File processed successfully!', 'success');
                this.updateProgress('Complete!', 100);
                setTimeout(() => this.hideProgress(), 2000);
            } else {
                throw new Error(result.error || 'Processing failed');
            }
        } catch (error) {
            console.error('Processing error:', error);
            this.showAlert(`Processing failed: ${error.message}`, 'danger');
            this.hideProgress();
        } finally {
            processBtn.disabled = false;
        }
    }

    displayResults(result) {
        const resultsSection = document.getElementById('results');
        const resultsContent = document.getElementById('resultsContent');
        
        const transcription = result.transcription;
        const summary = result.summary;
        const actionItems = result.action_items;

        let html = '';

        // Transcription Section
        html += `
            <div class="mb-4">
                <h4 class="text-info mb-3">
                    <i class="fas fa-file-alt me-2"></i>Transcription
                </h4>
                <div class="card bg-dark">
                    <div class="card-body">
                        <div class="mb-2">
                            <small class="text-muted">
                                <i class="fas fa-clock me-1"></i>Length: ${transcription.length} characters
                            </small>
                        </div>
                        <div class="transcript-text" style="max-height: 300px; overflow-y: auto;">
                            ${this.formatTranscript(transcription.text)}
                        </div>
                    </div>
                </div>
            </div>
        `;

        // Summary Section
        if (summary.success) {
            html += `
                <div class="mb-4">
                    <h4 class="text-warning mb-3">
                        <i class="fas fa-compress-alt me-2"></i>Summary
                    </h4>
                    <div class="card bg-dark">
                        <div class="card-body">
                            <p class="lead">${summary.summary}</p>
                            ${summary.key_points && summary.key_points.length > 0 ? `
                                <h6 class="mt-3 text-muted">Key Points:</h6>
                                <ul class="list-unstyled">
                                    ${summary.key_points.map(point => `
                                        <li class="mb-1">
                                            <i class="fas fa-chevron-right text-info me-2"></i>${point}
                                        </li>
                                    `).join('')}
                                </ul>
                            ` : ''}
                            <small class="text-muted">Method: ${summary.method}</small>
                        </div>
                    </div>
                </div>
            `;
        }

        // Action Items Section
        if (actionItems.success && actionItems.action_items.length > 0) {
            html += `
                <div class="mb-4">
                    <h4 class="text-success mb-3">
                        <i class="fas fa-tasks me-2"></i>Action Items (${actionItems.action_items.length})
                    </h4>
                    <div class="row">
                        ${actionItems.action_items.map((item, index) => `
                            <div class="col-md-6 mb-3">
                                <div class="card bg-dark h-100">
                                    <div class="card-body">
                                        <div class="d-flex justify-content-between align-items-start mb-2">
                                            <span class="badge bg-${this.getPriorityColor(item.priority)} mb-2">
                                                ${item.priority.toUpperCase()}
                                            </span>
                                            <small class="text-muted">#${index + 1}</small>
                                        </div>
                                        <p class="card-text">${item.item}</p>
                                        <div class="mt-2">
                                            <small class="text-muted">
                                                <i class="fas fa-user me-1"></i>${item.assigned_to}
                                            </small>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        } else {
            html += `
                <div class="mb-4">
                    <h4 class="text-success mb-3">
                        <i class="fas fa-tasks me-2"></i>Action Items
                    </h4>
                    <div class="alert alert-info">
                        <i class="fas fa-info-circle me-2"></i>No action items detected in the transcription.
                    </div>
                </div>
            `;
        }

        // Processing Info
        html += `
            <div class="mt-4">
                <h6 class="text-muted">Processing Information</h6>
                <div class="row">
                    <div class="col-md-4">
                        <small class="text-muted">
                            <i class="fas fa-file me-1"></i>File Type: ${result.processing_info.file_type}
                        </small>
                    </div>
                    <div class="col-md-4">
                        <small class="text-muted">
                            <i class="fas fa-robot me-1"></i>Model: ${result.processing_info.model_used}
                        </small>
                    </div>
                    <div class="col-md-4">
                        <small class="text-muted">
                            <i class="fas fa-clock me-1"></i>Processed: ${new Date(result.processing_info.processed_at).toLocaleString()}
                        </small>
                    </div>
                </div>
            </div>
        `;

        resultsContent.innerHTML = html;
        resultsSection.style.display = 'block';
        
        // Smooth scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }

    formatTranscript(text) {
        // Add some basic formatting to the transcript
        return text
            .split('. ')
            .map(sentence => sentence.trim())
            .filter(sentence => sentence.length > 0)
            .map(sentence => `<p class="mb-2">${sentence}${sentence.endsWith('.') ? '' : '.'}</p>`)
            .join('');
    }

    getPriorityColor(priority) {
        switch (priority.toLowerCase()) {
            case 'high': return 'danger';
            case 'medium': return 'warning';
            case 'low': return 'info';
            default: return 'secondary';
        }
    }

    showFileInfo(fileInfo) {
        const fileInfoSection = document.getElementById('fileInfo');
        const fileDetails = document.getElementById('fileDetails');
        
        const fileSizeMB = (fileInfo.size / (1024 * 1024)).toFixed(2);
        
        fileDetails.innerHTML = `
            <div class="row">
                <div class="col-md-4">
                    <strong>Filename:</strong><br>
                    <span class="text-info">${fileInfo.filename}</span>
                </div>
                <div class="col-md-4">
                    <strong>Size:</strong><br>
                    <span class="text-success">${fileSizeMB} MB</span>
                </div>
                <div class="col-md-4">
                    <strong>Status:</strong><br>
                    <span class="badge bg-success">Ready for Processing</span>
                </div>
            </div>
        `;
        
        fileInfoSection.style.display = 'block';
    }

    showProgress(text, percentage) {
        const progressContainer = document.getElementById('progressContainer');
        const progressBar = document.getElementById('progressBar');
        const progressText = document.getElementById('progressText');
        
        progressContainer.style.display = 'block';
        progressBar.style.width = percentage + '%';
        progressText.textContent = text;
    }

    updateProgress(text, percentage) {
        const progressBar = document.getElementById('progressBar');
        const progressText = document.getElementById('progressText');
        
        progressBar.style.width = percentage + '%';
        progressText.textContent = text;
    }

    hideProgress() {
        const progressContainer = document.getElementById('progressContainer');
        progressContainer.style.display = 'none';
    }

    showAlert(message, type) {
        const alertContainer = document.getElementById('alertContainer');
        const alertId = 'alert-' + Date.now();
        
        const alertHTML = `
            <div class="alert alert-${type} alert-dismissible fade show" id="${alertId}" role="alert">
                <i class="fas fa-${this.getAlertIcon(type)} me-2"></i>
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        alertContainer.insertAdjacentHTML('beforeend', alertHTML);
        
        // Auto-remove success alerts after 5 seconds
        if (type === 'success') {
            setTimeout(() => {
                const alert = document.getElementById(alertId);
                if (alert) {
                    alert.remove();
                }
            }, 5000);
        }
    }

    getAlertIcon(type) {
        switch (type) {
            case 'success': return 'check-circle';
            case 'danger': return 'exclamation-triangle';
            case 'warning': return 'exclamation-circle';
            case 'info': return 'info-circle';
            default: return 'info-circle';
        }
    }

    async checkHealth() {
        try {
            const response = await fetch('/api/health');
            const health = await response.json();
            
            if (!response.ok || health.status !== 'healthy') {
                this.showAlert('System health check failed. Some features may not work properly.', 'warning');
            }
            
            // Show warnings for missing services
            if (health.services && health.services.ffmpeg === 'not_found') {
                this.showAlert('FFmpeg not detected. Video file processing will not be available.', 'info');
            }
            
        } catch (error) {
            console.error('Health check error:', error);
            this.showAlert('Unable to check system health. Some features may not work properly.', 'warning');
        }
    }

    downloadResults() {
        if (!this.currentResults) {
            this.showAlert('No results to download.', 'warning');
            return;
        }

        const data = {
            filename: this.currentResults.filename,
            processed_at: this.currentResults.processing_info.processed_at,
            transcription: this.currentResults.transcription.text,
            summary: this.currentResults.summary.summary,
            key_points: this.currentResults.summary.key_points,
            action_items: this.currentResults.action_items.action_items
        };

        const jsonString = JSON.stringify(data, null, 2);
        const blob = new Blob([jsonString], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        
        const a = document.createElement('a');
        a.href = url;
        a.download = `analysis-results-${this.currentResults.filename}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        this.showAlert('Results downloaded successfully!', 'success');
    }
}

// Initialize the app when the DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    new AudioSummaryApp();
});
