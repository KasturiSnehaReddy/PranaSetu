# Deployment Instructions for Hugging Face

## 🚀 QUICK DEPLOYMENT (For Hackathon)

### Step 1: Upload Your Model Weights to Hugging Face Model Hub

Since your model weights are too large for git, upload them separately:

```bash
# Install Hugging Face CLI
pip install huggingface_hub

# Login
huggingface-cli login

# Create a model repository
# Go to https://huggingface.co/new and create a model repo (e.g., "mental-health-fusion-model")

# Upload your trained models
huggingface-cli upload YOUR_USERNAME/mental-health-fusion-model ./fusion_model/best_fusion_model.pth
huggingface-cli upload YOUR_USERNAME/mental-health-fusion-model ./img_embed_new/weight_predictor.pth
huggingface-cli upload YOUR_USERNAME/mental-health-fusion-model ./ckpts/checkpoint-4500
```

### Step 2: Update app.py with your model repo name

Replace `YOUR_USERNAME` in app.py line 91 with your actual Hugging Face username.

### Step 3: Deploy to Hugging Face Space

```bash
# Create a Space at https://huggingface.co/spaces
# Choose Gradio SDK

# Clone your space
git clone https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
cd YOUR_SPACE_NAME

# Copy files
cp ../udbhav/app.py .
cp ../udbhav/requirements.txt .
cp ../udbhav/README.md .

# Commit and push
git add .
git commit -m "Deploy mental health assessment model"
git push
```

### Alternative: Local Deployment (Faster for Demo)

If you just want to demo locally without uploading:

```bash
# Install gradio
pip install gradio

# Run app
python app.py

# It will automatically use your local checkpoints from:
# - ckpts/checkpoint-4500
# - fusion_model/best_fusion_model.pth
# - img_embed_new/weight_predictor.pth
```

The app will open at http://localhost:7860 with a public link for sharing!

## 📝 What Gets Deployed

✅ app.py - Loads YOUR trained models
✅ requirements.txt - All dependencies
✅ README.md - Documentation

The app will:
1. Check if models exist locally (for local deployment)
2. Download from Hugging Face Hub (for cloud deployment)
3. Fall back to base models if neither available
