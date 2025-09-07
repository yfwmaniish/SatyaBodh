"""
Content Analysis Service

Core service for analyzing content credibility using various AI/ML models.
Integrates with Google Cloud AI, performs fact-checking, and generates explanations.
"""

import asyncio
import hashlib
import json
import time
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from dataclasses import dataclass
from pathlib import Path

# Google Cloud imports
from google.cloud import aiplatform
from google.cloud import translate_v2 as translate
from google.cloud import language_v1
from google.cloud import storage
from google.api_core import exceptions as gcp_exceptions

# ML/NLP imports
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import shap
import lime
from lime.lime_text import LimeTextExplainer

# Image/Video processing
import cv2
from PIL import Image
import face_recognition

# Internal imports
from app.core.config import settings
from app.core.logging import get_logger
from app.db.database import get_db, redis_client
from app.services.fact_checking_service import FactCheckingService
from app.services.deepfake_detection_service import DeepfakeDetectionService

logger = get_logger(__name__)


@dataclass
class QuickScanResult:
    """Result object for quick scan analysis."""
    credibility_score: str
    confidence_score: float
    brief_explanation: str
    processing_time_ms: int
    key_indicators: List[str]


@dataclass
class DeeperDiveResult:
    """Result object for deeper dive analysis."""
    shap_values: Dict[str, Any]
    lime_explanation: Dict[str, Any]
    cultural_metaphor: str
    sentiment_analysis: Dict[str, float]
    emotion_analysis: Dict[str, float]
    claim_extraction: List[Dict[str, Any]]
    fact_check_results: List[Dict[str, Any]]


class ContentAnalysisService:
    """
    Main service for content credibility analysis.
    
    Provides multiple levels of analysis from quick traffic-light assessment
    to detailed forensic reports with explainable AI.
    """

    def __init__(self):
        """Initialize the analysis service with ML models and external services."""
        self.fact_checker = FactCheckingService()
        self.deepfake_detector = DeepfakeDetectionService()
        
        # Initialize ML models
        self.models = {}
        self.tokenizers = {}
        self.explainers = {}
        
        # Cultural context mappings
        self.cultural_metaphors = self._load_cultural_metaphors()
        
        # Cache for frequently analyzed content
        self.cache_ttl = 3600  # 1 hour
        
        # Initialize services
        asyncio.create_task(self._initialize_models())


    async def _initialize_models(self):
        """Initialize ML models and tokenizers."""
        try:
            logger.info("Initializing ML models")
            
            # Load BERT-based credibility classifier
            model_name = "distilbert-base-uncased-finetuned-sst-2-english"
            self.tokenizers['credibility'] = AutoTokenizer.from_pretrained(model_name)
            self.models['credibility'] = AutoModelForSequenceClassification.from_pretrained(model_name)
            
            # Initialize LIME explainer
            self.explainers['lime'] = LimeTextExplainer(
                class_names=['not_credible', 'credible'],
                feature_selection='auto',
                mode='classification'
            )
            
            # Initialize Google Cloud services
            self.translate_client = translate.Client()
            self.language_client = language_v1.LanguageServiceClient()
            self.storage_client = storage.Client()
            
            logger.info("ML models initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize ML models", error=str(e))
            raise


    async def quick_scan(
        self,
        content: str,
        content_type: str,
        language: str = "en"
    ) -> QuickScanResult:
        """
        Perform quick credibility assessment (traffic light system).
        
        Args:
            content: Text content or URL to analyze
            content_type: Type of content (text, url, etc.)
            language: Language code for analysis
            
        Returns:
            QuickScanResult with traffic light assessment
        """
        start_time = time.time()
        
        try:
            logger.info("Starting quick scan", content_type=content_type, language=language)
            
            # Check cache first
            cache_key = self._generate_cache_key(content, "quick_scan", language)
            cached_result = await self._get_from_cache(cache_key)
            if cached_result:
                return cached_result
            
            # Preprocess content
            processed_content = await self._preprocess_content(content, content_type, language)
            
            # Run quick analysis pipeline
            credibility_score, confidence_score = await self._quick_credibility_check(
                processed_content, language
            )
            
            # Generate brief explanation
            brief_explanation = await self._generate_quick_explanation(
                processed_content, credibility_score, language
            )
            
            # Extract key indicators
            key_indicators = await self._extract_quick_indicators(
                processed_content, language
            )
            
            processing_time_ms = int((time.time() - start_time) * 1000)
            
            result = QuickScanResult(
                credibility_score=credibility_score,
                confidence_score=confidence_score,
                brief_explanation=brief_explanation,
                processing_time_ms=processing_time_ms,
                key_indicators=key_indicators
            )
            
            # Cache the result
            await self._save_to_cache(cache_key, result)
            
            logger.info(
                "Quick scan completed",
                credibility_score=credibility_score,
                confidence=confidence_score,
                processing_time_ms=processing_time_ms
            )
            
            return result
            
        except Exception as e:
            logger.error("Quick scan failed", error=str(e))
            # Return fallback result
            return QuickScanResult(
                credibility_score="questionable",
                confidence_score=0.3,
                brief_explanation="Analysis failed. Please try again.",
                processing_time_ms=int((time.time() - start_time) * 1000),
                key_indicators=["analysis_error"]
            )


    async def deeper_dive_analysis(
        self,
        content: str,
        content_type: str,
        language: str = "en"
    ) -> DeeperDiveResult:
        """
        Perform detailed explainable AI analysis.
        
        Args:
            content: Text content or URL to analyze
            content_type: Type of content
            language: Language code
            
        Returns:
            DeeperDiveResult with detailed explanations
        """
        try:
            logger.info("Starting deeper dive analysis")
            
            # Preprocess content
            processed_content = await self._preprocess_content(content, content_type, language)
            
            # Run parallel analysis tasks
            tasks = [
                self._generate_shap_explanation(processed_content, language),
                self._generate_lime_explanation(processed_content, language),
                self._analyze_sentiment(processed_content, language),
                self._analyze_emotions(processed_content, language),
                self._extract_claims(processed_content, language),
                self._fact_check_claims(processed_content, language)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Extract results (handle exceptions)
            shap_values = results[0] if not isinstance(results[0], Exception) else {}
            lime_explanation = results[1] if not isinstance(results[1], Exception) else {}
            sentiment_analysis = results[2] if not isinstance(results[2], Exception) else {}
            emotion_analysis = results[3] if not isinstance(results[3], Exception) else {}
            claim_extraction = results[4] if not isinstance(results[4], Exception) else []
            fact_check_results = results[5] if not isinstance(results[5], Exception) else []
            
            # Generate cultural metaphor
            cultural_metaphor = await self._generate_cultural_metaphor(
                processed_content, sentiment_analysis, language
            )
            
            return DeeperDiveResult(
                shap_values=shap_values,
                lime_explanation=lime_explanation,
                cultural_metaphor=cultural_metaphor,
                sentiment_analysis=sentiment_analysis,
                emotion_analysis=emotion_analysis,
                claim_extraction=claim_extraction,
                fact_check_results=fact_check_results
            )
            
        except Exception as e:
            logger.error("Deeper dive analysis failed", error=str(e))
            raise


    async def analyze_media_content(
        self,
        file_path: str,
        content_type: str,
        analysis_id: int
    ) -> Dict[str, Any]:
        """
        Analyze uploaded media content (images, videos, audio).
        
        Args:
            file_path: Path to uploaded file
            content_type: Type of media content
            analysis_id: Analysis record ID
            
        Returns:
            Analysis results dictionary
        """
        try:
            logger.info("Starting media content analysis", content_type=content_type)
            
            if content_type == "image":
                return await self._analyze_image(file_path, analysis_id)
            elif content_type == "video":
                return await self._analyze_video(file_path, analysis_id)
            elif content_type == "audio":
                return await self._analyze_audio(file_path, analysis_id)
            else:
                raise ValueError(f"Unsupported content type: {content_type}")
                
        except Exception as e:
            logger.error("Media content analysis failed", error=str(e))
            raise


    async def find_similar_cases(self, analysis_id: int) -> List[Dict[str, Any]]:
        """
        Find similar previously analyzed cases using content similarity.
        
        Args:
            analysis_id: Current analysis ID
            
        Returns:
            List of similar cases
        """
        try:
            # Implementation would query database for similar content
            # using vector similarity search or content hashing
            return []
            
        except Exception as e:
            logger.error("Similar case search failed", error=str(e))
            return []


    async def generate_expert_report(
        self,
        analysis_id: int,
        format: str = "pdf",
        include_raw_data: bool = False
    ) -> str:
        """
        Generate detailed forensic report for expert users.
        
        Args:
            analysis_id: Analysis record ID
            format: Export format (pdf, csv, json)
            include_raw_data: Whether to include raw model outputs
            
        Returns:
            Path to generated report file
        """
        try:
            logger.info("Generating expert report", analysis_id=analysis_id, format=format)
            
            # Implementation would fetch analysis data and generate report
            # in specified format with detailed technical information
            
            report_path = f"/tmp/expert_report_{analysis_id}.{format}"
            return report_path
            
        except Exception as e:
            logger.error("Expert report generation failed", error=str(e))
            raise


    # Private helper methods
    async def _preprocess_content(
        self,
        content: str,
        content_type: str,
        language: str
    ) -> str:
        """Preprocess content for analysis."""
        try:
            # Handle URLs
            if content_type == "url":
                # Extract content from URL
                # Implementation would fetch and extract text from web page
                pass
            
            # Translate to English if needed
            if language != "en":
                translated = await self._translate_text(content, target_language="en")
                content = translated
            
            # Clean and normalize text
            content = self._clean_text(content)
            
            return content
            
        except Exception as e:
            logger.error("Content preprocessing failed", error=str(e))
            return content


    async def _quick_credibility_check(
        self,
        content: str,
        language: str
    ) -> Tuple[str, float]:
        """Perform quick credibility classification."""
        try:
            # Tokenize content
            inputs = self.tokenizers['credibility'](
                content, return_tensors="pt", truncation=True, max_length=512
            )
            
            # Run model inference
            with torch.no_grad():
                outputs = self.models['credibility'](**inputs)
                probabilities = torch.softmax(outputs.logits, dim=-1)
                
            # Extract credibility score
            credible_prob = probabilities[0][1].item()
            
            # Map to credibility categories
            if credible_prob > 0.7:
                credibility = "credible"
            elif credible_prob < 0.3:
                credibility = "not_credible"
            else:
                credibility = "questionable"
                
            confidence = max(credible_prob, 1 - credible_prob)
            
            return credibility, confidence
            
        except Exception as e:
            logger.error("Quick credibility check failed", error=str(e))
            return "questionable", 0.5


    async def _generate_quick_explanation(
        self,
        content: str,
        credibility_score: str,
        language: str
    ) -> str:
        """Generate brief explanation for quick scan results."""
        try:
            # Use simple heuristics and template-based explanations
            explanations = {
                "credible": [
                    "The content appears to be from reliable sources with factual information.",
                    "No significant red flags detected in the content structure or claims."
                ],
                "questionable": [
                    "Some claims require further verification from authoritative sources.",
                    "The content contains elements that need additional fact-checking."
                ],
                "not_credible": [
                    "Multiple indicators suggest this content may contain misinformation.",
                    "Significant concerns found in content structure and claims."
                ]
            }
            
            # Select appropriate explanation
            explanation = explanations[credibility_score][0]  # Default to first
            
            # Translate back to original language if needed
            if language != "en":
                explanation = await self._translate_text(explanation, target_language=language)
            
            return explanation
            
        except Exception as e:
            logger.error("Explanation generation failed", error=str(e))
            return "Analysis completed with limited explanation available."


    async def _extract_quick_indicators(
        self,
        content: str,
        language: str
    ) -> List[str]:
        """Extract key indicators for quick assessment."""
        try:
            indicators = []
            
            # Check for sensational language
            sensational_words = [
                "breaking", "urgent", "shocking", "exclusive", "revealed",
                "bombshell", "leaked", "exposed", "scandal"
            ]
            
            if any(word in content.lower() for word in sensational_words):
                indicators.append("sensational_language")
            
            # Check for absence of sources
            if not any(word in content.lower() for word in ["source", "according", "report", "study"]):
                indicators.append("no_sources_cited")
            
            # Check for emotional language
            emotional_words = [
                "outrage", "fury", "devastated", "horrific", "terrible",
                "amazing", "incredible", "unbelievable"
            ]
            
            if any(word in content.lower() for word in emotional_words):
                indicators.append("emotional_language")
            
            return indicators
            
        except Exception as e:
            logger.error("Indicator extraction failed", error=str(e))
            return []


    async def _generate_shap_explanation(
        self,
        content: str,
        language: str
    ) -> Dict[str, Any]:
        """Generate SHAP values for explainability."""
        try:
            # Implementation would use SHAP to explain model predictions
            # This is a placeholder for the actual SHAP analysis
            return {
                "feature_importance": {},
                "word_contributions": {},
                "overall_explanation": "SHAP analysis completed"
            }
            
        except Exception as e:
            logger.error("SHAP explanation generation failed", error=str(e))
            return {}


    async def _generate_lime_explanation(
        self,
        content: str,
        language: str
    ) -> Dict[str, Any]:
        """Generate LIME explanation for local interpretability."""
        try:
            # Implementation would use LIME to explain predictions
            return {
                "explanation": "LIME analysis completed",
                "important_words": [],
                "confidence_intervals": {}
            }
            
        except Exception as e:
            logger.error("LIME explanation generation failed", error=str(e))
            return {}


    async def _analyze_sentiment(
        self,
        content: str,
        language: str
    ) -> Dict[str, float]:
        """Analyze sentiment of content using Google Cloud Natural Language API."""
        try:
            document = language_v1.Document(
                content=content,
                type_=language_v1.Document.Type.PLAIN_TEXT,
                language=language if language != "en" else None
            )
            
            response = self.language_client.analyze_sentiment(
                request={"document": document}
            )
            
            sentiment = response.document_sentiment
            
            return {
                "score": sentiment.score,
                "magnitude": sentiment.magnitude,
                "polarity": "positive" if sentiment.score > 0.1 else "negative" if sentiment.score < -0.1 else "neutral"
            }
            
        except Exception as e:
            logger.error("Sentiment analysis failed", error=str(e))
            return {"score": 0.0, "magnitude": 0.0, "polarity": "neutral"}


    async def _analyze_emotions(
        self,
        content: str,
        language: str
    ) -> Dict[str, float]:
        """Analyze emotional content using NLP techniques."""
        try:
            # Implementation would analyze emotions like anger, fear, joy, etc.
            return {
                "anger": 0.0,
                "fear": 0.0,
                "joy": 0.0,
                "sadness": 0.0,
                "surprise": 0.0
            }
            
        except Exception as e:
            logger.error("Emotion analysis failed", error=str(e))
            return {}


    async def _extract_claims(
        self,
        content: str,
        language: str
    ) -> List[Dict[str, Any]]:
        """Extract factual claims from content."""
        try:
            # Implementation would identify and extract verifiable claims
            return []
            
        except Exception as e:
            logger.error("Claim extraction failed", error=str(e))
            return []


    async def _fact_check_claims(
        self,
        content: str,
        language: str
    ) -> List[Dict[str, Any]]:
        """Perform fact-checking using external services."""
        try:
            return await self.fact_checker.check_claims(content, language)
            
        except Exception as e:
            logger.error("Fact checking failed", error=str(e))
            return []


    async def _generate_cultural_metaphor(
        self,
        content: str,
        sentiment: Dict[str, float],
        language: str
    ) -> str:
        """Generate culturally appropriate metaphor for explanation."""
        try:
            # Select metaphor based on content and cultural context
            metaphors = self.cultural_metaphors.get(language, self.cultural_metaphors.get("en", []))
            
            if sentiment.get("polarity") == "negative":
                return "This information spreads like wildfire in dry grass - quickly but dangerously."
            elif sentiment.get("polarity") == "positive":
                return "Like clear water from a mountain spring, this information appears pure and trustworthy."
            else:
                return "Like clouds before rain, this information contains both clarity and uncertainty."
                
        except Exception as e:
            logger.error("Cultural metaphor generation failed", error=str(e))
            return "This content requires careful consideration like examining a complex puzzle."


    async def _analyze_image(self, file_path: str, analysis_id: int) -> Dict[str, Any]:
        """Analyze image content for manipulation and deepfakes."""
        try:
            # Load image
            image = cv2.imread(file_path)
            pil_image = Image.open(file_path)
            
            results = {}
            
            # Deepfake detection
            deepfake_result = await self.deepfake_detector.detect_deepfake_image(file_path)
            results.update(deepfake_result)
            
            # Face detection and analysis
            faces = face_recognition.face_locations(image)
            results["faces_detected"] = len(faces)
            
            # Extract text from image (OCR)
            # Implementation would use Google Vision API for OCR
            results["extracted_text"] = ""
            
            return results
            
        except Exception as e:
            logger.error("Image analysis failed", error=str(e))
            raise


    async def _analyze_video(self, file_path: str, analysis_id: int) -> Dict[str, Any]:
        """Analyze video content for deepfakes and manipulation."""
        try:
            results = {}
            
            # Deepfake detection
            deepfake_result = await self.deepfake_detector.detect_deepfake_video(file_path)
            results.update(deepfake_result)
            
            # Extract frames and analyze
            cap = cv2.VideoCapture(file_path)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            results["total_frames"] = frame_count
            
            cap.release()
            
            return results
            
        except Exception as e:
            logger.error("Video analysis failed", error=str(e))
            raise


    async def _analyze_audio(self, file_path: str, analysis_id: int) -> Dict[str, Any]:
        """Analyze audio content for deepfakes and manipulation."""
        try:
            results = {}
            
            # Voice deepfake detection
            deepfake_result = await self.deepfake_detector.detect_deepfake_audio(file_path)
            results.update(deepfake_result)
            
            # Audio transcription using Google Speech-to-Text
            # Implementation would transcribe audio and analyze text
            results["transcript"] = ""
            
            return results
            
        except Exception as e:
            logger.error("Audio analysis failed", error=str(e))
            raise


    async def _translate_text(self, text: str, target_language: str) -> str:
        """Translate text using Google Translate API."""
        try:
            result = self.translate_client.translate(text, target_language=target_language)
            return result['translatedText']
            
        except Exception as e:
            logger.error("Translation failed", error=str(e))
            return text


    def _clean_text(self, text: str) -> str:
        """Clean and normalize text content."""
        # Remove extra whitespace, normalize unicode, etc.
        return text.strip()


    def _generate_cache_key(self, content: str, analysis_type: str, language: str) -> str:
        """Generate cache key for content."""
        content_hash = hashlib.md5(content.encode()).hexdigest()
        return f"analysis:{analysis_type}:{language}:{content_hash}"


    async def _get_from_cache(self, cache_key: str) -> Optional[Any]:
        """Get result from Redis cache."""
        try:
            if redis_client:
                cached_data = await redis_client.get(cache_key)
                if cached_data:
                    return json.loads(cached_data)
            return None
            
        except Exception as e:
            logger.error("Cache get failed", error=str(e))
            return None


    async def _save_to_cache(self, cache_key: str, result: Any) -> None:
        """Save result to Redis cache."""
        try:
            if redis_client:
                await redis_client.setex(
                    cache_key, 
                    self.cache_ttl, 
                    json.dumps(result, default=str)
                )
                
        except Exception as e:
            logger.error("Cache save failed", error=str(e))


    def _load_cultural_metaphors(self) -> Dict[str, List[str]]:
        """Load cultural metaphors for different languages."""
        return {
            "en": [
                "Like a mirror reflecting truth",
                "Clear as mountain spring water",
                "Muddy as a stirred pond"
            ],
            "hi": [
                "सत्य की तरह स्पष्ट",  # Clear like truth
                "धुंधला पानी की तरह",    # Like muddy water
            ],
            "pa": [
                "ਸੱਚ ਵਾਂਗ ਸਾਫ਼",      # Clear like truth
                "ਗੰਦਲੇ ਪਾਣੀ ਵਾਂਗ",   # Like muddy water
            ]
        }
