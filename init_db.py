"""
Database Initialization Script for BrightPath Speech
Uses Flask-SQLAlchemy
"""

from flask import Flask
from models import db, Student, User, Goal, Session
from pathlib import Path
import json
from datetime import datetime

import os

# Initialize Flask app
app = Flask(__name__)

# Use absolute path - works on Windows
basedir = os.path.abspath(os.path.dirname(__file__))
db_folder = os.path.join(basedir, 'database')
db_file = os.path.join(db_folder, 'brightpath.db')

# Ensure database folder exists
Path(db_folder).mkdir(exist_ok=True)

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_file}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db.init_app(app)

# Paths
DATABASE_PATH = "database/brightpath.db"
MOCK_DATA_PATH = "data/mock_data.json"


def initialize_database():
    """Create database tables"""
    print("=" * 60)
    print("INITIALIZING BRIGHTPATH SPEECH DATABASE")
    print("=" * 60)
    
    # Create database directory if it doesn't exist
    db_dir = Path("database")
    db_dir.mkdir(exist_ok=True)
    
    with app.app_context():
        # Create all tables
        print("\n1. Creating database tables...")
        db.create_all()
        
        print(f"\n✓ Database created at: {DATABASE_PATH}")
        print(f"  - Students table")
        print(f"  - Users table")
        print(f"  - Goals table")
        print(f"  - Sessions table")


def create_sample_data():
    """Create sample data for testing"""
    print("\n2. Creating sample data...")
    
    with app.app_context():
        try:
            # Create sample User (SLP)
            sample_user = User(
                user_id="SLP_001",
                username="demo_slp",
                email="demo@brightpath.com",
                password_hash="demo_password",
                first_name="Demo",
                last_name="Therapist",
                role="slp",
                license_number="SLP-12345",
                organization="Demo School District"
            )
            db.session.add(sample_user)
            
            # Create sample student
            sample_student = Student(
                student_id="STU_001",
                first_name="Alex",
                last_name="Johnson",
                grade_level="3rd Grade",
                primary_disability="Speech Impairment",
                slp_id="SLP_001"
            )
            db.session.add(sample_student)
            
            # Create sample Goal
            sample_goal = Goal(
                student_id="STU_001",
                goal_type="articulation",
                description="Improve /r/ sound production in words",
                target_criteria="80% accuracy in conversation",
                target_phoneme="/r/",
                baseline_percentage=45.0,
                target_percentage=80.0,
                start_date=datetime.now(),
                status='in_progress'
            )
            db.session.add(sample_goal)
            db.session.flush()  # Get goal_id
            
            # Create sample session
            sample_session = Session(
                student_id="STU_001",
                goal_id=sample_goal.goal_id,
                slp_id="SLP_001",
                session_date=datetime.now(),
                accuracy_percentage=85.0,
                attempts_made=5,
                correct_attempts=4
            )
            db.session.add(sample_session)
            
            db.session.commit()
            print("   ✓ Sample data created:")
            print("     - 1 User/SLP (username: demo_slp)")
            print("     - 1 Student (Alex Johnson)")
            print("     - 1 Goal")
            print("     - 1 Session")
            
        except Exception as e:
            print(f"   ✗ Error creating sample data: {e}")
            db.session.rollback()
            import traceback
            traceback.print_exc()


def main():
    """Main initialization function"""
    # Initialize database
    initialize_database()
    
    # Ask user if they want to load mock data
    print("\n" + "=" * 60)
    load_data = input("Load sample data into database? (y/n): ").lower().strip()
    
    if load_data == 'y':
        create_sample_data()
    else:
        print("\n✓ Database created but empty.")
    
    print("\n" + "=" * 60)
    print("DATABASE INITIALIZATION COMPLETE!")
    print("=" * 60)
    print(f"\nYou can now connect to: database/brightpath.db")
    
    print("\n" + "=" * 60)
    print("NEXT STEPS:")
    print("=" * 60)
    print("1. Database is ready at: database/brightpath.db")
    print("2. You can now test with: python demo.py")
    print("3. Or run the Flask API: python app.py")
    print()


if __name__ == "__main__":
    main()