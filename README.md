# HeartCare AI - Heart Disease Risk Assessment Platform

A modern Django web application that provides intelligent heart disease risk assessment using machine learning. The platform features a user-friendly multi-step interface, secure JWT authentication, and comprehensive risk analysis based on symptoms, medical history, and lifestyle factors.

## 🚀 Features

- **Interactive Risk Assessment**: Multi-step form with visual progress tracking
- **Smart Prediction Engine**: Machine learning model trained on comprehensive health data
- **User Authentication**: Secure JWT-based login and registration system
- **Modern UI/UX**: Responsive design with smooth animations and intuitive interface
- **Real-time Results**: Instant risk assessment with detailed probability scores
- **Mobile-Friendly**: Fully responsive design for all devices

## 🔬 How It Works

The application analyzes 17+ health indicators including:
- **Symptoms**: Chest pain, shortness of breath, fatigue, palpitations, dizziness
- **Medical History**: Blood pressure, cholesterol levels, diabetes
- **Lifestyle Factors**: Smoking, obesity, physical activity, stress levels
- **Demographics**: Age, gender, family history

The trained SGDClassifier model provides probability scores categorized as:
- **Low Risk**: < 40% probability
- **Medium Risk**: 40-75% probability  
- **High Risk**: ≥ 75% probability

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.12+
- pip (Python package manager)
- Git

### Quick Start (Local Development)

1. **Clone the repository**
   ```bash
   git clone https://github.com/Ephrame-A/Heart-disease-prediction.git
   cd Heart-disease-prediction
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup database**
   ```bash
   python manage.py migrate
   ```

5. **Download and prepare dataset**
   ```bash
   python scripts/download_dataset.py
   ```

6. **Train initial model**
   ```bash
   python scripts/train.py
   ```

7. **Start development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Open your browser and go to `http://127.0.0.1:8000`
   - Register a new account or login
   - Navigate to the prediction page to assess heart disease risk

## 🐳 Docker Deployment (Production)

For production deployment with automated model retraining capabilities:

### Build and Deploy

```bash
# Build and start all services
docker compose up --build -d

# Run database migrations
docker compose exec web python manage.py migrate

# Create admin user (optional)
docker compose exec web python manage.py createsuperuser

# Collect static files
docker compose exec web python manage.py collectstatic --noinput
```

### Services Included
- **Web Application**: Django app with Gunicorn server
- **Redis**: Message broker for background tasks
- **Celery Worker**: Handles background model retraining
- **Celery Beat**: Scheduler for automated daily retraining

### Manual Model Retraining
```bash
docker compose exec web python manage.py shell
>>> from predictor.tasks import retrain_incremental
>>> retrain_incremental.delay(10000)
```

## 🧠 Machine Learning Model

### Model Architecture
- **Algorithm**: Stochastic Gradient Descent (SGD) Classifier
- **Features**: 17 binary health indicators + age (18 total features)
- **Training**: Incremental learning with `partial_fit` for continuous improvement
- **Performance**: High accuracy with AUC-based model validation

### Model Retraining (Advanced)
- **Incremental Learning**: Updates model with new data without full retraining
- **Automated Schedule**: Daily retraining at 3:00 AM UTC (configurable)
- **Quality Control**: Only accepts model updates that maintain or improve AUC scores
- **Versioning**: Automatic backup of previous models in `models/archive/`
- **Metadata Tracking**: Training history stored in `models/training_meta.json`

## 📁 Project Structure

```
Heart-disease-prediction/
├── heart_disease_project/     # Django project settings
├── predictor/                 # Main application
│   ├── views.py              # API endpoints and page views
│   ├── models.py             # Database models
│   ├── serializers.py        # API serializers
│   └── tasks.py              # Background tasks
├── templates/                 # HTML templates
│   ├── base.html             # Base template
│   ├── index.html            # Homepage
│   └── predictor/            # App-specific templates
├── static/                    # CSS, JS, images
├── models/                    # ML model artifacts
├── scripts/                   # Utility scripts
└── requirements.txt          # Python dependencies
```

## 🔧 API Endpoints

- `POST /api/register/` - User registration
- `POST /api/token/` - JWT token authentication
- `POST /api/token/refresh/` - Refresh JWT token
- `GET /api/profile/` - User profile information
- `POST /api/predict/` - Heart disease risk prediction

## 🚀 Technology Stack

- **Backend**: Django 5.2.6, Django REST Framework
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Database**: SQLite (development), PostgreSQL (production ready)
- **ML**: scikit-learn, pandas, joblib
- **Authentication**: JWT (JSON Web Tokens)
- **Task Queue**: Celery with Redis
- **Deployment**: Docker, Docker Compose, Gunicorn
- **Styling**: Custom CSS with Font Awesome icons

## 📊 Dataset Information

The model is trained on a comprehensive heart disease dataset including:
- **Size**: 100,000+ patient records
- **Features**: Symptoms, medical history, lifestyle factors, demographics
- **Source**: Kaggle heart disease datasets
- **Format**: CSV with binary features and continuous age variable

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This application is for educational and demonstration purposes only. It should not be used as a substitute for professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare providers for medical concerns.

## 📞 Support

For support or questions, please open an issue on GitHub or contact the development team.

