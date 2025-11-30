# PranaSetu

Full-stack application with AI-powered multi-modal analysis and patient management system.

## ✨ Features

- Patient management dashboard
- Multi-modal analysis (text, image, combined)
- Real-time risk scoring with ML
- AI-powered clinical insights
- Analysis history and trend visualization

## 🛠 Tech Stack

**Frontend:** HTML5, CSS3, JavaScript  
**Backend:** Node.js, Express.js, MongoDB  
**ML:** Python, PyTorch, FastAPI, BERT, EfficientNet  
**AI:** Google Gemini AI

## 🚀 Quick Start

### Backend
```bash
cd backend
npm install
pip install -r requirements.txt
npm run dev
```

### ML API
```bash
cd udbhav
pip install -r requirements.txt
python api.py
```

### Frontend
Open `frontend/index.html` in your browser or:
```bash
cd frontend
python -m http.server 3000
```

## ⚙️ Configuration

Create `.env` in backend directory:
```env
MONGODB_URI=mongodb://localhost:27017/pranasetu
PORT=5000
JWT_SECRET=your_secret_key
YOUR_API_KEY=your_gemini_api_key
```

## 📖 Usage

1. Register/Login as a user
2. Add and manage patients
3. Run analysis (text/image/multimodal)
4. View risk scores and insights
5. Track patient history and trends

## 📝 License

This project is for educational purposes.
