"""
Content Analysis API Endpoints

This module provides endpoints for content analysis - the core feature of SatyaBodh.
Includes Quick Scan, Deeper Dive analysis, and expert-level forensic reports.
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional, List
import asyncio
import hashlib
import json
from datetime import datetime

from app.db.database import get_db
from app.db.models import ContentAnalysis, User, AnalysisStatus, ContentType, CredibilityScore
from app.core.config import settings
from app.services.content_analysis_service import ContentAnalysisService
from app.services.auth_service import get_current_user
from app.schemas.content_analysis import (
    ContentAnalysisRequest,
    ContentAnalysisResponse,
    QuickScanResponse,
    DeeperDiveResponse,
    ExpertReportResponse
)
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()

# Initialize content analysis service
analysis_service = ContentAnalysisService()


@router.post("/quick-scan", response_model=QuickScanResponse)
async def quick_scan_content(
    request: ContentAnalysisRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Perform a quick credibility scan of content.
    Returns immediate traffic-light assessment (Red/Yellow/Green).
    """
    try:
        logger.info("Starting quick scan", user_id=current_user.id, content_type=request.content_type)
        
        # Create analysis record
        content_analysis = ContentAnalysis(
            user_id=current_user.id,
            content_type=ContentType(request.content_type),
            original_content=request.text_content,
            content_url=request.url,
            analysis_mode="quick",
            language=request.language or current_user.preferred_language,
            status=AnalysisStatus.PROCESSING,
            content_hash=_generate_content_hash(request)
        )
        
        db.add(content_analysis)
        db.commit()
        db.refresh(content_analysis)
        
        # Perform quick analysis
        result = await analysis_service.quick_scan(
            content=request.text_content or request.url,
            content_type=request.content_type,
            language=request.language or current_user.preferred_language
        )
        
        # Update analysis record with results
        content_analysis.status = AnalysisStatus.COMPLETED
        content_analysis.credibility_score = CredibilityScore(result.credibility_score)
        content_analysis.confidence_score = result.confidence_score
        content_analysis.explanation_summary = result.brief_explanation
        content_analysis.processing_time_ms = result.processing_time_ms
        
        db.commit()
        
        logger.info(
            "Quick scan completed", 
            analysis_id=content_analysis.id,
            credibility_score=result.credibility_score,
            confidence=result.confidence_score
        )
        
        # Schedule background tasks for detailed analysis if needed
        if result.confidence_score < settings.CONFIDENCE_THRESHOLD_HIGH:
            background_tasks.add_task(
                _perform_detailed_analysis, 
                content_analysis.id, 
                request
            )
        
        return QuickScanResponse(
            analysis_id=content_analysis.id,
            credibility_score=result.credibility_score,
            confidence_score=result.confidence_score,
            traffic_light_color=_get_traffic_light_color(result.credibility_score),
            brief_explanation=result.brief_explanation,
            processing_time_ms=result.processing_time_ms,
            can_dive_deeper=result.confidence_score < 0.9
        )
        
    except Exception as e:
        logger.error("Quick scan failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail="Analysis failed. Please try again.")


@router.get("/deeper-dive/{analysis_id}", response_model=DeeperDiveResponse)
async def get_deeper_dive(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed explainable AI analysis for a previously analyzed content.
    Includes cultural metaphors, highlighted suspicious elements, and reasoning.
    """
    try:
        # Fetch analysis record
        content_analysis = db.query(ContentAnalysis).filter(
            ContentAnalysis.id == analysis_id,
            ContentAnalysis.user_id == current_user.id
        ).first()
        
        if not content_analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        # Check if detailed analysis is available
        if not content_analysis.shap_values and content_analysis.status == AnalysisStatus.COMPLETED:
            # Trigger detailed analysis
            detailed_result = await analysis_service.deeper_dive_analysis(
                content_analysis.original_content or content_analysis.content_url,
                content_analysis.content_type.value,
                content_analysis.language
            )
            
            # Update with detailed results
            content_analysis.shap_values = detailed_result.shap_values
            content_analysis.lime_explanation = detailed_result.lime_explanation
            content_analysis.cultural_metaphor = detailed_result.cultural_metaphor
            content_analysis.sentiment_analysis = detailed_result.sentiment_analysis
            content_analysis.emotion_analysis = detailed_result.emotion_analysis
            content_analysis.claim_extraction = detailed_result.claim_extraction
            
            db.commit()
        
        logger.info("Deeper dive analysis retrieved", analysis_id=analysis_id)
        
        return DeeperDiveResponse(
            analysis_id=content_analysis.id,
            credibility_score=content_analysis.credibility_score.value,
            confidence_score=content_analysis.confidence_score,
            detailed_explanation=content_analysis.explanation_summary,
            cultural_metaphor=content_analysis.cultural_metaphor,
            highlighted_elements=_extract_highlighted_elements(content_analysis),
            reasoning_breakdown=_format_reasoning_breakdown(content_analysis),
            similar_cases=await analysis_service.find_similar_cases(analysis_id),
            authoritative_sources=_extract_sources(content_analysis),
            red_flags_detected=_extract_red_flags(content_analysis)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Deeper dive analysis failed", error=str(e), analysis_id=analysis_id)
        raise HTTPException(status_code=500, detail="Failed to retrieve detailed analysis")


@router.post("/upload-content")
async def upload_content_for_analysis(
    file: UploadFile = File(...),
    analysis_mode: str = Form("standard"),
    language: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload and analyze image, video, or audio content.
    Supports deepfake detection and media manipulation analysis.
    """
    try:
        # Validate file type and size
        if file.content_type not in settings.ALLOWED_FILE_TYPES:
            raise HTTPException(status_code=400, detail="Unsupported file type")
        
        if file.size > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(status_code=400, detail="File size exceeds limit")
        
        # Save uploaded file
        file_path = await _save_uploaded_file(file, current_user.id)
        
        # Determine content type
        content_type = _determine_content_type_from_file(file.content_type)
        
        # Create analysis record
        content_analysis = ContentAnalysis(
            user_id=current_user.id,
            content_type=content_type,
            file_path=file_path,
            analysis_mode=analysis_mode,
            language=language or current_user.preferred_language,
            status=AnalysisStatus.PENDING,
            content_hash=_generate_file_hash(file_path)
        )
        
        db.add(content_analysis)
        db.commit()
        db.refresh(content_analysis)
        
        logger.info(
            "File uploaded for analysis",
            analysis_id=content_analysis.id,
            content_type=content_type.value,
            file_size=file.size
        )
        
        # Start analysis in background
        await analysis_service.analyze_media_content(
            file_path=file_path,
            content_type=content_type.value,
            analysis_id=content_analysis.id
        )
        
        return {
            "analysis_id": content_analysis.id,
            "status": "processing",
            "message": "File uploaded successfully. Analysis in progress.",
            "estimated_completion": "2-5 minutes"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("File upload failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail="File upload failed")


@router.get("/expert-report/{analysis_id}")
async def get_expert_report(
    analysis_id: int,
    format: str = "pdf",  # pdf, csv, json
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate and download detailed forensic report for expert users.
    Includes raw model outputs, SHAP values, and technical metrics.
    """
    try:
        # Check if user has expert access
        if current_user.ui_mode != "expert" and current_user.role.value not in ["expert_moderator", "admin"]:
            raise HTTPException(status_code=403, detail="Expert access required")
        
        # Fetch analysis
        content_analysis = db.query(ContentAnalysis).filter(
            ContentAnalysis.id == analysis_id
        ).first()
        
        if not content_analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        if content_analysis.user_id != current_user.id and current_user.role.value not in ["expert_moderator", "admin"]:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Generate expert report
        report_path = await analysis_service.generate_expert_report(
            analysis_id=analysis_id,
            format=format,
            include_raw_data=True
        )
        
        logger.info(
            "Expert report generated",
            analysis_id=analysis_id,
            format=format,
            user_id=current_user.id
        )
        
        # Return file download
        return FileResponse(
            path=report_path,
            filename=f"satyabodh_analysis_{analysis_id}.{format}",
            media_type=_get_media_type_for_format(format)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Expert report generation failed", error=str(e), analysis_id=analysis_id)
        raise HTTPException(status_code=500, detail="Report generation failed")


@router.get("/analysis/{analysis_id}/status")
async def get_analysis_status(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get the current status of an analysis request.
    Useful for polling long-running analyses.
    """
    content_analysis = db.query(ContentAnalysis).filter(
        ContentAnalysis.id == analysis_id,
        ContentAnalysis.user_id == current_user.id
    ).first()
    
    if not content_analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return {
        "analysis_id": analysis_id,
        "status": content_analysis.status.value,
        "progress_percentage": _calculate_progress_percentage(content_analysis),
        "estimated_completion": _estimate_completion_time(content_analysis),
        "created_at": content_analysis.created_at,
        "updated_at": content_analysis.updated_at
    }


@router.get("/my-analyses")
async def get_user_analyses(
    limit: int = 20,
    offset: int = 0,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's analysis history with pagination.
    """
    query = db.query(ContentAnalysis).filter(
        ContentAnalysis.user_id == current_user.id
    )
    
    if status:
        query = query.filter(ContentAnalysis.status == status)
    
    analyses = query.order_by(
        ContentAnalysis.created_at.desc()
    ).offset(offset).limit(limit).all()
    
    return {
        "analyses": [
            {
                "id": analysis.id,
                "content_type": analysis.content_type.value,
                "credibility_score": analysis.credibility_score.value if analysis.credibility_score else None,
                "confidence_score": analysis.confidence_score,
                "status": analysis.status.value,
                "created_at": analysis.created_at,
                "processing_time_ms": analysis.processing_time_ms
            }
            for analysis in analyses
        ],
        "total": query.count(),
        "limit": limit,
        "offset": offset
    }


# Helper functions
def _generate_content_hash(request: ContentAnalysisRequest) -> str:
    """Generate hash for content deduplication."""
    content = request.text_content or request.url or ""
    return hashlib.sha256(content.encode()).hexdigest()


def _generate_file_hash(file_path: str) -> str:
    """Generate hash for uploaded files."""
    # Implementation would read file and generate hash
    return hashlib.sha256(file_path.encode()).hexdigest()


def _get_traffic_light_color(credibility_score: str) -> str:
    """Convert credibility score to traffic light color."""
    mapping = {
        "credible": "green",
        "questionable": "yellow", 
        "not_credible": "red"
    }
    return mapping.get(credibility_score, "yellow")


def _determine_content_type_from_file(content_type: str) -> ContentType:
    """Determine content type enum from MIME type."""
    if content_type.startswith("image/"):
        return ContentType.IMAGE
    elif content_type.startswith("video/"):
        return ContentType.VIDEO
    elif content_type.startswith("audio/"):
        return ContentType.AUDIO
    else:
        return ContentType.TEXT


def _get_media_type_for_format(format: str) -> str:
    """Get media type for file format."""
    mapping = {
        "pdf": "application/pdf",
        "csv": "text/csv",
        "json": "application/json"
    }
    return mapping.get(format, "application/octet-stream")


def _extract_highlighted_elements(content_analysis: ContentAnalysis) -> list:
    """Extract highlighted suspicious elements from analysis."""
    # Implementation would parse SHAP/LIME results
    return []


def _format_reasoning_breakdown(content_analysis: ContentAnalysis) -> dict:
    """Format the reasoning breakdown for UI display."""
    # Implementation would format technical results
    return {}


def _extract_sources(content_analysis: ContentAnalysis) -> list:
    """Extract authoritative sources from fact check results."""
    # Implementation would parse fact check results
    return []


def _extract_red_flags(content_analysis: ContentAnalysis) -> list:
    """Extract red flags detected in content."""
    # Implementation would parse analysis results
    return []


def _calculate_progress_percentage(content_analysis: ContentAnalysis) -> int:
    """Calculate analysis progress percentage."""
    if content_analysis.status == AnalysisStatus.COMPLETED:
        return 100
    elif content_analysis.status == AnalysisStatus.PROCESSING:
        return 50
    elif content_analysis.status == AnalysisStatus.PENDING:
        return 10
    else:
        return 0


def _estimate_completion_time(content_analysis: ContentAnalysis) -> Optional[str]:
    """Estimate remaining time for analysis completion."""
    if content_analysis.status == AnalysisStatus.COMPLETED:
        return None
    elif content_analysis.content_type in [ContentType.VIDEO, ContentType.AUDIO]:
        return "3-5 minutes"
    else:
        return "1-2 minutes"


async def _save_uploaded_file(file: UploadFile, user_id: int) -> str:
    """Save uploaded file to storage and return path."""
    # Implementation would save to Google Cloud Storage or local storage
    # Return the file path
    return f"/uploads/{user_id}/{file.filename}"


async def _perform_detailed_analysis(analysis_id: int, request: ContentAnalysisRequest):
    """Background task to perform detailed analysis."""
    # Implementation would perform deeper analysis
    pass
