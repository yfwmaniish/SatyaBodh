"""
Application Configuration

This module contains all configuration settings for the SatyaBodh backend API.
Settings are loaded from environment variables using Pydantic Settings.
"""

from typing import List, Optional
from pydantic import BaseSettings, validator, AnyHttpUrl
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # App Configuration
    APP_NAME: str = "SatyaBodh API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "AI-Powered Misinformation Detection Platform"
    APP_ENV: str = "development"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Database
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str
    CACHE_TTL: int = 3600
    CACHE_PREFIX: str = "satyabodh:"
    
    # Google Cloud Configuration
    GOOGLE_CLOUD_PROJECT: str
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = None
    ML_MODEL_BUCKET: Optional[str] = None
    TRAINING_DATA_BUCKET: Optional[str] = None
    
    # External APIs
    PIB_FACT_CHECK_API_KEY: Optional[str] = None
    PIB_FACT_CHECK_BASE_URL: str = "https://api.pib.gov.in/factcheck"
    AADHAAR_API_KEY: Optional[str] = None
    AADHAAR_API_BASE_URL: str = "https://api.aadhaar.gov.in"
    COWIN_API_KEY: Optional[str] = None
    COWIN_API_BASE_URL: str = "https://cdn-api.co-vin.in/api"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_BURST: int = 10
    
    # File Upload Configuration
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB in bytes
    ALLOWED_FILE_TYPES: List[str] = [
        "image/jpeg", "image/png", "image/gif", 
        "video/mp4", "text/plain"
    ]
    
    # Voice Interface
    SPEECH_API_KEY: Optional[str] = None
    SUPPORTED_LANGUAGES: List[str] = [
        "hi-IN", "en-IN", "ta-IN", "te-IN", "bn-IN"
    ]
    
    # Gamification
    POINTS_PER_QUIZ: int = 20
    POINTS_PER_MODULE: int = 50
    POINTS_PER_DAILY_TIP: int = 5
    POINTS_FOR_FEEDBACK: int = 10
    
    # Logging and Monitoring
    LOG_LEVEL: str = "INFO"
    SENTRY_DSN: Optional[str] = None
    
    # ML Model Configuration
    CONFIDENCE_THRESHOLD_HIGH: float = 0.8
    CONFIDENCE_THRESHOLD_MEDIUM: float = 0.5
    XAI_ENABLED: bool = True
    
    # Content Analysis
    MAX_TEXT_LENGTH: int = 10000
    MAX_BATCH_SIZE: int = 10
    ANALYSIS_TIMEOUT: int = 30
    
    # Community Moderation
    FLAG_THRESHOLD_FOR_REVIEW: int = 3
    TRUSTED_CONTRIBUTOR_MIN_POINTS: int = 100
    EXPERT_MODERATOR_APPROVAL_REQUIRED: bool = True
    
    @validator("ALLOWED_HOSTS", pre=True)
    def assemble_cors_origins(cls, v: str) -> List[str]:
        """Parse ALLOWED_HOSTS from comma-separated string."""
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    @validator("ALLOWED_FILE_TYPES", pre=True)
    def parse_file_types(cls, v: str) -> List[str]:
        """Parse ALLOWED_FILE_TYPES from comma-separated string."""
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v
    
    @validator("SUPPORTED_LANGUAGES", pre=True)
    def parse_languages(cls, v: str) -> List[str]:
        """Parse SUPPORTED_LANGUAGES from comma-separated string."""
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v
    
    class Config:
        case_sensitive = True
        env_file = ".env"
        env_file_encoding = "utf-8"


# Create cached settings instance
@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()


# Global settings instance
settings = get_settings()


# Content Analysis Configuration
class ContentAnalysisConfig:
    """Configuration for content analysis pipeline."""
    
    # Traffic Light System Thresholds
    CREDIBLE_THRESHOLD = settings.CONFIDENCE_THRESHOLD_HIGH  # Green
    QUESTIONABLE_THRESHOLD = settings.CONFIDENCE_THRESHOLD_MEDIUM  # Yellow
    # Below QUESTIONABLE_THRESHOLD = Red
    
    # Analysis Types
    TEXT_ANALYSIS_ENABLED = True
    IMAGE_ANALYSIS_ENABLED = True
    VIDEO_ANALYSIS_ENABLED = True
    URL_ANALYSIS_ENABLED = True
    
    # NLP Analysis Components
    SENTIMENT_ANALYSIS = True
    EMOTION_DETECTION = True
    CLAIM_EXTRACTION = True
    FACT_MATCHING = True
    PROPAGANDA_DETECTION = True
    BIAS_DETECTION = True
    
    # Computer Vision Components
    DEEPFAKE_DETECTION = True
    MANIPULATION_DETECTION = True
    OCR_ANALYSIS = True
    REVERSE_IMAGE_SEARCH = True
    
    # Explainable AI Configuration
    SHAP_ENABLED = settings.XAI_ENABLED
    LIME_ENABLED = settings.XAI_ENABLED
    CULTURAL_METAPHORS_ENABLED = True
    
    # Languages Supported for Analysis
    SUPPORTED_ANALYSIS_LANGUAGES = [
        "hi", "en", "ta", "te", "bn", "mr", "gu", "kn", "or", "pa"
    ]


# Learning Mode Configuration
class LearningModeConfig:
    """Configuration for the gamified learning system."""
    
    # Module Categories
    MODULE_CATEGORIES = [
        "Health Misinformation",
        "Political Propaganda", 
        "Financial Scams",
        "Social Media Literacy",
        "Deepfake Detection",
        "Source Verification"
    ]
    
    # Difficulty Levels
    DIFFICULTY_LEVELS = ["Beginner", "Intermediate", "Advanced"]
    
    # Achievement System
    ACHIEVEMENT_TYPES = [
        "First Analysis",
        "Weekly Learner", 
        "Quiz Master",
        "Fact Checker",
        "Community Helper",
        "Expert Contributor"
    ]
    
    # Progress Tracking
    TRACK_COMPLETION_RATE = True
    TRACK_ACCURACY_IMPROVEMENT = True
    TRACK_ENGAGEMENT_TIME = True


# Community Moderation Configuration
class ModerationConfig:
    """Configuration for the three-tiered moderation system."""
    
    # User Roles
    GENERAL_USER = "general"
    TRUSTED_CONTRIBUTOR = "trusted_contributor" 
    EXPERT_MODERATOR = "expert_moderator"
    
    # Verification Requirements
    AADHAAR_VERIFICATION_REQUIRED = True
    CONTRIBUTOR_APPLICATION_REVIEW = True
    EXPERT_NOMINATION_REQUIRED = True
    
    # Review Workflows
    AUTO_APPROVAL_THRESHOLD = 0.95
    HUMAN_REVIEW_THRESHOLD = 0.7
    EXPERT_ESCALATION_THRESHOLD = 0.5
    
    # Content Flagging
    FLAG_CATEGORIES = [
        "Incorrect Analysis",
        "Bias Detected", 
        "Technical Error",
        "Cultural Insensitivity",
        "Language Issue"
    ]
