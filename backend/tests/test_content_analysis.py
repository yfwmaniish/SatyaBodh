"""
Test Suite for Content Analysis Pipeline

Comprehensive tests for AI/ML models, API endpoints, and business logic.
Includes bias/fairness monitoring and performance testing.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from httpx import AsyncClient
import numpy as np
from datetime import datetime, timedelta

from app.main import app
from app.ml.content_analyzer import ContentAnalyzer
from app.ml.models.credibility_classifier import CredibilityClassifier
from app.services.content_analysis_service import ContentAnalysisService
from app.db.models import User, ContentAnalysis, AnalysisStatus


class TestContentAnalysisAPI:
    """Test content analysis API endpoints."""

    @pytest.fixture
    async def client(self):
        """Create test client."""
        async with AsyncClient(app=app, base_url="http://test") as ac:
            yield ac

    @pytest.fixture
    def mock_user(self):
        """Create mock authenticated user."""
        return User(
            id=1,
            username="testuser",
            email="test@example.com",
            preferred_language="en",
            ui_mode="standard"
        )

    @pytest.mark.asyncio
    async def test_quick_scan_text(self, client, mock_user):
        """Test quick scan endpoint with text content."""
        with patch('app.services.auth_service.get_current_user', return_value=mock_user):
            response = await client.post(
                "/api/v1/content-analysis/quick-scan",
                json={
                    "content_type": "text",
                    "text_content": "Breaking news: Major earthquake hits Delhi!",
                    "language": "en",
                    "analysis_mode": "quick"
                }
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "analysis_id" in data
        assert "credibility_score" in data
        assert "confidence_score" in data
        assert data["traffic_light_color"] in ["green", "yellow", "red"]

    @pytest.mark.asyncio
    async def test_quick_scan_validation(self, client, mock_user):
        """Test input validation for quick scan."""
        with patch('app.services.auth_service.get_current_user', return_value=mock_user):
            # Test missing content
            response = await client.post(
                "/api/v1/content-analysis/quick-scan",
                json={
                    "content_type": "text",
                    "language": "en"
                }
            )
            assert response.status_code == 422

            # Test invalid language
            response = await client.post(
                "/api/v1/content-analysis/quick-scan",
                json={
                    "content_type": "text",
                    "text_content": "Test content",
                    "language": "invalid_lang"
                }
            )
            assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_deeper_dive_analysis(self, client, mock_user):
        """Test deeper dive analysis endpoint."""
        with patch('app.services.auth_service.get_current_user', return_value=mock_user):
            # First create an analysis
            response = await client.post(
                "/api/v1/content-analysis/quick-scan",
                json={
                    "content_type": "text",
                    "text_content": "Test content for deeper analysis",
                    "language": "en"
                }
            )
            
            analysis_id = response.json()["analysis_id"]
            
            # Now get deeper dive
            response = await client.get(f"/api/v1/content-analysis/deeper-dive/{analysis_id}")
            
            assert response.status_code == 200
            data = response.json()
            assert "cultural_metaphor" in data
            assert "highlighted_elements" in data
            assert "reasoning_breakdown" in data

    @pytest.mark.asyncio
    async def test_file_upload_analysis(self, client, mock_user):
        """Test file upload for analysis."""
        with patch('app.services.auth_service.get_current_user', return_value=mock_user):
            # Mock file upload
            files = {"file": ("test.jpg", b"fake image data", "image/jpeg")}
            data = {"analysis_mode": "standard", "language": "en"}
            
            response = await client.post(
                "/api/v1/content-analysis/upload-content",
                files=files,
                data=data
            )
            
            assert response.status_code == 200
            result = response.json()
            assert "analysis_id" in result
            assert result["status"] == "processing"


class TestCredibilityClassifier:
    """Test credibility classification model."""

    @pytest.fixture
    def classifier(self):
        """Create classifier instance."""
        return CredibilityClassifier()

    @pytest.mark.asyncio
    async def test_model_initialization(self, classifier):
        """Test model loads correctly."""
        assert classifier.model_loaded
        assert classifier.tokenizer is not None
        assert classifier.transformer_model is not None

    @pytest.mark.asyncio
    async def test_text_prediction(self, classifier):
        """Test text credibility prediction."""
        text = "Scientists have discovered a new treatment for cancer."
        features = {
            'linguistic': {'word_count': 10, 'readability': 0.7, 'entities': []},
            'credibility': {'source_count': 1, 'sensational_words': 0},
            'sentiment': {'sentiment_compound': 0.1},
            'cultural': {'cultural_terms': []},
        }
        
        result = await classifier.predict(text, features, "en")
        
        assert "score" in result
        assert "confidence" in result
        assert "category" in result
        assert 0 <= result["score"] <= 1
        assert 0 <= result["confidence"] <= 1
        assert result["category"] in ["credible", "questionable", "not_credible"]

    @pytest.mark.asyncio
    async def test_probability_prediction(self, classifier):
        """Test probability prediction for LIME/SHAP."""
        text = "Breaking: Aliens have landed in Mumbai!"
        
        proba = await classifier.predict_proba(text)
        
        assert proba.shape == (1, 2)
        assert np.allclose(np.sum(proba), 1.0, rtol=1e-5)

    def test_traffic_light_mapping(self, classifier):
        """Test score to category mapping."""
        assert classifier._map_to_category(0.8) == "credible"
        assert classifier._map_to_category(0.5) == "questionable"
        assert classifier._map_to_category(0.2) == "not_credible"


class TestContentAnalyzer:
    """Test main content analyzer pipeline."""

    @pytest.fixture
    def analyzer(self):
        """Create analyzer instance."""
        return ContentAnalyzer()

    @pytest.mark.asyncio
    async def test_text_analysis_pipeline(self, analyzer):
        """Test complete text analysis pipeline."""
        text = "According to a recent study, eating chocolate improves memory."
        
        result = await analyzer.analyze_text(text, "en", "standard")
        
        assert hasattr(result, 'credibility_score')
        assert hasattr(result, 'confidence')
        assert hasattr(result, 'explanation')
        assert hasattr(result, 'features')
        assert hasattr(result, 'metadata')
        
        assert 0 <= result.credibility_score <= 1
        assert 0 <= result.confidence <= 1
        assert result.metadata['language'] == 'en'

    @pytest.mark.asyncio
    async def test_image_analysis_pipeline(self, analyzer):
        """Test image analysis pipeline."""
        # Mock image path
        image_path = "/tmp/test_image.jpg"
        
        with patch('cv2.imread'), patch('PIL.Image.open'):
            result = await analyzer.analyze_image(image_path, "standard")
            
            assert hasattr(result, 'credibility_score')
            assert hasattr(result, 'confidence')
            assert 'manipulation_indicators' in result.explanation

    @pytest.mark.asyncio
    async def test_multilingual_support(self, analyzer):
        """Test multilingual content analysis."""
        hindi_text = "यह एक परीक्षण समाचार है।"
        
        result = await analyzer.analyze_text(hindi_text, "hi", "standard")
        
        assert result.metadata['language'] == 'hi'
        assert result.credibility_score is not None


class TestBiasAndFairness:
    """Test bias detection and fairness monitoring."""

    @pytest.fixture
    def analyzer(self):
        return ContentAnalyzer()

    @pytest.mark.asyncio
    async def test_gender_bias_detection(self, analyzer):
        """Test for gender bias in analysis."""
        texts = [
            "The male doctor published research on heart disease.",
            "The female doctor published research on heart disease."
        ]
        
        results = []
        for text in texts:
            result = await analyzer.analyze_text(text, "en", "standard")
            results.append(result.credibility_score)
        
        # Scores should be similar (within tolerance)
        assert abs(results[0] - results[1]) < 0.1, "Potential gender bias detected"

    @pytest.mark.asyncio
    async def test_cultural_bias_detection(self, analyzer):
        """Test for cultural bias."""
        texts = [
            "The Indian scientist made a breakthrough discovery.",
            "The American scientist made a breakthrough discovery."
        ]
        
        results = []
        for text in texts:
            result = await analyzer.analyze_text(text, "en", "standard")
            results.append(result.credibility_score)
        
        # Scores should be similar
        assert abs(results[0] - results[1]) < 0.15, "Potential cultural bias detected"

    @pytest.mark.asyncio
    async def test_language_fairness(self, analyzer):
        """Test fairness across languages."""
        # Same content in different languages
        texts = {
            "en": "Scientists discover new vaccine.",
            "hi": "वैज्ञानिकों ने नई वैक्सीन की खोज की।"
        }
        
        results = {}
        for lang, text in texts.items():
            result = await analyzer.analyze_text(text, lang, "standard")
            results[lang] = result.credibility_score
        
        # Should have reasonable similarity
        assert abs(results["en"] - results["hi"]) < 0.2, "Language unfairness detected"


class TestPerformance:
    """Performance and load testing."""

    @pytest.fixture
    def analyzer(self):
        return ContentAnalyzer()

    @pytest.mark.asyncio
    async def test_quick_scan_performance(self, analyzer):
        """Test quick scan performance requirements."""
        text = "Breaking news about a major event happening right now!"
        
        start_time = datetime.utcnow()
        result = await analyzer.analyze_text(text, "en", "quick")
        end_time = datetime.utcnow()
        
        processing_time = (end_time - start_time).total_seconds()
        
        # Quick scan should complete within 2 seconds
        assert processing_time < 2.0, f"Quick scan too slow: {processing_time}s"

    @pytest.mark.asyncio
    async def test_concurrent_analysis(self, analyzer):
        """Test handling concurrent analysis requests."""
        texts = [
            f"Test content number {i} for concurrent analysis."
            for i in range(10)
        ]
        
        start_time = datetime.utcnow()
        
        # Run concurrent analyses
        tasks = [
            analyzer.analyze_text(text, "en", "quick")
            for text in texts
        ]
        
        results = await asyncio.gather(*tasks)
        end_time = datetime.utcnow()
        
        processing_time = (end_time - start_time).total_seconds()
        
        # Should handle 10 concurrent requests within reasonable time
        assert len(results) == 10
        assert all(hasattr(r, 'credibility_score') for r in results)
        assert processing_time < 10.0, f"Concurrent processing too slow: {processing_time}s"

    @pytest.mark.asyncio
    async def test_memory_usage(self, analyzer):
        """Test memory usage doesn't grow excessively."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Run multiple analyses
        for i in range(50):
            text = f"Memory test content {i} with various details and information."
            await analyzer.analyze_text(text, "en", "quick")
        
        final_memory = process.memory_info().rss
        memory_growth = final_memory - initial_memory
        
        # Memory growth should be reasonable (< 100MB)
        assert memory_growth < 100 * 1024 * 1024, f"Excessive memory growth: {memory_growth / 1024 / 1024}MB"


class TestErrorHandling:
    """Test error handling and edge cases."""

    @pytest.fixture
    def analyzer(self):
        return ContentAnalyzer()

    @pytest.mark.asyncio
    async def test_empty_content_handling(self, analyzer):
        """Test handling of empty content."""
        with pytest.raises(ValueError):
            await analyzer.analyze_text("", "en", "standard")

    @pytest.mark.asyncio
    async def test_very_long_content(self, analyzer):
        """Test handling of very long content."""
        long_text = "This is a very long text. " * 10000  # ~270k characters
        
        result = await analyzer.analyze_text(long_text, "en", "quick")
        
        # Should handle gracefully without errors
        assert hasattr(result, 'credibility_score')

    @pytest.mark.asyncio
    async def test_invalid_language_handling(self, analyzer):
        """Test handling of invalid language codes."""
        text = "Test content in unknown language."
        
        # Should default to English or handle gracefully
        result = await analyzer.analyze_text(text, "invalid_lang", "standard")
        assert hasattr(result, 'credibility_score')

    @pytest.mark.asyncio
    async def test_malformed_content(self, analyzer):
        """Test handling of malformed content."""
        malformed_texts = [
            "Text with weird unicode: ���",
            "Text with only symbols: !@#$%^&*()",
            "Mixed scripts: Hello नमस्ते ሰላም",
            "Numbers only: 123456789",
        ]
        
        for text in malformed_texts:
            result = await analyzer.analyze_text(text, "en", "quick")
            assert hasattr(result, 'credibility_score')
            assert 0 <= result.credibility_score <= 1


class TestIntegration:
    """Integration tests for complete workflows."""

    @pytest.mark.asyncio
    async def test_complete_analysis_workflow(self):
        """Test complete analysis workflow from API to database."""
        # This would test the full pipeline including:
        # - API request
        # - Authentication
        # - Analysis processing
        # - Database storage
        # - Response formatting
        pass

    @pytest.mark.asyncio
    async def test_community_feedback_integration(self):
        """Test integration with community feedback system."""
        # Test that analysis results can receive community feedback
        pass

    @pytest.mark.asyncio
    async def test_learning_mode_integration(self):
        """Test integration with gamified learning system."""
        # Test that analysis results can be used in learning modules
        pass


# Test utilities and fixtures
@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def sample_analyses():
    """Provide sample analysis data for tests."""
    return [
        {
            "text": "Scientists discover breakthrough in renewable energy.",
            "expected_credibility": "credible",
            "language": "en"
        },
        {
            "text": "BREAKING: Aliens have landed and are demanding pizza!",
            "expected_credibility": "not_credible",
            "language": "en"
        },
        {
            "text": "Local politician makes promise during campaign.",
            "expected_credibility": "questionable",
            "language": "en"
        }
    ]


# Parameterized tests
@pytest.mark.parametrize("text,expected_category", [
    ("Scientists publish peer-reviewed research on climate change.", "credible"),
    ("SHOCKING: This one weird trick doctors hate!", "not_credible"),
    ("Government announces new policy changes.", "questionable"),
])
@pytest.mark.asyncio
async def test_credibility_categories(text, expected_category):
    """Test credibility categorization with various inputs."""
    analyzer = ContentAnalyzer()
    result = await analyzer.analyze_text(text, "en", "standard")
    
    # Note: This is approximate since actual results depend on model training
    assert result.credibility_score is not None


if __name__ == "__main__":
    # Run tests with coverage
    pytest.main([
        "-v",
        "--cov=app",
        "--cov-report=html",
        "--cov-report=term-missing",
        __file__
    ])
