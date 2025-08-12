#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Comprehensive Notification Checker
Checks multiple LinkedIn areas for mentions and notifications
"""

import json
import time
import logging
from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_session_state(driver: webdriver.Chrome, storage_path: str = "linkedin_state.json"):
    """Load saved LinkedIn session state."""
    try:
        with open(storage_path, 'r') as f:
            session_state = json.load(f)
        
        # Navigate to LinkedIn first
        driver.get("https://www.linkedin.com")
        time.sleep(2)
        
        # Add cookies
        cookies_added = 0
        for cookie in session_state.get("cookies", []):
            try:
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
                logger.debug(f"Could not add cookie {cookie.get('name', 'unknown')}: {e}")
                continue
        
        logger.info(f"Added {cookies_added} cookies")
        
        # Set local storage
        local_storage_set = 0
        for key, value in session_state.get("localStorage", {}).items():
            try:
                driver.execute_script(f"window.localStorage.setItem('{key}', '{value}');")
                local_storage_set += 1
            except Exception as e:
                logger.debug(f"Could not set localStorage {key}: {e}")
                continue
        
        logger.info(f"Set {local_storage_set} localStorage items")
        
        # Set session storage
        session_storage = session_state.get("sessionStorage", {})
        session_storage_set = 0
        for key, value in session_storage.items():
            try:
                driver.execute_script(f"window.sessionStorage.setItem('{key}', '{value}');")
                session_storage_set += 1
            except Exception as e:
                logger.debug(f"Could not set sessionStorage {key}: {e}")
                continue
        
        logger.info(f"Set {session_storage_set} sessionStorage items")
        
        logger.info("Session state loaded successfully")
        
    except Exception as e:
        logger.error(f"Error loading session state: {e}")
        raise

def check_notifications_page(driver: webdriver.Chrome) -> List[Dict]:
    """Check the main notifications page."""
    print("\n🔍 Checking main notifications page...")
    
    try:
        driver.get("https://www.linkedin.com/notifications/")
        time.sleep(5)
        
        # Find notification elements
        notification_selectors = [
            "div.notification-item",
            "li.notification-item",
            "div[data-test-id='notification-item']",
            "div[class*='notification']",
            "li[class*='notification']"
        ]
        
        notifications = []
        for selector in notification_selectors:
            try:
                notifications = driver.find_elements(By.CSS_SELECTOR, selector)
                if notifications:
                    print(f"✅ Found {len(notifications)} notifications using: {selector}")
                    break
            except Exception:
                continue
        
        if not notifications:
            print("❌ No notifications found")
            return []
        
        results = []
        for i, notification in enumerate(notifications[:5]):  # Check first 5
            try:
                # Get text
                text_selectors = ["span", "div", "p"]
                text = ""
                for selector in text_selectors:
                    try:
                        elem = notification.find_element(By.CSS_SELECTOR, selector)
                        text = elem.text.strip()
                        if text and len(text) > 3:
                            break
                    except:
                        continue
                
                if text:
                    print(f"  📝 {i+1}: {text[:100]}{'...' if len(text) > 100 else ''}")
                    results.append({"source": "notifications", "text": text, "index": i+1})
                
            except Exception as e:
                print(f"  ❌ Error processing notification {i+1}: {e}")
                continue
        
        return results
        
    except Exception as e:
        print(f"❌ Error checking notifications: {e}")
        return []

def check_feed_page(driver: webdriver.Chrome) -> List[Dict]:
    """Check the main feed for recent activity."""
    print("\n🔍 Checking main feed for recent activity...")
    
    try:
        driver.get("https://www.linkedin.com/feed/")
        time.sleep(5)
        
        # Look for recent posts and comments
        feed_selectors = [
            "div.feed-shared-update-v2",
            "div[data-test-id='feed-post']",
            "div[class*='feed-post']",
            "article[class*='feed']"
        ]
        
        feed_items = []
        for selector in feed_selectors:
            try:
                feed_items = driver.find_elements(By.CSS_SELECTOR, selector)
                if feed_items:
                    print(f"✅ Found {len(feed_items)} feed items using: {selector}")
                    break
            except Exception:
                continue
        
        if not feed_items:
            print("❌ No feed items found")
            return []
        
        results = []
        for i, item in enumerate(feed_items[:3]):  # Check first 3
            try:
                # Get post text
                text_selectors = ["span", "div", "p"]
                text = ""
                for selector in text_selectors:
                    try:
                        elem = item.find_element(By.CSS_SELECTOR, selector)
                        text = elem.text.strip()
                        if text and len(text) > 10:
                            break
                    except:
                        continue
                
                if text:
                    print(f"  📝 Feed {i+1}: {text[:100]}{'...' if len(text) > 100 else ''}")
                    results.append({"source": "feed", "text": text, "index": i+1})
                
            except Exception as e:
                print(f"  ❌ Error processing feed item {i+1}: {e}")
                continue
        
        return results
        
    except Exception as e:
        print(f"❌ Error checking feed: {e}")
        return []

def check_network_page(driver: webdriver.Chrome) -> List[Dict]:
    """Check the network page for recent activity."""
    print("\n🔍 Checking network page for recent activity...")
    
    try:
        driver.get("https://www.linkedin.com/mynetwork/")
        time.sleep(5)
        
        # Look for network updates
        network_selectors = [
            "div.network-update",
            "div[class*='network']",
            "div[class*='update']",
            "li[class*='network']"
        ]
        
        network_items = []
        for selector in network_selectors:
            try:
                network_items = driver.find_elements(By.CSS_SELECTOR, selector)
                if network_items:
                    print(f"✅ Found {len(network_items)} network items using: {selector}")
                    break
            except Exception:
                continue
        
        if not network_items:
            print("❌ No network items found")
            return []
        
        results = []
        for i, item in enumerate(network_items[:3]):  # Check first 3
            try:
                # Get text
                text_selectors = ["span", "div", "p"]
                text = ""
                for selector in text_selectors:
                    try:
                        elem = item.find_element(By.CSS_SELECTOR, selector)
                        text = elem.text.strip()
                        if text and len(text) > 10:
                            break
                    except:
                        continue
                
                if text:
                    print(f"  📝 Network {i+1}: {text[:100]}{'...' if len(text) > 100 else ''}")
                    results.append({"source": "network", "text": text, "index": i+1})
                
            except Exception as e:
                print(f"  ❌ Error processing network item {i+1}: {e}")
                continue
        
        return results
        
    except Exception as e:
        print(f"❌ Error checking network: {e}")
        return []

def check_activity_page(driver: webdriver.Chrome) -> List[Dict]:
    """Check the activity page for recent interactions."""
    print("\n🔍 Checking activity page for recent interactions...")
    
    try:
        driver.get("https://www.linkedin.com/activity/")
        time.sleep(5)
        
        # Look for activity items
        activity_selectors = [
            "div.activity-item",
            "div[class*='activity']",
            "li[class*='activity']",
            "div[data-test-id*='activity']"
        ]
        
        activity_items = []
        for selector in activity_selectors:
            try:
                activity_items = driver.find_elements(By.CSS_SELECTOR, selector)
                if activity_items:
                    print(f"✅ Found {len(activity_items)} activity items using: {selector}")
                    break
            except Exception:
                continue
        
        if not activity_items:
            print("❌ No activity items found")
            return []
        
        results = []
        for i, item in enumerate(activity_items[:3]):  # Check first 3
            try:
                # Get text
                text_selectors = ["span", "div", "p"]
                text = ""
                for selector in text_selectors:
                    try:
                        elem = item.find_element(By.CSS_SELECTOR, selector)
                        text = elem.text.strip()
                        if text and len(text) > 10:
                            break
                    except:
                        continue
                
                if text:
                    print(f"  📝 Activity {i+1}: {text[:100]}{'...' if len(text) > 100 else ''}")
                    results.append({"source": "activity", "text": text, "index": i+1})
                
            except Exception as e:
                print(f"  ❌ Error processing activity item {i+1}: {e}")
                continue
        
        return results
        
    except Exception as e:
        print(f"❌ Error checking activity: {e}")
        return []

def main():
    """Main function to check all LinkedIn areas for activity."""
    print("🔍 LinkedIn Comprehensive Activity Checker")
    print("=" * 50)
    print("This will check multiple LinkedIn areas for mentions and activity.")
    print()
    
    try:
        # Setup Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Initialize driver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        try:
            # Remove automation indicators
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # Load session state
            load_session_state(driver)
            
            # Check all areas
            all_results = []
            
            # Check notifications
            notifications = check_notifications_page(driver)
            all_results.extend(notifications)
            
            # Check feed
            feed_items = check_feed_page(driver)
            all_results.extend(feed_items)
            
            # Check network
            network_items = check_network_page(driver)
            all_results.extend(network_items)
            
            # Check activity
            activity_items = check_activity_page(driver)
            all_results.extend(activity_items)
            
            # Summary
            print(f"\n📊 COMPREHENSIVE CHECK SUMMARY:")
            print(f"   • Total items found: {len(all_results)}")
            print(f"   • Notifications: {len([r for r in all_results if r['source'] == 'notifications'])}")
            print(f"   • Feed items: {len([r for r in all_results if r['source'] == 'feed'])}")
            print(f"   • Network updates: {len([r for r in all_results if r['source'] == 'network'])}")
            print(f"   • Activity items: {len([r for r in all_results if r['source'] == 'activity'])}")
            
            # Save results
            if all_results:
                with open("linkedin_comprehensive_check.json", "w") as f:
                    json.dump(all_results, f, indent=2)
                print(f"\n💾 Results saved to: linkedin_comprehensive_check.json")
            
            if not all_results:
                print("\n❌ No activity found in any area")
                print("💡 This might mean:")
                print("   • LinkedIn is not showing recent activity")
                print("   • Your comment hasn't generated notifications yet")
                print("   • Try checking again in a few minutes")
            
        finally:
            driver.quit()
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()
