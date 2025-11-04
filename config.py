# Application Configuration

# Database Settings
DATABASE_PATH = "database/brightpath.db"

# Audio Recording Settings
AUDIO_SETTINGS = {
    "sample_rate": 44100,
    "channels": 1,
    "chunk_size": 1024,
    "default_duration": 10,
}

# Speech Recognition Settings
SPEECH_RECOGNITION = {
    "model": "openai/whisper-large-v3",
    "language": "en",
    "task": "transcribe",
}

# Progress Tracking Settings
PROGRESS = {
    "minimum_samples": 3,  # Minimum number of samples needed for progress calculation
    "accuracy_threshold": 0.8,  # 80% accuracy threshold for goal achievement
    "consecutive_sessions": 3,  # Number of consecutive sessions needed at threshold
}

# Security Settings
SECURITY = {
    "encryption_key_path": "database/encryption.key",
    "session_timeout": 30,  # minutes
    "max_login_attempts": 3,
}

# File Paths
PATHS = {
    "recordings": "data/recordings",
    "reports": "data/reports",
    "logs": "logs",
}

# Report Generation Settings
REPORTS = {
    "default_format": "pdf",
    "include_graphs": True,
    "auto_generate": True,
    "frequency": "weekly",  # weekly, monthly, or quarterly
}