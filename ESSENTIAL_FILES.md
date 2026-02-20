# Essential Water Quality Dashboard Files

## Main Application Files:
- dataset_dashboard.py (Main dashboard on port 8517)
- requirements.txt (Python dependencies)
- sample_water_data.csv (Sample dataset)
- mixed_water_data.csv (Test dataset with mixed results)

## Core Functionality:
- Simple accuracy calculation based on pH, TDS, Turbidity
- WHO/BIS standards compliance checking
- Dynamic dataset upload and analysis
- Real-time accuracy percentage display

## How to Run:
python -m streamlit run dataset_dashboard.py --server.port 8517

## Access:
http://localhost:8517