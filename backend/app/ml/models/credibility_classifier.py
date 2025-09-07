"""
Credibility Classifier

ML model for determining the credibility of text content.
Uses ensemble of models and feature engineering for robust classification.
"""

import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModel
import numpy as np
from typing import Dict, List, Any, Tuple
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
import joblib
import os

from app.core.logging import get_logger
from app.core.config import settings

logger = get_logger(__name__)


class CredibilityClassifier:
    """
    Advanced credibility classifier using ensemble methods.
    
    Combines transformer-based embeddings with traditional ML features
    for robust credibility assessment.
    """

    def __init__(self):
        """Initialize the credibility classifier."""
        self.model_loaded = False
        self.tokenizer = None
        self.transformer_model = None
        self.ensemble_model = None
        self.feature_weights = {}
        
        # Traffic light thresholds
        self.thresholds = {
            'credible': 0.7,      # Green light
            'questionable': 0.3   # Yellow light (below this is red)
        }
        
        # Initialize model
        self._initialize_model()

    def _initialize_model(self):
        """Initialize the transformer and ensemble models."""
        try:
            logger.info("Initializing credibility classifier")
            
            # Load pre-trained transformer for embeddings
            model_name = "distilbert-base-multilingual-cased"
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.transformer_model = AutoModel.from_pretrained(model_name)
            
            # Initialize ensemble model (placeholder - would be trained model)
            self.ensemble_model = self._create_ensemble_model()
            
            # Feature importance weights
            self.feature_weights = {
                'transformer_embedding': 0.4,
                'linguistic_features': 0.25,
                'credibility_signals': 0.2,
                'sentiment_features': 0.1,
                'cultural_features': 0.05
            }
            
            self.model_loaded = True
            logger.info("Credibility classifier initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize credibility classifier", error=str(e))
            raise

    def _create_ensemble_model(self):
        """Create ensemble model for credibility classification."""
        # In production, this would load a pre-trained ensemble
        # For now, creating a placeholder ensemble
        models = {
            'random_forest': RandomForestClassifier(
                n_estimators=100, 
                random_state=42,
                class_weight='balanced'
            ),
            'logistic_regression': LogisticRegression(
                random_state=42,
                class_weight='balanced'
            )
        }
        return models

    async def predict(
        self,
        text: str,
        features: Dict[str, Any],
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Predict credibility score for given text and features.
        
        Args:
            text: Input text
            features: Extracted features
            language: Language code
            
        Returns:
            Prediction results with score and confidence
        """
        try:
            if not self.model_loaded:
                raise RuntimeError("Model not loaded")
            
            # Get transformer embeddings
            embeddings = await self._get_transformer_embeddings(text)
            
            # Combine all features
            combined_features = self._combine_features(embeddings, features)
            
            # Get ensemble predictions
            predictions = self._ensemble_predict(combined_features)
            
            # Calculate final score and confidence
            credibility_score = predictions['credibility_probability']
            confidence = predictions['confidence']
            
            # Map to traffic light categories
            category = self._map_to_category(credibility_score)
            
            return {
                'score': credibility_score,
                'confidence': confidence,
                'category': category,
                'feature_contributions': predictions['feature_importance'],
                'processing_time': predictions.get('processing_time', 0)
            }
            
        except Exception as e:
            logger.error("Credibility prediction failed", error=str(e))
            raise

    async def predict_proba(self, text: str) -> np.ndarray:
        """
        Get probability scores for LIME/SHAP explanations.
        
        Args:
            text: Input text
            
        Returns:
            Probability array [not_credible_prob, credible_prob]
        """
        try:
            # Simplified prediction for explainability
            embeddings = await self._get_transformer_embeddings(text)
            
            # Use a single model for consistency
            if 'logistic_regression' in self.ensemble_model:
                # Placeholder features for now
                features = embeddings[:10] if len(embeddings) >= 10 else np.pad(embeddings, (0, 10-len(embeddings)))
                features = features.reshape(1, -1)
                
                # Return probability distribution
                return np.array([[0.3, 0.7]])  # Placeholder
            
            return np.array([[0.5, 0.5]])
            
        except Exception as e:
            logger.error("Probability prediction failed", error=str(e))
            return np.array([[0.5, 0.5]])

    async def _get_transformer_embeddings(self, text: str) -> np.ndarray:
        """Get transformer-based embeddings for text."""
        try:
            # Tokenize text
            inputs = self.tokenizer(
                text, 
                return_tensors='pt', 
                truncation=True, 
                max_length=512,
                padding=True
            )
            
            # Get embeddings
            with torch.no_grad():
                outputs = self.transformer_model(**inputs)
                # Use CLS token embedding
                embeddings = outputs.last_hidden_state[:, 0, :].numpy()
                
            return embeddings.flatten()
            
        except Exception as e:
            logger.error("Failed to get transformer embeddings", error=str(e))
            return np.zeros(768)  # Default embedding size

    def _combine_features(
        self,
        embeddings: np.ndarray,
        features: Dict[str, Any]
    ) -> np.ndarray:
        """Combine all feature types into single feature vector."""
        try:
            combined = []
            
            # Transformer embeddings (reduced dimensionality)
            embedding_features = embeddings[:50] if len(embeddings) >= 50 else np.pad(embeddings, (0, 50-len(embeddings)))
            combined.extend(embedding_features)
            
            # Linguistic features
            linguistic = features.get('linguistic', {})
            linguistic_features = [
                linguistic.get('readability', 0),
                linguistic.get('sentiment', 0),
                linguistic.get('subjectivity', 0),
                len(linguistic.get('entities', [])),
                linguistic.get('word_count', 0) / 1000,  # Normalized
                linguistic.get('sentence_count', 1),
                linguistic.get('avg_word_length', 0),
                linguistic.get('capitalization_ratio', 0)
            ]
            combined.extend(linguistic_features)
            
            # Credibility signals
            credibility = features.get('credibility', {})
            credibility_features = [
                credibility.get('source_count', 0),
                credibility.get('url_count', 0),
                credibility.get('quote_count', 0),
                credibility.get('question_mark_ratio', 0),
                credibility.get('exclamation_ratio', 0),
                float(credibility.get('has_numbers', False)),
                float(credibility.get('has_dates', False)),
                credibility.get('sensational_words', 0)
            ]
            combined.extend(credibility_features)
            
            # Sentiment features
            sentiment_features = [
                features.get('sentiment_polarity', 0),
                features.get('emotion_intensity', 0)
            ]
            combined.extend(sentiment_features)
            
            # Cultural features
            cultural = features.get('cultural', {})
            cultural_features = [
                len(cultural.get('cultural_terms', [])),
                float(cultural.get('code_mixing', False)),
                cultural.get('local_context_score', 0)
            ]
            combined.extend(cultural_features)
            
            return np.array(combined)
            
        except Exception as e:
            logger.error("Feature combination failed", error=str(e))
            return np.zeros(70)  # Default feature vector size

    def _ensemble_predict(self, features: np.ndarray) -> Dict[str, Any]:
        """Make predictions using ensemble of models."""
        try:
            predictions = {}
            model_scores = []
            
            # For demo purposes, using heuristic-based scoring
            # In production, would use trained models
            
            # Basic heuristics for credibility assessment
            feature_vector = features.reshape(1, -1)
            
            # Simulate model predictions
            transformer_score = self._transformer_based_score(features)
            linguistic_score = self._linguistic_based_score(features)
            credibility_signals_score = self._credibility_signals_score(features)
            
            # Weighted ensemble
            final_score = (
                transformer_score * self.feature_weights['transformer_embedding'] +
                linguistic_score * self.feature_weights['linguistic_features'] +
                credibility_signals_score * self.feature_weights['credibility_signals']
            )
            
            # Calculate confidence based on agreement between models
            model_scores = [transformer_score, linguistic_score, credibility_signals_score]
            confidence = 1.0 - np.std(model_scores)  # Higher std = lower confidence
            
            predictions['credibility_probability'] = float(final_score)
            predictions['confidence'] = float(max(0.1, min(1.0, confidence)))
            predictions['feature_importance'] = {
                'transformer': float(transformer_score),
                'linguistic': float(linguistic_score),
                'credibility_signals': float(credibility_signals_score)
            }
            
            return predictions
            
        except Exception as e:
            logger.error("Ensemble prediction failed", error=str(e))
            return {
                'credibility_probability': 0.5,
                'confidence': 0.3,
                'feature_importance': {}
            }

    def _transformer_based_score(self, features: np.ndarray) -> float:
        """Score based on transformer embeddings."""
        try:
            # Simplified scoring based on embedding patterns
            embedding_features = features[:50]
            
            # Look for patterns that indicate credibility
            # This is a placeholder - real implementation would use trained model
            mean_activation = np.mean(np.abs(embedding_features))
            variance = np.var(embedding_features)
            
            # Heuristic: moderate activation with reasonable variance
            score = min(1.0, max(0.0, 0.5 + (0.3 - variance) + (mean_activation - 0.5) * 0.2))
            return score
            
        except Exception as e:
            logger.error("Transformer scoring failed", error=str(e))
            return 0.5

    def _linguistic_based_score(self, features: np.ndarray) -> float:
        """Score based on linguistic features."""
        try:
            # Extract linguistic features (positions 50-58)
            if len(features) < 58:
                return 0.5
                
            readability = features[50]
            sentiment = features[51]
            entity_count = features[53]
            word_count = features[54]
            
            score = 0.5
            
            # Readability scoring
            if 0.3 <= readability <= 0.7:  # Moderate readability is good
                score += 0.1
            
            # Sentiment neutrality is often more credible
            if abs(sentiment) < 0.3:
                score += 0.1
            
            # Reasonable entity count indicates structured content
            if 2 <= entity_count <= 10:
                score += 0.1
            
            # Word count - not too short, not too long
            if 0.05 <= word_count <= 0.5:  # 50-500 words (normalized)
                score += 0.1
                
            return min(1.0, max(0.0, score))
            
        except Exception as e:
            logger.error("Linguistic scoring failed", error=str(e))
            return 0.5

    def _credibility_signals_score(self, features: np.ndarray) -> float:
        """Score based on credibility signals."""
        try:
            # Extract credibility features (positions 58-66)
            if len(features) < 66:
                return 0.5
                
            source_count = features[58]
            url_count = features[59]
            quote_count = features[60]
            has_numbers = features[63]
            has_dates = features[64]
            sensational_words = features[65]
            
            score = 0.5
            
            # Source citations are positive
            if source_count > 0:
                score += min(0.2, source_count * 0.1)
            
            # URLs can be positive (if not excessive)
            if 1 <= url_count <= 3:
                score += 0.1
            elif url_count > 5:
                score -= 0.1
            
            # Quotes indicate sourced information
            if quote_count > 0:
                score += min(0.1, quote_count * 0.05)
            
            # Numbers and dates indicate factual content
            if has_numbers:
                score += 0.05
            if has_dates:
                score += 0.05
            
            # Sensational words are negative
            if sensational_words > 0:
                score -= min(0.2, sensational_words * 0.05)
                
            return min(1.0, max(0.0, score))
            
        except Exception as e:
            logger.error("Credibility signals scoring failed", error=str(e))
            return 0.5

    def _map_to_category(self, score: float) -> str:
        """Map numerical score to traffic light category."""
        if score >= self.thresholds['credible']:
            return 'credible'
        elif score >= self.thresholds['questionable']:
            return 'questionable'
        else:
            return 'not_credible'

    def update_thresholds(self, thresholds: Dict[str, float]):
        """Update classification thresholds."""
        self.thresholds.update(thresholds)
        logger.info("Updated classification thresholds", thresholds=self.thresholds)

    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance weights."""
        return self.feature_weights.copy()

    @property
    def model(self):
        """Get the underlying model for explainability."""
        return self.transformer_model
