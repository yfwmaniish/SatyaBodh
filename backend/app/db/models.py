"""
Database Models

This module contains all SQLAlchemy models for the SatyaBodh platform.
"""

from sqlalchemy import (
    Boolean, Column, Integer, String, Text, DateTime, Float, 
    ForeignKey, Enum, JSON, LargeBinary
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from datetime import datetime

from app.db.database import Base


# Enums for model fields
class ContentType(enum.Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    URL = "url"
    AUDIO = "audio"


class AnalysisStatus(enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class CredibilityScore(enum.Enum):
    CREDIBLE = "credible"          # Green
    QUESTIONABLE = "questionable"  # Yellow
    NOT_CREDIBLE = "not_credible" # Red


class UserRole(enum.Enum):
    GENERAL = "general"
    TRUSTED_CONTRIBUTOR = "trusted_contributor"
    EXPERT_MODERATOR = "expert_moderator"
    ADMIN = "admin"


class FlagStatus(enum.Enum):
    PENDING = "pending"
    REVIEWING = "reviewing"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"


# User Models
class User(Base):
    """User model for authentication and profile management."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    phone_number = Column(String(15))
    preferred_language = Column(String(10), default="hi")
    ui_mode = Column(String(20), default="standard")  # beginner, standard, expert
    
    # User status and verification
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    aadhaar_verified = Column(Boolean, default=False)
    role = Column(Enum(UserRole), default=UserRole.GENERAL)
    
    # Gamification
    total_points = Column(Integer, default=0)
    level = Column(Integer, default=1)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # Relationships
    content_analyses = relationship("ContentAnalysis", back_populates="user")
    feedback_submissions = relationship("UserFeedback", back_populates="user")
    learning_progress = relationship("UserProgress", back_populates="user")
    achievements = relationship("UserAchievement", back_populates="user")


class UserProfile(Base):
    """Extended user profile information."""
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    # Demographics
    age_range = Column(String(20))  # 18-25, 26-35, etc.
    location = Column(String(100))
    occupation = Column(String(100))
    education_level = Column(String(50))
    
    # Digital literacy assessment
    digital_literacy_score = Column(Float, default=0.0)
    media_literacy_score = Column(Float, default=0.0)
    
    # Preferences
    notification_preferences = Column(JSON)
    accessibility_preferences = Column(JSON)
    
    # Statistics
    analyses_count = Column(Integer, default=0)
    accuracy_rate = Column(Float, default=0.0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship
    user = relationship("User")


# Content Analysis Models
class ContentAnalysis(Base):
    """Main table for content analysis requests and results."""
    __tablename__ = "content_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Content information
    content_type = Column(Enum(ContentType), nullable=False)
    original_content = Column(Text)  # For text content
    content_url = Column(String(500))  # For URLs
    file_path = Column(String(500))  # For uploaded files
    content_hash = Column(String(64), index=True)  # For deduplication
    
    # Analysis configuration
    analysis_mode = Column(String(20), default="standard")  # quick, standard, deep
    language = Column(String(10))
    
    # Analysis status and results
    status = Column(Enum(AnalysisStatus), default=AnalysisStatus.PENDING)
    credibility_score = Column(Enum(CredibilityScore))
    confidence_score = Column(Float)  # 0.0 to 1.0
    
    # Detailed analysis results
    sentiment_analysis = Column(JSON)
    emotion_analysis = Column(JSON)
    claim_extraction = Column(JSON)
    fact_check_results = Column(JSON)
    propaganda_detection = Column(JSON)
    
    # Explainable AI results
    explanation_summary = Column(Text)
    cultural_metaphor = Column(Text)
    shap_values = Column(JSON)
    lime_explanation = Column(JSON)
    
    # Processing metadata
    processing_time_ms = Column(Integer)
    model_version = Column(String(50))
    external_apis_used = Column(JSON)
    
    # Community interaction
    flag_count = Column(Integer, default=0)
    upvote_count = Column(Integer, default=0)
    downvote_count = Column(Integer, default=0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="content_analyses")
    feedback = relationship("UserFeedback", back_populates="content_analysis")


class AnalysisReport(Base):
    """Detailed analysis reports for expert users."""
    __tablename__ = "analysis_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    content_analysis_id = Column(Integer, ForeignKey("content_analyses.id"))
    
    # Technical details
    raw_model_outputs = Column(JSON)
    feature_importances = Column(JSON)
    attention_weights = Column(JSON)
    
    # Computer vision specific (for images/videos)
    cv_analysis_results = Column(JSON)
    deepfake_detection = Column(JSON)
    reverse_image_search = Column(JSON)
    
    # NLP specific (for text)
    nlp_analysis_results = Column(JSON)
    named_entities = Column(JSON)
    topic_modeling = Column(JSON)
    
    # Export formats
    pdf_report_path = Column(String(500))
    csv_data_path = Column(String(500))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    content_analysis = relationship("ContentAnalysis")


# Community Feedback Models
class UserFeedback(Base):
    """User feedback on analysis results."""
    __tablename__ = "user_feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    content_analysis_id = Column(Integer, ForeignKey("content_analyses.id"))
    
    # Feedback details
    feedback_type = Column(String(50))  # flag, correction, suggestion
    original_verdict = Column(Enum(CredibilityScore))
    suggested_verdict = Column(Enum(CredibilityScore))
    
    reason = Column(Text)
    evidence_links = Column(JSON)
    confidence_level = Column(Integer)  # 1-5 scale
    
    # Moderation
    status = Column(Enum(FlagStatus), default=FlagStatus.PENDING)
    reviewed_by = Column(Integer, ForeignKey("users.id"))
    reviewer_notes = Column(Text)
    
    # Impact tracking
    helpful_votes = Column(Integer, default=0)
    accuracy_impact = Column(Float, default=0.0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="feedback_submissions")
    content_analysis = relationship("ContentAnalysis", back_populates="feedback")
    reviewer = relationship("User", foreign_keys=[reviewed_by])


# Learning Mode Models
class LearningModule(Base):
    """Media literacy learning modules."""
    __tablename__ = "learning_modules"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Module information
    title = Column(String(200), nullable=False)
    description = Column(Text)
    category = Column(String(50))  # health, political, financial, etc.
    difficulty_level = Column(String(20))  # beginner, intermediate, advanced
    
    # Content
    content = Column(JSON)  # Structured content with sections
    estimated_time_minutes = Column(Integer)
    language = Column(String(10), default="hi")
    
    # Gamification
    points_reward = Column(Integer, default=50)
    badge_id = Column(Integer, ForeignKey("badges.id"))
    
    # Status
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    quizzes = relationship("Quiz", back_populates="module")
    user_progress = relationship("UserProgress", back_populates="module")


class Quiz(Base):
    """Quizzes associated with learning modules."""
    __tablename__ = "quizzes"
    
    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("learning_modules.id"))
    
    # Quiz information
    title = Column(String(200), nullable=False)
    questions = Column(JSON)  # Array of question objects
    passing_score = Column(Integer, default=70)  # Percentage
    
    # Settings
    time_limit_minutes = Column(Integer)
    max_attempts = Column(Integer, default=3)
    randomize_questions = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    module = relationship("LearningModule", back_populates="quizzes")
    user_attempts = relationship("QuizAttempt", back_populates="quiz")


class QuizAttempt(Base):
    """User quiz attempts and results."""
    __tablename__ = "quiz_attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    quiz_id = Column(Integer, ForeignKey("quizzes.id"))
    
    # Attempt details
    attempt_number = Column(Integer, default=1)
    answers = Column(JSON)  # User's answers
    score = Column(Integer)  # Percentage score
    passed = Column(Boolean)
    
    # Timing
    time_taken_seconds = Column(Integer)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User")
    quiz = relationship("Quiz", back_populates="user_attempts")


class UserProgress(Base):
    """Track user progress through learning modules."""
    __tablename__ = "user_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    module_id = Column(Integer, ForeignKey("learning_modules.id"))
    
    # Progress tracking
    completion_percentage = Column(Integer, default=0)
    is_completed = Column(Boolean, default=False)
    best_quiz_score = Column(Integer, default=0)
    
    # Timing
    time_spent_minutes = Column(Integer, default=0)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship("User", back_populates="learning_progress")
    module = relationship("LearningModule", back_populates="user_progress")


# Gamification Models
class Badge(Base):
    """Achievement badges for gamification."""
    __tablename__ = "badges"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Badge information
    name = Column(String(100), nullable=False)
    description = Column(Text)
    category = Column(String(50))  # learning, contribution, accuracy, etc.
    
    # Requirements
    requirement_type = Column(String(50))  # points, modules_completed, accuracy_rate
    requirement_value = Column(Integer)
    
    # Visual
    icon_url = Column(String(500))
    color = Column(String(7))  # Hex color code
    
    # Rarity
    is_rare = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user_achievements = relationship("UserAchievement", back_populates="badge")


class UserAchievement(Base):
    """User achievements and badges earned."""
    __tablename__ = "user_achievements"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    badge_id = Column(Integer, ForeignKey("badges.id"))
    
    earned_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="achievements")
    badge = relationship("Badge", back_populates="user_achievements")


# System Models
class SystemSetting(Base):
    """System-wide configuration settings."""
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(Text)
    data_type = Column(String(20), default="string")  # string, integer, float, boolean, json
    description = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class AuditLog(Base):
    """Audit log for tracking important system events."""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Event details
    event_type = Column(String(50), nullable=False)  # login, analysis, feedback, etc.
    entity_type = Column(String(50))  # user, content_analysis, feedback
    entity_id = Column(Integer)
    
    # Event data
    old_values = Column(JSON)
    new_values = Column(JSON)
    metadata = Column(JSON)
    
    # Request info
    ip_address = Column(String(45))  # IPv6 compatible
    user_agent = Column(String(500))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    user = relationship("User")
