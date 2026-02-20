import subprocess
import sys
import os
import time
import threading
from pathlib import Path

def install_requirements():
    """Install required packages"""
    print("📦 Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def generate_sample_data():
    """Generate sample datasets"""
    print("📊 Generating sample data...")
    try:
        from generate_data import create_sample_datasets
        create_sample_datasets()
        print("✅ Sample data generated successfully!")
        return True
    except Exception as e:
        print(f"❌ Error generating sample data: {e}")
        return False

def start_api_server():
    """Start the FastAPI server"""
    print("🚀 Starting API server...")
    try:
        # Change to project directory
        os.chdir(Path(__file__).parent)
        
        # Start API server
        api_process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", "api:app", 
            "--host", "0.0.0.0", "--port", "8000"
        ])
        
        print("✅ API server started on http://localhost:8000")
        return api_process
    except Exception as e:
        print(f"❌ Error starting API server: {e}")
        return None

def start_dashboard():
    """Start the Streamlit dashboard"""
    print("📊 Starting dashboard...")
    try:
        # Wait a moment for API to start
        time.sleep(3)
        
        # Start Streamlit dashboard
        dashboard_process = subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", "dashboard_2x2.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ])
        
        print("✅ Dashboard started on http://localhost:8501")
        return dashboard_process
    except Exception as e:
        print(f"❌ Error starting dashboard: {e}")
        return None

def main():
    """Main application runner"""
    print("💧 Water Potability Prediction System")
    print("=" * 50)
    
    # Check if running in the correct directory
    if not Path("requirements.txt").exists():
        print("❌ Please run this script from the project directory")
        return
    
    # Install requirements
    if not install_requirements():
        return
    
    # Generate sample data
    generate_sample_data()
    
    print("\n🚀 Starting application components...")
    print("=" * 50)
    
    # Start API server
    api_process = start_api_server()
    if not api_process:
        return
    
    # Start dashboard
    dashboard_process = start_dashboard()
    if not dashboard_process:
        api_process.terminate()
        return
    
    print("\n✅ Application started successfully!")
    print("\n🌐 Access the application:")
    print("   API Documentation: http://localhost:8000/docs")
    print("   Dashboard: http://localhost:8501")
    print("   Health Check: http://localhost:8000/health")
    
    print("\n⚠️  Press Ctrl+C to stop all services")
    
    try:
        # Wait for processes
        while True:
            if api_process.poll() is not None:
                print("❌ API server stopped unexpectedly")
                break
            if dashboard_process.poll() is not None:
                print("❌ Dashboard stopped unexpectedly")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
        api_process.terminate()
        dashboard_process.terminate()
        print("✅ All services stopped")

if __name__ == "__main__":
    main()