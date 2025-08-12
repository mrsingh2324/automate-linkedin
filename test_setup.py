#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Setup Verification Tests
Tests that all components are properly installed and configured
"""

import os
import sys
import json
from typing import Dict, List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def test_imports() -> Dict[str, bool]:
    """Test if all required modules can be imported"""
    print("🔍 Testing module imports...")
    
    tests = {}
    
    # Test basic Python modules
    try:
        import requests
        tests["requests"] = True
        print("✅ requests module imported successfully")
    except ImportError:
        tests["requests"] = False
        print("❌ requests module import failed")
    
    try:
        import selenium
        tests["selenium"] = True
        print("✅ selenium module imported successfully")
    except ImportError:
        tests["selenium"] = False
        print("❌ selenium module import failed")
    
    try:
        import dotenv
        tests["python-dotenv"] = True
        print("✅ python-dotenv module imported successfully")
    except ImportError:
        tests["python-dotenv"] = False
        print("❌ python-dotenv module import failed")
    
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        tests["webdriver-manager"] = True
        print("✅ webdriver-manager module imported successfully")
    except ImportError:
        tests["webdriver-manager"] = False
        print("❌ webdriver-manager module import failed")
    
    # Test our custom modules
    try:
        from check_mentions import find_mentions, filter_relevant_mentions
        tests["check_mentions"] = True
        print("✅ check_mentions module imported successfully")
    except ImportError as e:
        tests["check_mentions"] = False
        print(f"❌ check_mentions module import failed: {e}")
    
    try:
        from fetch_post_context import fetch_post_context
        tests["fetch_post_context"] = True
        print("✅ fetch_post_context module imported successfully")
    except ImportError as e:
        tests["fetch_post_context"] = False
        print(f"❌ fetch_post_context module import failed: {e}")
    
    try:
        from deepseek_client import generate_linkedin_reply
        tests["deepseek_client"] = True
        print("✅ deepseek_client module imported successfully")
    except ImportError as e:
        tests["deepseek_client"] = False
        print(f"❌ deepseek_client module import failed: {e}")
    
    try:
        from post_reply import reply_to_mention
        tests["post_reply"] = True
        print("✅ post_reply module imported successfully")
    except ImportError as e:
        tests["post_reply"] = False
        print(f"❌ post_reply module import failed: {e}")
    
    try:
        from save_session import save_session, verify_session
        tests["save_session"] = True
        print("✅ save_session module imported successfully")
    except ImportError as e:
        tests["save_session"] = False
        print(f"❌ save_session module import failed: {e}")
    
    return tests

def test_configuration() -> Dict[str, bool]:
    """Test configuration and environment variables"""
    print("\n🔧 Testing configuration...")
    
    tests = {}
    
    # Test environment file
    env_file = ".env"
    if os.path.exists(env_file):
        tests["env_file_exists"] = True
        print("✅ .env file exists")
        
        # Test if it has the required API key
        try:
            with open(env_file, 'r') as f:
                content = f.read()
                if "OPENROUTER_KEY" in content and "your-api-key" not in content:
                    tests["api_key_configured"] = True
                    print("✅ OpenRouter API key appears to be configured")
                else:
                    tests["api_key_configured"] = False
                    print("⚠️  OpenRouter API key may not be properly configured")
        except Exception as e:
            tests["env_file_readable"] = False
            print(f"❌ Could not read .env file: {e}")
    else:
        tests["env_file_exists"] = False
        print("❌ .env file not found")
    
    # Test storage path
    storage_path = os.getenv("STORAGE_PATH", "linkedin_state.json")
    tests["storage_path_accessible"] = os.access(os.path.dirname(storage_path) or ".", os.W_OK)
    
    if tests["storage_path_accessible"]:
        print("✅ Storage path is writable")
    else:
        print("❌ Storage path is not writable")
    
    # Test API key environment variable
    api_key = os.getenv("OPENROUTER_KEY")
    if api_key and api_key != "your-api-key-here":
        tests["api_key_env_var"] = True
        print("✅ OPENROUTER_KEY environment variable is set")
    else:
        tests["api_key_env_var"] = False
        print("❌ OPENROUTER_KEY environment variable not set or invalid")
    
    return tests

def test_selenium() -> Dict[str, bool]:
    """Test Selenium WebDriver setup"""
    print("\n🌐 Testing Selenium WebDriver...")
    
    tests = {}
    
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager
        
        # Test ChromeDriver installation
        try:
            driver_path = ChromeDriverManager().install()
            tests["chromedriver_installed"] = True
            print(f"✅ ChromeDriver installed at: {driver_path}")
        except Exception as e:
            tests["chromedriver_installed"] = False
            print(f"❌ ChromeDriver installation failed: {e}")
            return tests
        
        # Test driver creation (headless to avoid opening browser)
        try:
            from selenium.webdriver.chrome.options import Options
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            
            service = Service(driver_path)
            driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Test basic functionality
            driver.get("https://www.google.com")
            title = driver.title
            driver.quit()
            
            tests["driver_functionality"] = True
            print("✅ WebDriver functionality test passed")
            
        except Exception as e:
            tests["driver_functionality"] = False
            print(f"❌ WebDriver functionality test failed: {e}")
        
    except Exception as e:
        tests["selenium_setup"] = False
        print(f"❌ Selenium setup failed: {e}")
    
    return tests

def test_ai_client() -> Dict[str, bool]:
    """Test AI client configuration"""
    print("\n🤖 Testing AI client...")
    
    tests = {}
    
    try:
        from deepseek_client import generate_linkedin_reply
        
        # Test if API key is configured
        api_key = os.getenv("OPENROUTER_KEY")
        if api_key and api_key != "your-api-key-here":
            tests["api_key_ready"] = True
            print("✅ API key is ready for AI client")
        else:
            tests["api_key_ready"] = False
            print("❌ API key not ready for AI client")
        
        # Test if the function exists
        if callable(generate_linkedin_reply):
            tests["function_exists"] = True
            print("✅ AI reply function is available")
        else:
            tests["function_exists"] = False
            print("❌ AI reply function not available")
        
    except Exception as e:
        tests["ai_client"] = False
        print(f"❌ AI client test failed: {e}")
    
    return tests

def run_all_tests() -> Dict[str, Dict[str, bool]]:
    """Run all tests and return results"""
    print("🧪 LinkedIn Auto Responder - Setup Verification")
    print("=" * 50)
    
    results = {
        "imports": test_imports(),
        "configuration": test_configuration(),
        "selenium": test_selenium(),
        "ai_client": test_ai_client()
    }
    
    return results

def print_summary(results: Dict[str, Dict[str, bool]]) -> None:
    """Print test results summary"""
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 50)
    
    total_tests = 0
    passed_tests = 0
    
    for category, tests in results.items():
        print(f"\n{category.upper()}:")
        for test_name, passed in tests.items():
            total_tests += 1
            if passed:
                passed_tests += 1
                status = "✅"
            else:
                status = "❌"
            print(f"  {status} {test_name}")
    
    print(f"\nOverall: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! Setup is complete.")
    elif passed_tests >= total_tests * 0.8:
        print("⚠️  Most tests passed. Setup may work with minor issues.")
    else:
        print("❌ Many tests failed. Setup needs attention.")
    
    # Print recommendations
    print("\n📋 RECOMMENDATIONS:")
    
    if not results["configuration"].get("api_key_configured", False):
        print("  • Configure your OpenRouter API key in .env file")
    
    if not results["selenium"].get("chromedriver_installed", False):
        print("  • ChromeDriver installation failed - check internet connection")
    
    if not results["imports"].get("selenium", False):
        print("  • Selenium not installed - run: pip install selenium")
    
    if not results["imports"].get("webdriver-manager", False):
        print("  • webdriver-manager not installed - run: pip install webdriver-manager")

def main():
    """Main test function"""
    try:
        results = run_all_tests()
        print_summary(results)
        
        # Return appropriate exit code
        total_tests = sum(len(tests) for tests in results.values())
        passed_tests = sum(sum(1 for passed in tests.values() if passed) for tests in results.values())
        
        if passed_tests == total_tests:
            return 0
        elif passed_tests >= total_tests * 0.8:
            return 1  # Warning
        else:
            return 2  # Error
            
    except Exception as e:
        print(f"\n❌ Test execution failed: {e}")
        return 2

if __name__ == "__main__":
    sys.exit(main())
