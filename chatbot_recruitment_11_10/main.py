#!/usr/bin/env python3
"""
Script để kích hoạt virtual environment và chạy Streamlit
"""
import runpy
import sys
from pathlib import Path


def get_venv_python():
    """Kiểm tra và kích hoạt virtual environment"""
    if sys.platform == "win32":
        venv_python = Path(".venv/Scripts/python.exe")
        venv_dir = Path(".venv/Scripts")
    else:
        venv_python = Path(".venv/bin/python")
        venv_dir = Path(".venv/bin")
    
    if venv_python.exists():
        print(f"✅ Using virtual environment: {venv_python.absolute()}")
        # Thêm venv vào PATH
        import os
        if venv_dir.exists():
            os.environ['PATH'] = f"{venv_dir}{os.pathsep}{os.environ.get('PATH', '')}"
            os.environ['VIRTUAL_ENV'] = str(Path(".venv").absolute())
    else:
        print("⚠️  Virtual environment not found at .venv/")


if __name__ == "__main__":
    # Kích hoạt venv trước
    get_venv_python()
    
    # Chạy Streamlit
    print("🚀 Starting Streamlit...")
    print("📍 Streamlit will run at: http://localhost:8501")
    print()
    
    sys.argv = ["streamlit", "run", "app.py"]
    runpy.run_module("streamlit", run_name="__main__")