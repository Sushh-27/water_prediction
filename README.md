# 💧 Water Potability Prediction System

An AI-powered drinking water quality prediction and monitoring system using Python, H2O AutoML, and Streamlit dashboard.

## 🌟 Features

- **AI-Powered Prediction**: Uses H2O AutoML for accurate water potability assessment
- **Real-time Dashboard**: Innovative 2x2 visualization layout with interactive components
- **Standards Compliance**: Checks against WHO/BIS water quality standards
- **RESTful API**: FastAPI backend with comprehensive endpoints
- **Batch Processing**: Handle multiple water samples simultaneously
- **Comprehensive Analytics**: Detailed performance metrics and visualizations

## 🚀 Quick Start

### Option 1: Automated Startup (Recommended)
```bash
# Run the main application script
python run_app.py
```

### Option 2: Manual Startup
```bash
# Install requirements
pip install -r requirements.txt

# Generate sample data
python generate_data.py

# Start API server (Terminal 1)
python -m uvicorn api:app --host 0.0.0.0 --port 8000

# Start Dashboard (Terminal 2)
streamlit run dashboard_2x2.py --server.port 8501
```

### Option 3: Windows Batch File
Double-click `start_app.bat` to automatically start all components.

## 🌐 Access Points

- **Dashboard**: http://localhost:8501
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

## 📁 Project Structure

```
project/
├── api.py                 # FastAPI backend server
├── dashboard.py           # Full Streamlit dashboard
├── dashboard_2x2.py       # Simplified 2x2 dashboard (recommended)
├── model.py               # H2O AutoML model implementation
├── data_processor.py      # Data processing and validation
├── generate_data.py       # Sample data generation
├── run_app.py             # Main application runner
├── start_app.bat          # Windows startup script
├── requirements.txt       # Python dependencies
├── config.json           # Application configuration
├── water_training_data.csv    # Generated training data
├── water_test_data.csv        # Generated test data
└── water_sample_data.csv      # Generated sample data
```

## 🔧 Key Components

### 1. Data Processing (`data_processor.py`)
- Handles water quality data loading and cleaning
- Fills missing values with appropriate strategies
- Computes potability based on WHO/BIS standards
- Validates water samples against standards

### 2. Machine Learning Model (`model.py`)
- Implements H2O AutoML for water potability prediction
- Handles model training, evaluation, and prediction
- Provides comprehensive performance metrics
- Supports both single and batch predictions

### 3. API Backend (`api.py`)
- FastAPI server with RESTful endpoints
- Real-time prediction capabilities
- Data validation and model management
- Comprehensive API documentation

### 4. Dashboard (`dashboard_2x2.py`)
- **Innovative 2x2 Layout**:
  - **Top Left**: Prediction Result Widget with large status display
  - **Top Right**: Model Performance Metrics with radar chart
  - **Bottom Left**: Parameter Distributions with histograms
  - **Bottom Right**: Correlation Analysis and Standards Compliance

## 📊 Water Quality Parameters

The system monitors these key parameters:
- **pH levels** (6.5-8.5)
- **Total Dissolved Solids** (TDS ≤ 300 mg/L)
- **Biochemical Oxygen Demand** (BOD ≤ 3 mg/L)
- **Dissolved Oxygen Saturation** (≥ 5%)
- **Turbidity** (≤ 5 NTU)
- **Heavy Metals** (Fe, Pb, etc.)
- **Chemical Parameters** (F, SO₄, Cl, etc.)

## 🎯 API Endpoints

### GET Endpoints
- `/` - Health check
- `/health` - Detailed system status
- `/model/info` - Model performance metrics
- `/standards` - Water quality standards
- `/config` - Application configuration

### POST Endpoints
- `/validate` - Validate water sample against standards
- `/predict` - Predict potability for single sample
- `/predict/batch` - Predict potability for multiple samples
- `/train` - Train model with uploaded dataset
- `/test/sample` - Generate test sample

## 🛠️ Technology Stack

- **Backend**: Python 3.8+, FastAPI, H2O AutoML
- **Frontend**: Streamlit, Plotly
- **Data Processing**: Pandas, NumPy, Scikit-learn
- **Visualization**: Plotly, Matplotlib, Seaborn
- **Deployment**: Uvicorn (ASGI server)

## 📈 Sample Data

The system includes generated sample datasets:
- **Training Data**: 2000 water samples
- **Test Data**: 500 water samples
- **Sample Data**: 100 water samples for demonstration

## 🔒 Water Quality Standards

Based on WHO/BIS guidelines:
- pH: 6.5 - 8.5
- TDS: ≤ 300 mg/L
- BOD: ≤ 3 mg/L
- DO: ≥ 5%
- Turbidity: ≤ 5 NTU
- And 20+ other parameters

## 🤝 Usage Examples

### Python API Client
```python
import requests

# Single prediction
sample = {
    "ph": 7.2,
    "tds": 250,
    "bod": 2.1,
    "do_sat_": 8.5,
    "turb": 3.2,
    "fe": 0.1,
    "f": 0.8,
    "pb": 0.005
}

response = requests.post("http://localhost:8000/predict", json=sample)
result = response.json()
print(f"Potable: {result['is_potable']}, Confidence: {result['confidence']:.2%}")
```

### Batch Prediction
```python
samples = [sample1, sample2, sample3]  # List of water samples
response = requests.post("http://localhost:8000/predict/batch", json=samples)
results = response.json()
```

## 📊 Dashboard Features

The innovative 2x2 dashboard provides:

1. **Real-time Prediction Results** - Large status display with confidence metrics
2. **Model Performance Analytics** - Accuracy, precision, recall, F1-score visualization
3. **Parameter Distribution Analysis** - Histograms and statistical summaries
4. **Correlation & Compliance** - Heatmaps and standards compliance indicators

## 🚨 Troubleshooting

### Common Issues

1. **Java not found** (for H2O):
   ```bash
   # Install OpenJDK 11
   sudo apt-get install openjdk-11-jre-headless  # Ubuntu/Debian
   ```

2. **Port already in use**:
   ```bash
   # Change ports in config.json or use different ports
   python -m uvicorn api:app --port 8001
   streamlit run dashboard_2x2.py --server.port 8502
   ```

3. **Memory issues**:
   - Reduce `max_models` in `config.json`
   - Use smaller datasets for training

## 📄 License

This project is for educational and demonstration purposes.

## 👥 Authors

WaterAI Team - AI-powered water quality monitoring solution

## 🙏 Acknowledgments

- WHO water quality guidelines
- BIS (Bureau of Indian Standards)
- H2O.ai AutoML platform
- Streamlit for dashboard framework