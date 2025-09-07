# SatyaBodh API Documentation

**Version:** 1.0  
**Base URL:** `https://api.satyabodh.in/v1`  
**Authentication:** JWT Bearer Token  

## Table of Contents

- [Authentication](#authentication)
- [Content Analysis](#content-analysis)
- [Community System](#community-system)
- [Learning Platform](#learning-platform)
- [User Management](#user-management)
- [Error Handling](#error-handling)
- [Rate Limits](#rate-limits)

## Authentication

### POST /auth/register
Register a new user account.

**Request Body:**
```json
{
  "username": "string",
  "email": "string",
  "password": "string",
  "preferred_language": "en",
  "ui_mode": "standard"
}
```

**Response:**
```json
{
  "user_id": 12345,
  "username": "john_doe",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### POST /auth/login
Authenticate user and get access token.

**Request Body:**
```json
{
  "username": "john_doe",
  "password": "secure_password"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

## Content Analysis

### POST /content-analysis/quick-scan
Perform quick credibility assessment with traffic light indicator.

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "content_type": "text",
  "text_content": "Breaking news: Major earthquake hits Delhi!",
  "language": "en",
  "analysis_mode": "quick",
  "cultural_context": "indian"
}
```

**Response:**
```json
{
  "analysis_id": 67890,
  "credibility_score": "questionable",
  "confidence_score": 0.75,
  "traffic_light_color": "yellow",
  "brief_explanation": "The claim contains unverified information about casualty numbers. Official sources have not confirmed these figures.",
  "processing_time_ms": 1250,
  "can_dive_deeper": true,
  "key_concerns": [
    "Unverified casualty numbers",
    "No official source citation",
    "Sensational language detected"
  ],
  "created_at": "2024-01-15T10:30:00Z"
}
```

### GET /content-analysis/deeper-dive/{analysis_id}
Get detailed explainable AI analysis with cultural metaphors.

**Parameters:**
- `analysis_id` (path): Analysis ID from quick scan

**Response:**
```json
{
  "analysis_id": 67890,
  "credibility_score": "not_credible",
  "confidence_score": 0.92,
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
  "reasoning_breakdown": [
    {
      "step_number": 1,
      "category": "source_verification",
      "description": "No credible sources cited for casualty claims",
      "evidence": ["Missing attribution", "No official quotes"],
      "confidence": 0.95
    }
  ],
  "similar_cases": [
    {
      "case_id": 12345,
      "similarity_score": 0.87,
      "brief_description": "Similar earthquake misinformation from 2023",
      "outcome": "not_credible",
      "date_analyzed": "2023-08-15T14:20:00Z"
    }
  ],
  "authoritative_sources": [
    {
      "name": "National Disaster Management Authority",
      "url": "https://ndma.gov.in",
      "credibility_rating": 0.95,
      "relevant_excerpt": "No major earthquake recorded in Delhi region today."
    }
  ],
  "red_flags_detected": [
    {
      "flag_type": "sensational_language",
      "description": "Use of alarming language without verification",
      "severity": "high",
      "evidence": ["thousands feared dead", "major earthquake"]
    }
  ]
}
```

### POST /content-analysis/upload-content
Upload and analyze media content (images, videos, audio).

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**Request Body:**
```
file: [binary file data]
analysis_mode: "standard"
language: "en"
```

**Response:**
```json
{
  "analysis_id": 78901,
  "status": "processing",
  "message": "File uploaded successfully. Analysis in progress.",
  "estimated_completion": "2-5 minutes",
  "supported_formats": {
    "images": [".jpg", ".png", ".gif", ".webp"],
    "videos": [".mp4", ".webm", ".mov"],
    "audio": [".mp3", ".wav", ".m4a"]
  },
  "file_info": {
    "filename": "suspicious_image.jpg",
    "size_bytes": 1048576,
    "content_type": "image/jpeg"
  }
}
```

### GET /content-analysis/analysis/{analysis_id}/status
Check the status of a long-running analysis.

**Response:**
```json
{
  "analysis_id": 78901,
  "status": "completed",
  "progress_percentage": 100,
  "estimated_completion": null,
  "results_available": true,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:32:15Z"
}
```

### GET /content-analysis/my-analyses
Get user's analysis history with pagination.

**Query Parameters:**
- `limit` (optional): Number of results (default: 20, max: 100)
- `offset` (optional): Pagination offset (default: 0)
- `status` (optional): Filter by status

**Response:**
```json
{
  "analyses": [
    {
      "id": 78901,
      "content_type": "image",
      "credibility_score": "credible",
      "confidence_score": 0.89,
      "status": "completed",
      "created_at": "2024-01-15T10:30:00Z",
      "processing_time_ms": 3450
    }
  ],
  "total": 156,
  "limit": 20,
  "offset": 0,
  "has_more": true
}
```

## Community System

### POST /community/feedback
Submit feedback on content analysis.

**Request Body:**
```json
{
  "analysis_id": 67890,
  "feedback_type": "accuracy",
  "rating": 4,
  "comment": "Analysis was accurate but explanation could be clearer",
  "helpful": true
}
```

**Response:**
```json
{
  "feedback_id": 45678,
  "analysis_id": 67890,
  "feedback_type": "accuracy",
  "rating": 4,
  "status": "submitted",
  "points_earned": 25,
  "created_at": "2024-01-15T11:00:00Z"
}
```

### POST /community/contributor/apply
Apply to become a trusted contributor.

**Request Body:**
```json
{
  "expertise_areas": ["journalism", "fact-checking"],
  "experience_description": "5 years of experience in digital journalism...",
  "motivation": "I want to help combat misinformation in my community...",
  "sample_work": "https://example.com/my-fact-check-article",
  "aadhaar_number": "1234-5678-9012",
  "phone_number": "+91-98765-43210"
}
```

**Response:**
```json
{
  "application_id": 11223,
  "status": "pending_verification",
  "verification_required": true,
  "next_step": "aadhaar_otp_verification",
  "estimated_review_time": "3-5 business days"
}
```

### POST /community/contributor/verify-aadhaar
Verify Aadhaar OTP for contributor application.

**Request Body:**
```json
{
  "application_id": 11223,
  "otp": "123456"
}
```

**Response:**
```json
{
  "status": "verified",
  "message": "Aadhaar verification successful",
  "next_step": "expert_review",
  "role_upgrade": "pending"
}
```

### GET /community/feedback/{analysis_id}
Get community feedback for a specific analysis.

**Response:**
```json
{
  "analysis_id": 67890,
  "total_feedback": 23,
  "feedback_summary": {
    "average_rating": 4.2,
    "total_votes": 23,
    "rating_distribution": {
      "1": 1,
      "2": 2,
      "3": 4,
      "4": 8,
      "5": 8
    }
  },
  "feedback": [
    {
      "id": 45678,
      "user": "trusted_contributor_123",
      "rating": 5,
      "comment": "Excellent analysis with clear explanations",
      "helpful_votes": 12,
      "created_at": "2024-01-15T11:00:00Z"
    }
  ]
}
```

## Learning Platform

### GET /learning/modules
Get available learning modules with user progress.

**Query Parameters:**
- `category` (optional): Filter by category
- `difficulty` (optional): Filter by difficulty level
- `language` (optional): Language preference

**Response:**
```json
{
  "modules": [
    {
      "id": 101,
      "title": "Identifying Deepfakes",
      "description": "Learn to spot AI-generated fake videos and images",
      "category": "media_literacy",
      "difficulty": "intermediate",
      "estimated_duration": "20 minutes",
      "user_progress": 0,
      "is_completed": false,
      "is_unlocked": true,
      "prerequisites": [],
      "points_reward": 100,
      "cultural_context": "indian"
    }
  ],
  "categories": ["media_literacy", "fact_checking", "digital_hygiene"],
  "difficulty_levels": ["beginner", "intermediate", "advanced"]
}
```

### GET /learning/modules/{module_id}
Get specific learning module content.

**Response:**
```json
{
  "id": 101,
  "title": "Identifying Deepfakes",
  "description": "Learn to spot AI-generated fake videos and images",
  "content": {
    "sections": [
      {
        "title": "What are Deepfakes?",
        "content": "Deepfakes are AI-generated videos...",
        "multimedia": [
          {
            "type": "video",
            "url": "https://cdn.satyabodh.in/videos/deepfake-intro.mp4",
            "duration": 120
          }
        ]
      }
    ]
  },
  "quiz_available": true,
  "user_progress": 0,
  "completion_certificate": true
}
```

### GET /learning/modules/{module_id}/quiz
Get quiz questions for a learning module.

**Response:**
```json
{
  "quiz_id": 501,
  "module_id": 101,
  "title": "Deepfake Detection Quiz",
  "passing_score": 7,
  "time_limit_minutes": 15,
  "questions": [
    {
      "id": 1001,
      "question_text": "What is the most common sign of a deepfake video?",
      "question_type": "multiple_choice",
      "options": [
        "Unnatural eye movements",
        "Perfect audio sync",
        "High video quality",
        "Normal facial expressions"
      ],
      "cultural_context": "Look for signs that might seem unusual in Indian cultural context",
      "points": 10
    }
  ]
}
```

### POST /learning/modules/{module_id}/quiz/attempt
Submit quiz answers and get results.

**Request Body:**
```json
{
  "answers": {
    "1001": "Unnatural eye movements",
    "1002": "Check multiple sources",
    "1003": "Report to moderators"
  },
  "time_taken": 780
}
```

**Response:**
```json
{
  "attempt_id": 2001,
  "score": 8,
  "max_score": 10,
  "percentage": 80,
  "is_passed": true,
  "time_taken": 780,
  "points_earned": 150,
  "detailed_results": [
    {
      "question_id": 1001,
      "user_answer": "Unnatural eye movements",
      "correct_answer": "Unnatural eye movements",
      "is_correct": true,
      "explanation": "Deepfakes often struggle with eye movements...",
      "cultural_context": "In Indian context, direct eye contact patterns..."
    }
  ],
  "badge_earned": {
    "id": 201,
    "name": "Deepfake Detective",
    "description": "Successfully completed deepfake detection module"
  }
}
```

### GET /learning/progress
Get user's overall learning progress and achievements.

**Response:**
```json
{
  "total_points": 1250,
  "current_level": 5,
  "next_level_points": 1500,
  "modules_completed": 8,
  "total_modules": 25,
  "completion_percentage": 32,
  "badges": [
    {
      "id": 201,
      "name": "Deepfake Detective",
      "icon": "https://cdn.satyabodh.in/badges/deepfake-detective.svg",
      "earned_at": "2024-01-15T12:00:00Z"
    }
  ],
  "achievements": [
    {
      "id": 301,
      "name": "First Analysis",
      "description": "Completed your first content analysis",
      "earned_at": "2024-01-10T09:15:00Z"
    }
  ],
  "recent_activities": [
    {
      "type": "quiz_completed",
      "description": "Completed quiz with 8/10",
      "points_earned": 150,
      "timestamp": "2024-01-15T12:00:00Z"
    }
  ]
}
```

### GET /learning/leaderboard
Get leaderboard rankings.

**Query Parameters:**
- `timeframe`: "all_time" | "monthly" | "weekly"
- `limit`: Number of results (default: 50)

**Response:**
```json
{
  "leaderboard": [
    {
      "rank": 1,
      "user_id": 12345,
      "username": "fact_checker_pro",
      "display_name": "Priya Singh",
      "total_points": 5280,
      "level": 12,
      "badges_count": 15,
      "is_current_user": false
    }
  ],
  "current_user_rank": 47,
  "total_participants": 1284
}
```

## User Management

### GET /users/profile
Get current user's profile information.

**Response:**
```json
{
  "user_id": 12345,
  "username": "john_doe",
  "email": "john@example.com",
  "display_name": "John Doe",
  "preferred_language": "en",
  "ui_mode": "standard",
  "role": "general_user",
  "total_points": 1250,
  "level": 5,
  "badges_count": 8,
  "analyses_count": 45,
  "account_created": "2024-01-01T00:00:00Z",
  "last_activity": "2024-01-15T12:00:00Z",
  "settings": {
    "notifications_enabled": true,
    "email_updates": false,
    "cultural_context_enabled": true,
    "voice_interface_enabled": true
  }
}
```

### PUT /users/profile
Update user profile information.

**Request Body:**
```json
{
  "display_name": "John Smith",
  "preferred_language": "hi",
  "ui_mode": "expert",
  "settings": {
    "notifications_enabled": false,
    "cultural_context_enabled": true
  }
}
```

### POST /users/change-password
Change user password.

**Request Body:**
```json
{
  "current_password": "old_password",
  "new_password": "new_secure_password"
}
```

## Error Handling

### Error Response Format
All errors follow a consistent format:

```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "The request is invalid",
    "details": "Text content is required for text analysis",
    "timestamp": "2024-01-15T12:00:00Z",
    "request_id": "req_123456789"
  }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `INVALID_REQUEST` | 400 | Malformed request body or parameters |
| `UNAUTHORIZED` | 401 | Invalid or missing authentication token |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Requested resource not found |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `CONTENT_TOO_LARGE` | 413 | Upload size exceeds limit |
| `UNSUPPORTED_LANGUAGE` | 422 | Language not supported |
| `ANALYSIS_FAILED` | 500 | Content analysis processing failed |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily unavailable |

## Rate Limits

### Default Limits
- **General Users**: 100 requests/hour per endpoint
- **Trusted Contributors**: 500 requests/hour per endpoint  
- **Expert Moderators**: 1000 requests/hour per endpoint

### Analysis-Specific Limits
- **Quick Scan**: 50 analyses/hour for general users
- **File Upload**: 20 uploads/hour, 100MB total/day
- **Deeper Dive**: 20 requests/hour

### Rate Limit Headers
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 85
X-RateLimit-Reset: 1642248000
X-RateLimit-Retry-After: 3600
```

## SDKs and Libraries

### Official SDKs
- **Python**: `pip install satyabodh-sdk`
- **JavaScript/Node.js**: `npm install satyabodh-sdk`
- **React**: `npm install @satyabodh/react-components`

### Community Libraries
- **PHP**: `composer require satyabodh/php-sdk`
- **Java**: Available on Maven Central
- **Go**: `go get github.com/satyabodh/go-sdk`

## Webhook Events

### Available Events
- `analysis.completed`: Analysis processing finished
- `feedback.received`: New community feedback
- `user.upgraded`: User role upgraded
- `badge.earned`: User earned new badge

### Webhook Format
```json
{
  "event": "analysis.completed",
  "data": {
    "analysis_id": 67890,
    "user_id": 12345,
    "credibility_score": "questionable",
    "confidence_score": 0.75
  },
  "timestamp": "2024-01-15T12:00:00Z"
}
```

## API Versioning

### Version Header
```
Accept: application/vnd.satyabodh.v1+json
```

### Deprecation Policy
- 6 months notice for breaking changes
- Backward compatibility maintained for 1 year
- Clear migration guides provided

## Support

### Developer Support
- **Documentation**: https://docs.satyabodh.in
- **API Status**: https://status.satyabodh.in  
- **Discord**: https://discord.gg/satyabodh
- **Email**: api-support@satyabodh.in

### Response Times
- **Critical Issues**: 2 hours
- **General Support**: 24 hours
- **Feature Requests**: 1 week
