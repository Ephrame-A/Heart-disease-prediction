# API Documentation

## Authentication Endpoints

### Register User
**POST** `/api/register/`

Register a new user account.

**Request Body:**
```json
{
  "username": "string",
  "email": "string",
  "password": "string",
  "password2": "string"
}
```

**Response:**
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "username": "string",
    "email": "string"
  }
}
```

### Login / Get Token
**POST** `/api/token/`

Authenticate user and receive JWT tokens.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### Refresh Token
**POST** `/api/token/refresh/`

Refresh an expired access token.

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

## User Endpoints

### Get User Profile
**GET** `/api/profile/`

Get current user profile information.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:**
```json
{
  "id": 1,
  "username": "string",
  "email": "string"
}
```

## Prediction Endpoints

### Heart Disease Risk Prediction
**POST** `/api/predict/`

Predict heart disease risk based on health indicators.

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/x-www-form-urlencoded
```

**Request Body (Form Data):**
```
Chest_Pain=0
Shortness_of_Breath=0
Fatigue=1
Palpitations=0
Dizziness=0
Swelling=0
Pain_Arms_Jaw_Back=0
Cold_Sweats_Nausea=0
High_BP=1
High_Cholesterol=1
Diabetes=0
Smoking=0
Obesity=0
Sedentary_Lifestyle=1
Family_History=1
Chronic_Stress=0
Gender=1
Age=45
```

**Response:**
```json
{
  "probability": 0.234,
  "label": "Low Risk"
}
```

**Risk Categories:**
- **Low Risk**: probability < 0.4 (< 40%)
- **Medium Risk**: 0.4 ≤ probability < 0.75 (40-75%)
- **High Risk**: probability ≥ 0.75 (≥ 75%)

## Error Responses

**400 Bad Request:**
```json
{
  "error": "Missing required fields: Age, Gender"
}
```

**401 Unauthorized:**
```json
{
  "detail": "Given token not valid for any token type"
}
```

**500 Internal Server Error:**
```json
{
  "error": "Internal server error"
}
```

## Health Indicators Reference

### Symptoms (Binary: 0=No, 1=Yes)
- `Chest_Pain`: Chest pain or discomfort
- `Shortness_of_Breath`: Difficulty breathing
- `Fatigue`: Unusual tiredness or exhaustion
- `Palpitations`: Heart racing or irregular heartbeat
- `Dizziness`: Feeling lightheaded or dizzy
- `Swelling`: Swelling in legs, ankles, or feet
- `Pain_Arms_Jaw_Back`: Pain radiating to arms, jaw, or back
- `Cold_Sweats_Nausea`: Cold sweating or feeling nauseous

### Medical History (Binary: 0=No, 1=Yes)
- `High_BP`: High blood pressure (hypertension)
- `High_Cholesterol`: Elevated cholesterol levels
- `Diabetes`: Type 1 or Type 2 diabetes

### Lifestyle Factors (Binary: 0=No, 1=Yes)
- `Smoking`: Current or recent smoking habit
- `Obesity`: Significantly overweight (BMI > 30)
- `Sedentary_Lifestyle`: Limited physical activity or exercise
- `Chronic_Stress`: Ongoing stress or anxiety

### Personal Information
- `Family_History`: Family history of heart disease (0=No, 1=Yes)
- `Gender`: Biological sex (0=Female, 1=Male)
- `Age`: Age in years (integer, 18-120)