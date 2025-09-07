# SatyaBodh - AI-Powered Misinformation Detection Platform

![SatyaBodh Logo](assets/logo.png)

## Overview

SatyaBodh is a comprehensive, AI-powered platform designed to combat misinformation in the multilingual Indian context. The platform leverages Google Cloud AI to detect, explain, and educate users about manipulative content across text, images, and videos.

### Key Features

- **🎯 Quick Scan**: Instant credibility assessment with traffic-light scoring (Red/Yellow/Green)
- **🔍 Deeper Dive**: Detailed explainable AI analysis with cultural metaphors
- **📚 Learning Mode**: Gamified media literacy training with modules, quizzes, and progress tracking
- **🗣️ Voice-First Interface**: Multilingual voice commands supporting Hindi, English, Tamil, and code-mixed variants
- **👥 Community Moderation**: Three-tiered feedback system with Trusted Contributors and Expert Moderators
- **📱 Adaptive UI**: Beginner, Standard, and Expert modes with dynamic complexity adjustment
- **🌐 Offline Capability**: Core features work in low-connectivity environments
- **🔐 Privacy-First**: Secure data handling with minimal retention, compliant with Indian privacy laws

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    SatyaBodh Platform                       │
├─────────────────────────────────────────────────────────────┤
│  Frontend (Next.js/React)                                  │
│  ├─ Adaptive UI (Beginner/Standard/Expert)                 │
│  ├─ Voice Interface (Multilingual)                         │
│  ├─ Learning Mode (Gamified)                               │
│  └─ PWA for Mobile                                         │
├─────────────────────────────────────────────────────────────┤
│  Backend API (Python/FastAPI)                              │
│  ├─ Content Analysis Engine                                │
│  ├─ Community Moderation System                            │
│  ├─ User Management & Authentication                       │
│  └─ External API Integration                               │
├─────────────────────────────────────────────────────────────┤
│  AI/ML Pipeline                                            │
│  ├─ Google Cloud Natural Language AI                       │
│  ├─ Google Cloud Vision AI                                 │
│  ├─ Explainable AI (SHAP/LIME)                            │
│  └─ Custom Models for Indian Context                       │
├─────────────────────────────────────────────────────────────┤
│  Data Layer                                                │
│  ├─ PostgreSQL (Primary Database)                          │
│  ├─ Redis (Caching & Sessions)                            │
│  └─ Cloud Storage (Media Files)                           │
├─────────────────────────────────────────────────────────────┤
│  External Integrations                                     │
│  ├─ PIB Fact Check API                                     │
│  ├─ Aadhaar Verification API                              │
│  └─ CoWIN API (Health Schemes)                            │
└─────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Backend
- **Python 3.9+** with FastAPI
- **PostgreSQL** for primary data storage
- **Redis** for caching and session management
- **Google Cloud AI Platform** for ML services
- **Docker** for containerization

### Frontend
- **Next.js 13+** with React 18
- **TypeScript** for type safety
- **Tailwind CSS** for styling
- **PWA** capabilities for mobile
- **Web Speech API** for voice interface

### AI/ML
- **Google Cloud Natural Language AI**
- **Google Cloud Vision AI**
- **SHAP/LIME** for explainable AI
- **TensorFlow** for custom models
- **scikit-learn** for data preprocessing

### Infrastructure
- **Google Cloud Platform**
- **Cloud Run** for serverless deployment
- **Cloud SQL** for managed PostgreSQL
- **Cloud Storage** for media files
- **Cloud CDN** for global content delivery

## Project Structure

```
satyabodh/
├── backend/                 # Backend API service
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Core functionality
│   │   ├── db/             # Database models and operations
│   │   ├── ml/             # ML pipeline and models
│   │   └── services/       # Business logic
│   ├── tests/
│   └── requirements.txt
├── frontend/               # Next.js frontend
│   ├── components/         # React components
│   ├── pages/              # Next.js pages
│   ├── public/             # Static assets
│   ├── styles/             # CSS and styling
│   └── utils/              # Utility functions
├── ml/                     # Machine Learning models
│   ├── training/           # Model training scripts
│   ├── preprocessing/      # Data preprocessing
│   └── evaluation/         # Model evaluation
├── docs/                   # Documentation
├── infra/                  # Infrastructure as code
├── scripts/                # Deployment and utility scripts
└── docker-compose.yml
```

## Getting Started

### Prerequisites

1. **Google Cloud Account** with enabled APIs:
   - Natural Language AI
   - Vision AI
   - Cloud SQL
   - Cloud Storage

2. **API Keys** (stored in environment variables):
   - PIB Fact Check API
   - Aadhaar Verification API

3. **Development Environment**:
   - Node.js 16+
   - Python 3.9+
   - Docker & Docker Compose

### Installation

1. Clone the repository:
```bash
git clone https://github.com/your-org/satyabodh.git
cd satyabodh
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Start development environment:
```bash
docker-compose up -d
```

4. Install dependencies:
```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

5. Run database migrations:
```bash
cd backend
alembic upgrade head
```

6. Start development servers:
```bash
# Backend (Terminal 1)
cd backend
uvicorn app.main:app --reload

# Frontend (Terminal 2)
cd frontend
npm run dev
```

## User Flow Diagrams

The project includes detailed user flow diagrams for all major features:

- **Content Verification Flow**: How users submit and analyze content
- **Community Moderation**: Three-tiered feedback system workflow
- **Contributor Application**: Aadhaar-based verification process
- **Expert Analysis**: Detailed forensic breakdown for journalists
- **Media Literacy Training**: Gamified learning experience
- **Offline Usage**: Functionality in low-connectivity scenarios
- **User Onboarding**: Adaptive interface selection
- **Voice Inquiry**: Voice-first interaction flow

## API Documentation

Once the development server is running, API documentation is available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

### E2E Tests
```bash
npm run test:e2e
```

## Deployment

### Development
```bash
docker-compose up
```

### Production (Google Cloud)
```bash
# Deploy backend
gcloud run deploy satyabodh-api --source=./backend

# Deploy frontend
npm run build
gcloud app deploy
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Google Cloud AI Platform for ML services
- Government of India for PIB Fact Check API
- All contributors and beta testers
- Media literacy organizations for content guidance

## Support

For support, email support@satyabodh.ai or join our Slack channel.

## Roadmap

### Phase 1: MVP (Q1 2026)
- [x] Core content analysis engine
- [x] Basic UI with traffic-light scoring
- [x] Simple community feedback
- [ ] PIB API integration
- [ ] Mobile responsive design

### Phase 2: Enhanced Features (Q2 2026)
- [ ] Full Learning Mode with gamification
- [ ] Three-tiered community system
- [ ] Voice interface
- [ ] Offline functionality

### Phase 3: Scale & Optimize (Q3-Q4 2026)
- [ ] Multiple Indian languages
- [ ] Advanced AI models
- [ ] Performance optimizations
- [ ] Enterprise features

---

Built with ❤️ for a more informed India
