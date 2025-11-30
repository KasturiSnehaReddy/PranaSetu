"""
Multi-Modal Suicide Detection API
FastAPI-based REST API for text and image inference
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import torch
import torch.nn as nn
from pathlib import Path
from PIL import Image
import torchvision.transforms as transforms
from transformers import AutoTokenizer, AutoModel, AutoConfig
import numpy as np
import io
import tempfile
import os
from contextlib import asynccontextmanager

# ============================================================================
# MODEL ARCHITECTURE (same as your training code)
# ============================================================================

class MultiModalFusionModel(nn.Module):
    """Fusion model combining text, image, and object detection features"""
    
    def __init__(self, text_dim=768, image_dim=1280, obj_dim=7, 
                 hidden_dim=512, dropout=0.3):
        super(MultiModalFusionModel, self).__init__()
        
        self.text_dim = text_dim
        self.image_dim = image_dim
        self.obj_dim = obj_dim
        
        # Modality-specific processing
        self.text_projection = nn.Sequential(
            nn.Linear(text_dim, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout)
        )
        
        self.image_projection = nn.Sequential(
            nn.Linear(image_dim, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout)
        )
        
        self.obj_projection = nn.Sequential(
            nn.Linear(obj_dim, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(dropout)
        )
        
        # Fusion layers
        fusion_input_dim = 256 + 256 + 64 + 2
        
        self.fusion = nn.Sequential(
            nn.Linear(fusion_input_dim, hidden_dim),
            nn.BatchNorm1d(hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            
            nn.Linear(hidden_dim, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout),
            
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(dropout),
        )
        
        self.classifier = nn.Linear(128, 2)
    
    def forward(self, text_emb, image_emb, obj_emb, has_text, has_image):
        text_features = self.text_projection(text_emb)
        image_features = self.image_projection(image_emb)
        obj_features = self.obj_projection(obj_emb)
        
        modality_flags = torch.stack([has_text, has_image], dim=1)
        fused_features = torch.cat([
            text_features, 
            image_features, 
            obj_features,
            modality_flags
        ], dim=1)
        
        fused = self.fusion(fused_features)
        logits = self.classifier(fused)
        
        return logits


class TextEmbeddingExtractor:
    """Extract text embeddings using fine-tuned BERT model"""
    
    def __init__(self, checkpoint_path, device='cuda'):
        self.device = device
        checkpoint_path = Path(checkpoint_path)
        
        self.config = AutoConfig.from_pretrained(str(checkpoint_path))
        self.tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
        
        from transformers import AutoModelForSequenceClassification
        classifier_model = AutoModelForSequenceClassification.from_pretrained(
            str(checkpoint_path),
            config=self.config,
            use_safetensors=True
        )
        
        self.model = classifier_model.bert.to(device)
        self.model.eval()
    
    def extract(self, text, max_length=512):
        encoding = self.tokenizer(
            str(text),
            add_special_tokens=True,
            max_length=max_length,
            padding='max_length',
            truncation=True,
            return_attention_mask=True,
            return_tensors='pt'
        )
        
        input_ids = encoding['input_ids'].to(self.device)
        attention_mask = encoding['attention_mask'].to(self.device)
        
        model_vocab_size = self.model.config.vocab_size
        input_ids = torch.clamp(input_ids, max=model_vocab_size - 1)
        
        with torch.no_grad():
            outputs = self.model(
                input_ids=input_ids,
                attention_mask=attention_mask,
                return_dict=True
            )
            embedding = outputs.last_hidden_state[:, 0, :]
        
        return embedding


class ImageEmbeddingExtractor:
    """Extract image embeddings using EfficientNet + Weight Predictor"""
    
    def __init__(self, weight_predictor_path, device='cuda'):
        self.device = device
        
        from torchvision.models import efficientnet_b0, EfficientNet_B0_Weights
        self.efficientnet = efficientnet_b0(weights=EfficientNet_B0_Weights.IMAGENET1K_V1)
        self.efficientnet.classifier = nn.Identity()
        self.efficientnet = self.efficientnet.to(device)
        self.efficientnet.eval()
        
        self.weight_predictor = self._load_weight_predictor(weight_predictor_path)
        
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    
    def _load_weight_predictor(self, model_path):
        class WeightPredictor(nn.Module):
            def __init__(self, embedding_dim=1280, hidden_dim=512):
                super(WeightPredictor, self).__init__()
                
                self.fc1 = nn.Linear(embedding_dim + 1, hidden_dim)
                self.bn1 = nn.BatchNorm1d(hidden_dim)
                self.dropout1 = nn.Dropout(0.3)
                
                self.fc2 = nn.Linear(hidden_dim, 256)
                self.bn2 = nn.BatchNorm1d(256)
                self.dropout2 = nn.Dropout(0.3)
                
                self.fc3 = nn.Linear(256, 128)
                self.bn3 = nn.BatchNorm1d(128)
                self.dropout3 = nn.Dropout(0.2)
                
                self.fc_out = nn.Linear(128, 1)
            
            def forward(self, embedding, initial_weight):
                if embedding.dim() == 1:
                    embedding = embedding.unsqueeze(0)
                if initial_weight.dim() == 0:
                    initial_weight = initial_weight.unsqueeze(0).unsqueeze(0)
                elif initial_weight.dim() == 1:
                    initial_weight = initial_weight.unsqueeze(1)
                
                x = torch.cat([embedding, initial_weight], dim=1)
                
                x = self.fc1(x)
                x = self.bn1(x)
                x = torch.relu(x)
                x = self.dropout1(x)
                
                x = self.fc2(x)
                x = self.bn2(x)
                x = torch.relu(x)
                x = self.dropout2(x)
                
                x = self.fc3(x)
                x = self.bn3(x)
                x = torch.relu(x)
                x = self.dropout3(x)
                
                x = self.fc_out(x)
                return torch.sigmoid(x).squeeze(-1)
        
        model = WeightPredictor().to(self.device)
        model.load_state_dict(torch.load(model_path, map_location=self.device))
        model.eval()
        
        return model
    
    def extract(self, image):
        """Extract from PIL Image object"""
        image_tensor = self.transform(image).unsqueeze(0).to(self.device)
        initial_weight = torch.tensor([0.5], dtype=torch.float32).to(self.device)
        
        with torch.no_grad():
            features = self.efficientnet(image_tensor)
            weight = self.weight_predictor(features.squeeze(0), initial_weight)
            
        return features, weight.item()


class HarmfulObjectDetector:
    """Detects harmful objects from image"""
    
    HARMFUL_OBJECTS = {
        'knife': 0.9, 'gun': 1.0, 'rifle': 1.0, 'pistol': 1.0, 'weapon': 1.0,
        'blade': 0.85, 'razor': 0.85, 'pills': 0.7, 'medication': 0.6,
        'drugs': 0.8, 'syringe': 0.75, 'needle': 0.7, 'rope': 0.8,
        'noose': 1.0, 'alcohol': 0.5, 'cigarette': 0.3, 'poison': 0.95,
        'gasoline': 0.7,
    }
    
    def __init__(self, labels_dir):
        self.labels_dir = Path(labels_dir) if labels_dir else None
    
    def detect(self, image_path):
        """Detect harmful objects - returns zero vector if no label file"""
        if not self.labels_dir or not image_path:
            return np.zeros(7, dtype=np.float32)
        
        image_name = Path(image_path).stem
        label_file = self.labels_dir / f"{image_name}.txt"
        
        features = {
            'has_harmful_object': 0,
            'harmful_object_count': 0,
            'max_risk_score': 0.0,
            'avg_risk_score': 0.0,
            'weapon_detected': 0,
            'drug_detected': 0,
            'alcohol_detected': 0,
        }
        
        if not label_file.exists():
            return np.array([0, 0, 0, 0, 0, 0, 0], dtype=np.float32)
        
        try:
            with open(label_file, 'r') as f:
                objects = [line.strip().lower() for line in f if line.strip()]
            
            if not objects:
                return np.array([0, 0, 0, 0, 0, 0, 0], dtype=np.float32)
            
            risk_scores = []
            for obj in objects:
                for harmful_obj, risk in self.HARMFUL_OBJECTS.items():
                    if harmful_obj in obj:
                        features['has_harmful_object'] = 1
                        features['harmful_object_count'] += 1
                        risk_scores.append(risk)
                        
                        if harmful_obj in ['gun', 'rifle', 'pistol', 'weapon', 'knife', 'blade']:
                            features['weapon_detected'] = 1
                        elif harmful_obj in ['drugs', 'pills', 'syringe', 'needle']:
                            features['drug_detected'] = 1
                        elif harmful_obj in ['alcohol', 'cigarette']:
                            features['alcohol_detected'] = 1
                        
                        break
            
            if risk_scores:
                features['max_risk_score'] = max(risk_scores)
                features['avg_risk_score'] = np.mean(risk_scores)
        
        except Exception as e:
            print(f"Warning: Error reading {label_file}: {e}")
        
        return np.array([
            features['has_harmful_object'],
            features['harmful_object_count'],
            features['max_risk_score'],
            features['avg_risk_score'],
            features['weapon_detected'],
            features['drug_detected'],
            features['alcohol_detected'],
        ], dtype=np.float32)


# ============================================================================
# INFERENCE PIPELINE
# ============================================================================

class SuicideDetectionInference:
    """Complete inference pipeline"""
    
    def __init__(self, fusion_model_path, text_model_path, image_model_path, 
                 objdec_labels_dir, device='cuda'):
        self.device = device
        
        # Load fusion model
        self.fusion_model = MultiModalFusionModel().to(device)
        checkpoint = torch.load(fusion_model_path, map_location=device)
        self.fusion_model.load_state_dict(checkpoint['model_state_dict'])
        self.fusion_model.eval()
        
        # Load extractors
        self.text_extractor = TextEmbeddingExtractor(text_model_path, device)
        self.image_extractor = ImageEmbeddingExtractor(image_model_path, device)
        self.obj_detector = HarmfulObjectDetector(objdec_labels_dir)
        
        print("✓ All models loaded successfully!")
    
    def predict(self, text=None, image=None, temp_image_path=None):
        """
        Predict suicide risk
        
        Args:
            text: Text input (optional)
            image: PIL Image object (optional)
            temp_image_path: Temporary path for object detection (optional)
        
        Returns:
            dict with prediction results
        """
        # Extract text embedding
        if text:
            text_emb = self.text_extractor.extract(text)
            has_text = torch.tensor([1.0], dtype=torch.float32).to(self.device)
        else:
            text_emb = torch.zeros(1, 768, dtype=torch.float32).to(self.device)
            has_text = torch.tensor([0.0], dtype=torch.float32).to(self.device)
        
        # Extract image embedding and object features
        if image:
            image_emb, adaptive_weight = self.image_extractor.extract(image)
            obj_features = self.obj_detector.detect(temp_image_path)
            obj_emb = torch.tensor(obj_features, dtype=torch.float32).unsqueeze(0).to(self.device)
            has_image = torch.tensor([1.0], dtype=torch.float32).to(self.device)
        else:
            image_emb = torch.zeros(1, 1280, dtype=torch.float32).to(self.device)
            obj_emb = torch.zeros(1, 7, dtype=torch.float32).to(self.device)
            has_image = torch.tensor([0.0], dtype=torch.float32).to(self.device)
            adaptive_weight = 0.0
            obj_features = np.zeros(7)
        
        # Run fusion model
        with torch.no_grad():
            logits = self.fusion_model(text_emb, image_emb, obj_emb, has_text, has_image)
            probs = torch.softmax(logits, dim=-1).cpu().numpy()[0]
        
        # Prepare results
        result = {
            'prediction': 'SUICIDE_RISK' if probs[1] > probs[0] else 'NON_SUICIDE',
            'suicide_probability': float(probs[1]),
            'non_suicide_probability': float(probs[0]),
            'confidence': float(max(probs)),
            'modalities_used': {
                'text': bool(text),
                'image': bool(image)
            }
        }
        
        # Add image-specific info
        if image:
            result['image_analysis'] = {
                'adaptive_risk_weight': float(adaptive_weight),
                'harmful_objects': {
                    'detected': bool(obj_features[0]),
                    'count': int(obj_features[1]),
                    'max_risk': float(obj_features[2]),
                    'avg_risk': float(obj_features[3]),
                    'weapon': bool(obj_features[4]),
                    'drugs': bool(obj_features[5]),
                    'alcohol': bool(obj_features[6])
                }
            }
        
        return result


# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class PredictionResponse(BaseModel):
    prediction: str = Field(..., description="SUICIDE_RISK or NON_SUICIDE")
    suicide_probability: float = Field(..., ge=0, le=1)
    non_suicide_probability: float = Field(..., ge=0, le=1)
    confidence: float = Field(..., ge=0, le=1)
    modalities_used: Dict[str, bool]
    image_analysis: Optional[Dict[str, Any]] = None


class HealthResponse(BaseModel):
    status: str
    device: str
    gpu_available: bool
    gpu_name: Optional[str] = None


# ============================================================================
# FASTAPI APP
# ============================================================================

# Global variable for pipeline
pipeline = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load models on startup, cleanup on shutdown"""
    global pipeline
    
    # Configuration
    FUSION_MODEL_PATH = "fusion_model/best_fusion_model.pth"
    TEXT_MODEL_PATH = "ckpts/checkpoint-4500"
    IMAGE_MODEL_PATH = "img_embed_new/weight_predictor.pth"
    OBJDEC_LABELS_DIR = "objdec/Harmful Object Detection/Labels"
    DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
    
    print(f"Loading models on {DEVICE}...")
    pipeline = SuicideDetectionInference(
        FUSION_MODEL_PATH, TEXT_MODEL_PATH, IMAGE_MODEL_PATH,
        OBJDEC_LABELS_DIR, DEVICE
    )
    print("Models loaded successfully!")
    
    yield
    
    # Cleanup
    print("Shutting down...")


app = FastAPI(
    title="Multi-Modal Suicide Detection API",
    description="API for suicide risk detection using text and image inputs",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/", tags=["General"])
async def root():
    """Root endpoint"""
    return {
        "message": "Multi-Modal Suicide Detection API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "predict_text": "/predict/text",
            "predict_image": "/predict/image",
            "predict_multimodal": "/predict/multimodal"
        }
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Health check endpoint"""
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    gpu_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    
    return HealthResponse(
        status="healthy",
        device=device,
        gpu_available=torch.cuda.is_available(),
        gpu_name=gpu_name
    )


@app.post("/predict/text", response_model=PredictionResponse, tags=["Prediction"])
async def predict_text(text: str = Form(..., description="Text input for analysis")):
    """
    Predict suicide risk from text only
    
    - **text**: Text content to analyze
    """
    if not text or not text.strip():
        raise HTTPException(status_code=400, detail="Text input cannot be empty")
    
    try:
        result = pipeline.predict(text=text.strip())
        return PredictionResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/predict/image", response_model=PredictionResponse, tags=["Prediction"])
async def predict_image(image: UploadFile = File(..., description="Image file for analysis")):
    """
    Predict suicide risk from image only
    
    - **image**: Image file (JPEG, PNG, etc.)
    """
    if not image.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        # Read image
        contents = await image.read()
        pil_image = Image.open(io.BytesIO(contents)).convert('RGB')
        
        # Save to temporary file for object detection
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            pil_image.save(temp_file.name)
            temp_path = temp_file.name
        
        try:
            result = pipeline.predict(image=pil_image, temp_image_path=temp_path)
            return PredictionResponse(**result)
        finally:
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/predict/multimodal", response_model=PredictionResponse, tags=["Prediction"])
async def predict_multimodal(
    text: Optional[str] = Form(None, description="Text input for analysis"),
    image: Optional[UploadFile] = File(None, description="Image file for analysis")
):
    """
    Predict suicide risk from both text and image
    
    - **text**: Text content to analyze (optional)
    - **image**: Image file (optional)
    
    At least one input (text or image) must be provided.
    """
    if not text and not image:
        raise HTTPException(
            status_code=400,
            detail="At least one input (text or image) must be provided"
        )
    
    # Validate image type if provided
    if image and not image.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        pil_image = None
        temp_path = None
        
        # Process image if provided
        if image:
            contents = await image.read()
            pil_image = Image.open(io.BytesIO(contents)).convert('RGB')
            
            # Save to temporary file for object detection
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
                pil_image.save(temp_file.name)
                temp_path = temp_file.name
        
        try:
            # Process text
            text_input = text.strip() if text else None
            
            result = pipeline.predict(
                text=text_input,
                image=pil_image,
                temp_image_path=temp_path
            )
            return PredictionResponse(**result)
        finally:
            # Clean up temp file
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        workers=1  # Use 1 worker for GPU models to avoid memory issues
    )
