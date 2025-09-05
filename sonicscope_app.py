#!/usr/bin/env python3
"""
SonicScope Audio Analysis System
A futuristic multi-page audio analysis platform for businesses
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import os
import json
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
import threading
from auth import SonicScopeAuth, login_required, get_current_user

from professional_analyzer import ProfessionalAnalyzer

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'sonicscope_secret_key_2025')

# Initialize authentication and professional analyzer
auth = SonicScopeAuth(app)
professional_analyzer = ProfessionalAnalyzer()

# Configuration
UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'results'

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

# Global storage for analysis results and action items
analysis_results = {}
analysis_status = {}

class SonicScopeAnalyzer:
    """Core audio analysis engine"""
    
    def __init__(self):
        self.supported_formats = ['mp3', 'wav', 'mp4', 'm4a', 'flac', 'ogg', 'webm']
    
    def analyze_audio(self, file_path, analysis_id):
        """Enhanced audio analysis with professional features"""
        # Simulate audio processing - replace with real transcription
        segments = [
            {'speaker': 'Speaker 1', 'text': 'We need to decide on the project timeline. I think we should commit to delivering by next Friday.', 'start_time': 0, 'end_time': 5},
            {'speaker': 'Speaker 2', 'text': 'That sounds urgent and might be risky. Are we confident we can meet that deadline?', 'start_time': 5, 'end_time': 10},
            {'speaker': 'Speaker 1', 'text': 'I am confident we can do it. Let\'s agree to move forward with this plan.', 'start_time': 10, 'end_time': 15},
            {'speaker': 'Speaker 3', 'text': 'Great idea! I love this approach. I will handle the documentation by Thursday.', 'start_time': 15, 'end_time': 20}
        ]
        
        # Professional analysis
        emotions = professional_analyzer.analyze_emotions(segments)
        meeting_quality = professional_analyzer.calculate_meeting_quality(segments, emotions)
        decisions = professional_analyzer.track_decisions(segments)
        commitments = professional_analyzer.detect_commitments(segments)
        risks = professional_analyzer.assess_risks(segments)
        speaker_performance = professional_analyzer.calculate_speaker_performance(segments, emotions)
        
        # Compile comprehensive results
        analysis_data = {
            'analysis_id': analysis_id,
            'transcript': ' '.join([seg['text'] for seg in segments]),
            'segments': segments,
            'speakers': list(set(seg['speaker'] for seg in segments)),
            'emotions': emotions,
            'meeting_quality': meeting_quality,
            'decisions': decisions,
            'commitments': commitments,
            'risks': risks,
            'speaker_performance': speaker_performance,
            'action_items': [
                {'item': 'Deliver project by next Friday', 'speaker': 'Speaker 1', 'priority': 'High', 'deadline': 'Friday'},
                {'item': 'Handle documentation', 'speaker': 'Speaker 3', 'priority': 'Medium', 'deadline': 'Thursday'}
            ],
            'duration': 20,
            'timestamp': datetime.now().isoformat()
        }
        
        # Generate executive summary
        analysis_data['executive_summary'] = professional_analyzer.generate_executive_summary(analysis_data)
        
        return analysis_data

analyzer = SonicScopeAnalyzer()

# Authentication routes
@app.route('/demo-login', methods=['POST'])
def demo_login():
    """Demo login without OAuth2"""
    name = request.form.get('demo_name', '').strip()
    email = request.form.get('demo_email', '').strip()
    
    if not name:
        return redirect(url_for('login', error='Name is required'))
    
    # Create demo user
    user_id = f"demo_{name.lower().replace(' ', '_')}"
    user_data = {
        'id': user_id,
        'name': name,
        'email': email or f"{name.lower().replace(' ', '.')}@demo.com",
        'picture': None,
        'provider': 'demo',
        'created_at': datetime.now().isoformat(),
        'last_login': datetime.now().isoformat(),
        'settings': {
            'theme': 'light',
            'color_scheme': 'gray',
            'notifications': True,
            'auto_enhancement': True
        },
        'audio_files': [],
        'action_items': []
    }
    
    # Check if demo user exists
    existing_user = auth.get_user(user_id)
    if existing_user:
        existing_user['last_login'] = datetime.now().isoformat()
        existing_user['name'] = name
        existing_user['email'] = user_data['email']
        user_data = existing_user
    
    auth.save_user(user_data)
    
    session['user_id'] = user_data['id']
    session['user_name'] = user_data['name']
    session['user_email'] = user_data['email']
    
    return redirect(url_for('dashboard'))

@app.route('/login')
def login():
    """Login page"""
    return render_template('login.html')

@app.route('/auth/<provider>')
def oauth_login(provider):
    """Initiate OAuth login"""
    auth_url = auth.get_auth_url(provider)
    if not auth_url:
        return jsonify({'error': 'Invalid provider'}), 400
    return redirect(auth_url)

@app.route('/auth/callback/<provider>')
def oauth_callback(provider):
    """Handle OAuth callback"""
    code = request.args.get('code')
    state = request.args.get('state')
    
    if not code:
        return redirect(url_for('login', error='Authorization denied'))
    
    user_data, error = auth.handle_callback(provider, code, state)
    
    if error:
        return redirect(url_for('login', error=error))
    
    session['user_id'] = user_data['id']
    session['user_name'] = user_data['name']
    session['user_email'] = user_data['email']
    
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('login'))

# Main application routes
@app.route('/')
@login_required
def dashboard():
    """Main dashboard"""
    user = get_current_user()
    return render_template('dashboard.html', user=user)

@app.route('/soundlab')
@login_required
def soundlab():
    """Sound Lab - Audio file analysis"""
    user = get_current_user()
    return render_template('soundlab.html', user=user)

@app.route('/livestudio')
@login_required
def livestudio():
    """Live Studio - Real-time audio analysis"""
    user = get_current_user()
    return render_template('livestudio.html', user=user)

@app.route('/actionitems')
@login_required
def actionitems():
    """Action Items management"""
    user = get_current_user()
    user_action_items = user.get('action_items', []) if user else []
    return render_template('actionitems.html', action_items=user_action_items, user=user)

@app.route('/settings')
@login_required
def settings():
    """User settings and preferences"""
    user = get_current_user()
    user_settings = user.get('settings', {}) if user else {}
    return render_template('settings.html', settings=user_settings, user=user)

@app.route('/upload', methods=['POST'])
@login_required
def upload_audio():
    """Handle audio file uploads"""
    if 'audio_file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['audio_file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        user = get_current_user()
        filename = secure_filename(file.filename)
        analysis_id = str(uuid.uuid4())
        
        # Create user-specific directory
        user_upload_dir = os.path.join(UPLOAD_FOLDER, user['id'])
        os.makedirs(user_upload_dir, exist_ok=True)
        
        file_path = os.path.join(user_upload_dir, f"{analysis_id}_{filename}")
        file.save(file_path)
        
        # Save file info to user data
        file_info = {
            'analysis_id': analysis_id,
            'filename': filename,
            'upload_date': datetime.now().isoformat(),
            'file_path': file_path
        }
        
        user['audio_files'].append(file_info)
        auth.save_user(user)
        
        # Start analysis in background
        analysis_status[analysis_id] = {'status': 'processing', 'progress': 0}
        thread = threading.Thread(target=process_audio_analysis, args=(file_path, analysis_id, user['id']))
        thread.start()
        
        return jsonify({'analysis_id': analysis_id, 'status': 'processing'})
    
    return jsonify({'error': 'Invalid file format'}), 400

@app.route('/results/<analysis_id>')
@login_required
def view_results(analysis_id):
    """View professional analysis results"""
    if analysis_id in analysis_results:
        user = get_current_user()
        return render_template('professional_results.html', 
                             results=analysis_results[analysis_id], 
                             user=user)
    else:
        return redirect(url_for('soundlab', error='Analysis not found'))

@app.route('/api/analysis/<analysis_id>')
@login_required
def get_analysis_status(analysis_id):
    """Get analysis status and results"""
    if analysis_id in analysis_results:
        return jsonify(analysis_results[analysis_id])
    elif analysis_id in analysis_status:
        return jsonify(analysis_status[analysis_id])
    else:
        return jsonify({'error': 'Analysis not found'}), 404

@app.route('/api/settings', methods=['POST'])
@login_required
def update_settings():
    """Update user settings"""
    user = get_current_user()
    settings = request.json
    
    user['settings'].update(settings)
    auth.save_user(user)
    
    return jsonify({'success': True})

def process_audio_analysis(file_path, analysis_id, user_id):
    """Process audio analysis in background"""
    try:
        analysis_status[analysis_id] = {'status': 'processing', 'progress': 50}
        result = analyzer.analyze_audio(file_path, analysis_id)
        
        # Store results
        analysis_results[analysis_id] = result
        analysis_status[analysis_id] = {'status': 'completed', 'progress': 100}
        
        # Add action items to user data
        user = auth.get_user(user_id)
        if user:
            for item in result.get('action_items', []):
                item['analysis_id'] = analysis_id
                item['created_at'] = datetime.now().isoformat()
                user['action_items'].append(item)
            auth.save_user(user)
            
    except Exception as e:
        analysis_status[analysis_id] = {'status': 'error', 'error': str(e)}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in analyzer.supported_formats

if __name__ == '__main__':
    print("🚀 Starting SonicScope Audio Analysis System...")
    print("🌐 Access at: http://localhost:3000")
    print("🔐 OAuth2 Authentication: Google, Microsoft")
    print("🎵 Features: Sound Lab | Live Studio | Action Items | Settings")
    app.run(host='0.0.0.0', port=3000, debug=True)
