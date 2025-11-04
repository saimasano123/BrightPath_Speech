"""
Test script for Voice Analyzer
Tests transcription and pronunciation analysis with the database
"""

from voice_analyzer import VoiceAnalyzer
from models_old import db, Student, Session, Practice, IEPGoal
from init_db import app
import datetime
from pathlib import Path


def test_transcription(audio_file: str):
    """Test basic transcription"""
    print("\n" + "="*60)
    print("TEST 1: Basic Transcription")
    print("="*60)
    
    analyzer = VoiceAnalyzer()
    result = analyzer.transcribe(audio_file)
    
    if result['success']:
        print(f"✓ Transcription: {result['text']}")
        print(f"✓ Candidates: {result['candidates']}")
        
        # Analyze speech metrics
        metrics = analyzer.analyze_speech_metrics(result['text'])
        if metrics:
            print("\nSpeech Metrics:")
            for key, value in metrics.items():
                print(f"  {key.replace('_', ' ').title()}: {value}")
        
        return True
    else:
        print(f"✗ Transcription failed: {result.get('error')}")
        return False


def test_pronunciation_analysis(audio_file: str, target_text: str):
    """Test pronunciation analysis against target text"""
    print("\n" + "="*60)
    print("TEST 2: Pronunciation Analysis")
    print("="*60)
    print(f"Target text: '{target_text}'")
    
    analyzer = VoiceAnalyzer()
    result = analyzer.analyze_pronunciation(audio_file, target_text)
    
    if result['success']:
        print(f"\n✓ Spoken text: '{result['spoken_text']}'")
        print(f"✓ Word accuracy: {result['word_accuracy_percentage']}%")
        print(f"✓ Phoneme accuracy: {result['phoneme_accuracy_percentage']}%")
        print(f"✓ Correct: {result['is_correct']}")
        print(f"✓ Feedback: {result['feedback']}")
        return True
    else:
        print(f"✗ Analysis failed: {result.get('error')}")
        return False


def test_database_integration(audio_file: str, target_text: str):
    """Test saving analysis results to database"""
    print("\n" + "="*60)
    print("TEST 3: Database Integration")
    print("="*60)
    
    with app.app_context():
        # Get or create a test student
        student = Student.query.filter_by(username="demo_slp").first()
        if not student:
            print("✗ Demo student not found. Run init_db.py first!")
            return False
        
        print(f"✓ Using student: {student.first_name} {student.last_name}")
        
        # Analyze pronunciation
        analyzer = VoiceAnalyzer()
        result = analyzer.analyze_pronunciation(audio_file, target_text)
        
        if not result['success']:
            print(f"✗ Analysis failed: {result.get('error')}")
            return False
        
        # Create a session record
        session = Session(
            student_id=student.student_id,
            session_date=datetime.datetime.now(),
            spoken_text=result['spoken_text'],
            target_text=target_text,
            accuracy_percentage=result['word_accuracy_percentage'],
            attempts_made=1,
            correct_attempts=1 if result['is_correct'] else 0
        )
        
        db.session.add(session)
        db.session.commit()
        
        print(f"✓ Session saved! Session ID: {session.session_id}")
        print(f"  - Spoken: '{result['spoken_text']}'")
        print(f"  - Accuracy: {result['word_accuracy_percentage']}%")
        
        # Create a practice record (if we have an IEP goal)
        iep_goal = IEPGoal.query.filter_by(student_id=student.student_id).first()
        if iep_goal:
            practice = Practice(
                student_id=student.student_id,
                goal_id=iep_goal.goal_id,
                practice_date=datetime.datetime.now(),
                target_word=target_text.split()[0] if target_text else "test",
                accuracy_percentage=result['word_accuracy_percentage'],
                attempts=1,
                duration_seconds=5  # Placeholder
            )
            
            db.session.add(practice)
            db.session.commit()
            
            print(f"✓ Practice saved! Practice ID: {practice.practice_id}")
        else:
            print("⚠ No IEP goal found - skipping practice record")
        
        # Query and display saved data
        print("\n--- Latest Sessions for this Student ---")
        recent_sessions = Session.query.filter_by(
            student_id=student.student_id
        ).order_by(Session.session_date.desc()).limit(3).all()
        
        for i, s in enumerate(recent_sessions, 1):
            print(f"{i}. {s.session_date.strftime('%Y-%m-%d %H:%M')} - "
                  f"Accuracy: {s.accuracy_percentage}% - "
                  f"Text: '{s.spoken_text[:50]}'")
        
        return True


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("BRIGHTPATH SPEECH - VOICE ANALYZER TESTS")
    print("="*60)
    
    # Check if audio file exists
    audio_file = "recorded_audio.wav"
    if not Path(audio_file).exists():
        print(f"\n✗ Audio file '{audio_file}' not found!")
        print("\nPlease record an audio file first:")
        print("  1. Use your voice_recorder.py script, OR")
        print("  2. Record any WAV file and name it 'recorded_audio.wav'")
        return
    
    print(f"\n✓ Using audio file: {audio_file}")
    
    # Test 1: Basic transcription
    test_transcription(audio_file)
    
    # Test 2: Pronunciation analysis
    target_text = "hello world"  # Change this to match your audio
    test_pronunciation_analysis(audio_file, target_text)
    
    # Test 3: Database integration
    test_database_integration(audio_file, target_text)
    
    print("\n" + "="*60)
    print("TESTS COMPLETE!")
    print("="*60)


if __name__ == "__main__":
    main()