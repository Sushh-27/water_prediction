import h2o
import pandas as pd
import numpy as np
import json
import os
import logging
from h2o.automl import H2OAutoML
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WaterPotabilityModel:
    """H2O AutoML model for water potability prediction"""
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize model with configuration"""
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.model_config = self.config['model_config']
        self.model = None
        self.metrics = {}
        self.is_trained = False
        
        # Initialize H2O
        self._init_h2o()
    
    def _init_h2o(self):
        """Initialize H2O cluster"""
        try:
            h2o.shutdown(prompt=False)
        except:
            pass
        
        h2o.init(nthreads=-1, max_mem_size="4G")
        logger.info("H2O cluster initialized")
    
    def train(self, train_data: pd.DataFrame, test_data: pd.DataFrame) -> dict:
        """Train H2O AutoML model"""
        logger.info("Starting model training...")
        
        # Save data to CSV for H2O
        train_path = "temp_train.csv"
        test_path = "temp_test.csv"
        
        train_data.to_csv(train_path, index=False)
        test_data.to_csv(test_path, index=False)
        
        # Import to H2O
        train_h2o = h2o.import_file(train_path)
        test_h2o = h2o.import_file(test_path)
        
        # Set target column as factor
        y = 'potability'
        train_h2o[y] = train_h2o[y].asfactor()
        test_h2o[y] = test_h2o[y].asfactor()
        
        # Get features
        x = [c for c in train_h2o.columns if c != y]
        
        # Train AutoML
        aml = H2OAutoML(
            max_models=self.model_config['max_models'],
            seed=1,
            balance_classes=self.model_config['balance_classes'],
            max_runtime_secs=self.model_config['max_runtime_secs']
        )
        
        aml.train(x=x, y=y, training_frame=train_h2o)
        
        # Store model and results
        self.model = aml
        self.metrics = self._evaluate_model(test_h2o, y)
        self.is_trained = True
        
        # Cleanup temporary files
        os.remove(train_path)
        os.remove(test_path)
        
        logger.info("Model training completed")
        return self.metrics
    
    def _evaluate_model(self, test_h2o, target_col: str) -> dict:
        """Evaluate model performance"""
        # Get predictions
        predictions = self.model.leader.predict(test_h2o).as_data_frame()
        y_pred = predictions['predict'].astype(int)
        y_true = test_h2o[target_col].as_data_frame().astype(int)
        
        # Calculate metrics
        metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, zero_division=0),
            'recall': recall_score(y_true, y_pred, zero_division=0),
            'f1_score': f1_score(y_true, y_pred, zero_division=0),
            'classification_report': classification_report(y_true, y_pred, output_dict=True)
        }
        
        logger.info(f"Accuracy: {metrics['accuracy']:.4f}")
        logger.info(f"Precision: {metrics['precision']:.4f}")
        logger.info(f"Recall: {metrics['recall']:.4f}")
        logger.info(f"F1-Score: {metrics['f1_score']:.4f}")
        
        return metrics
    
    def predict(self, data: pd.DataFrame) -> dict:
        """Make predictions on new data"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Save to CSV and load to H2O
        temp_path = "temp_predict.csv"
        data.to_csv(temp_path, index=False)
        h2o_data = h2o.import_file(temp_path)
        
        # Make predictions
        predictions = self.model.leader.predict(h2o_data).as_data_frame()
        
        # Cleanup
        os.remove(temp_path)
        
        # Format results
        results = {
            'predictions': predictions['predict'].tolist(),
            'probabilities': {
                'potable': predictions.get('p1', [0.5] * len(predictions)).tolist(),
                'non_potable': predictions.get('p0', [0.5] * len(predictions)).tolist()
            }
        }
        
        return results
    
    def predict_single(self, sample: dict) -> dict:
        """Predict potability for a single water sample"""
        # Convert to DataFrame
        df = pd.DataFrame([sample])
        
        # Make prediction
        results = self.predict(df)
        
        # Format single prediction
        prediction = {
            'is_potable': bool(results['predictions'][0]),
            'potability_probability': results['probabilities']['potable'][0],
            'non_potability_probability': results['probabilities']['non_potable'][0],
            'confidence': max(results['probabilities']['potable'][0], 
                            results['probabilities']['non_potable'][0])
        }
        
        return prediction
    
    def get_model_info(self) -> dict:
        """Get model information and leaderboard"""
        if not self.is_trained:
            return {"error": "Model not trained yet"}
        
        leaderboard = self.model.leaderboard.as_data_frame()
        info = {
            'leader_model': str(self.model.leader),
            'leaderboard': leaderboard.head().to_dict('records'),
            'model_metrics': self.metrics
        }
        
        return info
    
    def save_model(self, path: str = "water_potability_model"):
        """Save trained model"""
        if not self.is_trained:
            raise ValueError("No trained model to save")
        
        model_path = h2o.save_model(self.model.leader, path=path, force=True)
        logger.info(f"Model saved to: {model_path}")
        return model_path
    
    def load_model(self, path: str):
        """Load pre-trained model"""
        self.model = h2o.load_model(path)
        self.is_trained = True
        logger.info(f"Model loaded from: {path}")

class ModelTrainer:
    """High-level model training orchestrator"""
    
    def __init__(self, data_processor, model):
        self.data_processor = data_processor
        self.model = model
    
    def train_from_file(self, file_path: str) -> dict:
        """Complete training pipeline from raw data file"""
        logger.info(f"Starting training pipeline with file: {file_path}")
        
        # Load and process data
        df = self.data_processor.load_data(file_path)
        df = self.data_processor.fill_missing_values(df)
        df = self.data_processor.compute_potability(df)
        df = self.data_processor.add_probability_tracking(df)
        
        # Prepare features
        X, y = self.data_processor.prepare_features(df)
        
        # Split data
        train_df, test_df, X_train, X_test, y_train, y_test = self.data_processor.split_data(X, y)
        
        # Save processed data
        train_df.to_csv("processed_train.csv", index=False)
        test_df.to_csv("processed_test.csv", index=False)
        
        logger.info(f"Training data shape: {train_df.shape}")
        logger.info(f"Test data shape: {test_df.shape}")
        
        # Train model
        metrics = self.model.train(train_df, test_df)
        
        # Save final dataset with predictions
        final_df = df.copy()
        prediction_results = self.model.predict(pd.concat([X_train, X_test], axis=0))
        final_df['predicted_potability'] = prediction_results['predictions']
        final_df['potability_probability'] = prediction_results['probabilities']['potable']
        final_df.to_csv("water_with_predictions.csv", index=False)
        
        return {
            'metrics': metrics,
            'data_shapes': {
                'train': train_df.shape,
                'test': test_df.shape,
                'total': final_df.shape
            },
            'files_created': [
                'processed_train.csv',
                'processed_test.csv', 
                'water_with_predictions.csv'
            ]
        }

if __name__ == "__main__":
    # Example usage
    from data_processor import WaterDataProcessor
    
    # Initialize components
    processor = WaterDataProcessor()
    model = WaterPotabilityModel()
    trainer = ModelTrainer(processor, model)
    
    print("Water Potability Model initialized!")
    print("Ready for training or loading pre-trained model.")