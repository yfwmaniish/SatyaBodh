# SatyaBodh Developer Quick Reference

Quick reference for developers working on the SatyaBodh platform.

## Quick Setup

```bash
# Clone and setup
git clone https://github.com/yourusername/satyabodh.git
cd satyabodh

# Start development environment
docker-compose -f docker-compose.dev.yml up -d

# Install dependencies
npm install --prefix frontend
pip install -r backend/requirements.txt

# Setup database
cd backend && python manage.py migrate
python manage.py createsuperuser

# Start servers
npm run dev --prefix frontend &
python manage.py runserver 0.0.0.0:8000 &
```

## Project Structure

```
satyabodh/
├── backend/                 # Django backend
│   ├── apps/               # Django applications
│   │   ├── content_analysis/
│   │   ├── community/
│   │   ├── learning/
│   │   └── users/
│   ├── ml/                 # ML pipeline components
│   ├── api/                # API endpoints
│   └── config/             # Django settings
├── frontend/               # Next.js frontend
│   ├── components/         # React components
│   ├── contexts/           # React contexts
│   ├── pages/              # Next.js pages
│   ├── hooks/              # Custom React hooks
│   └── utils/              # Utility functions
├── ml_models/              # ML model artifacts
├── terraform/              # Infrastructure as code
├── k8s/                    # Kubernetes manifests
├── tests/                  # Test suites
└── docs/                   # Documentation
```

## Key Commands

### Backend (Django)

```bash
# Database
python manage.py makemigrations
python manage.py migrate
python manage.py dbshell

# Testing
pytest
python manage.py test

# Static files
python manage.py collectstatic

# Shell
python manage.py shell

# Create app
python manage.py startapp app_name

# Load fixtures
python manage.py loaddata fixture_name.json
```

### Frontend (Next.js)

```bash
# Development
npm run dev

# Build
npm run build
npm start

# Lint
npm run lint
npm run lint:fix

# Type check
npm run type-check

# Test
npm test
npm run test:watch
npm run test:coverage
```

### Docker

```bash
# Development
docker-compose -f docker-compose.dev.yml up -d
docker-compose -f docker-compose.dev.yml down

# Production
docker-compose up -d
docker-compose down

# Build specific service
docker-compose build backend
docker-compose build frontend

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Testing

```bash
# Backend tests
cd backend
pytest --cov=. --cov-report=html
python manage.py test --parallel

# Frontend tests
cd frontend
npm test
npm run test:e2e

# Load testing
locust -f tests/load/locustfile.py
```

## API Endpoints

### Authentication
```http
POST /api/auth/register
POST /api/auth/login
POST /api/auth/refresh
POST /api/auth/logout
```

### Content Analysis
```http
POST /api/content-analysis/quick-scan
GET  /api/content-analysis/deeper-dive/{id}
POST /api/content-analysis/upload-content
GET  /api/content-analysis/analysis/{id}/status
GET  /api/content-analysis/my-analyses
```

### Community
```http
POST /api/community/feedback
GET  /api/community/feedback/{analysis_id}
POST /api/community/contributor/apply
POST /api/community/contributor/verify-aadhaar
```

### Learning
```http
GET  /api/learning/modules
GET  /api/learning/modules/{id}
GET  /api/learning/modules/{id}/quiz
POST /api/learning/modules/{id}/quiz/attempt
GET  /api/learning/progress
GET  /api/learning/leaderboard
```

## Environment Variables

### Backend (.env)
```env
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:pass@localhost:5432/db
REDIS_URL=redis://localhost:6379
JWT_SECRET=your-jwt-secret
SENDGRID_API_KEY=your-sendgrid-key
AADHAAR_API_KEY=your-aadhaar-key
HUGGINGFACE_TOKEN=your-hf-token
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
NEXT_PUBLIC_SENTRY_DSN=your-sentry-dsn
```

## Database Models

### Key Models
```python
# Content Analysis
class ContentAnalysis(models.Model):
    user = models.ForeignKey(User)
    content_type = models.CharField(max_length=20)
    text_content = models.TextField(null=True)
    credibility_score = models.CharField(max_length=20)
    confidence_score = models.FloatField()
    processing_status = models.CharField(max_length=20)

# Community Feedback
class CommunityFeedback(models.Model):
    analysis = models.ForeignKey(ContentAnalysis)
    user = models.ForeignKey(User)
    feedback_type = models.CharField(max_length=20)
    rating = models.IntegerField()
    comment = models.TextField()
    helpful_votes = models.IntegerField(default=0)

# Learning Module
class LearningModule(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50)
    difficulty = models.CharField(max_length=20)
    content = models.JSONField()
    points_reward = models.IntegerField()
```

## React Components

### Key Components
```typescript
// UI Context
const UIContext = React.createContext<UIContextType>()

// Main Page Components
const HomePage: React.FC = () => { ... }
const AnalysisPage: React.FC = () => { ... }
const LearningPage: React.FC = () => { ... }

// Shared Components
const VoiceInterface: React.FC<VoiceInterfaceProps> = () => { ... }
const FileUpload: React.FC<FileUploadProps> = () => { ... }
const AnalysisResults: React.FC<AnalysisResultsProps> = () => { ... }
```

### Hooks
```typescript
// Custom hooks
const useAnalysis = () => { ... }
const useVoice = () => { ... }
const useAuth = () => { ... }
const useLocalization = () => { ... }
```

## ML Pipeline

### Core Components
```python
# Content Analyzer
class ContentAnalyzer:
    def analyze_text(self, text: str) -> AnalysisResult
    def analyze_image(self, image_path: str) -> AnalysisResult
    def analyze_video(self, video_path: str) -> AnalysisResult
    def analyze_audio(self, audio_path: str) -> AnalysisResult

# Credibility Classifier
class CredibilityClassifier:
    def predict(self, features: Dict) -> Tuple[str, float]
    def explain(self, features: Dict) -> List[str]

# Feature Extractor
class FeatureExtractor:
    def extract_text_features(self, text: str) -> Dict
    def extract_image_features(self, image: np.ndarray) -> Dict
    def extract_audio_features(self, audio: np.ndarray) -> Dict
```

## Deployment

### Development
```bash
# Local development
docker-compose -f docker-compose.dev.yml up -d

# Access services
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# Database: localhost:5432
# Redis: localhost:6379
```

### Staging
```bash
# Deploy to staging
git push origin staging
# GitHub Actions automatically deploys
```

### Production
```bash
# Deploy infrastructure
cd terraform
terraform apply -var-file="production.tfvars"

# Deploy applications
kubectl apply -f k8s/
```

## Monitoring & Logging

### Health Checks
```http
GET /health              # Application health
GET /api/health         # API health
GET /metrics            # Prometheus metrics
```

### Logging
```python
import logging
logger = logging.getLogger(__name__)

# Log levels
logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical message")
```

### Monitoring Commands
```bash
# Check application status
kubectl get pods -n satyabodh
kubectl logs -f deployment/satyabodh-backend

# Check resource usage
kubectl top nodes
kubectl top pods -n satyabodh

# Port forwarding
kubectl port-forward service/satyabodh-backend 8000:80
```

## Testing Patterns

### Backend Testing
```python
# Test case example
class ContentAnalysisTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_text_analysis(self):
        response = self.client.post('/api/content-analysis/quick-scan', {
            'content_type': 'text',
            'text_content': 'Test content',
            'language': 'en'
        })
        self.assertEqual(response.status_code, 200)
```

### Frontend Testing
```typescript
// Test component example
import { render, screen, fireEvent } from '@testing-library/react';
import { VoiceInterface } from './VoiceInterface';

test('voice interface activation', () => {
  render(<VoiceInterface />);
  const button = screen.getByRole('button');
  fireEvent.click(button);
  expect(screen.getByText(/listening/i)).toBeInTheDocument();
});
```

## Common Debugging

### Backend Issues
```bash
# Database connection issues
python manage.py dbshell

# Django debug toolbar
pip install django-debug-toolbar

# Print SQL queries
from django.db import connection
print(connection.queries)

# Performance profiling
python -m cProfile manage.py runserver
```

### Frontend Issues
```bash
# React DevTools
npm install -g react-devtools

# Bundle analysis
npm run analyze

# TypeScript issues
npm run type-check

# Performance profiling
import { Profiler } from 'react';
```

### ML Pipeline Issues
```python
# Model debugging
import torch
print(f"CUDA available: {torch.cuda.is_available()}")

# Feature inspection
print(f"Feature shape: {features.shape}")
print(f"Feature stats: {features.describe()}")

# Model outputs
predictions = model.predict(features)
probabilities = model.predict_proba(features)
```

## Performance Optimization

### Backend
- Use database indexes
- Implement caching with Redis
- Optimize N+1 queries with select_related/prefetch_related
- Use async views for I/O bound operations
- Implement proper pagination

### Frontend
- Code splitting with Next.js
- Image optimization
- Lazy loading components
- Memoization with React.memo
- Service worker for caching

### Database
- Index frequently queried fields
- Use database connection pooling
- Implement read replicas
- Regular VACUUM and ANALYZE
- Monitor query performance

## Security Checklist

### Backend
- [ ] HTTPS enabled
- [ ] CORS properly configured
- [ ] SQL injection protection
- [ ] XSS protection
- [ ] CSRF protection
- [ ] Input validation
- [ ] Rate limiting
- [ ] Secure headers

### Frontend
- [ ] Content Security Policy
- [ ] XSS protection
- [ ] Secure cookie settings
- [ ] Input sanitization
- [ ] Authentication state management
- [ ] Secure API communication

### Infrastructure
- [ ] Network security groups
- [ ] SSL certificates
- [ ] Secret management
- [ ] Access controls
- [ ] Audit logging
- [ ] Vulnerability scanning

## Git Workflow

```bash
# Feature branch
git checkout -b feature/new-feature
git commit -m "feat: add new feature"
git push origin feature/new-feature

# Create pull request
# After review and approval:
git checkout main
git pull origin main
git merge feature/new-feature
git push origin main

# Hotfix
git checkout -b hotfix/critical-bug
git commit -m "fix: resolve critical bug"
git push origin hotfix/critical-bug
```

## Useful Resources

### Documentation
- [Django Documentation](https://docs.djangoproject.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [React Documentation](https://reactjs.org/docs)
- [Terraform Documentation](https://www.terraform.io/docs)

### Tools
- [Postman](https://www.postman.com/) - API testing
- [pgAdmin](https://www.pgadmin.org/) - PostgreSQL management
- [Redis Commander](https://github.com/joeferner/redis-commander) - Redis GUI
- [k9s](https://k9scli.io/) - Kubernetes CLI

### Monitoring
- [Sentry](https://sentry.io/) - Error tracking
- [New Relic](https://newrelic.com/) - Application monitoring
- [Prometheus](https://prometheus.io/) - Metrics collection
- [Grafana](https://grafana.com/) - Metrics visualization

## Emergency Procedures

### Application Down
1. Check service status: `kubectl get pods`
2. Check logs: `kubectl logs -f deployment/satyabodh-backend`
3. Scale up if needed: `kubectl scale deployment satyabodh-backend --replicas=5`
4. Rollback if needed: `kubectl rollout undo deployment/satyabodh-backend`

### Database Issues
1. Check connections: `SELECT * FROM pg_stat_activity;`
2. Kill long queries: `SELECT pg_terminate_backend(pid);`
3. Check disk space: `df -h`
4. Restore from backup if needed

### High Load
1. Enable autoscaling: `kubectl autoscale deployment satyabodh-backend --min=3 --max=20`
2. Check resource usage: `kubectl top pods`
3. Scale database read replicas
4. Enable CDN for static content

---

This quick reference provides the essential information developers need to work effectively with the SatyaBodh platform. Keep this document updated as the project evolves.
