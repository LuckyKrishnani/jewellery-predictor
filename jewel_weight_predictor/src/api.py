"""
FastAPI Backend for Jewelry Weight Prediction and Affordability Assessment
Production-ready API with comprehensive endpoints
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List
import torch
from PIL import Image
import numpy as np
import io
import yaml
from pathlib import Path
import sys
import uvicorn

sys.path.append(str(Path(__file__).parent.parent))

from src.models.weight_predictor import create_model
from src.transforms import get_inference_transforms
from src.utils import load_checkpoint


# Pydantic models for request/response
class PredictionResponse(BaseModel):
    """Response model for weight prediction"""
    predicted_weight_grams: float = Field(..., description="Predicted weight in grams")
    weight_range: str = Field(..., description="Weight range category")
    price_breakdown: dict = Field(..., description="Price breakdown details")
    assumptions: dict = Field(..., description="Pricing assumptions")


class AffordabilityRequest(BaseModel):
    """Request model for affordability check"""
    budget_inr: float = Field(..., gt=0, description="User's budget in INR")


class AffordabilityResponse(BaseModel):
    """Response model for affordability assessment"""
    predicted_weight_grams: float
    weight_range: str
    price_breakdown: dict
    budget_inr: float
    is_affordable: bool
    price_difference_inr: float
    affordability_status: str
    assumptions: dict


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    model_loaded: bool
    device: str


class WeightRangeInfo(BaseModel):
    """Weight range information"""
    name: str
    min_weight: float
    max_weight: float
    typical_items: List[str]


# Initialize FastAPI app
app = FastAPI(
    title="Jewelry Weight Predictor API",
    description="Enterprise-grade API for jewelry weight prediction and affordability assessment",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global variables for model
model = None
transform = None
config = None
device = None


def load_model_and_config():
    """Load model and configuration on startup"""
    global model, transform, config, device
    
    try:
        # Load config
        config_path = Path(__file__).parent.parent / 'configs' / 'default.yaml'
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        # Device
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Load model
        model = create_model(config['model']).to(device)
        
        # Load checkpoint
        checkpoint_path = Path(config['training']['checkpoint_dir']) / config['training']['best_model_name']
        
        if checkpoint_path.exists():
            model, _, _, _ = load_checkpoint(model, checkpoint_path, device=device)
            model.eval()
            print(f"✓ Model loaded from {checkpoint_path}")
        else:
            print(f"⚠ Warning: Checkpoint not found at {checkpoint_path}")
            print("  Model initialized with random weights")
        
        # Transforms
        transform = get_inference_transforms(config['model']['input_size'])
        
        print(f"✓ API initialized successfully")
        print(f"  Device: {device}")
        
    except Exception as e:
        print(f"✗ Error loading model: {str(e)}")
        raise


@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    load_model_and_config()


def preprocess_image(image_bytes: bytes) -> torch.Tensor:
    """Preprocess uploaded image"""
    try:
        # Load image
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        
        # Convert to numpy
        image = np.array(image)
        
        # Apply transforms
        transformed = transform(image=image)
        image_tensor = transformed['image']
        
        # Add batch dimension
        image_tensor = image_tensor.unsqueeze(0)
        
        return image_tensor
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image: {str(e)}")


def calculate_price(weight: float, metal: str = 'Gold') -> dict:
    """Calculate jewelry price"""
    # Get pricing parameters
    if metal.lower() == 'platinum':
        price_per_gram = config['affordability']['platinum_price_per_gram']
    else:
        price_per_gram = config['affordability']['gold_price_per_gram']
    
    making_charges_percent = config['affordability']['making_charges_percent']
    gst_percent = config['affordability']['gst_percent']
    
    # Calculate
    base_price = weight * price_per_gram
    making_charges = base_price * (making_charges_percent / 100)
    total_before_gst = base_price + making_charges
    gst = total_before_gst * (gst_percent / 100)
    final_price = total_before_gst + gst
    
    return {
        'base_price_inr': round(base_price, 2),
        'making_charges_inr': round(making_charges, 2),
        'gst_inr': round(gst, 2),
        'total_price_inr': round(final_price, 2)
    }


def get_weight_range(weight: float) -> str:
    """Get weight range category"""
    ranges = config['affordability']['weight_ranges']
    
    for range_info in ranges:
        if range_info['min'] <= weight < range_info['max']:
            return range_info['name']
    
    return 'Unknown'


@app.get("/", response_model=dict)
async def root():
    """Root endpoint"""
    return {
        "message": "Jewelry Weight Predictor API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "predict": "/predict",
            "affordability": "/affordability",
            "weight_ranges": "/weight-ranges",
            "docs": "/docs"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "device": str(device)
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict_weight(
    file: UploadFile = File(..., description="Jewelry image file"),
    metal: str = Form(default="Gold", description="Metal type (Gold/Platinum)")
):
    """
    Predict jewelry weight from image
    
    - **file**: Upload jewelry image (JPEG, PNG)
    - **metal**: Metal type (Gold or Platinum)
    
    Returns predicted weight and estimated price
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Read image
    image_bytes = await file.read()
    
    # Preprocess
    image_tensor = preprocess_image(image_bytes).to(device)
    
    # Predict
    with torch.no_grad():
        prediction = model(image_tensor)
    
    predicted_weight = prediction.item()
    
    # Calculate price
    price_breakdown = calculate_price(predicted_weight, metal)
    
    # Get weight range
    weight_range = get_weight_range(predicted_weight)
    
    return {
        "predicted_weight_grams": round(predicted_weight, 2),
        "weight_range": weight_range,
        "price_breakdown": price_breakdown,
        "assumptions": {
            "metal": metal,
            "gold_price_per_gram_inr": config['affordability']['gold_price_per_gram'],
            "platinum_price_per_gram_inr": config['affordability']['platinum_price_per_gram'],
            "making_charges_percent": config['affordability']['making_charges_percent'],
            "gst_percent": config['affordability']['gst_percent']
        }
    }


@app.post("/affordability", response_model=AffordabilityResponse)
async def check_affordability(
    file: UploadFile = File(..., description="Jewelry image file"),
    budget: float = Form(..., gt=0, description="Budget in INR"),
    metal: str = Form(default="Gold", description="Metal type (Gold/Platinum)")
):
    """
    Check if jewelry is affordable within budget
    
    - **file**: Upload jewelry image (JPEG, PNG)
    - **budget**: Your budget in INR
    - **metal**: Metal type (Gold or Platinum)
    
    Returns affordability assessment with price breakdown
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Read image
    image_bytes = await file.read()
    
    # Preprocess
    image_tensor = preprocess_image(image_bytes).to(device)
    
    # Predict
    with torch.no_grad():
        prediction = model(image_tensor)
    
    predicted_weight = prediction.item()
    
    # Calculate price
    price_breakdown = calculate_price(predicted_weight, metal)
    total_price = price_breakdown['total_price_inr']
    
    # Check affordability
    is_affordable = total_price <= budget
    price_difference = budget - total_price
    
    # Get weight range
    weight_range = get_weight_range(predicted_weight)
    
    return {
        "predicted_weight_grams": round(predicted_weight, 2),
        "weight_range": weight_range,
        "price_breakdown": price_breakdown,
        "budget_inr": budget,
        "is_affordable": is_affordable,
        "price_difference_inr": round(price_difference, 2),
        "affordability_status": "Affordable ✓" if is_affordable else "Over Budget ✗",
        "assumptions": {
            "metal": metal,
            "gold_price_per_gram_inr": config['affordability']['gold_price_per_gram'],
            "platinum_price_per_gram_inr": config['affordability']['platinum_price_per_gram'],
            "making_charges_percent": config['affordability']['making_charges_percent'],
            "gst_percent": config['affordability']['gst_percent']
        }
    }


@app.get("/weight-ranges", response_model=List[WeightRangeInfo])
async def get_weight_ranges():
    """
    Get available weight ranges
    
    Returns list of weight range categories with typical items
    """
    ranges = config['affordability']['weight_ranges']
    
    # Add typical items for each range
    typical_items = {
        'Light': ['Nose pins', 'Small studs', 'Delicate chains'],
        'Medium-Light': ['Rings', 'Small pendants', 'Light earrings'],
        'Medium': ['Bracelets', 'Medium necklaces', 'Bangles'],
        'Heavy': ['Heavy necklaces', 'Bangle sets', 'Statement pieces'],
        'Very Heavy': ['Bridal sets', 'Temple jewelry', 'Multiple bangles']
    }
    
    result = []
    for range_info in ranges:
        result.append({
            'name': range_info['name'],
            'min_weight': range_info['min'],
            'max_weight': range_info['max'],
            'typical_items': typical_items.get(range_info['name'], [])
        })
    
    return result


@app.get("/pricing-info", response_model=dict)
async def get_pricing_info():
    """
    Get current pricing information
    
    Returns current metal prices and charges
    """
    return {
        "gold_price_per_gram_inr": config['affordability']['gold_price_per_gram'],
        "platinum_price_per_gram_inr": config['affordability']['platinum_price_per_gram'],
        "making_charges_percent": config['affordability']['making_charges_percent'],
        "gst_percent": config['affordability']['gst_percent'],
        "note": "Prices are configurable and can be updated based on market rates"
    }


def main():
    """Run the API server"""
    uvicorn.run(
        "src.api:app",
        host=config['api']['host'],
        port=config['api']['port'],
        reload=config['api']['reload'],
        log_level=config['api']['log_level']
    )


if __name__ == "__main__":
    main()
