"""
Feature Extractor

Comprehensive feature extraction for different types of content.
Extracts linguistic, visual, audio, and credibility-related features.
"""

import re
import numpy as np
import cv2
from PIL import Image, ExifTags
import librosa
from typing import Dict, List, Any, Tuple
from datetime import datetime
import textstat
from collections import Counter
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer

from app.core.logging import get_logger

logger = get_logger(__name__)


class FeatureExtractor:
    """
    Comprehensive feature extraction for multimodal content analysis.
    
    Extracts features from text, images, videos, and audio for ML models.
    """

    def __init__(self):
        """Initialize feature extractor with NLP models and analyzers."""
        self.nlp_models = {}
        self.sentiment_analyzer = None
        self.tfidf_vectorizer = None
        
        # Cultural and linguistic patterns
        self.indian_languages = {
            'hi': ['Hindi', 'हिंदी', 'देवनागरी'],
            'pa': ['Punjabi', 'ਪੰਜਾਬੀ', 'गुरमुखी'],
            'te': ['Telugu', 'తెలుగు'],
            'ta': ['Tamil', 'தமிழ்'],
            'bn': ['Bengali', 'বাংলা'],
            'gu': ['Gujarati', 'ગુજરાતી'],
            'kn': ['Kannada', 'ಕನ್ನಡ'],
            'ml': ['Malayalam', 'മലയാളം'],
            'mr': ['Marathi', 'मराठी'],
            'or': ['Odia', 'ଓଡ଼ିଆ']
        }
        
        # Sensational words list
        self.sensational_words = [
            'breaking', 'urgent', 'shocking', 'exclusive', 'revealed',
            'bombshell', 'leaked', 'exposed', 'scandal', 'alert',
            'emergency', 'crisis', 'disaster', 'tragedy', 'outrage',
            'fury', 'devastated', 'horrific', 'terrible', 'amazing',
            'incredible', 'unbelievable', 'must read', 'viral'
        ]
        
        # Cultural terms (Indian context)
        self.cultural_terms = [
            'ji', 'sahab', 'mata', 'baba', 'pandit', 'guru',
            'bollywood', 'cricket', 'ipl', 'bjp', 'congress',
            'modi', 'gandhi', 'ram', 'krishna', 'diwali',
            'holi', 'eid', 'christmas', 'lakh', 'crore'
        ]
        
        self._initialize_models()

    def _initialize_models(self):
        """Initialize NLP models and analyzers."""
        try:
            # Initialize NLTK components
            try:
                nltk.download('vader_lexicon', quiet=True)
                self.sentiment_analyzer = SentimentIntensityAnalyzer()
            except Exception as e:
                logger.warning("Failed to initialize NLTK sentiment analyzer", error=str(e))
            
            # Initialize spaCy models
            try:
                self.nlp_models['en'] = spacy.load('en_core_web_sm')
            except OSError:
                logger.warning("spaCy English model not found")
                self.nlp_models['en'] = None
            
            # Initialize TF-IDF vectorizer
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=1000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            
            logger.info("Feature extractor initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize feature extractor", error=str(e))

    async def extract_text_features(
        self,
        text: str,
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Extract comprehensive features from text content.
        
        Args:
            text: Input text
            language: Language code
            
        Returns:
            Dictionary of extracted features
        """
        try:
            features = {
                'linguistic': await self._extract_linguistic_features(text, language),
                'credibility': await self._extract_credibility_features(text),
                'sentiment': await self._extract_sentiment_features(text),
                'cultural': await self._extract_cultural_features(text, language),
                'structural': await self._extract_structural_features(text)
            }
            
            return features
            
        except Exception as e:
            logger.error("Text feature extraction failed", error=str(e))
            return self._get_default_text_features()

    async def extract_image_features(
        self,
        image: np.ndarray
    ) -> Dict[str, Any]:
        """
        Extract features from image content.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Dictionary of extracted features
        """
        try:
            features = {
                'visual': await self._extract_visual_features(image),
                'technical': await self._extract_technical_features(image),
                'metadata': await self._extract_image_metadata(image)
            }
            
            return features
            
        except Exception as e:
            logger.error("Image feature extraction failed", error=str(e))
            return self._get_default_image_features()

    async def extract_audio_features(
        self,
        audio: np.ndarray,
        sr: int
    ) -> Dict[str, Any]:
        """
        Extract features from audio content.
        
        Args:
            audio: Audio signal as numpy array
            sr: Sample rate
            
        Returns:
            Dictionary of extracted features
        """
        try:
            features = {
                'spectral': await self._extract_spectral_features(audio, sr),
                'prosodic': await self._extract_prosodic_features(audio, sr),
                'technical': await self._extract_audio_technical_features(audio, sr)
            }
            
            return features
            
        except Exception as e:
            logger.error("Audio feature extraction failed", error=str(e))
            return self._get_default_audio_features()

    # Text feature extraction methods
    async def _extract_linguistic_features(
        self,
        text: str,
        language: str
    ) -> Dict[str, Any]:
        """Extract linguistic and readability features."""
        try:
            features = {}
            
            # Basic text statistics
            word_count = len(text.split())
            sentence_count = len(re.split(r'[.!?]+', text))
            char_count = len(text)
            
            features.update({
                'word_count': word_count,
                'sentence_count': max(1, sentence_count),
                'char_count': char_count,
                'avg_word_length': char_count / max(1, word_count),
                'avg_sentence_length': word_count / max(1, sentence_count)
            })
            
            # Readability metrics
            try:
                features['flesch_reading_ease'] = textstat.flesch_reading_ease(text)
                features['flesch_kincaid_grade'] = textstat.flesch_kincaid_grade(text)
                features['readability'] = textstat.flesch_reading_ease(text) / 100.0
            except Exception:
                features['readability'] = 0.5
            
            # Capitalization analysis
            upper_count = sum(1 for c in text if c.isupper())
            features['capitalization_ratio'] = upper_count / max(1, char_count)
            
            # Punctuation analysis
            punctuation_count = len(re.findall(r'[.!?:;,]', text))
            features['punctuation_density'] = punctuation_count / max(1, word_count)
            
            # Named entity extraction
            if self.nlp_models.get('en'):
                doc = self.nlp_models['en'](text)
                entities = [(ent.text, ent.label_) for ent in doc.ents]
                features['entities'] = entities
                features['entity_density'] = len(entities) / max(1, word_count)
            else:
                features['entities'] = []
                features['entity_density'] = 0
            
            return features
            
        except Exception as e:
            logger.error("Linguistic feature extraction failed", error=str(e))
            return {
                'word_count': 0, 'sentence_count': 1, 'readability': 0.5,
                'entities': [], 'capitalization_ratio': 0, 'punctuation_density': 0
            }

    async def _extract_credibility_features(self, text: str) -> Dict[str, Any]:
        """Extract credibility-related signals from text."""
        try:
            features = {}
            
            # Source indicators
            source_patterns = [
                r'\b(?:according to|reports|study|research|data|statistics)\b',
                r'\b(?:source|cite|reference|quoted|said)\b',
                r'\b(?:expert|official|spokesman|representative)\b'
            ]
            
            source_count = 0
            for pattern in source_patterns:
                source_count += len(re.findall(pattern, text.lower()))
            
            features['source_count'] = source_count
            
            # URL and link detection
            url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
            features['url_count'] = len(re.findall(url_pattern, text))
            
            # Quote detection
            quote_patterns = [r'"[^"]*"', r"'[^']*'", r'"[^"]*"', r''[^']*'']
            quote_count = 0
            for pattern in quote_patterns:
                quote_count += len(re.findall(pattern, text))
            features['quote_count'] = quote_count
            
            # Question and exclamation marks
            features['question_mark_ratio'] = text.count('?') / max(1, len(text.split()))
            features['exclamation_ratio'] = text.count('!') / max(1, len(text.split()))
            
            # Numbers and dates
            features['has_numbers'] = bool(re.search(r'\d+', text))
            date_pattern = r'\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}[-/]\d{1,2}[-/]\d{1,2}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}[,]? \d{4})\b'
            features['has_dates'] = bool(re.search(date_pattern, text, re.IGNORECASE))
            
            # Sensational language detection
            sensational_count = 0
            text_lower = text.lower()
            for word in self.sensational_words:
                sensational_count += text_lower.count(word)
            features['sensational_words'] = sensational_count
            
            return features
            
        except Exception as e:
            logger.error("Credibility feature extraction failed", error=str(e))
            return {
                'source_count': 0, 'url_count': 0, 'quote_count': 0,
                'question_mark_ratio': 0, 'exclamation_ratio': 0,
                'has_numbers': False, 'has_dates': False, 'sensational_words': 0
            }

    async def _extract_sentiment_features(self, text: str) -> Dict[str, Any]:
        """Extract sentiment and emotional features."""
        try:
            features = {}
            
            if self.sentiment_analyzer:
                sentiment_scores = self.sentiment_analyzer.polarity_scores(text)
                features.update({
                    'sentiment_compound': sentiment_scores['compound'],
                    'sentiment_positive': sentiment_scores['pos'],
                    'sentiment_neutral': sentiment_scores['neu'],
                    'sentiment_negative': sentiment_scores['neg']
                })
            else:
                features.update({
                    'sentiment_compound': 0.0,
                    'sentiment_positive': 0.0,
                    'sentiment_neutral': 1.0,
                    'sentiment_negative': 0.0
                })
            
            # Emotional intensity words
            emotion_words = {
                'anger': ['angry', 'rage', 'fury', 'outrage', 'mad', 'furious'],
                'fear': ['afraid', 'scared', 'terrified', 'panic', 'worry', 'anxious'],
                'joy': ['happy', 'joyful', 'excited', 'celebrate', 'cheerful'],
                'sadness': ['sad', 'depressed', 'grief', 'mourn', 'tragic', 'devastating']
            }
            
            text_lower = text.lower()
            for emotion, words in emotion_words.items():
                count = sum(text_lower.count(word) for word in words)
                features[f'{emotion}_intensity'] = count / max(1, len(text.split()))
            
            return features
            
        except Exception as e:
            logger.error("Sentiment feature extraction failed", error=str(e))
            return {
                'sentiment_compound': 0.0, 'sentiment_positive': 0.0,
                'sentiment_neutral': 1.0, 'sentiment_negative': 0.0
            }

    async def _extract_cultural_features(
        self,
        text: str,
        language: str
    ) -> Dict[str, Any]:
        """Extract cultural context and language mixing features."""
        try:
            features = {}
            
            text_lower = text.lower()
            
            # Cultural terms detection
            cultural_count = 0
            found_terms = []
            for term in self.cultural_terms:
                if term in text_lower:
                    cultural_count += text_lower.count(term)
                    found_terms.append(term)
            
            features['cultural_terms'] = found_terms
            features['cultural_term_density'] = cultural_count / max(1, len(text.split()))
            
            # Script mixing detection (Roman + Devanagari/other scripts)
            has_devanagari = bool(re.search(r'[\u0900-\u097F]', text))
            has_arabic = bool(re.search(r'[\u0600-\u06FF]', text))
            has_tamil = bool(re.search(r'[\u0B80-\u0BFF]', text))
            has_telugu = bool(re.search(r'[\u0C00-\u0C7F]', text))
            
            script_count = sum([has_devanagari, has_arabic, has_tamil, has_telugu])
            features['script_mixing'] = script_count > 1
            
            # Code-mixing detection (English + Indian language)
            english_words = len(re.findall(r'\b[a-zA-Z]+\b', text))
            total_words = len(text.split())
            features['code_mixing'] = (english_words / max(1, total_words)) < 0.8 and script_count > 0
            
            # Local context indicators
            local_indicators = [
                'india', 'indian', 'delhi', 'mumbai', 'bangalore', 'hyderabad',
                'pm', 'cm', 'panchayat', 'constituency', 'lok sabha', 'rajya sabha'
            ]
            
            local_count = 0
            for indicator in local_indicators:
                local_count += text_lower.count(indicator)
            
            features['local_context_score'] = local_count / max(1, len(text.split()))
            
            return features
            
        except Exception as e:
            logger.error("Cultural feature extraction failed", error=str(e))
            return {
                'cultural_terms': [], 'cultural_term_density': 0,
                'script_mixing': False, 'code_mixing': False, 'local_context_score': 0
            }

    async def _extract_structural_features(self, text: str) -> Dict[str, Any]:
        """Extract structural features of the text."""
        try:
            features = {}
            
            # Paragraph structure
            paragraphs = text.split('\n\n')
            features['paragraph_count'] = len(paragraphs)
            features['avg_paragraph_length'] = np.mean([len(p.split()) for p in paragraphs if p.strip()])
            
            # Line breaks and formatting
            features['line_break_count'] = text.count('\n')
            features['has_bullet_points'] = bool(re.search(r'[•\-\*]\s', text))
            features['has_numbering'] = bool(re.search(r'\d+\.\s', text))
            
            # Capital words (shouting)
            words = text.split()
            capital_words = [w for w in words if w.isupper() and len(w) > 1]
            features['capital_words_ratio'] = len(capital_words) / max(1, len(words))
            
            return features
            
        except Exception as e:
            logger.error("Structural feature extraction failed", error=str(e))
            return {
                'paragraph_count': 1, 'avg_paragraph_length': 0,
                'line_break_count': 0, 'capital_words_ratio': 0
            }

    # Image feature extraction methods
    async def _extract_visual_features(self, image: np.ndarray) -> Dict[str, Any]:
        """Extract visual features from image."""
        try:
            features = {}
            
            # Basic image properties
            height, width = image.shape[:2]
            features['width'] = width
            features['height'] = height
            features['aspect_ratio'] = width / height
            
            # Color analysis
            if len(image.shape) == 3:
                # Color histogram
                hist_b = cv2.calcHist([image], [0], None, [256], [0, 256])
                hist_g = cv2.calcHist([image], [1], None, [256], [0, 256])
                hist_r = cv2.calcHist([image], [2], None, [256], [0, 256])
                
                features['color_histogram'] = {
                    'blue_variance': float(np.var(hist_b)),
                    'green_variance': float(np.var(hist_g)),
                    'red_variance': float(np.var(hist_r))
                }
                
                # Color dominance
                mean_colors = np.mean(image, axis=(0, 1))
                features['dominant_colors'] = mean_colors.tolist()
                
                # Saturation and brightness
                hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
                features['mean_saturation'] = float(np.mean(hsv[:, :, 1]))
                features['mean_brightness'] = float(np.mean(hsv[:, :, 2]))
            
            # Texture analysis
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
            
            # Edge detection
            edges = cv2.Canny(gray, 100, 200)
            features['edge_density'] = float(np.sum(edges > 0) / (width * height))
            
            # Texture measures
            features['intensity_variance'] = float(np.var(gray))
            features['intensity_mean'] = float(np.mean(gray))
            
            return features
            
        except Exception as e:
            logger.error("Visual feature extraction failed", error=str(e))
            return {'width': 0, 'height': 0, 'aspect_ratio': 1.0}

    async def _extract_technical_features(self, image: np.ndarray) -> Dict[str, Any]:
        """Extract technical features for manipulation detection."""
        try:
            features = {}
            
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
            
            # Noise analysis
            noise_estimate = np.var(cv2.Laplacian(gray, cv2.CV_64F))
            features['noise_score'] = float(noise_estimate)
            
            # Compression artifacts (simplified)
            # Look for 8x8 block patterns (JPEG compression)
            features['compression_score'] = self._estimate_compression_artifacts(gray)
            
            # Edge consistency
            edges = cv2.Canny(gray, 50, 150)
            features['edge_score'] = float(np.sum(edges > 0) / edges.size)
            
            # Frequency domain analysis
            features['frequency_analysis'] = self._analyze_frequency_domain(gray)
            
            return features
            
        except Exception as e:
            logger.error("Technical feature extraction failed", error=str(e))
            return {'noise_score': 0.0, 'compression_score': 0.0, 'edge_score': 0.0}

    async def _extract_image_metadata(self, image: np.ndarray) -> Dict[str, Any]:
        """Extract metadata features (placeholder for EXIF data)."""
        try:
            # This would extract EXIF data in real implementation
            features = {
                'has_exif': False,
                'creation_date': None,
                'camera_info': None,
                'gps_data': None,
                'software_signature': None
            }
            
            return features
            
        except Exception as e:
            logger.error("Image metadata extraction failed", error=str(e))
            return {}

    # Audio feature extraction methods
    async def _extract_spectral_features(
        self,
        audio: np.ndarray,
        sr: int
    ) -> Dict[str, Any]:
        """Extract spectral features from audio."""
        try:
            features = {}
            
            # Spectral centroid
            spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=sr)
            features['spectral_centroid_mean'] = float(np.mean(spectral_centroids))
            features['spectral_centroid_std'] = float(np.std(spectral_centroids))
            
            # Spectral rolloff
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr)
            features['spectral_rolloff_mean'] = float(np.mean(spectral_rolloff))
            
            # Zero crossing rate
            zcr = librosa.feature.zero_crossing_rate(audio)
            features['zero_crossing_rate'] = float(np.mean(zcr))
            
            # MFCCs
            mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
            features['mfcc_mean'] = np.mean(mfccs, axis=1).tolist()
            features['mfcc_std'] = np.std(mfccs, axis=1).tolist()
            
            # Chroma features
            chroma = librosa.feature.chroma_stft(y=audio, sr=sr)
            features['chroma_mean'] = float(np.mean(chroma))
            
            return features
            
        except Exception as e:
            logger.error("Spectral feature extraction failed", error=str(e))
            return {}

    async def _extract_prosodic_features(
        self,
        audio: np.ndarray,
        sr: int
    ) -> Dict[str, Any]:
        """Extract prosodic features (pitch, rhythm, etc.)."""
        try:
            features = {}
            
            # Pitch estimation
            pitches, magnitudes = librosa.piptrack(y=audio, sr=sr)
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            
            if pitch_values:
                features['pitch_mean'] = float(np.mean(pitch_values))
                features['pitch_std'] = float(np.std(pitch_values))
                features['pitch_variance'] = float(np.var(pitch_values))
            else:
                features['pitch_mean'] = 0.0
                features['pitch_std'] = 0.0
                features['pitch_variance'] = 0.0
            
            # Rhythm and tempo
            tempo, beats = librosa.beat.beat_track(y=audio, sr=sr)
            features['tempo'] = float(tempo)
            features['rhythm_score'] = float(len(beats) / (len(audio) / sr))
            
            # Energy and intensity
            features['energy_mean'] = float(np.mean(audio**2))
            features['energy_std'] = float(np.std(audio**2))
            
            return features
            
        except Exception as e:
            logger.error("Prosodic feature extraction failed", error=str(e))
            return {}

    async def _extract_audio_technical_features(
        self,
        audio: np.ndarray,
        sr: int
    ) -> Dict[str, Any]:
        """Extract technical features for voice manipulation detection."""
        try:
            features = {}
            
            # Signal quality measures
            features['signal_to_noise_ratio'] = self._estimate_snr(audio)
            features['dynamic_range'] = float(np.max(audio) - np.min(audio))
            
            # Compression artifacts
            features['compression_score'] = self._estimate_audio_compression(audio)
            
            # Splice detection (simplified)
            features['splice_count'] = self._detect_splices(audio, sr)
            
            # Clipping detection
            max_val = np.max(np.abs(audio))
            clipped_samples = np.sum(np.abs(audio) >= 0.95 * max_val)
            features['clipping_ratio'] = float(clipped_samples / len(audio))
            
            return features
            
        except Exception as e:
            logger.error("Audio technical feature extraction failed", error=str(e))
            return {}

    # Helper methods
    def _estimate_compression_artifacts(self, gray_image: np.ndarray) -> float:
        """Estimate JPEG compression artifacts."""
        try:
            # Simplified DCT-based artifact detection
            # Look for 8x8 block boundaries
            h, w = gray_image.shape
            block_size = 8
            artifact_score = 0.0
            
            for i in range(0, h - block_size, block_size):
                for j in range(0, w - block_size, block_size):
                    block = gray_image[i:i+block_size, j:j+block_size]
                    # Simple measure of blockiness
                    horizontal_diff = np.sum(np.abs(np.diff(block, axis=1)))
                    vertical_diff = np.sum(np.abs(np.diff(block, axis=0)))
                    artifact_score += (horizontal_diff + vertical_diff) / (block_size * block_size)
            
            return float(artifact_score / ((h // block_size) * (w // block_size)))
            
        except Exception as e:
            logger.error("Compression artifact estimation failed", error=str(e))
            return 0.0

    def _analyze_frequency_domain(self, image: np.ndarray) -> Dict[str, float]:
        """Analyze frequency domain characteristics."""
        try:
            # FFT analysis
            f_transform = np.fft.fft2(image)
            f_shift = np.fft.fftshift(f_transform)
            magnitude_spectrum = np.log(np.abs(f_shift) + 1)
            
            return {
                'frequency_energy': float(np.sum(magnitude_spectrum)),
                'high_freq_ratio': float(np.sum(magnitude_spectrum[magnitude_spectrum > np.mean(magnitude_spectrum)]) / np.sum(magnitude_spectrum))
            }
            
        except Exception as e:
            logger.error("Frequency domain analysis failed", error=str(e))
            return {'frequency_energy': 0.0, 'high_freq_ratio': 0.0}

    def _estimate_snr(self, audio: np.ndarray) -> float:
        """Estimate signal-to-noise ratio."""
        try:
            # Simplified SNR estimation
            signal_power = np.mean(audio**2)
            noise_estimate = np.var(np.diff(audio))  # Simplified noise estimation
            snr = 10 * np.log10(signal_power / max(noise_estimate, 1e-10))
            return float(snr)
            
        except Exception as e:
            logger.error("SNR estimation failed", error=str(e))
            return 0.0

    def _estimate_audio_compression(self, audio: np.ndarray) -> float:
        """Estimate audio compression artifacts."""
        try:
            # Look for compression-related patterns
            # This is a simplified implementation
            fft = np.abs(np.fft.rfft(audio))
            high_freq_energy = np.sum(fft[len(fft)//2:])
            total_energy = np.sum(fft)
            compression_score = 1.0 - (high_freq_energy / max(total_energy, 1e-10))
            return float(compression_score)
            
        except Exception as e:
            logger.error("Audio compression estimation failed", error=str(e))
            return 0.0

    def _detect_splices(self, audio: np.ndarray, sr: int) -> int:
        """Detect potential splice points in audio."""
        try:
            # Simplified splice detection based on energy changes
            frame_size = sr // 10  # 100ms frames
            energy_frames = []
            
            for i in range(0, len(audio) - frame_size, frame_size):
                frame = audio[i:i + frame_size]
                energy = np.sum(frame**2)
                energy_frames.append(energy)
            
            # Find sudden energy changes
            energy_diff = np.abs(np.diff(energy_frames))
            threshold = np.mean(energy_diff) + 2 * np.std(energy_diff)
            splice_count = np.sum(energy_diff > threshold)
            
            return int(splice_count)
            
        except Exception as e:
            logger.error("Splice detection failed", error=str(e))
            return 0

    # Default feature dictionaries
    def _get_default_text_features(self) -> Dict[str, Any]:
        """Get default text features when extraction fails."""
        return {
            'linguistic': {'word_count': 0, 'readability': 0.5, 'entities': []},
            'credibility': {'source_count': 0, 'sensational_words': 0},
            'sentiment': {'sentiment_compound': 0.0},
            'cultural': {'cultural_terms': [], 'code_mixing': False},
            'structural': {'paragraph_count': 1}
        }

    def _get_default_image_features(self) -> Dict[str, Any]:
        """Get default image features when extraction fails."""
        return {
            'visual': {'width': 0, 'height': 0, 'aspect_ratio': 1.0},
            'technical': {'noise_score': 0.0, 'compression_score': 0.0},
            'metadata': {}
        }

    def _get_default_audio_features(self) -> Dict[str, Any]:
        """Get default audio features when extraction fails."""
        return {
            'spectral': {'spectral_centroid_mean': 0.0},
            'prosodic': {'pitch_mean': 0.0, 'tempo': 0.0},
            'technical': {'signal_to_noise_ratio': 0.0}
        }
