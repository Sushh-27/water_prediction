@echo off
echo 💧 Water Potability Prediction System - Startup Script
echo ====================================================

echo 📦 Installing Python requirements...
pip install -r requirements.txt

echo 📊 Generating sample data...
python generate_data.py

echo 🚀 Starting API server...
start "API Server" cmd /k "python -m uvicorn api:app --host 0.0.0.0 --port 8000"

timeout /t 5 /nobreak >nul

echo 📊 Starting Dashboard...
start "Dashboard" cmd /k "streamlit run dashboard_2x2.py --server.port 8501"

echo.
echo ✅ Application started successfully!
echo.
echo 🌐 Access the application:
echo    API Documentation: http://localhost:8000/docs
echo    Dashboard: http://localhost:8501
echo    Health Check: http://localhost:8000/health
echo.
echo ⚠️  Close the command windows to stop the services
echo.
pause