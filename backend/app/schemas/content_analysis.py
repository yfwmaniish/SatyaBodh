"""
Pydantic schemas for Content Analysis endpoints

These schemas define the request/response models for content analysis operations.
Includes validation rules and serialization logic.
"""

from pydantic import BaseModel, validator, HttpUrl
from typing import Optional, List, Dict, Any, Union
from datetime import datetime
from enum import Enum


class ContentTypeEnum(str, Enum):
    """Content types supported for analysis."""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    URL = "url"


class AnalysisModeEnum(str, Enum):
    """Analysis modes available."""
    QUICK = "quick"
    STANDARD = "standard"
    DEEP = "deep"
    EXPERT = "expert"


class CredibilityScoreEnum(str, Enum):
    """Credibility assessment levels."""
    CREDIBLE = "credible"
    QUESTIONABLE = "questionable"
    NOT_CREDIBLE = "not_credible"


class TrafficLightColor(str, Enum):
    """Traffic light colors for quick assessment."""
    GREEN = "green"
    YELLOW = "yellow"
    RED = "red"


# Request Schemas
class ContentAnalysisRequest(BaseModel):
    """Request schema for content analysis."""
    
    content_type: ContentTypeEnum
    text_content: Optional[str] = None
    url: Optional[HttpUrl] = None
    language: Optional[str] = None
    analysis_mode: AnalysisModeEnum = AnalysisModeEnum.STANDARD
    include_explanations: bool = True
    cultural_context: Optional[str] = None  # e.g., "indian", "punjabi", "telugu"
    
    @validator('text_content')
    def text_content_validation(cls, v, values):
        """Validate text content requirements."""
        if values.get('content_type') == ContentTypeEnum.TEXT and not v:
            raise ValueError('text_content is required for text analysis')
        if v and len(v.strip()) < 10:
            raise ValueError('text_content must be at least 10 characters')
        if v and len(v) > 50000:  # 50KB limit for text
            raise ValueError('text_content exceeds maximum length')
        return v
    
    @validator('url')
    def url_validation(cls, v, values):
        """Validate URL requirements."""
        if values.get('content_type') == ContentTypeEnum.URL and not v:
            raise ValueError('url is required for URL analysis')
        return v
    
    @validator('language')
    def language_validation(cls, v):
        """Validate language code."""
        if v:
            supported_languages = [
                'en', 'hi', 'pa', 'te', 'ta', 'bn', 'gu', 'kn', 
                'ml', 'mr', 'or', 'as', 'ur', 'ne'
            ]
            if v not in supported_languages:
                raise ValueError(f'Language {v} not supported. Supported: {supported_languages}')
        return v

    class Config:
        schema_extra = {
            "example": {
                "content_type": "text",
                "text_content": "Breaking: Major earthquake hits Delhi, thousands feared dead!",
                "language": "en",
                "analysis_mode": "standard",
                "include_explanations": True,
                "cultural_context": "indian"
            }
        }


class FileUploadRequest(BaseModel):
    """Request schema for file upload analysis."""
    
    analysis_mode: AnalysisModeEnum = AnalysisModeEnum.STANDARD
    language: Optional[str] = None
    cultural_context: Optional[str] = None
    check_deepfakes: bool = True
    extract_text: bool = True  # For images/videos with text


# Response Schemas
class BaseAnalysisResponse(BaseModel):
    """Base response schema for all analysis types."""
    
    analysis_id: int
    credibility_score: CredibilityScoreEnum
    confidence_score: float  # 0.0 to 1.0
    processing_time_ms: int
    created_at: datetime
    
    class Config:
        orm_mode = True


class QuickScanResponse(BaseAnalysisResponse):
    """Response schema for quick scan analysis."""
    
    traffic_light_color: TrafficLightColor
    brief_explanation: str
    can_dive_deeper: bool
    key_concerns: List[str] = []
    
    class Config:
        schema_extra = {
            "example": {
                "analysis_id": 12345,
                "credibility_score": "questionable",
                "confidence_score": 0.75,
                "processing_time_ms": 1250,
                "traffic_light_color": "yellow",
                "brief_explanation": "The claim contains unverified information about casualty numbers. Official sources have not confirmed these figures.",
                "can_dive_deeper": True,
                "key_concerns": [
                    "Unverified casualty numbers",
                    "No official source citation",
                    "Sensational language detected"
                ],
                "created_at": "2024-01-15T10:30:00Z"
            }
        }


class HighlightedElement(BaseModel):
    """Schema for highlighted suspicious elements."""
    
    text: str
    start_position: int
    end_position: int
    concern_type: str  # e.g., "unverified_claim", "emotional_language", "bias"
    severity: str  # "low", "medium", "high"
    explanation: str


class SimilarCase(BaseModel):
    """Schema for similar analyzed cases."""
    
    case_id: int
    similarity_score: float
    brief_description: str
    outcome: CredibilityScoreEnum
    date_analyzed: datetime


class AuthoritativeSource(BaseModel):
    """Schema for authoritative sources."""
    
    name: str
    url: str
    credibility_rating: float
    relevant_excerpt: str
    publication_date: Optional[datetime] = None


class RedFlag(BaseModel):
    """Schema for detected red flags."""
    
    flag_type: str
    description: str
    severity: str
    evidence: List[str]


class ReasoningStep(BaseModel):
    """Schema for reasoning breakdown steps."""
    
    step_number: int
    category: str  # e.g., "source_check", "fact_verification", "sentiment_analysis"
    description: str
    evidence: List[str]
    confidence: float


class DeeperDiveResponse(BaseAnalysisResponse):
    """Response schema for deeper dive analysis."""
    
    detailed_explanation: str
    cultural_metaphor: Optional[str] = None
    highlighted_elements: List[HighlightedElement]
    reasoning_breakdown: List[ReasoningStep]
    similar_cases: List[SimilarCase]
    authoritative_sources: List[AuthoritativeSource]
    red_flags_detected: List[RedFlag]
    sentiment_analysis: Dict[str, float] = {}
    emotion_analysis: Dict[str, float] = {}
    linguistic_features: Dict[str, Any] = {}
    
    class Config:
        schema_extra = {
            "example": {
                "analysis_id": 12345,
                "credibility_score": "not_credible",
                "confidence_score": 0.92,
                "processing_time_ms": 5430,
                "detailed_explanation": "This content shows multiple indicators of misinformation including unverified claims, emotional manipulation, and absence of credible sources.",
                "cultural_metaphor": "This claim spreads like 'jungle fire' - fast but without substance, leaving only smoke and confusion behind.",
                "highlighted_elements": [
                    {
                        "text": "thousands feared dead",
                        "start_position": 45,
                        "end_position": 65,
                        "concern_type": "unverified_claim",
                        "severity": "high",
                        "explanation": "No official casualty count has been released"
                    }
                ],
                "red_flags_detected": [
                    {
                        "flag_type": "sensational_language",
                        "description": "Use of alarming language without verification",
                        "severity": "high",
                        "evidence": ["thousands feared dead", "major earthquake"]
                    }
                ],
                "created_at": "2024-01-15T10:30:00Z"
            }
        }


class ExpertReportResponse(BaseModel):
    """Response schema for expert forensic report."""
    
    analysis_id: int
    report_format: str  # pdf, csv, json
    download_url: str
    expires_at: datetime
    file_size_bytes: int
    contains_raw_data: bool


class MediaAnalysisResponse(BaseAnalysisResponse):
    """Response schema for media content analysis."""
    
    content_type: ContentTypeEnum
    file_path: str
    deepfake_detected: Optional[bool] = None
    deepfake_confidence: Optional[float] = None
    manipulation_detected: Optional[bool] = None
    extracted_text: Optional[str] = None
    visual_elements: List[Dict[str, Any]] = []
    technical_metadata: Dict[str, Any] = {}


class AnalysisStatusResponse(BaseModel):
    """Response schema for analysis status polling."""
    
    analysis_id: int
    status: str  # pending, processing, completed, failed
    progress_percentage: int
    estimated_completion: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class AnalysisHistoryItem(BaseModel):
    """Schema for individual analysis history item."""
    
    id: int
    content_type: ContentTypeEnum
    credibility_score: Optional[CredibilityScoreEnum] = None
    confidence_score: Optional[float] = None
    status: str
    created_at: datetime
    processing_time_ms: Optional[int] = None
    brief_summary: Optional[str] = None


class AnalysisHistoryResponse(BaseModel):
    """Response schema for user analysis history."""
    
    analyses: List[AnalysisHistoryItem]
    total: int
    limit: int
    offset: int
    has_more: bool
    
    @validator('has_more', always=True)
    def calculate_has_more(cls, v, values):
        """Calculate if there are more results."""
        total = values.get('total', 0)
        offset = values.get('offset', 0)
        limit = values.get('limit', 20)
        return (offset + limit) < total


# Specialized schemas for different content types
class TextAnalysisRequest(ContentAnalysisRequest):
    """Specialized request for text analysis."""
    
    content_type: ContentTypeEnum = ContentTypeEnum.TEXT
    check_grammar: bool = True
    analyze_style: bool = True
    detect_bias: bool = True


class URLAnalysisRequest(ContentAnalysisRequest):
    """Specialized request for URL analysis."""
    
    content_type: ContentTypeEnum = ContentTypeEnum.URL
    check_domain_reputation: bool = True
    analyze_page_structure: bool = True
    extract_metadata: bool = True


class BatchAnalysisRequest(BaseModel):
    """Request schema for batch analysis of multiple content items."""
    
    items: List[ContentAnalysisRequest]
    priority: str = "normal"  # low, normal, high
    callback_url: Optional[HttpUrl] = None
    
    @validator('items')
    def validate_batch_size(cls, v):
        """Validate batch size limits."""
        if len(v) == 0:
            raise ValueError('Batch must contain at least one item')
        if len(v) > 100:  # Configurable limit
            raise ValueError('Batch size cannot exceed 100 items')
        return v


class BatchAnalysisResponse(BaseModel):
    """Response schema for batch analysis."""
    
    batch_id: str
    total_items: int
    estimated_completion: str
    status_check_url: str
    created_at: datetime


# Error schemas
class AnalysisError(BaseModel):
    """Schema for analysis error responses."""
    
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    retry_after_seconds: Optional[int] = None


class ContentAnalysisResponse(BaseModel):
    """Generic response schema that can adapt to different analysis types."""
    
    analysis_id: int
    content_type: ContentTypeEnum
    analysis_mode: AnalysisModeEnum
    result: Union[QuickScanResponse, DeeperDiveResponse, MediaAnalysisResponse]
    metadata: Dict[str, Any] = {}
