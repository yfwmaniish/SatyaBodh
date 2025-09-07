"""
Content Analyzer - AI/ML Pipeline

Main orchestrator for the AI/ML pipeline that handles content analysis
including NLP, computer vision, and explainable AI components.
"""

import asyncio
import numpy as np
import torch
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
import cv2
from PIL import Image
import librosa

# ML/AI imports
from transformers import (
    AutoTokenizer, AutoModelForSequenceClassification,
    pipeline, AutoModel
)
import shap
import lime
from lime.lime_text import LimeTextExplainer
from lime.lime_image import LimeImageExplainer
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd

# Google Cloud AI
from google.cloud import language_v1
from google.cloud import vision
from google.cloud import videointelligence
from google.cloud import speech

from app.core.config import settings
from app.core.logging import get_logger
from app.ml.models.credibility_classifier import CredibilityClassifier
from app.ml.models.deepfake_detector import DeepfakeDetector
from app.ml.models.bias_detector import BiasDetector
from app.ml.explainers.shap_explainer import SHAPExplainer
from app.ml.explainers.lime_explainer import LIMEExplainer
from app.ml.utils.text_preprocessor import TextPreprocessor
from app.ml.utils.feature_extractor import FeatureExtractor

logger = get_logger(__name__)


@dataclass
class AnalysisResult:
    """Comprehensive analysis result."""
    credibility_score: float
    confidence: float
    explanation: Dict[str, Any]
    features: Dict[str, Any]
    metadata: Dict[str, Any]


class ContentAnalyzer:
    """
    Main AI/ML pipeline for content analysis.
    
    Orchestrates multiple AI models and provides explainable results
    for different types of content (text, images, videos, audio).
    """

    def __init__(self):
        """Initialize the content analyzer with all ML components."""
        self.models_loaded = False
        
        # Core ML models
        self.credibility_classifier = None
        self.deepfake_detector = None
        self.bias_detector = None
        
        # Explainability components
        self.shap_explainer = None
        self.lime_explainer = None
        
        # Preprocessors and feature extractors
        self.text_preprocessor = None
        self.feature_extractor = None
        
        # Google Cloud clients
        self.language_client = None
        self.vision_client = None
        self.video_client = None
        self.speech_client = None
        
        # NLP models
        self.nlp_models = {}
        
        # Initialize everything
        asyncio.create_task(self._initialize_pipeline())

    async def _initialize_pipeline(self):
        """Initialize all ML models and components."""
        try:
            logger.info("Initializing AI/ML pipeline")
            
            # Initialize preprocessors
            self.text_preprocessor = TextPreprocessor()
            self.feature_extractor = FeatureExtractor()
            
            # Initialize core models
            self.credibility_classifier = CredibilityClassifier()
            self.deepfake_detector = DeepfakeDetector()
            self.bias_detector = BiasDetector()
            
            # Initialize explainers
            self.shap_explainer = SHAPExplainer()
            self.lime_explainer = LIMEExplainer()
            
            # Load NLP models
            await self._load_nlp_models()
            
            # Initialize Google Cloud clients
            self._initialize_gcp_clients()
            
            self.models_loaded = True
            logger.info("AI/ML pipeline initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize AI/ML pipeline", error=str(e))
            raise

    async def _load_nlp_models(self):
        """Load NLP models for different languages."""
        try:
            # Load multilingual models
            models_config = {
                'en': 'distilbert-base-uncased',
                'multilingual': 'distilbert-base-multilingual-cased',
                'hindi': 'ai4bharat/indic-bert',
                'sentiment': 'cardiffnlp/twitter-roberta-base-sentiment-latest'
            }
            
            for model_name, model_path in models_config.items():
                try:
                    tokenizer = AutoTokenizer.from_pretrained(model_path)
                    model = AutoModel.from_pretrained(model_path)
                    self.nlp_models[model_name] = {
                        'tokenizer': tokenizer,
                        'model': model
                    }
                    logger.info(f"Loaded NLP model: {model_name}")
                except Exception as e:
                    logger.warning(f"Failed to load model {model_name}", error=str(e))
            
            # Load spaCy models for different languages
            try:
                self.nlp_models['spacy_en'] = spacy.load('en_core_web_sm')
            except OSError:
                logger.warning("spaCy English model not found, using fallback")
                self.nlp_models['spacy_en'] = None
                
        except Exception as e:
            logger.error("Failed to load NLP models", error=str(e))

    def _initialize_gcp_clients(self):
        """Initialize Google Cloud AI clients."""
        try:
            self.language_client = language_v1.LanguageServiceClient()
            self.vision_client = vision.ImageAnnotatorClient()
            self.video_client = videointelligence.VideoIntelligenceServiceClient()
            self.speech_client = speech.SpeechClient()
            logger.info("Google Cloud AI clients initialized")
        except Exception as e:
            logger.warning("Failed to initialize GCP clients", error=str(e))

    async def analyze_text(
        self,
        text: str,
        language: str = "en",
        analysis_mode: str = "standard"
    ) -> AnalysisResult:
        """
        Comprehensive text analysis pipeline.
        
        Args:
            text: Input text to analyze
            language: Language code
            analysis_mode: Analysis depth (quick, standard, deep)
            
        Returns:
            AnalysisResult with credibility assessment and explanations
        """
        try:
            logger.info("Starting text analysis", language=language, mode=analysis_mode)
            
            if not self.models_loaded:
                raise RuntimeError("ML pipeline not initialized")
            
            # Preprocess text
            processed_text = await self.text_preprocessor.preprocess(text, language)
            
            # Extract features
            features = await self.feature_extractor.extract_text_features(
                processed_text, language
            )
            
            # Run credibility analysis
            credibility_result = await self.credibility_classifier.predict(
                processed_text, features, language
            )
            
            # Run bias detection
            bias_result = await self.bias_detector.analyze_text(
                processed_text, language
            )
            
            # Generate explanations based on analysis mode
            explanation = {}
            if analysis_mode in ["standard", "deep"]:
                explanation.update(await self._generate_text_explanations(
                    processed_text, credibility_result, features, analysis_mode
                ))
            
            # Sentiment and emotion analysis
            sentiment_emotion = await self._analyze_sentiment_emotion(
                processed_text, language
            )
            
            return AnalysisResult(
                credibility_score=credibility_result['score'],
                confidence=credibility_result['confidence'],
                explanation={
                    **explanation,
                    'bias_analysis': bias_result,
                    'sentiment_emotion': sentiment_emotion,
                    'linguistic_features': features['linguistic'],
                    'cultural_context': features.get('cultural', {})
                },
                features=features,
                metadata={
                    'language': language,
                    'analysis_mode': analysis_mode,
                    'processing_time': credibility_result.get('processing_time', 0),
                    'model_version': '1.0'
                }
            )
            
        except Exception as e:
            logger.error("Text analysis failed", error=str(e))
            raise

    async def analyze_image(
        self,
        image_path: str,
        analysis_mode: str = "standard"
    ) -> AnalysisResult:
        """
        Comprehensive image analysis pipeline.
        
        Args:
            image_path: Path to image file
            analysis_mode: Analysis depth
            
        Returns:
            AnalysisResult with manipulation detection and explanations
        """
        try:
            logger.info("Starting image analysis", path=image_path, mode=analysis_mode)
            
            # Load image
            image = cv2.imread(image_path)
            pil_image = Image.open(image_path)
            
            # Extract features
            features = await self.feature_extractor.extract_image_features(image)
            
            # Run deepfake/manipulation detection
            manipulation_result = await self.deepfake_detector.analyze_image(
                image_path, features
            )
            
            # OCR and text extraction
            extracted_text = await self._extract_text_from_image(image_path)
            text_analysis = None
            if extracted_text.strip():
                text_analysis = await self.analyze_text(
                    extracted_text, analysis_mode="quick"
                )
            
            # Generate explanations
            explanation = {}
            if analysis_mode in ["standard", "deep"]:
                explanation = await self._generate_image_explanations(
                    image, manipulation_result, features, analysis_mode
                )
            
            return AnalysisResult(
                credibility_score=manipulation_result['credibility_score'],
                confidence=manipulation_result['confidence'],
                explanation={
                    **explanation,
                    'manipulation_indicators': manipulation_result['indicators'],
                    'extracted_text_analysis': text_analysis,
                    'visual_features': features['visual']
                },
                features=features,
                metadata={
                    'analysis_mode': analysis_mode,
                    'image_dimensions': f"{image.shape[1]}x{image.shape[0]}",
                    'has_extracted_text': bool(extracted_text.strip()),
                    'model_version': '1.0'
                }
            )
            
        except Exception as e:
            logger.error("Image analysis failed", error=str(e))
            raise

    async def analyze_video(
        self,
        video_path: str,
        analysis_mode: str = "standard"
    ) -> AnalysisResult:
        """
        Comprehensive video analysis pipeline.
        
        Args:
            video_path: Path to video file
            analysis_mode: Analysis depth
            
        Returns:
            AnalysisResult with deepfake detection and temporal analysis
        """
        try:
            logger.info("Starting video analysis", path=video_path, mode=analysis_mode)
            
            # Extract video metadata and frames
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = frame_count / fps if fps > 0 else 0
            
            # Sample frames for analysis
            sample_frames = await self._sample_video_frames(cap, frame_count)
            cap.release()
            
            # Analyze sampled frames
            frame_results = []
            for frame_idx, frame in sample_frames:
                frame_features = await self.feature_extractor.extract_image_features(frame)
                frame_result = await self.deepfake_detector.analyze_image_array(
                    frame, frame_features
                )
                frame_result['frame_index'] = frame_idx
                frame_results.append(frame_result)
            
            # Temporal consistency analysis
            temporal_analysis = await self._analyze_temporal_consistency(frame_results)
            
            # Overall video assessment
            overall_score = np.mean([r['credibility_score'] for r in frame_results])
            overall_confidence = np.mean([r['confidence'] for r in frame_results])
            
            # Generate explanations
            explanation = {}
            if analysis_mode in ["standard", "deep"]:
                explanation = await self._generate_video_explanations(
                    frame_results, temporal_analysis, analysis_mode
                )
            
            return AnalysisResult(
                credibility_score=overall_score,
                confidence=overall_confidence,
                explanation={
                    **explanation,
                    'temporal_analysis': temporal_analysis,
                    'frame_analysis': frame_results,
                    'video_metadata': {
                        'fps': fps,
                        'duration': duration,
                        'frame_count': frame_count
                    }
                },
                features={'video_features': await self._extract_video_features(video_path)},
                metadata={
                    'analysis_mode': analysis_mode,
                    'frames_analyzed': len(frame_results),
                    'duration_seconds': duration,
                    'model_version': '1.0'
                }
            )
            
        except Exception as e:
            logger.error("Video analysis failed", error=str(e))
            raise

    async def analyze_audio(
        self,
        audio_path: str,
        analysis_mode: str = "standard"
    ) -> AnalysisResult:
        """
        Comprehensive audio analysis pipeline.
        
        Args:
            audio_path: Path to audio file
            analysis_mode: Analysis depth
            
        Returns:
            AnalysisResult with voice cloning detection and analysis
        """
        try:
            logger.info("Starting audio analysis", path=audio_path, mode=analysis_mode)
            
            # Load audio
            audio, sr = librosa.load(audio_path, sr=None)
            duration = len(audio) / sr
            
            # Extract audio features
            features = await self.feature_extractor.extract_audio_features(audio, sr)
            
            # Voice cloning detection
            voice_analysis = await self.deepfake_detector.analyze_audio(
                audio_path, features
            )
            
            # Speech-to-text and analyze transcript
            transcript = await self._transcribe_audio(audio_path)
            text_analysis = None
            if transcript.strip():
                text_analysis = await self.analyze_text(
                    transcript, analysis_mode="quick"
                )
            
            # Generate explanations
            explanation = {}
            if analysis_mode in ["standard", "deep"]:
                explanation = await self._generate_audio_explanations(
                    voice_analysis, features, analysis_mode
                )
            
            return AnalysisResult(
                credibility_score=voice_analysis['credibility_score'],
                confidence=voice_analysis['confidence'],
                explanation={
                    **explanation,
                    'voice_analysis': voice_analysis['indicators'],
                    'transcript_analysis': text_analysis,
                    'audio_features': features['spectral']
                },
                features=features,
                metadata={
                    'analysis_mode': analysis_mode,
                    'duration_seconds': duration,
                    'sample_rate': sr,
                    'has_transcript': bool(transcript.strip()),
                    'model_version': '1.0'
                }
            )
            
        except Exception as e:
            logger.error("Audio analysis failed", error=str(e))
            raise

    # Helper methods for specific analysis components
    async def _generate_text_explanations(
        self,
        text: str,
        credibility_result: Dict,
        features: Dict,
        analysis_mode: str
    ) -> Dict[str, Any]:
        """Generate comprehensive text explanations."""
        explanations = {}
        
        try:
            if analysis_mode == "deep":
                # SHAP explanations
                shap_result = await self.shap_explainer.explain_text(
                    text, self.credibility_classifier.model
                )
                explanations['shap_values'] = shap_result
                
                # LIME explanations
                lime_result = await self.lime_explainer.explain_text(
                    text, self.credibility_classifier.predict_proba
                )
                explanations['lime_explanation'] = lime_result
            
            # Feature importance
            explanations['feature_importance'] = {
                'readability': features['linguistic'].get('readability', 0),
                'sentiment_polarity': features['linguistic'].get('sentiment', 0),
                'named_entities': len(features['linguistic'].get('entities', [])),
                'source_indicators': features['credibility'].get('source_count', 0)
            }
            
            # Cultural context explanation
            if features.get('cultural'):
                explanations['cultural_analysis'] = await self._generate_cultural_explanation(
                    text, features['cultural']
                )
                
        except Exception as e:
            logger.error("Failed to generate text explanations", error=str(e))
            
        return explanations

    async def _generate_image_explanations(
        self,
        image: np.ndarray,
        manipulation_result: Dict,
        features: Dict,
        analysis_mode: str
    ) -> Dict[str, Any]:
        """Generate comprehensive image explanations."""
        explanations = {}
        
        try:
            if analysis_mode == "deep":
                # LIME for images
                lime_result = await self.lime_explainer.explain_image(
                    image, self.deepfake_detector.predict_image
                )
                explanations['lime_image_explanation'] = lime_result
            
            # Visual feature analysis
            explanations['visual_analysis'] = {
                'compression_artifacts': features['technical'].get('compression_score', 0),
                'noise_patterns': features['technical'].get('noise_score', 0),
                'edge_consistency': features['technical'].get('edge_score', 0),
                'color_distribution': features['visual'].get('color_histogram', {})
            }
            
        except Exception as e:
            logger.error("Failed to generate image explanations", error=str(e))
            
        return explanations

    async def _generate_video_explanations(
        self,
        frame_results: List[Dict],
        temporal_analysis: Dict,
        analysis_mode: str
    ) -> Dict[str, Any]:
        """Generate comprehensive video explanations."""
        explanations = {}
        
        try:
            explanations['temporal_consistency'] = {
                'frame_variance': temporal_analysis.get('variance', 0),
                'inconsistent_frames': temporal_analysis.get('inconsistent_count', 0),
                'smooth_transitions': temporal_analysis.get('smooth_ratio', 1.0)
            }
            
            explanations['frame_analysis_summary'] = {
                'suspicious_frame_count': len([r for r in frame_results if r['credibility_score'] < 0.5]),
                'average_confidence': np.mean([r['confidence'] for r in frame_results]),
                'detection_patterns': await self._analyze_detection_patterns(frame_results)
            }
            
        except Exception as e:
            logger.error("Failed to generate video explanations", error=str(e))
            
        return explanations

    async def _generate_audio_explanations(
        self,
        voice_analysis: Dict,
        features: Dict,
        analysis_mode: str
    ) -> Dict[str, Any]:
        """Generate comprehensive audio explanations."""
        explanations = {}
        
        try:
            explanations['voice_characteristics'] = {
                'pitch_stability': features['prosodic'].get('pitch_variance', 0),
                'formant_consistency': features['spectral'].get('formant_score', 0),
                'breathing_patterns': features['prosodic'].get('breathing_score', 0),
                'speech_rhythm': features['prosodic'].get('rhythm_score', 0)
            }
            
            explanations['technical_analysis'] = {
                'compression_artifacts': features['technical'].get('compression_score', 0),
                'splice_detection': features['technical'].get('splice_count', 0),
                'noise_profile': features['technical'].get('noise_profile', {})
            }
            
        except Exception as e:
            logger.error("Failed to generate audio explanations", error=str(e))
            
        return explanations

    async def _analyze_sentiment_emotion(
        self,
        text: str,
        language: str
    ) -> Dict[str, Any]:
        """Analyze sentiment and emotions in text."""
        try:
            result = {
                'sentiment': {'polarity': 0, 'subjectivity': 0},
                'emotions': {'anger': 0, 'fear': 0, 'joy': 0, 'sadness': 0}
            }
            
            # Use Google Cloud Natural Language API
            if self.language_client:
                document = language_v1.Document(
                    content=text,
                    type_=language_v1.Document.Type.PLAIN_TEXT
                )
                
                sentiment_response = self.language_client.analyze_sentiment(
                    request={"document": document}
                )
                
                result['sentiment'] = {
                    'polarity': sentiment_response.document_sentiment.score,
                    'magnitude': sentiment_response.document_sentiment.magnitude
                }
            
            return result
            
        except Exception as e:
            logger.error("Sentiment/emotion analysis failed", error=str(e))
            return {'sentiment': {}, 'emotions': {}}

    async def _extract_text_from_image(self, image_path: str) -> str:
        """Extract text from image using OCR."""
        try:
            if self.vision_client:
                with open(image_path, 'rb') as image_file:
                    content = image_file.read()
                
                image = vision.Image(content=content)
                response = self.vision_client.text_detection(image=image)
                
                if response.text_annotations:
                    return response.text_annotations[0].description
            
            return ""
            
        except Exception as e:
            logger.error("Text extraction from image failed", error=str(e))
            return ""

    async def _transcribe_audio(self, audio_path: str) -> str:
        """Transcribe audio to text."""
        try:
            if self.speech_client:
                with open(audio_path, 'rb') as audio_file:
                    content = audio_file.read()
                
                audio = speech.RecognitionAudio(content=content)
                config = speech.RecognitionConfig(
                    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                    language_code="en-US"
                )
                
                response = self.speech_client.recognize(config=config, audio=audio)
                
                transcript = ""
                for result in response.results:
                    transcript += result.alternatives[0].transcript
                
                return transcript
            
            return ""
            
        except Exception as e:
            logger.error("Audio transcription failed", error=str(e))
            return ""

    async def _sample_video_frames(
        self,
        cap: cv2.VideoCapture,
        frame_count: int,
        max_frames: int = 10
    ) -> List[Tuple[int, np.ndarray]]:
        """Sample representative frames from video."""
        sample_indices = np.linspace(0, frame_count - 1, max_frames, dtype=int)
        frames = []
        
        for idx in sample_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if ret:
                frames.append((idx, frame))
        
        return frames

    async def _analyze_temporal_consistency(
        self,
        frame_results: List[Dict]
    ) -> Dict[str, Any]:
        """Analyze temporal consistency across video frames."""
        scores = [r['credibility_score'] for r in frame_results]
        
        return {
            'variance': float(np.var(scores)),
            'mean_score': float(np.mean(scores)),
            'inconsistent_count': len([s for s in scores if abs(s - np.mean(scores)) > 2 * np.std(scores)]),
            'smooth_ratio': 1.0 - (np.var(scores) / (np.mean(scores) + 1e-6))
        }

    async def _extract_video_features(self, video_path: str) -> Dict[str, Any]:
        """Extract video-level features."""
        return {
            'codec_info': {},
            'bitrate_analysis': {},
            'frame_rate_consistency': 1.0
        }

    async def _generate_cultural_explanation(
        self,
        text: str,
        cultural_features: Dict
    ) -> Dict[str, Any]:
        """Generate culturally contextualized explanation."""
        return {
            'cultural_references': cultural_features.get('references', []),
            'language_mixing': cultural_features.get('code_mixing', False),
            'local_context': cultural_features.get('local_terms', [])
        }

    async def _analyze_detection_patterns(
        self,
        frame_results: List[Dict]
    ) -> Dict[str, Any]:
        """Analyze patterns in frame-level detection results."""
        return {
            'clustering': 'distributed',
            'trend': 'stable',
            'outliers': len([r for r in frame_results if r['credibility_score'] < 0.3])
        }

    async def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded models."""
        return {
            'models_loaded': self.models_loaded,
            'available_models': list(self.nlp_models.keys()),
            'gcp_clients_active': all([
                self.language_client,
                self.vision_client,
                self.video_client,
                self.speech_client
            ]),
            'pipeline_version': '1.0',
            'supported_languages': ['en', 'hi', 'pa', 'te', 'ta', 'bn', 'gu', 'kn', 'ml', 'mr'],
            'supported_content_types': ['text', 'image', 'video', 'audio']
        }
