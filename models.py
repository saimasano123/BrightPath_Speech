"""
Database Models for BrightPath Speech / TalkMetrics
Compliant with FERPA regulations for student data privacy
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

# Initialize SQLAlchemy
db = SQLAlchemy()


class Student(db.Model):
    __tablename__ = 'students'

    student_id = db.Column(db.String(50), primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.DateTime)
    grade_level = db.Column(db.String(20))
    iep_start_date = db.Column(db.DateTime)
    iep_end_date = db.Column(db.DateTime)
    primary_disability = db.Column(db.String(100))
    slp_id = db.Column(db.String(50), db.ForeignKey('users.user_id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    goals = db.relationship("Goal", back_populates="student", cascade="all, delete-orphan")
    sessions = db.relationship("Session", back_populates="student", cascade="all, delete-orphan")
    slp = db.relationship("User", back_populates="students")

    def __repr__(self):
        return f"<Student(id={self.student_id}, name={self.first_name} {self.last_name})>"

    def to_dict(self):
        return {
            'student_id': self.student_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'grade_level': self.grade_level,
            'primary_disability': self.primary_disability,
            'is_active': self.is_active
        }


class Goal(db.Model):
    __tablename__ = 'goals'

    goal_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.String(50), db.ForeignKey('students.student_id'), nullable=False)
    goal_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    target_criteria = db.Column(db.String(200))
    target_phoneme = db.Column(db.String(20))
    phoneme_position = db.Column(db.String(20))
    baseline_percentage = db.Column(db.Float, default=0.0)
    current_percentage = db.Column(db.Float, default=0.0)
    target_percentage = db.Column(db.Float, default=80.0)
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    target_date = db.Column(db.DateTime)
    achieved_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), default="in_progress")
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    student = db.relationship("Student", back_populates="goals")
    sessions = db.relationship("Session", back_populates="goal", cascade="all, delete-orphan")

    def calculate_progress(self):
        if self.target_percentage == 0:
            return 0
        return min((self.current_percentage / self.target_percentage) * 100, 100)


class Session(db.Model):
    __tablename__ = 'sessions'

    session_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.String(50), db.ForeignKey('students.student_id'), nullable=False)
    goal_id = db.Column(db.Integer, db.ForeignKey('goals.goal_id'), nullable=False)
    slp_id = db.Column(db.String(50), db.ForeignKey('users.user_id'))
    session_date = db.Column(db.DateTime, default=datetime.utcnow)
    session_type = db.Column(db.String(50))
    duration_minutes = db.Column(db.Integer)
    accuracy_percentage = db.Column(db.Float, default=0.0)
    attempts_made = db.Column(db.Integer, default=0)
    correct_attempts = db.Column(db.Integer, default=0)
    audio_file_path = db.Column(db.String(500))
    analysis_results = db.Column(db.Text)
    slp_notes = db.Column(db.Text)
    student_engagement = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    student = db.relationship("Student", back_populates="sessions")
    goal = db.relationship("Goal", back_populates="sessions")
    slp = db.relationship("User", back_populates="sessions")


class User(db.Model):
    __tablename__ = 'users'

    user_id = db.Column(db.String(50), primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(500), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    license_number = db.Column(db.String(100))
    organization = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    students = db.relationship("Student", back_populates="slp")
    sessions = db.relationship("Session", back_populates="slp")


def create_database(app):
    """Create tables within Flask context"""
    with app.app_context():
        db.create_all()
        print("✓ Database tables created successfully!")
