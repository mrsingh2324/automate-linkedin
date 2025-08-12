#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Setup Script
Automates the installation and setup process
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required")
        sys.exit(1)
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing Python dependencies...")
    
    try:
        # Install from requirements.txt
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True, text=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        print("Trying individual package installation...")
        
        # Try installing packages individually
        packages = ["selenium", "requests", "python-dotenv", "webdriver-manager"]
        for package in packages:
            try:
                print(f"Installing {package}...")
                subprocess.run([sys.executable, "-m", "pip", "install", package], 
                              check=True, capture_output=True, text=True)
                print(f"✅ {package} installed")
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to install {package}: {e}")
                return False
        
        return True

def setup_chrome_driver():
    """Setup Chrome WebDriver"""
    print("🌐 Setting up Chrome WebDriver...")
    
    try:
        # Test if webdriver-manager can install ChromeDriver
        test_code = """
from webdriver_manager.chrome import ChromeDriverManager
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

try:
    driver_path = ChromeDriverManager().install()
    print(f"ChromeDriver path: {driver_path}")
    
    # Test creating a driver
    service = Service(driver_path)
    driver = webdriver.Chrome(service=service)
    driver.quit()
    print("✅ Chrome WebDriver setup successful")
except Exception as e:
    print(f"❌ Chrome WebDriver setup failed: {e}")
    exit(1)
"""
        
        result = subprocess.run([sys.executable, "-c", test_code], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Chrome WebDriver setup successful")
            return True
        else:
            print(f"❌ Chrome WebDriver setup failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error setting up Chrome WebDriver: {e}")
        return False

def setup_environment():
    """Setup environment file"""
    print("🔧 Setting up environment configuration...")
    
    env_file = ".env"
    env_example = "env.example"
    
    if os.path.exists(env_file):
        print(f"✅ Environment file {env_file} already exists")
        return True
    
    if os.path.exists(env_example):
        try:
            shutil.copy(env_example, env_file)
            print(f"✅ Created {env_file} from {env_example}")
            print("⚠️  Please edit .env and add your OpenRouter API key")
            return True
        except Exception as e:
            print(f"❌ Error creating environment file: {e}")
            return False
    else:
        print(f"❌ {env_example} not found")
        return False

def run_tests():
    """Run setup verification tests"""
    print("🧪 Running setup verification tests...")
    
    try:
        result = subprocess.run([sys.executable, "test_setup.py"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ All tests passed!")
            return True
        else:
            print(f"❌ Some tests failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return False

def print_next_steps():
    """Print next steps for the user"""
    print("\n" + "="*60)
    print("🎉 SETUP COMPLETE!")
    print("="*60)
    print("Next steps:")
    print("1. Edit .env file and add your OpenRouter API key")
    print("2. Run: python save_session.py")
    print("3. Login to LinkedIn when the browser opens")
    print("4. Test with: python test_setup.py")
    print("5. Run dry-run: python main.py --dry-run")
    print("6. Run live: python main.py")
    print("\nFor help, see README.md")
    print("="*60)

def main():
    """Main setup function"""
    print("🚀 LinkedIn Auto Responder Setup")
    print("="*40)
    
    try:
        # Check Python version
        check_python_version()
        
        # Install dependencies
        if not install_dependencies():
            print("❌ Failed to install dependencies")
            sys.exit(1)
        
        # Setup Chrome WebDriver
        if not setup_chrome_driver():
            print("❌ Failed to setup Chrome WebDriver")
            sys.exit(1)
        
        # Setup environment
        if not setup_environment():
            print("❌ Failed to setup environment")
            sys.exit(1)
        
        # Run tests
        if not run_tests():
            print("⚠️  Some tests failed, but setup may still work")
        
        # Print next steps
        print_next_steps()
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
