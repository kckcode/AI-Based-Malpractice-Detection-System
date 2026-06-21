import os
import subprocess
import sys

def run_script():
    print("=== Starting Advanced AI Exam Proctoring System ===")
    
    base_dir = os.path.abspath(os.path.dirname(__file__))
    
    # 1. Install Requirements
    print("\n[1/3] Installing dependencies...")
    req_path = os.path.join(base_dir, "backend", "requirements.txt")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_path])
    
    # 2. Start Backend using Uvicorn
    print("\n[2/3] Starting FastAPI Server...")
    print(">>> Access the application at: http://localhost:8000")
    print(">>> Student Login: student@test.com / password")
    print(">>> Admin Dashboard: admin / 123")
    print("--------------------------------------------------\n")
    
    backend_dir = os.path.join(base_dir, "backend")
    # Change cwd to root so that it can import ai_module
    os.chdir(base_dir)
    subprocess.check_call([sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])

if __name__ == "__main__":
    try:
        run_script()
    except KeyboardInterrupt:
        print("\nShutting down system...")
