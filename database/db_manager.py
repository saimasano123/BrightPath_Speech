"""
Database manager for BrightPath Speech / TalkMetrics
Handles all database operations with proper security and encryption
"""

import sqlite3
import json
import datetime
from pathlib import Path
from typing import Dict, List, Optional, Union
import os
from cryptography.fernet import Fernet

class SpeechTherapyDB:
    def __init__(self, db_path: str = "database/brightpath.db"):
        """Initialize database connection and setup"""
        self.db_path = db_path
        self._ensure_db_directory()
        
        # Create encryption key if it doesn't exist
        key_path = Path("database/encryption.key")
        if not key_path.exists():
            key = Fernet.generate_key()
            with open(key_path, "wb") as key_file:
                key_file.write(key)
        
        # Load encryption key
        with open(key_path, "rb") as key_file:
            self.cipher_suite = Fernet(key_file.read())
        
        # Initialize database
        self._init_db()

    def _ensure_db_directory(self):
        """Ensure the database directory exists"""
        db_dir = os.path.dirname(self.db_path)
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)

    def _init_db(self):
        """Initialize database with schema"""
        with open("database/schema.sql", "r") as f:
            schema = f.read()
        
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript(schema)

    def _encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data"""
        return self.cipher_suite.encrypt(data.encode()).decode()

    def _decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        return self.cipher_suite.decrypt(encrypted_data.encode()).decode()

    def add_student(self, student_id: str, first_name: str, last_name: str, 
                   date_of_birth: str, grade_level: str) -> int:
        """Add a new student to the database"""
        encrypted_id = self._encrypt_data(student_id)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO students (student_id, first_name, last_name, date_of_birth, grade_level)
                VALUES (?, ?, ?, ?, ?)
            """, (encrypted_id, first_name, last_name, date_of_birth, grade_level))
            return cursor.lastrowid

    def add_iep_goal(self, student_id: int, goal_type: str, description: str,
                     target_criteria: str, start_date: str) -> int:
        """Add a new IEP goal for a student"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO iep_goals (student_id, goal_type, description, target_criteria, start_date)
                VALUES (?, ?, ?, ?, ?)
            """, (student_id, goal_type, description, target_criteria, start_date))
            return cursor.lastrowid

    def add_speech_session(self, student_id: int, duration_minutes: int,
                          recording_path: Optional[str] = None,
                          transcription: Optional[str] = None,
                          notes: Optional[str] = None) -> int:
        """Record a new speech therapy session"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO speech_sessions 
                (student_id, session_date, duration_minutes, recording_path, transcription, notes)
                VALUES (?, CURRENT_TIMESTAMP, ?, ?, ?, ?)
            """, (student_id, duration_minutes, recording_path, transcription, notes))
            return cursor.lastrowid

    def update_progress(self, session_id: int, goal_id: int, 
                       accuracy_percentage: float,
                       words_attempted: int, words_correct: int,
                       notes: Optional[str] = None) -> int:
        """Record progress for a specific goal in a session"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO progress_tracking
                (session_id, goal_id, accuracy_percentage, words_attempted, words_correct, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (session_id, goal_id, accuracy_percentage, words_attempted, words_correct, notes))
            return cursor.lastrowid

    def get_student_progress(self, student_id: int, goal_id: Optional[int] = None,
                           start_date: Optional[str] = None,
                           end_date: Optional[str] = None) -> List[Dict]:
        """Get progress data for a student, optionally filtered by goal and date range"""
        query = """
            SELECT 
                pt.*, 
                ss.session_date,
                ig.goal_type,
                ig.description as goal_description
            FROM progress_tracking pt
            JOIN speech_sessions ss ON pt.session_id = ss.id
            JOIN iep_goals ig ON pt.goal_id = ig.id
            WHERE ss.student_id = ?
        """
        params = [student_id]
        
        if goal_id:
            query += " AND pt.goal_id = ?"
            params.append(goal_id)
        
        if start_date:
            query += " AND ss.session_date >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND ss.session_date <= ?"
            params.append(end_date)
        
        query += " ORDER BY ss.session_date"
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def generate_progress_report(self, student_id: int, report_period: str) -> Dict:
        """Generate a comprehensive progress report for a student"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get student info
            cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
            student = dict(cursor.fetchone())
            student['student_id'] = self._decrypt_data(student['student_id'])
            
            # Get active goals
            cursor.execute("""
                SELECT * FROM iep_goals 
                WHERE student_id = ? AND status = 'active'
            """, (student_id,))
            goals = [dict(row) for row in cursor.fetchall()]
            
            # Get progress for each goal
            for goal in goals:
                cursor.execute("""
                    SELECT AVG(accuracy_percentage) as avg_accuracy,
                           SUM(words_correct) as total_correct,
                           SUM(words_attempted) as total_attempted
                    FROM progress_tracking
                    WHERE goal_id = ?
                """, (goal['id'],))
                progress = dict(cursor.fetchone())
                goal['progress'] = progress
            
            report = {
                'student': student,
                'goals': goals,
                'report_period': report_period,
                'generated_date': datetime.datetime.now().isoformat()
            }
            
            # Save report
            cursor.execute("""
                INSERT INTO progress_reports 
                (student_id, report_date, report_period, content)
                VALUES (?, CURRENT_DATE, ?, ?)
            """, (student_id, report_period, json.dumps(report)))
            
            return report