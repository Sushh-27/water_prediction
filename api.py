from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime

from data_processor import WaterDataProcessor, DataValidator
from model import WaterPotabilityModel, ModelTrainer

# Initialize FastAPI app
app = FastAPI(
    title="Water Potability Prediction API",
    description="AI-powered drinking water quality prediction system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model and processor instances
processor = WaterDataProcessor()
validator = DataValidator()
model = WaterPotabilityModel()
trainer = ModelTrainer(processor, model)

# Pydantic models for request/response
class WaterSample(BaseModel):
    ph: Optional[float] = None
    tds: Optional[float] = None
    bod: Optional[float] = None
    do_sat_: Optional[float] = None
    turb: Optional[float] = None
    fe: Optional[float] = None
    f: Optional[float] = None
    so4: Optional[float] = None
    cl: Optional[float] = None
    no3_n: Optional[float] = None
    pb: Optional[float] = None
    alk_tot: Optional[float] = None
    ca: Optional[float] = None
    mg: Optional[float] = None
    zn: Optional[float] = None
    mn: Optional[float] = None
    hg: Optional[float] = None
    cd: Optional[float] = None
    cu: Optional[float] = None
    se: Optional[float] = None
    ni: Optional[float] = None
    cr: Optional[float] = None

class PredictionResponse(BaseModel):
    is_potable: bool
    potability_probability: float
    non_potability_probability: float
    confidence: float
    timestamp: str

class BatchPredictionResponse(BaseModel):
    predictions: List[Dict]
    summary: Dict
    timestamp: str

class TrainingResponse(BaseModel):
    success: bool
    metrics: Dict
    data_shapes: Dict
    files_created: List[str]
    timestamp: str

# API Endpoints

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Water Potability Prediction API is running!",
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "model_trained": model.is_trained,
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.post("/validate", response_model=Dict)
async def validate_water_sample(sample: WaterSample):
    """Validate a single water sample against standards"""
    sample_dict = sample.dict(exclude_none=True)
    if not sample_dict:
        raise HTTPException(status_code=400, detail="No parameters provided")
    
    validation_result = validator.validate_water_sample(sample_dict)
    validation_result['timestamp'] = datetime.now().isoformat()
    
    return validation_result

@app.post("/predict", response_model=PredictionResponse)
async def predict_potability(sample: WaterSample):
    """Predict potability for a single water sample"""
    if not model.is_trained:
        raise HTTPException(
            status_code=400, 
            detail="Model not trained. Please train the model first."
        )
    
    sample_dict = sample.dict(exclude_none=True)
    if not sample_dict:
        raise HTTPException(status_code=400, detail="No parameters provided")
    
    try:
        prediction = model.predict_single(sample_dict)
        prediction['timestamp'] = datetime.now().isoformat()
        return PredictionResponse(**prediction)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/predict/batch", response_model=BatchPredictionResponse)
async def predict_batch(samples: List[WaterSample]):
    """Predict potability for multiple water samples"""
    if not model.is_trained:
        raise HTTPException(
            status_code=400, 
            detail="Model not trained. Please train the model first."
        )
    
    if not samples:
        raise HTTPException(status_code=400, detail="No samples provided")
    
    try:
        # Convert to DataFrame
        samples_data = [sample.dict(exclude_none=True) for sample in samples]
        df = pd.DataFrame(samples_data)
        
        # Make predictions
        results = model.predict(df)
        
        # Format response
        predictions = []
        for i in range(len(samples_data)):
            pred = {
                'sample_id': i,
                'parameters': samples_data[i],
                'is_potable': bool(results['predictions'][i]),
                'potability_probability': results['probabilities']['potable'][i],
                'non_potability_probability': results['probabilities']['non_potable'][i]
            }
            predictions.append(pred)
        
        # Create summary
        potable_count = sum(1 for p in results['predictions'] if p == 1)
        summary = {
            'total_samples': len(samples),
            'potable_samples': potable_count,
            'non_potable_samples': len(samples) - potable_count,
            'potability_rate': potable_count / len(samples)
        }
        
        response = {
            'predictions': predictions,
            'summary': summary,
            'timestamp': datetime.now().isoformat()
        }
        
        return BatchPredictionResponse(**response)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")

@app.post("/train", response_model=TrainingResponse)
async def train_model(file: UploadFile = File(...)):
    """Train the model with uploaded dataset"""
    try:
        # Save uploaded file
        file_path = f"uploaded_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Validate file format
        try:
            pd.read_csv(file_path, nrows=1)
        except Exception:
            os.remove(file_path)
            raise HTTPException(status_code=400, detail="Invalid CSV file format")
        
        # Train model
        training_result = trainer.train_from_file(file_path)
        
        # Cleanup uploaded file
        os.remove(file_path)
        
        response = {
            'success': True,
            'metrics': training_result['metrics'],
            'data_shapes': training_result['data_shapes'],
            'files_created': training_result['files_created'],
            'timestamp': datetime.now().isoformat()
        }
        
        return TrainingResponse(**response)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training error: {str(e)}")

@app.get("/model/info")
async def get_model_info():
    """Get model information and performance metrics"""
    if not model.is_trained:
        raise HTTPException(status_code=400, detail="Model not trained yet")
    
    try:
        info = model.get_model_info()
        info['timestamp'] = datetime.now().isoformat()
        return info
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting model info: {str(e)}")

@app.get("/standards")
async def get_water_standards():
    """Get water quality standards"""
    return {
        "standards": processor.config['water_quality_standards'],
        "timestamp": datetime.now().isoformat()
    }

@app.get("/config")
async def get_app_config():
    """Get application configuration"""
    return {
        "config": processor.config,
        "timestamp": datetime.now().isoformat()
    }

# Utility endpoint for testing
@app.post("/test/sample")
async def create_test_sample():
    """Create a test water sample for demonstration"""
    test_sample = {
        "ph": 7.2,
        "tds": 250.0,
        "bod": 2.1,
        "do_sat_": 8.5,
        "turb": 3.2,
        "fe": 0.1,
        "f": 0.8,
        "pb": 0.005
    }
    
    return {
        "sample": test_sample,
        "message": "Test sample created successfully",
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)