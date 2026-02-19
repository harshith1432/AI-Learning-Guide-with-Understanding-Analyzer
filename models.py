from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False) # Name
    student_id = db.Column(db.String(50), unique=True, nullable=False) # Unique ID
    total_points = db.Column(db.Integer, default=0)
    current_streak = db.Column(db.Integer, default=0)
    last_login = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    history = db.relationship('LearningHistory', backref='user', lazy=True)

class LearningHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course = db.Column(db.String(50))
    subject = db.Column(db.String(100))
    topic = db.Column(db.String(100))
    video_id = db.Column(db.String(50))
    video_title = db.Column(db.String(200))
    watch_time = db.Column(db.Integer)  # in seconds
    completion_percentage = db.Column(db.Float, default=0.0)
    understanding_score = db.Column(db.Integer)  # 0-100
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class QuestionAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    topic = db.Column(db.String(100))
    question = db.Column(db.Text)
    student_answer = db.Column(db.Text)
    ai_feedback = db.Column(db.Text)
    score_awarded = db.Column(db.Integer)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
