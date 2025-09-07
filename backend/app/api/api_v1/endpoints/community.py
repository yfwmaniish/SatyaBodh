"""
Community Feedback and Moderation API Endpoints

Three-tiered feedback system:
- General Users: Basic feedback and reporting
- Trusted Contributors: Enhanced feedback and fact-checking
- Expert Moderators: Full moderation capabilities and oversight
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from app.db.database import get_db
from app.db.models import (
    User, ContentAnalysis, UserFeedback, ModerationAction,
    UserRole, ContributorApplication, Badge, Achievement
)
from app.services.auth_service import get_current_user
from app.services.aadhaar_verification_service import AadhaarVerificationService
from app.services.moderation_service import ModerationService
from app.schemas.community import (
    FeedbackCreate, FeedbackResponse, ModerationActionCreate,
    ContributorApplicationCreate, ContributorApplicationResponse
)
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()

# Initialize services
aadhaar_service = AadhaarVerificationService()
moderation_service = ModerationService()


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(
    feedback: FeedbackCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit feedback on content analysis."""
    try:
        # Check if user has already provided feedback for this analysis
        existing_feedback = db.query(UserFeedback).filter(
            UserFeedback.user_id == current_user.id,
            UserFeedback.analysis_id == feedback.analysis_id
        ).first()
        
        if existing_feedback:
            # Update existing feedback
            existing_feedback.feedback_type = feedback.feedback_type
            existing_feedback.rating = feedback.rating
            existing_feedback.comment = feedback.comment
            existing_feedback.updated_at = datetime.utcnow()
            db.commit()
            
            feedback_record = existing_feedback
        else:
            # Create new feedback
            feedback_record = UserFeedback(
                user_id=current_user.id,
                analysis_id=feedback.analysis_id,
                feedback_type=feedback.feedback_type,
                rating=feedback.rating,
                comment=feedback.comment,
                helpful_votes=0
            )
            db.add(feedback_record)
            db.commit()
            db.refresh(feedback_record)
        
        # Background tasks
        background_tasks.add_task(
            _process_feedback,
            feedback_record.id,
            current_user.id
        )
        
        logger.info("Feedback submitted", 
                   feedback_id=feedback_record.id, 
                   user_id=current_user.id)
        
        return FeedbackResponse.from_orm(feedback_record)
        
    except Exception as e:
        logger.error("Feedback submission failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to submit feedback")


@router.post("/contributor/apply", response_model=ContributorApplicationResponse)
async def apply_for_contributor(
    application: ContributorApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Apply to become a trusted contributor."""
    try:
        # Check if user already has a pending/approved application
        existing_app = db.query(ContributorApplication).filter(
            ContributorApplication.user_id == current_user.id,
            ContributorApplication.status.in_(["pending", "approved"])
        ).first()
        
        if existing_app:
            raise HTTPException(
                status_code=400, 
                detail="Application already exists or user is already a contributor"
            )
        
        # Create application
        app = ContributorApplication(
            user_id=current_user.id,
            expertise_areas=application.expertise_areas,
            experience_description=application.experience_description,
            motivation=application.motivation,
            sample_work=application.sample_work,
            aadhaar_number=application.aadhaar_number,
            phone_number=application.phone_number,
            status="pending",
            verification_status="pending"
        )
        
        db.add(app)
        db.commit()
        db.refresh(app)
        
        # Start Aadhaar verification process
        verification_result = await aadhaar_service.initiate_verification(
            aadhaar_number=application.aadhaar_number,
            phone_number=application.phone_number,
            user_id=current_user.id
        )
        
        if verification_result['success']:
            app.verification_token = verification_result['token']
            db.commit()
        
        logger.info("Contributor application submitted", 
                   application_id=app.id, 
                   user_id=current_user.id)
        
        return ContributorApplicationResponse.from_orm(app)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Contributor application failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to submit application")


@router.post("/contributor/verify-aadhaar")
async def verify_aadhaar_otp(
    otp: str,
    application_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Verify Aadhaar OTP for contributor application."""
    try:
        app = db.query(ContributorApplication).filter(
            ContributorApplication.id == application_id,
            ContributorApplication.user_id == current_user.id
        ).first()
        
        if not app:
            raise HTTPException(status_code=404, detail="Application not found")
        
        # Verify OTP
        verification_result = await aadhaar_service.verify_otp(
            token=app.verification_token,
            otp=otp
        )
        
        if verification_result['success']:
            app.verification_status = "verified"
            app.verified_at = datetime.utcnow()
            
            # Auto-approve if verification is successful
            app.status = "approved"
            app.approved_at = datetime.utcnow()
            
            # Upgrade user role to trusted contributor
            current_user.role = UserRole.TRUSTED_CONTRIBUTOR
            
            db.commit()
            
            logger.info("Aadhaar verification successful", 
                       application_id=app.id, 
                       user_id=current_user.id)
            
            return {"status": "verified", "message": "Verification successful"}
        else:
            return {"status": "failed", "message": "Invalid OTP"}
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Aadhaar verification failed", error=str(e))
        raise HTTPException(status_code=500, detail="Verification failed")


@router.post("/moderation/action")
async def take_moderation_action(
    action: ModerationActionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Take moderation action (Expert Moderators only)."""
    try:
        # Check permissions
        if current_user.role not in [UserRole.EXPERT_MODERATOR, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Process moderation action
        result = await moderation_service.process_action(
            action=action,
            moderator_id=current_user.id,
            db=db
        )
        
        logger.info("Moderation action taken", 
                   action=action.action_type, 
                   moderator_id=current_user.id)
        
        return {"status": "success", "action_id": result.id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Moderation action failed", error=str(e))
        raise HTTPException(status_code=500, detail="Moderation action failed")


@router.get("/feedback/{analysis_id}")
async def get_analysis_feedback(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get community feedback for an analysis."""
    try:
        feedback_list = db.query(UserFeedback).filter(
            UserFeedback.analysis_id == analysis_id
        ).order_by(UserFeedback.helpful_votes.desc()).all()
        
        return {
            "analysis_id": analysis_id,
            "total_feedback": len(feedback_list),
            "feedback_summary": _summarize_feedback(feedback_list),
            "feedback": [FeedbackResponse.from_orm(f) for f in feedback_list[:10]]
        }
        
    except Exception as e:
        logger.error("Failed to get feedback", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get feedback")


@router.post("/feedback/{feedback_id}/vote")
async def vote_on_feedback(
    feedback_id: int,
    helpful: bool,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Vote on whether feedback is helpful."""
    try:
        feedback = db.query(UserFeedback).filter(
            UserFeedback.id == feedback_id
        ).first()
        
        if not feedback:
            raise HTTPException(status_code=404, detail="Feedback not found")
        
        # Prevent self-voting
        if feedback.user_id == current_user.id:
            raise HTTPException(status_code=400, detail="Cannot vote on own feedback")
        
        # Update helpful votes
        if helpful:
            feedback.helpful_votes += 1
        else:
            feedback.helpful_votes = max(0, feedback.helpful_votes - 1)
        
        db.commit()
        
        return {"status": "success", "helpful_votes": feedback.helpful_votes}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Feedback voting failed", error=str(e))
        raise HTTPException(status_code=500, detail="Voting failed")


# Background task functions
async def _process_feedback(feedback_id: int, user_id: int):
    """Process feedback and update user reputation."""
    try:
        # Award points for providing feedback
        # Check if this leads to badge achievements
        # Update community trust metrics
        pass
    except Exception as e:
        logger.error("Feedback processing failed", error=str(e))


def _summarize_feedback(feedback_list: List[UserFeedback]) -> dict:
    """Summarize community feedback."""
    if not feedback_list:
        return {}
    
    ratings = [f.rating for f in feedback_list if f.rating is not None]
    
    return {
        "average_rating": sum(ratings) / len(ratings) if ratings else None,
        "total_votes": len(feedback_list),
        "rating_distribution": {
            "1": len([r for r in ratings if r == 1]),
            "2": len([r for r in ratings if r == 2]),
            "3": len([r for r in ratings if r == 3]),
            "4": len([r for r in ratings if r == 4]),
            "5": len([r for r in ratings if r == 5]),
        }
    }
