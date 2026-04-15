# University Smart Enrollment Portal

A full-stack university enrollment portal with AI-powered dropout risk prediction.

## 🚀 Features

### For Students
- Login with secure JWT authentication
- View personal attendance percentage
- Check CGPA and grades
- Monitor payment warnings
- See dropout risk score with explanations
- Get attendance improvement recommendations

### For Admin/Teachers
- Access all students' information
- Update attendance and grades
- Manage payment records
- Monitor student dropout risk
- Export data for analysis

### AI-Powered Risk Prediction
- **CatBoost** machine learning model for dropout prediction
- Automatic fallback to rule-based scoring
- Explainable risk factors
- Feature importance visualization
- Easy model retraining pipeline

## 🛠️ Tech Stack

**Backend**
- Django 5.2.6
- Django REST Framework
- MySQL database
- JWT authentication (SimpleJWT)
- CatBoost 1.2.8 for ML

**Frontend**
- Angular 9
- Bootstrap
- HttpClient with interceptors

## 📋 Quick Start

### Prerequisites
- Python 3.8+
- MySQL 5.7+
- Node.js 14+ (for Angular)
- pip

### Backend Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure database**
   - Create MySQL database: `smart_enrollment_db`
   - Create user: `enroll_user`
   - Update credentials in `smart_enrollment/settings.py`

3. **Run migrations**
   ```bash
   python manage.py migrate
   ```

4. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

5. **Start server**
   ```bash
   python manage.py runserver
   ```

### Machine Learning Setup

1. **Export training data**
   ```bash
   python manage.py export_training_csv
   ```

2. **Edit training_data.csv**
   - Add `dropout_label=1` for actual dropout cases

3. **Train CatBoost model**
   ```bash
   python train_dropout_model.py
   ```
   
   Outputs:
   - `enrollment_app/risk_model.cbm` - Binary model
   - `feature_importance.png` - Visualization

4. **Test model**
   - Call risk endpoint: `GET /api/students/<id>/risk/`
   - Or rename model to test fallback

### Frontend Setup

```bash
cd <angular-project-directory>
npm install
ng serve
```

## 📚 Documentation

- **[CATBOOST_SETUP_GUIDE.md](CATBOOST_SETUP_GUIDE.md)** - Complete ML setup and usage
- **[POSTMAN_API_EXAMPLES.md](POSTMAN_API_EXAMPLES.md)** - API testing guide with examples
- **[AI_PROMPT_FOR_CATBOOST_CHAT.md](AI_PROMPT_FOR_CATBOOST_CHAT.md)** - Next enhancement prompt
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Detailed project overview
- **[IMPLEMENTATION_CHECKLIST.md](IMPLEMENTATION_CHECKLIST.md)** - Implementation status

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/token/` - Get JWT tokens
- `POST /api/auth/refresh/` - Refresh access token

### Students
- `GET /api/students/` - List students
- `GET /api/students/me/` - Get own details
- `GET /api/students/<id>/risk/` - **Get dropout risk** 🎯
- `GET /api/students/<id>/attendance_projection/` - Calculate needed attendance
- `POST /api/students/` - Create student (admin)
- `PATCH /api/students/<id>/` - Update student

### Payments
- `GET /api/payments/` - List payments
- `POST /api/payments/` - Create payment
- `PATCH /api/payments/<id>/` - Update payment

## 🤖 AI Risk Model

### Features
1. **Attendance %** (0-100)
2. **CGPA** (0-10 scale)
3. **Overdue payments** (count)

### How It Works

**Primary**: CatBoost ML model (if trained)
```json
{
    "risk": 45,
    "reasons": [
        "Attendance below 75% (72.5%)",
        "1 overdue payment(s)"
    ]
}
```

**Fallback**: Rule-based weighted scoring
- 50% attendance risk
- 30% CGPA risk
- 20% payment risk

### Risk Interpretation
- 0-30: Low risk
- 31-60: Medium risk
- 61-80: High risk
- 81-100: Critical risk

## 📁 Project Structure

```
.
├── smart_enrollment/          # Django project
│   ├── settings.py            # Configuration
│   └── urls.py                # URL routing
├── enrollment_app/            # Main app
│   ├── models.py              # Student, Payment models
│   ├── views.py               # API views + risk endpoint
│   ├── serializers.py         # DRF serializers
│   ├── permissions.py         # Access control
│   ├── risk_model.cbm        # CatBoost model (generated)
│   └── management/commands/
│       └── export_training_csv.py
├── train_dropout_model.py    # ML training script
├── training_data.csv         # Training data (generated)
├── requirements.txt          # Python dependencies
└── *.md                      # Documentation
```

## 🧪 Testing

### Quick Test
```bash
# Get JWT token
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"..."}'

# Get risk prediction
curl -X GET http://localhost:8000/api/students/1/risk/ \
  -H "Authorization: Bearer <token>"
```

### Full API Tests
See [POSTMAN_API_EXAMPLES.md](POSTMAN_API_EXAMPLES.md) for comprehensive testing guide.

## 🔐 Permissions

- **Staff/Admin**: Full access to all records
- **Students**: Read-only access to their own data
- **All endpoints**: Require JWT authentication

## 🚀 Next Steps

Use **[AI_PROMPT_FOR_CATBOOST_CHAT.md](AI_PROMPT_FOR_CATBOOST_CHAT.md)** for:
- Hyperparameter tuning
- SHAP/LIME explainability
- More features
- Cross-validation
- Model versioning
- Performance monitoring

## 📝 Dependencies

Key packages:
- Django==5.2.6
- djangorestframework==3.16.1
- djangorestframework-simplejwt==5.5.1
- catboost==1.2.8
- pandas==2.3.3
- numpy==2.3.4
- mysqlclient==2.2.4

See `requirements.txt` for full list.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

## 📄 License

[Your License Here]

## 🙏 Acknowledgments

Built with Django, Angular, and CatBoost.

