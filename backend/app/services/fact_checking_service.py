"""
Fact-Checking Service

Service for verifying claims against authoritative sources and databases.
Integrates with Google Fact Check Tools API and other verification services.
"""

import asyncio
import aiohttp
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class FactCheckResult:
    """Result of a fact-check operation."""
    claim: str
    verdict: str  # "true", "false", "mixed", "unproven"
    confidence: float
    sources: List[Dict[str, str]]
    explanation: str


class FactCheckingService:
    """
    Service for fact-checking claims using multiple verification sources.
    """

    def __init__(self):
        """Initialize fact-checking service."""
        self.google_fact_check_api_url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
        self.session = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session."""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session

    async def check_claims(self, content: str, language: str = "en") -> List[Dict[str, Any]]:
        """
        Check factual claims in content.

        Args:
            content: Content to fact-check
            language: Language code

        Returns:
            List of fact-check results
        """
        try:
            logger.info("Starting fact-check", language=language)

            # Extract claims from content
            claims = await self._extract_claims(content)

            if not claims:
                return []

            # Check each claim
            results = []
            for claim in claims:
                result = await self._check_single_claim(claim, language)
                if result:
                    results.append(result)

            return results

        except Exception as e:
            logger.error("Fact-checking failed", error=str(e))
            return []

    async def _extract_claims(self, content: str) -> List[str]:
        """Extract verifiable claims from content."""
        try:
            # Simple claim extraction - in production would use NLP
            sentences = content.split('.')
            claims = []

            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) > 20:  # Minimum claim length
                    # Basic heuristics for factual claims
                    if any(word in sentence.lower() for word in [
                        'said', 'reported', 'according', 'study', 'research',
                        'data', 'statistics', 'percent', 'killed', 'died',
                        'announced', 'confirmed', 'revealed'
                    ]):
                        claims.append(sentence)

            return claims[:5]  # Limit to top 5 claims

        except Exception as e:
            logger.error("Claim extraction failed", error=str(e))
            return []

    async def _check_single_claim(self, claim: str, language: str) -> Optional[Dict[str, Any]]:
        """Check a single claim against fact-check databases."""
        try:
            # Check Google Fact Check Tools API
            google_results = await self._check_google_fact_check(claim, language)

            if google_results:
                return {
                    "claim": claim,
                    "source": "google_fact_check",
                    "results": google_results,
                    "summary": self._summarize_fact_check_results(google_results)
                }

            return None

        except Exception as e:
            logger.error("Single claim check failed", error=str(e), claim=claim)
            return None

    async def _check_google_fact_check(self, claim: str, language: str) -> List[Dict[str, Any]]:
        """Check claim using Google Fact Check Tools API."""
        try:
            if not settings.GOOGLE_FACT_CHECK_API_KEY:
                logger.warning("Google Fact Check API key not configured")
                return []

            session = await self._get_session()
            params = {
                'key': settings.GOOGLE_FACT_CHECK_API_KEY,
                'query': claim,
                'languageCode': language
            }

            async with session.get(self.google_fact_check_api_url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._process_google_results(data.get('claims', []))
                else:
                    logger.error("Google Fact Check API error", status=response.status)
                    return []

        except Exception as e:
            logger.error("Google fact check failed", error=str(e))
            return []

    def _process_google_results(self, claims: List[Dict]) -> List[Dict[str, Any]]:
        """Process Google Fact Check API results."""
        processed = []

        for claim_data in claims:
            try:
                claim_review = claim_data.get('claimReview', [])
                if claim_review:
                    review = claim_review[0]  # Take first review
                    processed.append({
                        'text': claim_data.get('text', ''),
                        'claimant': claim_data.get('claimant', ''),
                        'publisher': review.get('publisher', {}).get('name', ''),
                        'url': review.get('url', ''),
                        'title': review.get('title', ''),
                        'review_date': review.get('reviewDate', ''),
                        'textual_rating': review.get('textualRating', ''),
                        'language_code': review.get('languageCode', '')
                    })

            except Exception as e:
                logger.error("Error processing Google result", error=str(e))
                continue

        return processed

    def _summarize_fact_check_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize fact-check results."""
        if not results:
            return {
                'verdict': 'unproven',
                'confidence': 0.0,
                'explanation': 'No fact-check results found'
            }

        # Simple summarization logic
        ratings = [r.get('textual_rating', '').lower() for r in results]
        
        if any('false' in rating for rating in ratings):
            verdict = 'false'
            confidence = 0.8
        elif any('true' in rating for rating in ratings):
            verdict = 'true'  
            confidence = 0.8
        elif any('mixed' in rating or 'partial' in rating for rating in ratings):
            verdict = 'mixed'
            confidence = 0.6
        else:
            verdict = 'unproven'
            confidence = 0.3

        return {
            'verdict': verdict,
            'confidence': confidence,
            'explanation': f'Based on {len(results)} fact-check source(s)',
            'sources': len(results)
        }

    async def close(self):
        """Close HTTP session."""
        if self.session and not self.session.closed:
            await self.session.close()
