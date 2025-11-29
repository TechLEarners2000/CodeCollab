from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

class Task(db.Model):
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    description = db.Column(db.Text)
    assignee = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default='pending')
    priority = db.Column(db.String(20), default='medium')
    deadline = db.Column(db.DateTime)
    created_by = db.Column(db.String(100))
    zoho_task_id = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'assignee': self.assignee,
            'status': self.status,
            'priority': self.priority,
            'deadline': self.deadline.isoformat() if self.deadline else None,
            'created_by': self.created_by,
            'zoho_task_id': self.zoho_task_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class KnowledgeEntry(db.Model):
    __tablename__ = 'knowledge_base'
    
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100))
    keywords = db.Column(db.Text)
    user_id = db.Column(db.String(100))
    channel_id = db.Column(db.String(100))
    workdrive_file_id = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'content': self.content,
            'category': self.category,
            'keywords': self.keywords,
            'user_id': self.user_id,
            'channel_id': self.channel_id,
            'workdrive_file_id': self.workdrive_file_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class SentimentLog(db.Model):
    __tablename__ = 'sentiment_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.String(100), nullable=False)
    channel_id = db.Column(db.String(100))
    emotion = db.Column(db.String(50), nullable=False)
    score = db.Column(db.Float, nullable=False)
    needs_attention = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'message': self.message,
            'user_id': self.user_id,
            'channel_id': self.channel_id,
            'emotion': self.emotion,
            'score': self.score,
            'needs_attention': self.needs_attention,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class MeetingSummary(db.Model):
    __tablename__ = 'meeting_summaries'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    original_notes = db.Column(db.Text, nullable=False)
    bullet_summary = db.Column(db.Text)
    key_decisions = db.Column(db.Text)
    action_items = db.Column(db.Text)
    participants = db.Column(db.Text)
    zoho_calendar_event_id = db.Column(db.String(100))
    workdrive_doc_id = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'original_notes': self.original_notes,
            'bullet_summary': self.bullet_summary,
            'key_decisions': self.key_decisions,
            'action_items': self.action_items,
            'participants': self.participants,
            'zoho_calendar_event_id': self.zoho_calendar_event_id,
            'workdrive_doc_id': self.workdrive_doc_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class ZohoToken(db.Model):
    __tablename__ = 'zoho_tokens'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False, unique=True)
    access_token = db.Column(db.Text, nullable=False)
    refresh_token = db.Column(db.Text, nullable=False)
    token_type = db.Column(db.String(50), default='Bearer')
    expires_at = db.Column(db.DateTime)
    scope = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'token_type': self.token_type,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'scope': self.scope
        }

class UserSettings(db.Model):
    __tablename__ = 'user_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False, unique=True)
    focus_mode = db.Column(db.Boolean, default=False)
    notification_preference = db.Column(db.String(50), default='all')
    xp_points = db.Column(db.Integer, default=0)
    badges = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'focus_mode': self.focus_mode,
            'notification_preference': self.notification_preference,
            'xp_points': self.xp_points,
            'badges': self.badges
        }
