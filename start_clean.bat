@echo off
echo 💧 Water Quality Dashboard - Clean Startup
echo ========================================

echo 📦 Installing requirements...
pip install -r requirements.txt

echo 🚀 Starting dashboard on port 8517...
python -m streamlit run dataset_dashboard.py --server.port 8517

echo.
echo 🌐 Access dashboard at: http://localhost:8517
echo.
pause