# 🧠 Prana-Setu: Mental Health Risk Assessment Platform

A comprehensive mental health risk assessment platform that combines machine learning-based suicide risk detection with a patient management system for healthcare professionals.

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Contributing](#contributing)

## ✨ Features

### 🔐 Doctor Dashboard
- **Patient Management**: Add, edit, view, and delete patient records
- **Multi-Modal Analysis**: Support for text, image, and combined (multimodal) mental health assessments
- **Real-time Risk Scoring**: ML-powered suicide risk detection (0.00-1.00 scale)
- **Analysis History**: Complete timeline of all patient analyses with risk trends
- **Visual Analytics**: Interactive graphs showing risk score progression over time
- **Image Preview**: View analyzed images directly in the dashboard
- **AI Clinical Assistant**: Get professional psychological insights and treatment recommendations

### 🤖 AI/ML Features
- **Multi-Modal Fusion Model**: Combines text, image, and object detection features
- **Text Analysis**: BERT-based text embedding for sentiment and suicide risk indicators
- **Image Analysis**: EfficientNet-based visual analysis with harmful object detection
- **Adaptive Weighting**: Dynamic weight adjustment based on input modality
- **Psychology Assistant**: Gemini AI-powered clinical support for doctors

### 💳 Credit System
- **Usage Tracking**: 0.04 credits per analysis
- **Credit Management**: Real-time credit balance updates
- **Usage History**: Complete log of all analyses performed

## 🛠 Tech Stack

### Frontend
- **HTML5/CSS3/JavaScript**: Vanilla JS with modern ES6+ features
- **RemixIcon**: Icon library for UI elements
- **Responsive Design**: Mobile-friendly interface

### Backend
- **Node.js**: Runtime environment
- **Express.js**: Web application framework
- **MongoDB**: NoSQL database for user and patient data
- **Mongoose**: MongoDB object modeling
- **JWT**: Authentication and authorization
- **bcryptjs**: Password hashing

### Machine Learning
- **Python 3.13**: Programming language
- **PyTorch**: Deep learning framework
- **FastAPI**: ML API server
- **Transformers (HuggingFace)**: BERT model for text analysis
- **EfficientNet**: Image feature extraction
- **Google Gemini AI**: LLM for clinical insights

## 📁 Project Structure

```
Hackathon_2025/
├── frontend/
│   ├── index.html              # Landing page
│   ├── login.html              # Login page
│   ├── signup.html             # Registration page
│   ├── dashboard.html          # Main doctor dashboard
│   └── public/
│       ├── css/                # Stylesheets
│       ├── js/                 # JavaScript files
│       └── Images/             # Static images
│
├── backend/
│   ├── server.js               # Express server entry point
│   ├── .env                    # Environment variables
│   ├── genai_helper.py         # Gemini AI integration
│   ├── requirements.txt        # Python dependencies
│   ├── models/
│   │   ├── User.js            # Doctor user schema
│   │   └── Patient.js         # Patient schema with analyses
│   ├── routes/
│   │   ├── auth.js            # Authentication routes
│   │   ├── user.js            # User management routes
│   │   ├── patient.js         # Patient CRUD + analysis routes
│   │   └── analysis.js        # AI psychology analysis routes
│   └── middleware/
│       └── auth.js            # JWT authentication middleware
│
└── udbhav/                     # ML Model
    ├── api.py                  # FastAPI ML server
    ├── inference.py            # Prediction pipeline
    ├── train_fusion.py         # Model training script
    ├── requirements.txt        # ML dependencies
    ├── fusion_model/           # Trained model weights
    ├── ckpts/                  # BERT checkpoints
    ├── img_embed_new/          # Image embeddings
    └── text_embed/             # Text embeddings
```

## 🚀 Installation

### Prerequisites
- Node.js (v14+)
- Python 3.13+
- MongoDB (local or Atlas)
- Google Gemini API key

### Backend Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd Hackathon_2025/backend
```

2. **Install Node.js dependencies**
```bash
npm install
```

3. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
Create a `.env` file in the `backend` directory:
```env
MONGODB_URI=mongodb://localhost:27017/pranasetu
PORT=5000
JWT_SECRET=your_jwt_secret_key_here
YOUR_API_KEY=your_gemini_api_key_here
```

5. **Start the backend server**
```bash
npm run dev
```

### ML Model Setup

1. **Navigate to ML directory**
```bash
cd ../udbhav
```

2. **Install ML dependencies**
```bash
pip install -r requirements.txt
```

3. **Download model weights**
- Ensure `fusion_model/best_fusion_model.pth` exists
- Ensure `ckpts/checkpoint-4500/` contains BERT weights
- Ensure embedding files are in `img_embed_new/` and `text_embed/`

4. **Start the ML API server**
```bash
python api.py
```
The ML API will run on `http://localhost:8000`

### Frontend Setup

1. **Open the frontend**
Simply open `frontend/index.html` in a browser or use a live server:
```bash
# Using Python
cd frontend
python -m http.server 3000

# Using Node.js (http-server)
npx http-server frontend -p 3000
```

## ⚙️ Configuration

### MongoDB Setup
- **Local**: Install MongoDB and ensure it's running on `mongodb://localhost:27017`
- **Atlas**: Create a cluster and update `MONGODB_URI` in `.env`

### API Keys
- **Gemini AI**: Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
- Add to `.env` as `YOUR_API_KEY=your_key_here`

## 📖 Usage

### 1. Register as a Doctor
- Navigate to signup page
- Create an account with email and password
- Login with credentials

### 2. Manage Patients
- Add new patients with details (name, age, gender, contact, notes)
- Edit patient information
- View patient profiles and analysis history

### 3. Run Risk Assessments
- Select a patient from the dashboard
- Click "New Analysis for this Patient"
- Choose analysis type:
  - **Text Only**: Enter patient's written content
  - **Image Only**: Upload relevant images
  - **Multimodal**: Combine text and images
- Click "Run Analysis"
- View risk score (0.00-1.00) with color-coded severity

### 4. Get Clinical Insights
- In patient detail view, click "Get My Analysis" on any text-based analysis
- Receive AI-generated clinical assessment including:
  - Risk analysis and contributing factors
  - Diagnostic considerations
  - Treatment recommendations
  - Patient management strategies
  - Warning signs to monitor

### 5. Track Patient Progress
- View risk trend graphs over time
- Monitor analysis history in timeline format
- Review statistics (total analyses, average risk, distribution)

## 🔌 API Documentation

### Authentication Endpoints

#### Register
```http
POST /api/auth/register
Content-Type: application/json

{
  "name": "Dr. John Smith",
  "email": "doctor@example.com",
  "password": "securepassword"
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "doctor@example.com",
  "password": "securepassword"
}
```

### Patient Endpoints

#### Get All Patients
```http
GET /api/patient/all
Authorization: Bearer <token>
```

#### Create Patient
```http
POST /api/patient/create
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Jane Doe",
  "email": "jane@example.com",
  "age": 28,
  "gender": "female",
  "phone": "1234567890",
  "notes": "First visit"
}
```

#### Add Analysis
```http
POST /api/patient/:id/analysis
Authorization: Bearer <token>
Content-Type: application/json

{
  "type": "text",
  "inputText": "I feel hopeless...",
  "imagePath": "",
  "imageData": "",
  "riskScore": 0.65,
  "result": "MEDIUM risk",
  "details": "Analysis details"
}
```

### ML Prediction Endpoints

#### Text Analysis
```http
POST http://localhost:8000/predict/text
Content-Type: multipart/form-data

text: "I feel hopeless and alone"
```

#### Image Analysis
```http
POST http://localhost:8000/predict/image
Content-Type: multipart/form-data

image: <file>
```

#### Multimodal Analysis
```http
POST http://localhost:8000/predict/multimodal
Content-Type: multipart/form-data

text: "I feel hopeless"
image: <file>
```

### AI Clinical Assistant

#### Get Psychology Analysis
```http
POST /api/analysis/psychology-help
Authorization: Bearer <token>
Content-Type: application/json

{
  "text": "Patient's input text",
  "riskScore": 0.65
}
```

## 🎨 UI Features

- **Color-coded Risk Levels**:
  - 🟢 Low (0.00-0.40): Green
  - 🟡 Medium (0.41-0.70): Orange
  - 🔴 High (0.71-1.00): Red

- **Interactive Graphs**: SVG-based risk trend visualization
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Real-time Updates**: Instant credit balance and analysis updates
- **Image Viewer**: Modal-based full-size image preview

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is created for hackathon purposes.

## 👥 Team

- **ML Model**: Suicide risk detection using multi-modal fusion
- **Backend**: Patient management and authentication system
- **Frontend**: Doctor dashboard and analytics interface
- **AI Integration**: Clinical assistant using Gemini AI

## 🆘 Support

For support, please contact the development team or open an issue in the repository.

---

**Note**: This is a clinical decision support tool and should not be used as the sole basis for diagnosis or treatment. Always consult with qualified mental health professionals.
