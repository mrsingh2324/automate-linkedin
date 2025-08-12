#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Save Session Module
Handles LinkedIn login and session management
"""

import json
import time
import logging
from typing import Optional, Dict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def save_session(storage_path: str = "linkedin_state.json") -> bool:
    """
    Save LinkedIn session state after manual login.
    
    Args:
        storage_path: Path to save the session state
        
    Returns:
        bool: True if session was saved successfully, False otherwise
    """
    try:
        print("🚀 LinkedIn Session Setup")
        print("=" * 40)
        print("This will open a browser window for you to login to LinkedIn.")
        print("After logging in, the session will be saved for future use.")
        print()
        
        # Setup Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Initialize driver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Remove automation indicators
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        print("🌐 Opening LinkedIn...")
        driver.get("https://www.linkedin.com/login")
        
        print("📝 Please login to LinkedIn in the browser window.")
        print("⏳ Waiting for login to complete...")
        
        # Wait for user to login manually
        login_indicators = [
            "div.feed-identity-module",
            "div.feed-identity-module__actor",
            "div[data-test-id='feed-identity-module']",
            "div[class*='identity']",
            "div[data-test-id='identity-module']"
        ]
        
        logged_in = False
        max_wait = 300  # 5 minutes
        
        for i in range(max_wait):
            try:
                for indicator in login_indicators:
                    try:
                        driver.find_element(By.CSS_SELECTOR, indicator)
                        logged_in = True
                        break
                    except:
                        continue
                
                if logged_in:
                    break
                    
                time.sleep(1)
                
                # Show progress
                if i % 30 == 0:  # Every 30 seconds
                    print(f"⏳ Still waiting... ({i//60}m {i%60}s)")
                    
            except Exception as e:
                logger.debug(f"Check attempt {i} failed: {e}")
                continue
        
        if not logged_in:
            print("❌ Login timeout. Please try again.")
            driver.quit()
            return False
        
        print("✅ Login detected! Waiting for LinkedIn to fully load...")
        
        # Wait for LinkedIn to fully load and populate localStorage
        print("⏳ Waiting 10 seconds for LinkedIn to fully load authentication data...")
        time.sleep(10)
        
        # Navigate to feed to ensure we're on the right page
        print("🌐 Navigating to LinkedIn feed...")
        driver.get("https://www.linkedin.com/feed/")
        time.sleep(5)  # Wait for feed to load
        
        # Wait a bit more for localStorage to be populated
        print("⏳ Waiting 5 more seconds for localStorage to populate...")
        time.sleep(5)
        
        print("💾 Capturing session data...")
        
        # Get cookies
        cookies = driver.get_cookies()
        print(f"🍪 Captured {len(cookies)} cookies")
        
        # Get local storage with better error handling
        local_storage = {}
        try:
            local_storage = driver.execute_script("""
                try {
                    return Object.assign({}, window.localStorage);
                } catch (e) {
                    console.error('Error accessing localStorage:', e);
                    return {};
                }
            """)
            print(f"💾 Captured {len(local_storage)} localStorage items")
            
            # Check for critical LinkedIn keys
            critical_keys = ['li_at', 'li_oid', 'li_member', 'li_visitor']
            missing_keys = [key for key in critical_keys if key not in local_storage]
            if missing_keys:
                print(f"⚠️  Missing critical localStorage keys: {missing_keys}")
                print("🔄 Refreshing page and trying again...")
                
                # Refresh and try again
                driver.refresh()
                time.sleep(5)
                local_storage = driver.execute_script("return Object.assign({}, window.localStorage);")
                print(f"💾 After refresh: {len(local_storage)} localStorage items")
                
        except Exception as e:
            logger.warning(f"Could not access local storage: {e}")
            print(f"⚠️  localStorage capture failed: {e}")
        
        # Get session storage
        session_storage = {}
        try:
            session_storage = driver.execute_script("""
                try {
                    return Object.assign({}, window.sessionStorage);
                } catch (e) {
                    console.error('Error accessing sessionStorage:', e);
                    return {};
                }
            """)
            print(f"💾 Captured {len(session_storage)} sessionStorage items")
        except Exception as e:
            logger.warning(f"Could not access session storage: {e}")
            print(f"⚠️  sessionStorage capture failed: {e}")
        
        # Verify we have critical data
        if not local_storage.get('li_at'):
            print("ℹ️  li_at not in localStorage - this is normal for LinkedIn")
            print("ℹ️  LinkedIn stores authentication data in cookies, not localStorage")
        
        # Check if we have the critical cookies
        li_at_cookie = next((c for c in cookies if c.get('name') == 'li_at'), None)
        if li_at_cookie:
            print("✅ Critical li_at cookie found - session should work")
        else:
            print("❌ Critical li_at cookie missing - session will not work")
            return False
        
        # Create session state
        session_state = {
            "cookies": cookies,
            "localStorage": local_storage,
            "sessionStorage": session_storage,
            "url": driver.current_url,
            "timestamp": time.time()
        }
        
        # Save to file
        with open(storage_path, 'w') as f:
            json.dump(session_state, f, indent=2)
        
        print(f"✅ Session saved to: {storage_path}")
        print(f"📊 Session data: {len(cookies)} cookies, {len(local_storage)} localStorage, {len(session_storage)} sessionStorage")
        
        # Verify the saved session
        print("🔍 Verifying saved session...")
        if verify_session(storage_path):
            print("✅ Session verification successful!")
        else:
            print("⚠️  Session verification failed - session may not work properly")
        
        print("🔒 You can now close the browser window.")
        
        # Keep browser open for a moment so user can see success
        time.sleep(3)
        driver.quit()
        
        return True
        
    except Exception as e:
        logger.error(f"Error saving session: {e}")
        print(f"❌ Error: {e}")
        try:
            driver.quit()
        except:
            pass
        return False

def verify_session(storage_path: str = "linkedin_state.json") -> bool:
    """
    Verify if a saved session is still valid.
    
    Args:
        storage_path: Path to the session state file
        
    Returns:
        bool: True if session is valid, False otherwise
    """
    try:
        print(f"🔍 Verifying session from: {storage_path}")
        
        # Load session state
        with open(storage_path, 'r') as f:
            session_state = json.load(f)
        
        print(f"📊 Session data loaded: {len(session_state.get('cookies', []))} cookies, {len(session_state.get('localStorage', {}))} localStorage items")
        
        # Check for critical data
        cookies = session_state.get("cookies", [])
        local_storage = session_state.get("localStorage", {})
        
        # Check for critical cookies (these are the most important)
        critical_cookies = ['li_at', 'JSESSIONID', 'bcookie']
        missing_cookies = [name for name in critical_cookies if not any(c.get('name') == name for c in cookies)]
        if missing_cookies:
            print(f"⚠️  Missing critical cookies: {missing_cookies}")
            return False
        
        # Check for localStorage (optional but helpful)
        critical_local_storage = ['li_at', 'li_oid', 'li_member']
        missing_local_storage = [key for key in critical_local_storage if key not in local_storage]
        if missing_local_storage:
            print(f"⚠️  Missing localStorage keys: {missing_local_storage}")
            print("ℹ️  This is normal - LinkedIn stores auth data in cookies, not localStorage")
        
        print("✅ Critical cookies found - session should work")
        
        # Setup Chrome options (headless for verification)
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        
        # Initialize driver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        try:
            # Apply session state
            print("🌐 Loading LinkedIn...")
            driver.get("https://www.linkedin.com")
            time.sleep(2)
            
            # Add cookies
            print("🍪 Applying cookies...")
            cookies_added = 0
            for cookie in cookies:
                try:
                    # Clean cookie data for Selenium
                    clean_cookie = {k: v for k, v in cookie.items() if k in ['name', 'value', 'path', 'domain', 'secure', 'httpOnly', 'expiry', 'sameSite']}
                    if 'expiry' in clean_cookie:
                        try:
                            clean_cookie['expiry'] = int(clean_cookie['expiry'])
                        except:
                            clean_cookie.pop('expiry', None)
                    if 'domain' in clean_cookie and clean_cookie['domain'] is None:
                        clean_cookie.pop('domain', None)
                    
                    driver.add_cookie(clean_cookie)
                    cookies_added += 1
                except Exception as e:
                    print(f"⚠️  Could not add cookie {cookie.get('name', 'unknown')}: {e}")
                    continue
            
            print(f"✅ Added {cookies_added}/{len(cookies)} cookies")
            
            # Set local storage
            print("💾 Setting localStorage...")
            local_storage_set = 0
            for key, value in local_storage.items():
                try:
                    driver.execute_script(f"window.localStorage.setItem('{key}', '{value}');")
                    local_storage_set += 1
                except Exception as e:
                    print(f"⚠️  Could not set localStorage {key}: {e}")
                    continue
            
            print(f"✅ Set {local_storage_set}/{len(local_storage)} localStorage items")
            
            # Set session storage
            print("💾 Setting sessionStorage...")
            session_storage = session_state.get("sessionStorage", {})
            session_storage_set = 0
            for key, value in session_storage.items():
                try:
                    driver.execute_script(f"window.sessionStorage.setItem('{key}', '{value}');")
                    session_storage_set += 1
                except Exception as e:
                    print(f"⚠️  Could not set sessionStorage {key}: {e}")
                    continue
            
            print(f"✅ Set {session_storage_set}/{len(session_storage)} sessionStorage items")
            
            # Navigate to LinkedIn and check if logged in
            print("🌐 Navigating to LinkedIn feed...")
            driver.get("https://www.linkedin.com/feed/")
            time.sleep(5)  # Wait for page to load
            
            # Check for login indicators with multiple strategies
            login_indicators = [
                "div.feed-identity-module",
                "div.feed-identity-module__actor",
                "div[data-test-id='feed-identity-module']",
                "div[class*='identity']",
                "div[data-test-id='identity-module']",
                "div[data-test-id='global-nav']",
                "nav.global-nav",
                "div[data-test-id='nav-settings']",
                "div[data-test-id='nav-profile']",
                "div[data-test-id='nav-home']"
            ]
            
            logged_in = False
            found_indicator = None
            
            for indicator in login_indicators:
                try:
                    element = driver.find_element(By.CSS_SELECTOR, indicator)
                    if element.is_displayed():
                        logged_in = True
                        found_indicator = indicator
                        print(f"✅ Found login indicator: {indicator}")
                        break
                except:
                    continue
            
            # If no login indicators found, try alternative verification methods
            if not logged_in:
                print("🔍 No standard login indicators found, trying alternative methods...")
                
                # Method 1: Check if we can access profile elements
                try:
                    profile_elements = driver.find_elements(By.CSS_SELECTOR, "div[data-test-id='nav-profile'], div[data-test-id='profile']")
                    if profile_elements:
                        logged_in = True
                        found_indicator = "profile element"
                        print("✅ Found profile element - user is logged in")
                except:
                    pass
                
                # Method 2: Check if we're not redirected to login
                if "login" in driver.current_url.lower():
                    print("❌ Redirected to login page - session expired")
                    return False
                
                # Method 3: Check if we can see feed content
                try:
                    feed_content = driver.find_elements(By.CSS_SELECTOR, "div[data-test-id='feed-content'], div.feed-content, div[class*='feed']")
                    if feed_content:
                        logged_in = True
                        found_indicator = "feed content"
                        print("✅ Found feed content - user is logged in")
                except:
                    pass
                
                # Method 4: Check page title and URL for login status
                page_title = driver.title.lower()
                current_url = driver.current_url.lower()
                
                if "feed" in current_url and "linkedin" in page_title:
                    # We're on the feed page, let's check if we can see any user-specific content
                    try:
                        # Look for any element that indicates a logged-in user
                        user_elements = driver.find_elements(By.CSS_SELECTOR, "[data-test-id*='user'], [data-test-id*='profile'], [class*='user'], [class*='profile']")
                        if user_elements:
                            logged_in = True
                            found_indicator = "user-specific content"
                            print("✅ Found user-specific content - user is logged in")
                    except:
                        pass
            
            if logged_in:
                print(f"✅ Session verification successful - logged in via {found_indicator}!")
                return True
            else:
                print("❌ Session verification failed - not logged in")
                print("🔍 Checking page content for debugging...")
                
                # Debug: check page title and URL
                print(f"📄 Page title: {driver.title}")
                print(f"🌐 Current URL: {driver.current_url}")
                
                # Try to get some page content for debugging
                try:
                    page_text = driver.find_element(By.TAG_NAME, "body").text[:500]
                    print(f"📄 Page content preview: {page_text[:200]}...")
                except:
                    print("⚠️  Could not read page content")
                
                return False
                
        finally:
            driver.quit()
            
    except Exception as e:
        logger.error(f"Error verifying session: {e}")
        print(f"❌ Session verification error: {e}")
        return False

if __name__ == "__main__":
    print("🔐 LinkedIn Session Manager")
    print("=" * 30)
    print("1. Save new session (login required)")
    print("2. Verify existing session")
    print("3. Exit")
    
    choice = input("\nChoose an option (1-3): ").strip()
    
    if choice == "1":
        save_session()
    elif choice == "2":
        if verify_session():
            print("✅ Session is valid!")
        else:
            print("❌ Session is invalid or expired.")
            print("Please run option 1 to create a new session.")
    elif choice == "3":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice. Please run again and select 1, 2, or 3.")
