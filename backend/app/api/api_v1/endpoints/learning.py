"""
Gamified Learning Mode API Endpoints

Interactive media literacy modules with:
- Quiz system with cultural contexts
- Points, badges, and achievements
- Leaderboards and progress tracking
- Adaptive learning paths
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

from app.db.database import get_db
from app.db.models import (
    User, LearningModule, Quiz, Question, QuizAttempt, 
    UserProgress, Badge, Achievement, UserBadge, UserAchievement
)
from app.services.auth_service import get_current_user
from app.services.gamification_service import GamificationService
from app.schemas.learning import (
    LearningModuleResponse, QuizResponse, QuizAttemptCreate,
    QuizAttemptResponse, ProgressResponse, LeaderboardResponse
)
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()

gamification_service = GamificationService()


@router.get("/modules", response_model=List[LearningModuleResponse])
async def get_learning_modules(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    language: Optional[str] = "en",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get available learning modules."""
    try:
        query = db.query(LearningModule).filter(
            LearningModule.is_active == True
        )
        
        if category:
            query = query.filter(LearningModule.category == category)
        
        if difficulty:
            query = query.filter(LearningModule.difficulty == difficulty)
        
        if language != "en":
            query = query.filter(LearningModule.languages.contains([language]))
        
        modules = query.order_by(LearningModule.order_index).all()
        
        # Add user progress information
        for module in modules:
            progress = db.query(UserProgress).filter(
                UserProgress.user_id == current_user.id,
                UserProgress.module_id == module.id
            ).first()
            
            module.user_progress = progress.completion_percentage if progress else 0
            module.is_completed = progress.is_completed if progress else False
            module.is_unlocked = _is_module_unlocked(module, current_user.id, db)
        
        logger.info("Learning modules retrieved", 
                   user_id=current_user.id, 
                   count=len(modules))
        
        return [LearningModuleResponse.from_orm(m) for m in modules]
        
    except Exception as e:
        logger.error("Failed to get learning modules", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get modules")


@router.get("/modules/{module_id}", response_model=LearningModuleResponse)
async def get_learning_module(
    module_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific learning module with content."""
    try:
        module = db.query(LearningModule).filter(
            LearningModule.id == module_id,
            LearningModule.is_active == True
        ).first()
        
        if not module:
            raise HTTPException(status_code=404, detail="Module not found")
        
        # Check if module is unlocked
        if not _is_module_unlocked(module, current_user.id, db):
            raise HTTPException(status_code=403, detail="Module locked")
        
        # Get user progress
        progress = db.query(UserProgress).filter(
            UserProgress.user_id == current_user.id,
            UserProgress.module_id == module_id
        ).first()
        
        module.user_progress = progress.completion_percentage if progress else 0
        module.is_completed = progress.is_completed if progress else False
        
        return LearningModuleResponse.from_orm(module)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get module", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get module")


@router.get("/modules/{module_id}/quiz", response_model=QuizResponse)
async def get_module_quiz(
    module_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get quiz for a learning module."""
    try:
        module = db.query(LearningModule).filter(
            LearningModule.id == module_id
        ).first()
        
        if not module:
            raise HTTPException(status_code=404, detail="Module not found")
        
        quiz = db.query(Quiz).filter(
            Quiz.module_id == module_id,
            Quiz.is_active == True
        ).first()
        
        if not quiz:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        # Get questions (without correct answers for security)
        questions = db.query(Question).filter(
            Question.quiz_id == quiz.id,
            Question.is_active == True
        ).order_by(Question.order_index).all()
        
        # Remove correct answers from response
        for question in questions:
            question.correct_answer = None
            question.explanation = None
        
        quiz.questions = questions
        
        return QuizResponse.from_orm(quiz)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get quiz", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get quiz")


@router.post("/modules/{module_id}/quiz/attempt", response_model=QuizAttemptResponse)
async def submit_quiz_attempt(
    module_id: int,
    attempt: QuizAttemptCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit quiz attempt and get results."""
    try:
        quiz = db.query(Quiz).filter(
            Quiz.module_id == module_id,
            Quiz.is_active == True
        ).first()
        
        if not quiz:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        # Calculate score
        questions = db.query(Question).filter(
            Question.quiz_id == quiz.id
        ).all()
        
        score_data = _calculate_quiz_score(questions, attempt.answers)
        
        # Create quiz attempt record
        quiz_attempt = QuizAttempt(
            user_id=current_user.id,
            quiz_id=quiz.id,
            answers=attempt.answers,
            score=score_data['score'],
            max_score=score_data['max_score'],
            time_taken=attempt.time_taken,
            is_passed=score_data['score'] >= quiz.passing_score
        )
        
        db.add(quiz_attempt)
        db.commit()
        db.refresh(quiz_attempt)
        
        # Update user progress
        await _update_user_progress(
            user_id=current_user.id,
            module_id=module_id,
            quiz_passed=quiz_attempt.is_passed,
            db=db
        )
        
        # Award points and check for achievements
        background_tasks.add_task(
            _process_quiz_completion,
            current_user.id,
            quiz_attempt.id,
            score_data
        )
        
        # Prepare response with correct answers and explanations
        detailed_results = _prepare_detailed_results(questions, attempt.answers)
        
        logger.info("Quiz attempt submitted", 
                   user_id=current_user.id, 
                   quiz_id=quiz.id,
                   score=score_data['score'])
        
        return QuizAttemptResponse(
            id=quiz_attempt.id,
            score=score_data['score'],
            max_score=score_data['max_score'],
            percentage=score_data['percentage'],
            is_passed=quiz_attempt.is_passed,
            time_taken=attempt.time_taken,
            detailed_results=detailed_results,
            points_earned=score_data.get('points_earned', 0)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Quiz attempt submission failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to submit quiz")


@router.get("/progress", response_model=ProgressResponse)
async def get_user_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's learning progress."""
    try:
        progress_records = db.query(UserProgress).filter(
            UserProgress.user_id == current_user.id
        ).all()
        
        # Get user's badges and achievements
        badges = db.query(UserBadge).join(Badge).filter(
            UserBadge.user_id == current_user.id
        ).all()
        
        achievements = db.query(UserAchievement).join(Achievement).filter(
            UserAchievement.user_id == current_user.id
        ).all()
        
        # Calculate overall statistics
        total_modules = db.query(LearningModule).filter(
            LearningModule.is_active == True
        ).count()
        
        completed_modules = len([p for p in progress_records if p.is_completed])
        
        total_points = current_user.total_points or 0
        current_level = gamification_service.calculate_level(total_points)
        next_level_points = gamification_service.get_next_level_points(current_level)
        
        return ProgressResponse(
            total_points=total_points,
            current_level=current_level,
            next_level_points=next_level_points,
            modules_completed=completed_modules,
            total_modules=total_modules,
            completion_percentage=(completed_modules / max(total_modules, 1)) * 100,
            badges=[{"id": b.badge.id, "name": b.badge.name, "icon": b.badge.icon_url, "earned_at": b.earned_at} for b in badges],
            achievements=[{"id": a.achievement.id, "name": a.achievement.name, "description": a.achievement.description, "earned_at": a.earned_at} for a in achievements],
            recent_activities=_get_recent_activities(current_user.id, db)
        )
        
    except Exception as e:
        logger.error("Failed to get user progress", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get progress")


@router.get("/leaderboard", response_model=List[LeaderboardResponse])
async def get_leaderboard(
    timeframe: str = "all_time",  # all_time, monthly, weekly
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get leaderboard rankings."""
    try:
        query = db.query(User).filter(
            User.total_points > 0,
            User.is_active == True
        )
        
        # Apply timeframe filter
        if timeframe == "monthly":
            start_date = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            query = query.filter(User.last_activity_at >= start_date)
        elif timeframe == "weekly":
            start_date = datetime.utcnow() - timedelta(days=7)
            query = query.filter(User.last_activity_at >= start_date)
        
        users = query.order_by(User.total_points.desc()).limit(limit).all()
        
        leaderboard = []
        for rank, user in enumerate(users, 1):
            level = gamification_service.calculate_level(user.total_points)
            
            leaderboard.append(LeaderboardResponse(
                rank=rank,
                user_id=user.id,
                username=user.username,
                display_name=user.display_name or user.username,
                avatar_url=user.avatar_url,
                total_points=user.total_points,
                level=level,
                is_current_user=(user.id == current_user.id)
            ))
        
        return leaderboard
        
    except Exception as e:
        logger.error("Failed to get leaderboard", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get leaderboard")


@router.get("/badges")
async def get_available_badges(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all available badges and user's progress."""
    try:
        badges = db.query(Badge).filter(Badge.is_active == True).all()
        
        user_badges = db.query(UserBadge).filter(
            UserBadge.user_id == current_user.id
        ).all()
        
        user_badge_ids = {ub.badge_id for ub in user_badges}
        
        result = []
        for badge in badges:
            result.append({
                "id": badge.id,
                "name": badge.name,
                "description": badge.description,
                "icon_url": badge.icon_url,
                "rarity": badge.rarity,
                "points_required": badge.points_required,
                "is_earned": badge.id in user_badge_ids,
                "earned_at": next((ub.earned_at for ub in user_badges if ub.badge_id == badge.id), None)
            })
        
        return {"badges": result}
        
    except Exception as e:
        logger.error("Failed to get badges", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get badges")


# Helper functions
def _is_module_unlocked(module: LearningModule, user_id: int, db: Session) -> bool:
    """Check if a module is unlocked for the user."""
    if not module.prerequisites:
        return True
    
    # Check if all prerequisite modules are completed
    for prereq_id in module.prerequisites:
        progress = db.query(UserProgress).filter(
            UserProgress.user_id == user_id,
            UserProgress.module_id == prereq_id,
            UserProgress.is_completed == True
        ).first()
        
        if not progress:
            return False
    
    return True


def _calculate_quiz_score(questions: List[Question], answers: Dict[int, Any]) -> Dict[str, Any]:
    """Calculate quiz score and performance metrics."""
    total_questions = len(questions)
    correct_answers = 0
    
    for question in questions:
        user_answer = answers.get(question.id)
        if user_answer == question.correct_answer:
            correct_answers += 1
    
    score = correct_answers
    max_score = total_questions
    percentage = (score / max_score) * 100 if max_score > 0 else 0
    
    # Calculate points based on performance
    base_points = score * 10
    bonus_points = 0
    
    if percentage >= 90:
        bonus_points = 50  # Perfect score bonus
    elif percentage >= 80:
        bonus_points = 25  # Excellent score bonus
    
    return {
        "score": score,
        "max_score": max_score,
        "percentage": percentage,
        "points_earned": base_points + bonus_points
    }


def _prepare_detailed_results(questions: List[Question], answers: Dict[int, Any]) -> List[Dict[str, Any]]:
    """Prepare detailed results with explanations."""
    results = []
    
    for question in questions:
        user_answer = answers.get(question.id)
        is_correct = user_answer == question.correct_answer
        
        results.append({
            "question_id": question.id,
            "question_text": question.question_text,
            "user_answer": user_answer,
            "correct_answer": question.correct_answer,
            "is_correct": is_correct,
            "explanation": question.explanation,
            "cultural_context": question.cultural_context
        })
    
    return results


async def _update_user_progress(user_id: int, module_id: int, quiz_passed: bool, db: Session):
    """Update user's progress for a module."""
    progress = db.query(UserProgress).filter(
        UserProgress.user_id == user_id,
        UserProgress.module_id == module_id
    ).first()
    
    if not progress:
        progress = UserProgress(
            user_id=user_id,
            module_id=module_id,
            completion_percentage=0,
            is_completed=False
        )
        db.add(progress)
    
    if quiz_passed:
        progress.completion_percentage = 100
        progress.is_completed = True
        progress.completed_at = datetime.utcnow()
    else:
        # Partial credit for attempt
        progress.completion_percentage = max(progress.completion_percentage, 50)
    
    db.commit()


async def _process_quiz_completion(user_id: int, quiz_attempt_id: int, score_data: Dict[str, Any]):
    """Process quiz completion for gamification."""
    try:
        # Award points, check for badges and achievements
        await gamification_service.process_quiz_completion(
            user_id=user_id,
            quiz_attempt_id=quiz_attempt_id,
            points_earned=score_data['points_earned'],
            percentage=score_data['percentage']
        )
    except Exception as e:
        logger.error("Failed to process quiz completion", error=str(e))


def _get_recent_activities(user_id: int, db: Session) -> List[Dict[str, Any]]:
    """Get user's recent learning activities."""
    # Get recent quiz attempts
    recent_attempts = db.query(QuizAttempt).filter(
        QuizAttempt.user_id == user_id
    ).order_by(QuizAttempt.created_at.desc()).limit(5).all()
    
    activities = []
    for attempt in recent_attempts:
        activities.append({
            "type": "quiz_completed",
            "description": f"Completed quiz with {attempt.score}/{attempt.max_score}",
            "points_earned": attempt.score * 10,
            "timestamp": attempt.created_at
        })
    
    return activities
