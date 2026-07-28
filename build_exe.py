"""
Build Script to convert YouTube Downloader Python App into standalone Windows .exe
"""

import subprocess
import sys
import os

# Set UTF-8 stdout encoding for Windows console print
sys.stdout.reconfigure(encoding='utf-8')

def build():
    print("==================================================")
    print(" Building standalone executable (.exe) for Windows ")
    print("==================================================")
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name=YouTubeDownloader",
        "--clean",
        "app.py"
    ]
    
    print(f"Executing: {' '.join(cmd)}\n")
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        exe_path = os.path.abspath(os.path.join("dist", "YouTubeDownloader.exe"))
        print("\n==================================================")
        print(" Success! Created executable:")
        print(f" Path: {exe_path}")
        print("==================================================")
    else:
        print("\nError creating .exe")

if __name__ == "__main__":
    build()
