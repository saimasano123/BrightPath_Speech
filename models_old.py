"""
Database Models for BrightPath Speech / TalkMetrics
Defines the database schema for students, sessions, goals, and users
Compliant with FERPA regulations for student data privacy
"""
from flask_sqlalchemy import SQLAlchemy
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Initialize SQLAlchemy
db = SQLAlchemy()

class Student(db.Model):
    __tablename__ = 'students'
    # ... rest of your Student class
    
class SLP(db.Model):
    __tablename__ = 'slps'
    # ... rest of your SLP class
db = SQLAlchemy()

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import json

Base = declarative_base()


class Student(Base):
    """Student model - stores student demographic and IEP information"""
    __tablename__ = 'students'
    
    # Primary Key
    student_id = Column(String(50), primary_key=True)
    
    # Personal Information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(DateTime)
    grade_level = Column(String(20))
    
    # IEP Information
    iep_start_date = Column(DateTime)
    iep_end_date = Column(DateTime)
    primary_disability = Column(String(100))
    
    # Assigned SLP
    slp_id = Column(String(50), ForeignKey('users.user_id'))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Relationships
    goals = relationship("Goal", back_populates="student", cascade="all, delete-orphan")
    sessions = relationship("Session", back_populates="student", cascade="all, delete-orphan")
    slp = relationship("User", back_populates="students")
    
    def __repr__(self):
        return f"<Student(id={self.student_id}, name={self.first_name} {self.last_name})>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'student_id': self.student_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'grade_level': self.grade_level,
            'primary_disability': self.primary_disability,
            'is_active': self.is_active
        }


class Goal(Base):
    """IEP Goal model - stores individualized speech therapy goals"""
    __tablename__ = 'goals'
    
    # Primary Key
    goal_id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Foreign Key
    student_id = Column(String(50), ForeignKey('students.student_id'), nullable=False)
    
    # Goal Information
    goal_type = Column(String(50), nullable=False)  # e.g., "articulation", "fluency"
    description = Column(Text, nullable=False)
    target_criteria = Column(String(200))  # e.g., "80% accuracy across 3 sessions"
    
    # Phoneme/Sound specific (if applicable)
    target_phoneme = Column(String(20))  # e.g., "/r/", "/s/"
    phoneme_position = Column(String(20))  # e.g., "initial", "medial", "final"
    
    # Progress Tracking
    baseline_percentage = Column(Float, default=0.0)
    current_percentage = Column(Float, default=0.0)
    target_percentage = Column(Float, default=80.0)
    
    # Dates
    start_date = Column(DateTime, default=datetime.utcnow)
    target_date = Column(DateTime)
    achieved_date = Column(DateTime, nullable=True)
    
    # Status
    status = Column(String(20), default="in_progress")  # "in_progress", "achieved", "discontinued"
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="goals")
    sessions = relationship("Session", back_populates="goal", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Goal(id={self.goal_id}, type={self.goal_type}, student={self.student_id})>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'goal_id': self.goal_id,
            'student_id': self.student_id,
            'goal_type': self.goal_type,
            'description': self.description,
            'target_criteria': self.target_criteria,
            'baseline_percentage': self.baseline_percentage,
            'current_percentage': self.current_percentage,
            'target_percentage': self.target_percentage,
            'status': self.status
        }
    
    def calculate_progress(self):
        """Calculate progress percentage toward goal"""
        if self.target_percentage == 0:
            return 0
        progress = (self.current_percentage / self.target_percentage) * 100
        return min(progress, 100)  # Cap at 100%


class Session(Base):
    """Therapy Session model - stores individual session data and results"""
    __tablename__ = 'sessions'
    
    # Primary Key
    session_id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Foreign Keys
    student_id = Column(String(50), ForeignKey('students.student_id'), nullable=False)
    goal_id = Column(Integer, ForeignKey('goals.goal_id'), nullable=False)
    slp_id = Column(String(50), ForeignKey('users.user_id'))
    
    # Session Information
    session_date = Column(DateTime, default=datetime.utcnow)
    session_type = Column(String(50))  # "therapy", "assessment", "practice"
    duration_minutes = Column(Integer)
    
    # Performance Metrics
    accuracy_percentage = Column(Float, default=0.0)
    attempts_made = Column(Integer, default=0)
    correct_attempts = Column(Integer, default=0)
    
    # Audio Recording Reference
    audio_file_path = Column(String(500))  # Path to recorded audio file
    
    # AI Analysis Results (stored as JSON string)
    analysis_results = Column(Text)  # JSON: phoneme-level accuracy, confidence scores, etc.
    
    # Notes
    slp_notes = Column(Text)  # Clinical observations
    student_engagement = Column(String(20))  # "high", "medium", "low"
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="sessions")
    goal = relationship("Goal", back_populates="sessions")
    slp = relationship("User", back_populates="sessions")
    
    def __repr__(self):
        return f"<Session(id={self.session_id}, student={self.student_id}, date={self.session_date})>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'session_id': self.session_id,
            'student_id': self.student_id,
            'goal_id': self.goal_id,
            'session_date': self.session_date.isoformat() if self.session_date else None,
            'accuracy_percentage': self.accuracy_percentage,
            'attempts_made': self.attempts_made,
            'correct_attempts': self.correct_attempts,
            'student_engagement': self.student_engagement
        }
    
    def set_analysis_results(self, results_dict):
        """Store AI analysis results as JSON"""
        self.analysis_results = json.dumps(results_dict)
    
    def get_analysis_results(self):
        """Retrieve AI analysis results from JSON"""
        if self.analysis_results:
            return json.loads(self.analysis_results)
        return None


class User(Base):
    """User model - stores SLP, admin, and parent user information"""
    __tablename__ = 'users'
    
    # Primary Key
    user_id = Column(String(50), primary_key=True)
    
    # Authentication
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    password_hash = Column(String(500), nullable=False)  # Encrypted password
    
    # Personal Information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    
    # Role and Permissions
    role = Column(String(20), nullable=False)  # "slp", "admin", "parent"
    is_active = Column(Boolean, default=True)
    
    # Professional Information (for SLPs)
    license_number = Column(String(100))
    organization = Column(String(200))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Relationships
    students = relationship("Student", back_populates="slp")
    sessions = relationship("Session", back_populates="slp")
    
    def __repr__(self):
        return f"<User(id={self.user_id}, username={self.username}, role={self.role})>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization (exclude password)"""
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'role': self.role,
            'is_active': self.is_active
        }


# Helper function to create all tables
def create_database(engine):
    """
    Create all database tables
    
    Usage:
        from sqlalchemy import create_engine
        engine = create_engine('sqlite:///database/brightpath.db')
        create_database(engine)
    """
    Base.metadata.create_all(engine)
    print("✓ Database tables created successfully!")


# Helper function to drop all tables (use with caution!)
def drop_database(engine):
    """
    Drop all database tables - USE WITH CAUTION!
    This will delete all data!
    """
    Base.metadata.drop_all(engine)
    print("✓ Database tables dropped!")