import h2o
import pandas as pd
import numpy as np
from h2o.automl import H2OAutoML

class WaterQualityH2OModel:
    def __init__(self):
        """Initialize H2O AutoML for water quality prediction"""
        h2o.init(nthreads=-1, max_mem_size="4G")
        self.model = None
        self.is_trained = False
    
    def prepare_data(self, df):
        """Prepare data for H2O AutoML"""
        # Create target variable based on safety rules
        df['is_safe'] = ~((df['ph'] < 6.5) | (df['ph'] > 8.5) | 
                         (df['tds'] > 300) | (df['turb'] > 5))
        df['is_safe'] = df['is_safe'].astype(int)
        
        # Select features
        feature_cols = ['ph', 'tds', 'turb']
        X = df[feature_cols]
        y = df['is_safe']
        
        return X, y
    
    def train_model(self, train_df, test_df=None):
        """Train H2O AutoML model"""
        # Prepare data
        X_train, y_train = self.prepare_data(train_df)
        train_data = pd.concat([X_train, y_train], axis=1)
        
        # Convert to H2O frame
        train_h2o = h2o.H2OFrame(train_data)
        train_h2o['is_safe'] = train_h2o['is_safe'].asfactor()
        
        # Train AutoML
        aml = H2OAutoML(
            max_models=10,
            seed=1,
            balance_classes=True,
            max_runtime_secs=120
        )
        
        aml.train(x=['ph', 'tds', 'turb'], y='is_safe', training_frame=train_h2o)
        
        self.model = aml
        self.is_trained = True
        
        return aml.leaderboard.head()
    
    def predict(self, df):
        """Make predictions using trained model"""
        if not self.is_trained:
            raise ValueError("Model not trained yet")
        
        # Prepare data
        X, _ = self.prepare_data(df)
        
        # Convert to H2O frame
        h2o_data = h2o.H2OFrame(X)
        
        # Make predictions
        predictions = self.model.leader.predict(h2o_data)
        pred_df = predictions.as_data_frame()
        
        return pred_df

# Example usage
if __name__ == "__main__":
    # Initialize model
    model = WaterQualityH2OModel()
    
    # Create sample training data
    train_data = pd.DataFrame({
        'ph': [7.2, 6.8, 5.5, 9.1, 7.0, 6.5, 8.5, 7.8],
        'tds': [150, 200, 350, 400, 180, 250, 280, 160],
        'turb': [3.2, 4.1, 6.2, 7.1, 2.8, 4.5, 5.2, 3.0]
    })
    
    # Train model
    leaderboard = model.train_model(train_data)
    print("H2O AutoML Leaderboard:")
    print(leaderboard)
    
    # Test prediction
    test_data = pd.DataFrame({
        'ph': [7.5, 6.0, 8.8],
        'tds': [180, 400, 250],
        'turb': [2.5, 6.5, 4.8]
    })
    
    predictions = model.predict(test_data)
    print("\nPredictions:")
    print(predictions)