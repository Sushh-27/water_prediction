import pandas as pd
import numpy as np
import json
from typing import Dict, List, Optional, Tuple
from sklearn.model_selection import train_test_split
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WaterDataProcessor:
    """Handles water quality data processing and feature engineering"""
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize with configuration"""
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.standards = self.config['water_quality_standards']
        self.fill_columns = [
            'ph', 'tds', 'bod', 'do_sat_', 'turb', 'fe', 'f', 'so4', 'cl', 
            'no3_n', 'pb', 'alk_tot', 'ca', 'mg', 'zn', 'mn', 'hg', 'cd', 
            'cu', 'se', 'ni', 'cr'
        ]
    
    def load_data(self, file_path: str) -> pd.DataFrame:
        """Load and clean water quality dataset"""
        try:
            df = pd.read_csv(file_path)
            df.columns = df.columns.str.strip().str.lower()
            logger.info(f"Loaded data with shape: {df.shape}")
            return df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
    
    def fill_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fill missing numeric values with mean values"""
        df_copy = df.copy()
        
        for col in self.fill_columns:
            if col in df_copy.columns:
                df_copy[col] = pd.to_numeric(df_copy[col], errors='coerce')
                mean_val = df_copy[col].mean()
                if np.isnan(mean_val):
                    mean_val = np.random.uniform(0.1, 5)  # Fallback value
                df_copy[col] = df_copy[col].fillna(mean_val)
        
        return df_copy
    
    def compute_potability(self, df: pd.DataFrame) -> pd.DataFrame:
        """Compute potability based on WHO/BIS standards"""
        df_copy = df.copy()
        
        # Apply water quality standards
        conditions = (
            (df_copy.get('ph', np.nan).between(self.standards['ph_min'], self.standards['ph_max'])) &
            (df_copy.get('tds', np.nan) <= self.standards['tds_max']) &
            (df_copy.get('bod', np.nan) <= self.standards['bod_max']) &
            (df_copy.get('do_sat_', np.nan) >= self.standards['do_min']) &
            (df_copy.get('turb', np.nan) <= self.standards['turbidity_max']) &
            (df_copy.get('fe', np.nan) <= self.standards['iron_max']) &
            (df_copy.get('f', np.nan) <= self.standards['fluoride_max']) &
            (df_copy.get('so4', np.nan) <= self.standards['sulfate_max']) &
            (df_copy.get('cl', np.nan) <= self.standards['chloride_max']) &
            (df_copy.get('no3_n', np.nan) <= self.standards['nitrate_max']) &
            (df_copy.get('pb', np.nan) <= self.standards['lead_max'])
        )
        
        df_copy['potability'] = np.where(conditions, 1, 0)
        
        # Ensure both classes exist
        if len(df_copy['potability'].unique()) < 2:
            logger.warning("Only one class found - randomizing some labels for demo")
            df_copy.loc[df_copy.sample(frac=0.5, random_state=42).index, 'potability'] = 1
        
        logger.info(f"Potability distribution:\n{df_copy['potability'].value_counts()}")
        return df_copy
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare features and target variable"""
        # Select numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        feature_cols = [col for col in numeric_cols if col not in ['potability', 'probability']]
        
        X = df[feature_cols]
        y = df['potability']
        
        return X, y
    
    def split_data(self, X: pd.DataFrame, y: pd.Series, 
                   test_size: float = 0.2) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
        """Split data into train and test sets"""
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        train_df = pd.concat([X_train, y_train], axis=1)
        test_df = pd.concat([X_test, y_test], axis=1)
        
        return train_df, test_df, X_train, X_test, y_train, y_test
    
    def add_probability_tracking(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add cumulative probability tracking"""
        df_copy = df.copy()
        sort_col = 'ph' if 'ph' in df_copy.columns else df_copy.select_dtypes(include=[np.number]).columns[0]
        df_copy = df_copy.sort_values(by=sort_col).reset_index(drop=True)
        df_copy['probability'] = df_copy['potability'].cumsum() / (df_copy.index + 1)
        return df_copy

class DataValidator:
    """Validate water quality data and parameters"""
    
    def __init__(self, config_path: str = "config.json"):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.standards = self.config['water_quality_standards']
    
    def validate_water_sample(self, sample: Dict) -> Dict:
        """Validate a single water sample against standards"""
        results = {
            'is_valid': True,
            'violations': [],
            'parameters': {}
        }
        
        # Check each parameter
        param_checks = {
            'ph': (self.standards['ph_min'], self.standards['ph_max']),
            'tds': (0, self.standards['tds_max']),
            'bod': (0, self.standards['bod_max']),
            'do_sat_': (self.standards['do_min'], 100),
            'turb': (0, self.standards['turbidity_max']),
            'fe': (0, self.standards['iron_max']),
            'f': (0, self.standards['fluoride_max']),
            'pb': (0, self.standards['lead_max'])
        }
        
        for param, (min_val, max_val) in param_checks.items():
            if param in sample:
                value = float(sample[param])
                is_valid = min_val <= value <= max_val
                results['parameters'][param] = {
                    'value': value,
                    'valid': is_valid,
                    'range': f"{min_val} - {max_val}"
                }
                
                if not is_valid:
                    results['is_valid'] = False
                    results['violations'].append({
                        'parameter': param,
                        'value': value,
                        'expected_range': f"{min_val} - {max_val}"
                    })
        
        return results

if __name__ == "__main__":
    # Example usage
    processor = WaterDataProcessor()
    validator = DataValidator()
    
    # Test with sample data
    sample = {
        'ph': 7.2,
        'tds': 250,
        'bod': 2.1,
        'do_sat_': 8.5,
        'turb': 3.2,
        'fe': 0.1,
        'f': 0.8,
        'pb': 0.005
    }
    
    validation = validator.validate_water_sample(sample)
    print("Validation Results:")
    print(json.dumps(validation, indent=2))