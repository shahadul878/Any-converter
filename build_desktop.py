#!/usr/bin/env python3
"""
Build script for the desktop application using PyInstaller.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def build_desktop():
    """Build the desktop application."""
    print("Building Convert Any Desktop Application...")
    
    # Ensure we're in the right directory
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # Clean previous builds
    build_dir = project_root / "build"
    dist_dir = project_root / "dist"
    
    if build_dir.exists():
        shutil.rmtree(build_dir)
        print("Cleaned build directory")
    
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
        print("Cleaned dist directory")
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--onefile",
        "--windowed",
        "--name=ConvertAny",
        "--icon=assets/icon.ico",  # You'll need to add an icon file
        "--add-data=converter;converter",
        "--hidden-import=PIL",
        "--hidden-import=pyvips",
        "--hidden-import=ffmpeg",
        "--hidden-import=PySide6",
        "--hidden-import=fastapi",
        "--hidden-import=uvicorn",
        "--collect-all=PIL",
        "--collect-all=pyvips",
        "--collect-all=ffmpeg",
        "converter/desktop/main.py"
    ]
    
    try:
        # Run PyInstaller
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Build completed successfully!")
        print(f"Output: {dist_dir}")
        
        # List generated files
        if dist_dir.exists():
            for file in dist_dir.iterdir():
                print(f"Generated: {file.name} ({file.stat().st_size / 1024 / 1024:.1f} MB)")
        
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")
        print(f"Error output: {e.stderr}")
        sys.exit(1)


def build_web():
    """Build the web application."""
    print("Building Convert Any Web Application...")
    
    project_root = Path(__file__).parent
    web_frontend_dir = project_root / "web-frontend"
    
    if not web_frontend_dir.exists():
        print("Web frontend directory not found!")
        return
    
    # Install dependencies
    print("Installing frontend dependencies...")
    subprocess.run(["npm", "install"], cwd=web_frontend_dir, check=True)
    
    # Build frontend
    print("Building frontend...")
    subprocess.run(["npm", "run", "build"], cwd=web_frontend_dir, check=True)
    
    # Copy built files to web directory
    dist_dir = web_frontend_dir / "dist"
    web_static_dir = project_root / "converter" / "web" / "static"
    
    if web_static_dir.exists():
        shutil.rmtree(web_static_dir)
    
    shutil.copytree(dist_dir, web_static_dir)
    print(f"Frontend built and copied to {web_static_dir}")


def create_docker_image():
    """Create Docker image for the web application."""
    print("Creating Docker image...")
    
    project_root = Path(__file__).parent
    
    # Build frontend first
    build_web()
    
    # Build Docker image
    cmd = [
        "docker", "build",
        "-t", "convert-any:latest",
        "-f", "Dockerfile",
        "."
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("Docker image created successfully!")
        print("Run with: docker run -p 8000:8000 convert-any:latest")
    except subprocess.CalledProcessError as e:
        print(f"Docker build failed: {e}")
        sys.exit(1)


def main():
    """Main build function."""
    if len(sys.argv) < 2:
        print("Usage: python build_desktop.py [desktop|web|docker|all]")
        sys.exit(1)
    
    target = sys.argv[1].lower()
    
    if target == "desktop":
        build_desktop()
    elif target == "web":
        build_web()
    elif target == "docker":
        create_docker_image()
    elif target == "all":
        build_desktop()
        build_web()
        create_docker_image()
    else:
        print("Invalid target. Use: desktop, web, docker, or all")
        sys.exit(1)


if __name__ == "__main__":
    main()
