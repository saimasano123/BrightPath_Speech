"""
BrightPath Speech - Simple Demo Script
Easy-to-use demo that tests the entire pipeline:
Recording → Analysis → Database → Results

This is the EASIEST way to test everything works!
"""

import time
import os
from pathlib import Path
from audio_recorder import AudioRecorder
from voice_analyzer import VoiceAnalyzer
import datetime

# Import Flask app and database first
from init_db import app
from models import db, Student, Session, Goal, User


class BrightPathDemo:
    def __init__(self):
        """Initialize the demo"""
        print("\n" + "="*60)
        print("🎤 BRIGHTPATH SPEECH - SIMPLE DEMO")
        print("="*60)
        
        self.recorder = AudioRecorder()
        self.analyzer = None  # Will load when needed
        self.recordings_folder = "demo_recordings"
        Path(self.recordings_folder).mkdir(exist_ok=True)
        
    def show_menu(self):
        """Show main menu"""
        print("\n" + "="*60)
        print("MAIN MENU")
        print("="*60)
        print("1. Quick Test (Record + Analyze + Save)")
        print("2. Just Record Audio")
        print("3. Just Analyze Existing Audio")
        print("4. View Student Progress")
        print("5. List Audio Devices")
        print("6. Exit")
        print("="*60)
        
    def quick_test(self):
        """Full pipeline test - easiest option!"""
        print("\n" + "="*60)
        print("QUICK TEST - Full Pipeline")
        print("="*60)
        
        # Step 1: Get student
        print("\n📋 Step 1: Select Student")
        with app.app_context():
            students = Student.query.all()
            if not students:
                print("❌ No students found! Run init_db.py first.")
                return
            
            print("\nAvailable students:")
            for i, s in enumerate(students):
                print(f"{i+1}. {s.first_name} {s.last_name}")
            
            choice = input(f"\nSelect student (1-{len(students)}): ").strip()
            try:
                student = students[int(choice) - 1]
                print(f"✅ Selected: {student.first_name} {student.last_name}")
            except:
                print("❌ Invalid selection")
                return
        
        # Step 2: Get target word
        print("\n🎯 Step 2: Target Word")
        target_word = input("Enter target word to practice (e.g., 'hello'): ").strip()
        if not target_word:
            target_word = "hello"
            print(f"Using default: {target_word}")
        
        # Step 3: Record
        print("\n🎤 Step 3: Record Audio")
        print(f"Get ready to say: '{target_word}'")
        input("Press Enter when ready to record (will record for 5 seconds)...")
        
        filename = f"{self.recordings_folder}/test_{int(time.time())}.wav"
        result = self.recorder.record(
            output_path=filename,
            duration=5.0,
            countdown=True
        )
        
        if not result['success']:
            print(f"❌ Recording failed: {result.get('error')}")
            return
        
        print(f"✅ Recording saved: {filename}")
        
        # Ask if they want to play it back
        playback = input("\nPlay back recording? [y/N]: ").strip().lower()
        if playback == 'y':
            self.recorder.play_audio(filename)
        
        # Step 4: Analyze
        print("\n🔍 Step 4: Analyze Speech")
        print("Loading AI model (this may take a moment first time)...")
        
        if self.analyzer is None:
            self.analyzer = VoiceAnalyzer()
        
        analysis = self.analyzer.analyze_pronunciation(filename, target_word)
        
        if not analysis['success']:
            print(f"❌ Analysis failed: {analysis.get('error')}")
            return
        
        # Show results
        print("\n" + "="*60)
        print("📊 ANALYSIS RESULTS")
        print("="*60)
        print(f"Target Word:       '{target_word}'")
        print(f"What You Said:     '{analysis['spoken_text']}'")
        print(f"Word Accuracy:     {analysis['word_accuracy_percentage']:.1f}%")
        print(f"Phoneme Accuracy:  {analysis['phoneme_accuracy_percentage']:.1f}%")
        print(f"Correct:           {'✅ Yes' if analysis['is_correct'] else '❌ No'}")
        print(f"Feedback:          {analysis['feedback']}")
        print("="*60)
        
        # Step 5: Save to database
        print("\n💾 Step 5: Save to Database")
        with app.app_context():
            try:
               # Get a goal for this student (or use None)
                goal = Goal.query.filter_by(student_id=student.student_id).first()

                session = Session(
                    student_id=student.student_id,
                    goal_id=goal.goal_id if goal else 1,  # Use existing goal or default
                    session_date=datetime.datetime.now(),
                    accuracy_percentage=analysis['word_accuracy_percentage'],
                    attempts_made=1,
                    correct_attempts=1 if analysis['is_correct'] else 0,
                    slp_notes=f"Target: {target_word}, Spoken: {analysis['spoken_text']}"
                )

                db.session.add(session)
                db.session.commit()
                print(f"✅ Session saved! ID: {session.session_id}")
            except Exception as e:
                print(f"❌ Database error: {e}")
                return
        
        # Success!
        print("\n" + "="*60)
        print("🎉 COMPLETE! All steps successful!")
        print("="*60)
        
    def just_record(self):
        """Just record audio"""
        print("\n" + "="*60)
        print("🎤 RECORD AUDIO")
        print("="*60)
        
        duration = input("Recording duration in seconds (default 5): ").strip()
        try:
            duration = float(duration)
        except:
            duration = 5.0
        
        filename = f"{self.recordings_folder}/recording_{int(time.time())}.wav"
        
        input(f"\nPress Enter to start {duration}s recording...")
        
        result = self.recorder.record(
            output_path=filename,
            duration=duration,
            countdown=True
        )
        
        if result['success']:
            print(f"\n✅ Saved: {filename}")
            print(f"   Duration: {result['duration']}s")
            print(f"   Max Volume: {result['max_volume']}")
            
            playback = input("\nPlay back? [y/N]: ").strip().lower()
            if playback == 'y':
                self.recorder.play_audio(filename)
        else:
            print(f"❌ Failed: {result.get('error')}")
    
    def just_analyze(self):
        """Analyze existing audio file"""
        print("\n" + "="*60)
        print("🔍 ANALYZE AUDIO")
        print("="*60)
        
        # List available files
        recordings = list(Path(self.recordings_folder).glob("*.wav"))
        if not recordings:
            print("❌ No recordings found!")
            print(f"Record something first or place WAV files in: {self.recordings_folder}/")
            return
        
        print("\nAvailable recordings:")
        for i, f in enumerate(recordings):
            print(f"{i+1}. {f.name}")
        
        choice = input(f"\nSelect file (1-{len(recordings)}): ").strip()
        try:
            audio_file = str(recordings[int(choice) - 1])
        except:
            print("❌ Invalid selection")
            return
        
        target_word = input("Enter target word: ").strip()
        if not target_word:
            print("❌ Target word required")
            return
        
        print("\nAnalyzing (this may take a moment)...")
        
        if self.analyzer is None:
            self.analyzer = VoiceAnalyzer()
        
        analysis = self.analyzer.analyze_pronunciation(audio_file, target_word)
        
        if analysis['success']:
            print("\n" + "="*60)
            print("📊 RESULTS")
            print("="*60)
            print(f"Target:            '{target_word}'")
            print(f"Spoken:            '{analysis['spoken_text']}'")
            print(f"Word Accuracy:     {analysis['word_accuracy_percentage']:.1f}%")
            print(f"Phoneme Accuracy:  {analysis['phoneme_accuracy_percentage']:.1f}%")
            print(f"Correct:           {'✅' if analysis['is_correct'] else '❌'}")
            print(f"Feedback:          {analysis['feedback']}")
            print("="*60)
        else:
            print(f"❌ Analysis failed: {analysis.get('error')}")
    
    def view_progress(self):
        """View student progress"""
        print("\n" + "="*60)
        print("📈 STUDENT PROGRESS")
        print("="*60)
        
        with app.app_context():
            students = Student.query.all()
            if not students:
                print("❌ No students found")
                return
            
            print("\nSelect student:")
            for i, s in enumerate(students):
                print(f"{i+1}. {s.first_name} {s.last_name}")
            
            choice = input(f"\nSelect (1-{len(students)}): ").strip()
            try:
                student = students[int(choice) - 1]
            except:
                print("❌ Invalid selection")
                return
            
            # Get sessions
            sessions = Session.query.filter_by(
                student_id=student.student_id
            ).order_by(Session.session_date.desc()).limit(10).all()
            
            print(f"\n{'='*60}")
            print(f"Progress for: {student.first_name} {student.last_name}")
            print(f"{'='*60}")
            
            if not sessions:
                print("No practice sessions yet.")
                return
            
            print(f"\nTotal Sessions: {len(sessions)}")
            avg_accuracy = sum(s.accuracy_percentage for s in sessions) / len(sessions)
            print(f"Average Accuracy: {avg_accuracy:.1f}%")
            
            print(f"\n{'Recent Sessions:':-^60}")
            print(f"{'Date':<20} {'Target':<15} {'Accuracy':<10}")
            print("-" * 60)
            
            for s in sessions:
                date_str = s.session_date.strftime('%Y-%m-%d %H:%M')
                target = s.target_text[:12] if s.target_text else 'N/A'
                print(f"{date_str:<20} {target:<15} {s.accuracy_percentage:>6.1f}%")
    
    def list_devices(self):
        """List audio devices"""
        print("\n" + "="*60)
        print("🎧 AUDIO DEVICES")
        print("="*60)
        
        devices = self.recorder.list_input_devices()
        
        if not devices:
            print("❌ No input devices found!")
            return
        
        print("\nAvailable input devices:")
        for i, device in enumerate(devices):
            print(f"\n{i+1}. {device['name']}")
            print(f"   Channels: {device['channels']}")
            print(f"   Sample Rate: {device['sample_rate']} Hz")
        
        print(f"\n{'='*60}")
        default = self.recorder.get_default_input_device()
        print(f"Default device index: {default}")
    
    def run(self):
        """Main loop"""
        while True:
            self.show_menu()
            choice = input("\nSelect option (1-6): ").strip()
            
            if choice == '1':
                self.quick_test()
            elif choice == '2':
                self.just_record()
            elif choice == '3':
                self.just_analyze()
            elif choice == '4':
                self.view_progress()
            elif choice == '5':
                self.list_devices()
            elif choice == '6':
                print("\n👋 Goodbye!")
                break
            else:
                print("❌ Invalid option. Try again.")
            
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        demo = BrightPathDemo()
        demo.run()
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()