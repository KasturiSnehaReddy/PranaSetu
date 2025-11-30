# Patient Management System - PranaSetu

## Overview

The application is now configured for **doctors** to manage patients and perform mental health risk analyses.

## Key Features

### 1. Patient Dashboard

- **View all patients** in a table with:
  - Patient ID, Name, Email, Age
  - Total analyses performed
  - Latest risk score
  - Action buttons (View, Edit, Delete)
- **Search patients** by name, email, or ID
- **Add new patients** with detailed information

### 2. Patient Management

- **Add Patient**: Click "Add Patient" button
  - Required: Patient Name
  - Optional: Email, Age, Gender, Phone, Notes
- **Edit Patient**: Click edit icon or "Edit Patient Info" button
- **Delete Patient**: Removes patient and all their analysis history
- **View Patient Details**: Click on any row to see full patient profile

### 3. Patient Analysis System

- Each patient has their own **analysis history**
- Analyses are stored per patient (not per doctor)
- View patient's:
  - Complete analysis timeline
  - Risk trend statistics
  - Analysis type breakdown
  - Risk distribution (High/Medium/Low)

### 4. Running Analyses

- **For specific patient**:
  - Open patient detail view
  - Click "New Analysis for this Patient"
  - Select analysis type (Text/Image/Combined)
  - Results are saved to patient's record
- **Quick analysis** (not saved to patient):
  - Go to "New Analysis" tab
  - Perform analysis without patient association

### 5. Credit System

- Doctor has credits (4 initial credits)
- Each analysis uses 1 credit
- Credits are tracked in doctor's profile
- Patient analyses deduct from doctor's credits

## API Endpoints

### Patient Routes (`/api/patient`)

- `GET /all` - Get all patients for logged-in doctor
- `GET /:id` - Get specific patient details
- `POST /create` - Add new patient
- `PUT /update/:id` - Update patient information
- `DELETE /delete/:id` - Delete patient
- `POST /:id/analysis` - Add analysis for patient
- `DELETE /:patientId/analysis/:analysisId` - Delete specific analysis

## Database Schema

### Patient Model

```javascript
{
  name: String (required),
  email: String,
  age: Number,
  gender: String,
  phone: String,
  notes: String,
  doctorId: ObjectId (references User),
  analyses: [{
    type: String (text/image/multimodal),
    inputText: String,
    imagePath: String,
    riskScore: Number (0-1),
    result: String,
    timestamp: Date,
    details: String
  }],
  latestRiskScore: Number,
  totalAnalyses: Number
}
```

## How to Use

### 1. Start the Backend

```bash
cd backend
node server.js
```

### 2. Open Frontend

- Open `frontend/index.html` in browser
- Login with your doctor account
- You'll be redirected to dashboard

### 3. Add Your First Patient

- Click "Add Patient" button
- Fill in patient details
- Click "Save Patient"

### 4. Analyze Patient Data

- Click on patient row to view details
- Click "New Analysis for this Patient"
- Choose analysis type:
  - **Text Only**: Social media posts, messages
  - **Image Only**: Photos, screenshots
  - **Text + Image**: Combined analysis
- Add any notes
- Click "Run Analysis"

### 5. View Results

- Risk score is displayed (0.00 - 1.00)
  - **Low Risk**: 0.00 - 0.40 (Green)
  - **Medium Risk**: 0.41 - 0.70 (Orange)
  - **High Risk**: 0.71 - 1.00 (Red)
- All analyses are saved to patient timeline
- Statistics automatically updated

## Navigation

- **Home Button** → Returns to Patient Dashboard
- **New Analysis** → Quick analysis without patient record
- **Profile** → View doctor's credits and usage history

## Features Comparison

| Feature          | Original (User-based) | New (Patient-based)       |
| ---------------- | --------------------- | ------------------------- |
| Main Entity      | User (self-service)   | Patient (doctor manages)  |
| Analysis Storage | Per user account      | Per patient record        |
| User Management  | Self-registration     | Doctor adds patients      |
| Credit Usage     | User's own credits    | Doctor's credits          |
| Use Case         | Individual users      | Clinical/medical practice |

## Important Notes

1. **Patient Privacy**: Each doctor only sees their own patients
2. **Data Persistence**: All analyses are permanently stored in MongoDB
3. **Credit Management**: Monitor your credits - each analysis costs 1 credit
4. **Backup**: Patient data includes full history - deletion is permanent
5. **Search**: Use search bar to quickly find patients by name or email

## Future Enhancements

- Export patient reports (PDF)
- Bulk analysis import
- Risk trend visualization charts
- Email notifications for high-risk patients
- Multi-doctor collaboration
- Patient consent management
