## an alternative approach to get the image embeddings, without the adaptive weightage.

import os
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models
from PIL import Image
import json
from tqdm import tqdm
from pathlib import Path

# Set random seeds for reproducibility
def set_seed(seed=42):
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

set_seed(42)

# Emotion to Suicide Risk Mapping
EMOTION_RISK_MAPPING = {
    'angry': {
        'risk_level': 'high',
        'suicide_weight': 0.85,  # High risk
        'non_suicide_weight': 0.15,
        'description': 'Anger can indicate aggression and suicidal ideation'
    },
    'disgusted': {
        'risk_level': 'high',
        'suicide_weight': 0.80,  # High risk
        'non_suicide_weight': 0.20,
        'description': 'Self-disgust is a strong suicide risk factor'
    },
    'fearful': {
        'risk_level': 'high',
        'suicide_weight': 0.90,  # Very high risk
        'non_suicide_weight': 0.10,
        'description': 'Fear and anxiety strongly associated with suicide risk'
    },
    'sad': {
        'risk_level': 'high',
        'suicide_weight': 0.95,  # Very high risk
        'non_suicide_weight': 0.05,
        'description': 'Sadness/depression is primary suicide risk indicator'
    },
    'happy': {
        'risk_level': 'low',
        'suicide_weight': 0.10,  # Low risk
        'non_suicide_weight': 0.90,
        'description': 'Positive emotion indicates lower suicide risk'
    },
    'neutral': {
        'risk_level': 'low',
        'suicide_weight': 0.30,  # Low to moderate risk
        'non_suicide_weight': 0.70,
        'description': 'Neutral emotion with slight risk (emotional numbness)'
    },
    'surprised': {
        'risk_level': 'ambiguous',
        'suicide_weight': 0.50,  # Ambiguous - equal weight
        'non_suicide_weight': 0.50,
        'description': 'Surprise can be positive or negative context'
    }
}

class EmotionImageDataset(Dataset):
    def __init__(self, root_dir, transform=None):
        self.root_dir = Path(root_dir)
        self.transform = transform
        self.images = []
        self.labels = []
        self.emotion_names = []
        
        # Load all images from emotion folders
        for emotion_folder in self.root_dir.iterdir():
            if emotion_folder.is_dir():
                emotion = emotion_folder.name
                for img_path in emotion_folder.glob('*'):
                    if img_path.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                        self.images.append(str(img_path))
                        self.emotion_names.append(emotion)
                        # Store risk weights
                        self.labels.append(EMOTION_RISK_MAPPING.get(emotion, {
                            'suicide_weight': 0.5,
                            'non_suicide_weight': 0.5
                        }))
    
    def __len__(self):
        return len(self.images)
    
    def __getitem__(self, idx):
        img_path = self.images[idx]
        emotion = self.emotion_names[idx]
        risk_info = self.labels[idx]
        
        # Load image
        try:
            image = Image.open(img_path).convert('RGB')
            if self.transform:
                image = self.transform(image)
        except Exception as e:
            print(f"Error loading {img_path}: {e}")
            # Return a blank image if loading fails
            image = torch.zeros(3, 224, 224)
        
        return {
            'image': image,
            'emotion': emotion,
            'suicide_weight': risk_info['suicide_weight'],
            'non_suicide_weight': risk_info['non_suicide_weight'],
            'risk_level': risk_info['risk_level'],
            'img_path': img_path
        }

class EfficientNetEmbedder(nn.Module):
    def __init__(self):
        super(EfficientNetEmbedder, self).__init__()
        # Load pre-trained EfficientNet-B0
        self.efficientnet = models.efficientnet_b0(pretrained=True)
        
        # Remove the classification head to get embeddings
        # EfficientNet-B0 produces 1280-dimensional features
        self.efficientnet.classifier = nn.Identity()
        
        self.embedding_dim = 1280
        
    def forward(self, x):
        # Get embeddings from EfficientNet
        embeddings = self.efficientnet(x)
        return embeddings

def create_embeddings(data_dir, output_dir, batch_size=32, num_workers=0):
    """
    Generate embeddings for emotion images using EfficientNet-B0
    
    Args:
        data_dir: Directory containing emotion folders (train/test)
        output_dir: Directory to save embeddings
        batch_size: Batch size for processing
        num_workers: Number of data loading workers
    """
    
    print("="*80)
    print("EMOTION IMAGE EMBEDDING GENERATION WITH EFFICIENTNET-B0")
    print("="*80)
    print()
    
    # Check device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
    print()
    
    # Create output directory
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True, parents=True)
    
    # Image transformations for EfficientNet-B0 (224x224 input)
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                           std=[0.229, 0.224, 0.225])
    ])
    
    # Load model
    print("Loading EfficientNet-B0 model...")
    model = EfficientNetEmbedder()
    model = model.to(device)
    model.eval()
    print(f"✓ Model loaded: EfficientNet-B0")
    print(f"✓ Embedding dimension: {model.embedding_dim}")
    print()
    
    # Process train and test sets
    for split in ['train', 'test']:
        split_dir = Path(data_dir) / split
        if not split_dir.exists():
            print(f"⚠ Skipping {split} - directory not found")
            continue
        
        print(f"\n{'='*80}")
        print(f"PROCESSING {split.upper()} SET")
        print(f"{'='*80}\n")
        
        # Create dataset and dataloader
        dataset = EmotionImageDataset(split_dir, transform=transform)
        dataloader = DataLoader(
            dataset, 
            batch_size=batch_size, 
            shuffle=False,
            num_workers=num_workers,
            pin_memory=torch.cuda.is_available()
        )
        
        print(f"Total images in {split}: {len(dataset)}")
        
        # Count images per emotion
        emotion_counts = {}
        for emotion in dataset.emotion_names:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        print(f"\nEmotion distribution:")
        for emotion, count in sorted(emotion_counts.items()):
            risk_info = EMOTION_RISK_MAPPING.get(emotion, {})
            risk_level = risk_info.get('risk_level', 'unknown')
            suicide_weight = risk_info.get('suicide_weight', 0.5)
            print(f"  {emotion:12s}: {count:5d} images | Risk: {risk_level:10s} | Suicide Weight: {suicide_weight:.2f}")
        print()
        
        # Generate embeddings
        all_embeddings = []
        all_emotions = []
        all_suicide_weights = []
        all_non_suicide_weights = []
        all_risk_levels = []
        all_img_paths = []
        
        print(f"Generating embeddings...")
        with torch.no_grad():
            for batch in tqdm(dataloader, desc=f"Processing {split}"):
                images = batch['image'].to(device)
                
                # Get embeddings
                embeddings = model(images)
                
                # Store results
                all_embeddings.append(embeddings.cpu().numpy())
                all_emotions.extend(batch['emotion'])
                all_suicide_weights.extend(batch['suicide_weight'].numpy())
                all_non_suicide_weights.extend(batch['non_suicide_weight'].numpy())
                all_risk_levels.extend(batch['risk_level'])
                all_img_paths.extend(batch['img_path'])
                
                # Clear GPU cache periodically
                if torch.cuda.is_available() and len(all_embeddings) % 10 == 0:
                    torch.cuda.empty_cache()
        
        # Concatenate all embeddings
        all_embeddings = np.vstack(all_embeddings)
        
        print(f"\n✓ Generated {len(all_embeddings)} embeddings")
        print(f"  Embedding shape: {all_embeddings.shape}")
        print()
        
        # Save embeddings and metadata
        output_file = output_dir / f"{split}_embeddings.npz"
        metadata_file = output_dir / f"{split}_metadata.json"
        
        print(f"Saving embeddings to: {output_file}")
        np.savez_compressed(
            output_file,
            embeddings=all_embeddings,
            emotions=np.array(all_emotions),
            suicide_weights=np.array(all_suicide_weights),
            non_suicide_weights=np.array(all_non_suicide_weights),
            risk_levels=np.array(all_risk_levels),
            img_paths=np.array(all_img_paths)
        )
        
        # Save metadata
        metadata = {
            'split': split,
            'total_images': len(all_embeddings),
            'embedding_dim': model.embedding_dim,
            'emotion_counts': emotion_counts,
            'emotion_risk_mapping': EMOTION_RISK_MAPPING,
            'model': 'EfficientNet-B0',
            'input_size': '224x224',
            'device': str(device)
        }
        
        print(f"Saving metadata to: {metadata_file}")
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✓ {split.upper()} set complete!\n")
        
        # Calculate risk statistics
        print(f"Risk Statistics for {split}:")
        print("-"*60)
        high_risk = sum(1 for r in all_risk_levels if r == 'high')
        low_risk = sum(1 for r in all_risk_levels if r == 'low')
        ambiguous = sum(1 for r in all_risk_levels if r == 'ambiguous')
        
        print(f"  High Risk (suicide):     {high_risk:5d} images ({high_risk/len(all_embeddings)*100:.1f}%)")
        print(f"  Low Risk (non-suicide):  {low_risk:5d} images ({low_risk/len(all_embeddings)*100:.1f}%)")
        print(f"  Ambiguous:               {ambiguous:5d} images ({ambiguous/len(all_embeddings)*100:.1f}%)")
        
        avg_suicide_weight = np.mean(all_suicide_weights)
        print(f"\n  Average Suicide Weight: {avg_suicide_weight:.3f}")
        print()
    
    # Clear GPU cache
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    
    print("="*80)
    print("EMBEDDING GENERATION COMPLETE!")
    print("="*80)
    print()
    print(f"All embeddings saved to: {output_dir}")
    print()
    print("Risk Mapping Summary:")
    print("-"*80)
    for emotion, info in sorted(EMOTION_RISK_MAPPING.items()):
        print(f"{emotion:12s}: {info['risk_level']:10s} | "
              f"Suicide: {info['suicide_weight']:.2f} | "
              f"Non-Suicide: {info['non_suicide_weight']:.2f}")
        print(f"              {info['description']}")
        print()

def load_embeddings(embeddings_dir, split='train'):
    """
    Load embeddings and metadata from saved files
    
    Args:
        embeddings_dir: Directory containing saved embeddings
        split: 'train' or 'test'
    
    Returns:
        Dictionary containing embeddings and metadata
    """
    embeddings_dir = Path(embeddings_dir)
    
    # Load embeddings
    data = np.load(embeddings_dir / f"{split}_embeddings.npz", allow_pickle=True)
    
    # Load metadata
    with open(embeddings_dir / f"{split}_metadata.json", 'r') as f:
        metadata = json.load(f)
    
    return {
        'embeddings': data['embeddings'],
        'emotions': data['emotions'],
        'suicide_weights': data['suicide_weights'],
        'non_suicide_weights': data['non_suicide_weights'],
        'risk_levels': data['risk_levels'],
        'img_paths': data['img_paths'],
        'metadata': metadata
    }

if __name__ == "__main__":
    # Configuration
    DATA_DIR = "emotion_images"
    OUTPUT_DIR = "img_embed"
    BATCH_SIZE = 32
    NUM_WORKERS = 0  # Set to 0 on Windows to avoid multiprocessing issues
    
    # Generate embeddings
    create_embeddings(
        data_dir=DATA_DIR,
        output_dir=OUTPUT_DIR,
        batch_size=BATCH_SIZE,
        num_workers=NUM_WORKERS
    )
    
    # Example: Load and verify embeddings
    print("\n" + "="*80)
    print("VERIFICATION - LOADING SAVED EMBEDDINGS")
    print("="*80 + "\n")
    
    for split in ['train', 'test']:
        try:
            data = load_embeddings(OUTPUT_DIR, split=split)
            print(f"{split.upper()} Set:")
            print(f"  Embeddings shape: {data['embeddings'].shape}")
            print(f"  Number of emotions: {len(data['emotions'])}")
            print(f"  Embedding dimension: {data['metadata']['embedding_dim']}")
            print()
        except FileNotFoundError:
            print(f"  {split} embeddings not found (skipped)")
            print()
