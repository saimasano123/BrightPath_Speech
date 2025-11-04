"""
BrightPath Speech - Flask API
Main application with REST API endpoints for speech therapy platform
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from models_old import db, Student, SLP, IEPGoal, Session, Practice
from voice_analyzer import VoiceAnalyzer
from audio_recorder import AudioRecorder
import datetime
import os
from pathlib import Path
from werkzeug.utils import secure_filename
import json

# Initialize Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database/brightpath.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize extensions
db.init_app(app)
CORS(app)  # Enable CORS for frontend access

# Create upload folder
Path(app.config['UPLOAD_FOLDER']).mkdir(parents=True, exist_ok=True)

# Initialize voice analyzer (load once at startup)
print("Initializing Voice Analyzer...")
analyzer = VoiceAnalyzer()
print("✓ Voice Analyzer ready!")

# Initialize audio recorder
recorder = AudioRecorder()


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ['wav', 'mp3', 'ogg']


# ============================================================================
# AUTHENTICATION & USER ROUTES
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'BrightPath Speech API is running',
        'timestamp': datetime.datetime.now().isoformat()
    })


@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all students"""
    students = Student.query.all()
    return jsonify({
        'students': [{
            'student_id': s.student_id,
            'username': s.username,
            'first_name': s.first_name,
            'last_name': s.last_name,
            'grade_level': s.grade_level,
            'date_of_birth': s.date_of_birth.isoformat() if s.date_of_birth else None,
            'created_at': s.created_at.isoformat() if s.created_at else None
        } for s in students]
    })


@app.route('/api/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """Get student by ID"""
    student = Student.query.get_or_404(student_id)
    
    # Get IEP goals
    iep_goals = IEPGoal.query.filter_by(student_id=student_id).all()
    
    # Get recent sessions
    recent_sessions = Session.query.filter_by(
        student_id=student_id
    ).order_by(Session.session_date.desc()).limit(10).all()
    
    return jsonify({
        'student': {
            'student_id': student.student_id,
            'username': student.username,
            'first_name': student.first_name,
            'last_name': student.last_name,
            'grade_level': student.grade_level,
            'date_of_birth': student.date_of_birth.isoformat() if student.date_of_birth else None
        },
        'iep_goals': [{
            'goal_id': g.goal_id,
            'goal_description': g.goal_description,
            'target_sounds': g.target_sounds,
            'baseline_accuracy': g.baseline_accuracy,
            'target_accuracy': g.target_accuracy,
            'progress_percentage': g.progress_percentage,
            'status': g.status
        } for g in iep_goals],
        'recent_sessions': [{
            'session_id': s.session_id,
            'session_date': s.session_date.isoformat(),
            'accuracy_percentage': s.accuracy_percentage,
            'spoken_text': s.spoken_text,
            'target_text': s.target_text,
            'attempts_made': s.attempts_made
        } for s in recent_sessions]
    })


# ============================================================================
# AUDIO RECORDING ROUTES
# ============================================================================

@app.route('/api/audio/devices', methods=['GET'])
def get_audio_devices():
    """Get list of available audio input devices"""
    try:
        devices = recorder.list_input_devices()
        return jsonify({
            'success': True,
            'devices': devices
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/audio/record', methods=['POST'])
def record_audio():
    """Record audio from microphone"""
    data = request.get_json()
    
    duration = data.get('duration', 5.0)
    device_index = data.get('device_index', None)
    filename = data.get('filename', f'recording_{int(datetime.datetime.now().timestamp())}.wav')
    
    # Secure filename
    filename = secure_filename(filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    try:
        result = recorder.record(
            output_path=filepath,
            duration=duration,
            device_index=device_index,
            show_volume=False,
            countdown=False
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'file_path': filepath,
                'filename': filename,
                'duration': result['duration'],
                'max_volume': result['max_volume']
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', 'Recording failed')
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/audio/upload', methods=['POST'])
def upload_audio():
    """Upload audio file"""
    if 'audio' not in request.files:
        return jsonify({
            'success': False,
            'error': 'No audio file provided'
        }), 400
    
    file = request.files['audio']
    
    if file.filename == '':
        return jsonify({
            'success': False,
            'error': 'No file selected'
        }), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to avoid collisions
        name, ext = os.path.splitext(filename)
        filename = f"{name}_{int(datetime.datetime.now().timestamp())}{ext}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        file.save(filepath)
        
        return jsonify({
            'success': True,
            'file_path': filepath,
            'filename': filename
        })
    
    return jsonify({
        'success': False,
        'error': 'Invalid file type'
    }), 400


# ============================================================================
# SPEECH ANALYSIS ROUTES
# ============================================================================

@app.route('/api/analyze/transcribe', methods=['POST'])
def transcribe_audio():
    """Transcribe audio file"""
    data = request.get_json()
    
    file_path = data.get('file_path')
    if not file_path or not os.path.exists(file_path):
        return jsonify({
            'success': False,
            'error': 'Invalid file path'
        }), 400
    
    try:
        result = analyzer.transcribe(file_path)
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/analyze/pronunciation', methods=['POST'])
def analyze_pronunciation():
    """Analyze pronunciation against target text"""
    data = request.get_json()
    
    file_path = data.get('file_path')
    target_text = data.get('target_text', '')
    student_id = data.get('student_id')
    
    if not file_path or not os.path.exists(file_path):
        return jsonify({
            'success': False,
            'error': 'Invalid file path'
        }), 400
    
    if not target_text:
        return jsonify({
            'success': False,
            'error': 'Target text is required'
        }), 400
    
    try:
        # Analyze pronunciation
        result = analyzer.analyze_pronunciation(file_path, target_text)
        
        # Save to database if student_id provided
        if result['success'] and student_id:
            student = Student.query.get(student_id)
            if student:
                session = Session(
                    student_id=student_id,
                    session_date=datetime.datetime.now(),
                    spoken_text=result['spoken_text'],
                    target_text=target_text,
                    accuracy_percentage=result['word_accuracy_percentage'],
                    attempts_made=1,
                    correct_attempts=1 if result['is_correct'] else 0
                )
                db.session.add(session)
                db.session.commit()
                
                result['session_id'] = session.session_id
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ============================================================================
# PRACTICE & SESSION ROUTES
# ============================================================================

@app.route('/api/practice/start', methods=['POST'])
def start_practice_session():
    """Start a new practice session"""
    data = request.get_json()
    
    student_id = data.get('student_id')
    goal_id = data.get('goal_id')
    
    if not student_id:
        return jsonify({
            'success': False,
            'error': 'Student ID is required'
        }), 400
    
    # Verify student exists
    student = Student.query.get(student_id)
    if not student:
        return jsonify({
            'success': False,
            'error': 'Student not found'
        }), 404
    
    # Get IEP goal if provided
    goal = None
    if goal_id:
        goal = IEPGoal.query.get(goal_id)
    
    return jsonify({
        'success': True,
        'student': {
            'student_id': student.student_id,
            'first_name': student.first_name,
            'last_name': student.last_name
        },
        'goal': {
            'goal_id': goal.goal_id,
            'goal_description': goal.goal_description,
            'target_sounds': goal.target_sounds
        } if goal else None,
        'session_started': datetime.datetime.now().isoformat()
    })


@app.route('/api/practice/submit', methods=['POST'])
def submit_practice():
    """Submit a practice attempt"""
    data = request.get_json()
    
    student_id = data.get('student_id')
    goal_id = data.get('goal_id')
    file_path = data.get('file_path')
    target_word = data.get('target_word', '')
    
    if not all([student_id, file_path, target_word]):
        return jsonify({
            'success': False,
            'error': 'Missing required fields'
        }), 400
    
    try:
        # Analyze the pronunciation
        result = analyzer.analyze_pronunciation(file_path, target_word)
        
        if not result['success']:
            return jsonify(result), 500
        
        # Save practice record
        practice = Practice(
            student_id=student_id,
            goal_id=goal_id,
            practice_date=datetime.datetime.now(),
            target_word=target_word,
            accuracy_percentage=result['word_accuracy_percentage'],
            attempts=1,
            duration_seconds=5  # You can calculate actual duration
        )
        db.session.add(practice)
        db.session.commit()
        
        # Update IEP goal progress if applicable
        if goal_id:
            goal = IEPGoal.query.get(goal_id)
            if goal:
                # Calculate average accuracy for this goal
                practices = Practice.query.filter_by(goal_id=goal_id).all()
                avg_accuracy = sum(p.accuracy_percentage for p in practices) / len(practices)
                goal.progress_percentage = min(avg_accuracy, 100.0)
                db.session.commit()
        
        return jsonify({
            'success': True,
            'practice_id': practice.practice_id,
            'accuracy': result['word_accuracy_percentage'],
            'is_correct': result['is_correct'],
            'feedback': result['feedback'],
            'spoken_text': result['spoken_text']
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/sessions/<int:student_id>', methods=['GET'])
def get_student_sessions(student_id):
    """Get all sessions for a student"""
    limit = request.args.get('limit', 50, type=int)
    
    sessions = Session.query.filter_by(
        student_id=student_id
    ).order_by(Session.session_date.desc()).limit(limit).all()
    
    return jsonify({
        'sessions': [{
            'session_id': s.session_id,
            'session_date': s.session_date.isoformat(),
            'accuracy_percentage': s.accuracy_percentage,
            'spoken_text': s.spoken_text,
            'target_text': s.target_text,
            'attempts_made': s.attempts_made,
            'correct_attempts': s.correct_attempts
        } for s in sessions]
    })


@app.route('/api/progress/<int:student_id>', methods=['GET'])
def get_student_progress(student_id):
    """Get detailed progress report for a student"""
    student = Student.query.get_or_404(student_id)
    
    # Get all sessions
    sessions = Session.query.filter_by(student_id=student_id).all()
    
    # Get all practices
    practices = Practice.query.filter_by(student_id=student_id).all()
    
    # Get IEP goals
    goals = IEPGoal.query.filter_by(student_id=student_id).all()
    
    # Calculate statistics
    total_sessions = len(sessions)
    avg_accuracy = sum(s.accuracy_percentage for s in sessions) / max(total_sessions, 1)
    total_practice_time = sum(p.duration_seconds for p in practices)
    
    return jsonify({
        'student': {
            'student_id': student.student_id,
            'first_name': student.first_name,
            'last_name': student.last_name,
            'grade_level': student.grade_level
        },
        'statistics': {
            'total_sessions': total_sessions,
            'total_practices': len(practices),
            'average_accuracy': round(avg_accuracy, 2),
            'total_practice_time_minutes': round(total_practice_time / 60, 2)
        },
        'goals': [{
            'goal_id': g.goal_id,
            'description': g.goal_description,
            'target_sounds': g.target_sounds,
            'progress_percentage': g.progress_percentage,
            'status': g.status
        } for g in goals],
        'recent_sessions': [{
            'session_date': s.session_date.isoformat(),
            'accuracy_percentage': s.accuracy_percentage
        } for s in sessions[-10:]]  # Last 10 sessions
    })


# ============================================================================
# IEP GOAL ROUTES
# ============================================================================

@app.route('/api/goals/<int:student_id>', methods=['GET'])
def get_student_goals(student_id):
    """Get all IEP goals for a student"""
    goals = IEPGoal.query.filter_by(student_id=student_id).all()
    
    return jsonify({
        'goals': [{
            'goal_id': g.goal_id,
            'goal_description': g.goal_description,
            'target_sounds': g.target_sounds,
            'baseline_accuracy': g.baseline_accuracy,
            'target_accuracy': g.target_accuracy,
            'progress_percentage': g.progress_percentage,
            'status': g.status,
            'start_date': g.start_date.isoformat() if g.start_date else None,
            'target_date': g.target_date.isoformat() if g.target_date else None
        } for g in goals]
    })


@app.route('/api/goals', methods=['POST'])
def create_goal():
    """Create a new IEP goal"""
    data = request.get_json()
    
    required_fields = ['student_id', 'goal_description']
    if not all(field in data for field in required_fields):
        return jsonify({
            'success': False,
            'error': 'Missing required fields'
        }), 400
    
    try:
        goal = IEPGoal(
            student_id=data['student_id'],
            goal_description=data['goal_description'],
            target_sounds=data.get('target_sounds', ''),
            baseline_accuracy=data.get('baseline_accuracy', 0.0),
            target_accuracy=data.get('target_accuracy', 80.0),
            start_date=datetime.datetime.now(),
            target_date=datetime.datetime.now() + datetime.timedelta(days=180),  # 6 months
            status='active'
        )
        
        db.session.add(goal)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'goal_id': goal.goal_id,
            'message': 'Goal created successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ============================================================================
# RUN APPLICATION
# ============================================================================

if __name__ == '__main__':
    with app.app_context():
        # Ensure database tables exist
        db.create_all()
    
    print("\n" + "="*60)
    print("🚀 BRIGHTPATH SPEECH API SERVER")
    print("="*60)
    print("Server running at: http://localhost:5000")
    print("API Documentation available at: http://localhost:5000/api/health")
    print("\nPress Ctrl+C to stop the server")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)