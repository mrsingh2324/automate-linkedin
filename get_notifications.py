#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Notification Extractor
Gets the latest 10 LinkedIn notifications and saves them to a file for analysis
"""

import json
import time
import logging
from datetime import datetime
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

def get_all_notifications(driver: webdriver.Chrome, max_notifications: int = 10) -> List[Dict]:
    """
    Get all notifications from LinkedIn notifications page.
    
    Args:
        driver: Selenium WebDriver instance
        max_notifications: Maximum number of notifications to extract
        
    Returns:
        List of notification dictionaries
    """
    try:
        logger.info("Navigating to LinkedIn notifications...")
        driver.get("https://www.linkedin.com/notifications/")
        time.sleep(5)
        
        # Wait for notifications to load
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[class*='notification'], li[class*='notification']"))
            )
        except Exception:
            logger.warning("Notifications may not have loaded completely")
        
        # Find notification elements - comprehensive selectors
        notification_selectors = [
            "div.notification-item",
            "li.notification-item", 
            "div[data-test-id='notification-item']",
            "div[class*='notification']",
            "li[class*='notification']",
            "div[class*='feed-identity-module']",
            "div[class*='feed-shared-update-v2']",
            "div[class*='feed-shared-text']",
            "div[class*='feed-shared-update']",
            "div[class*='feed-shared']",
            "div[class*='feed']",
            "li",
            "div"
        ]
        
        notifications = []
        for selector in notification_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    notifications = elements[:max_notifications]
                    logger.info(f"Found {len(notifications)} notifications using selector: {selector}")
                    break
            except Exception:
                continue
        
        if not notifications:
            logger.warning("No notifications found")
            return []
        
        logger.info(f"Processing {len(notifications)} notifications...")
        
        extracted_notifications = []
        
        for i, notification in enumerate(notifications):
            try:
                notification_data = {}
                
                # Get notification text - multiple methods
                notification_text = ""
                
                # Method 1: Raw text from element
                try:
                    notification_text = notification.text.strip()
                    if notification_text:
                        notification_text = ' '.join(notification_text.split())  # Clean whitespace
                        notification_data['raw_text'] = notification_text
                except Exception:
                    pass
                
                # Method 2: Try specific selectors
                if not notification_text:
                    text_selectors = [
                        "span[class*='message']",
                        "div[class*='message']",
                        "span[class*='text']",
                        "div[class*='text']",
                        "span[class*='content']",
                        "div[class*='content']",
                        "span[class*='description']",
                        "div[class*='description']",
                        "span[class*='summary']",
                        "div[class*='summary']",
                        "p",
                        "span",
                        "div"
                    ]
                    
                    for selector in text_selectors:
                        try:
                            elem = notification.find_element(By.CSS_SELECTOR, selector)
                            text = elem.text.strip()
                            if text and len(text) > 5:
                                notification_text = text
                                notification_data['extracted_text'] = text
                                break
                        except Exception:
                            continue
                
                # Method 3: Get all text from child elements
                if not notification_text:
                    try:
                        all_text = []
                        for elem in notification.find_elements(By.CSS_SELECTOR, "*"):
                            text = elem.text.strip()
                            if text and len(text) > 3:
                                all_text.append(text)
                        if all_text:
                            notification_text = " | ".join(all_text[:5])
                            notification_data['combined_text'] = notification_text
                    except Exception:
                        pass
                
                # Method 4: Try to get text from specific notification content areas
                if not notification_text or len(notification_text) < 10:
                    try:
                        content_selectors = [
                            "span[class*='message']",
                            "div[class*='message']",
                            "span[class*='text']",
                            "div[class*='text']",
                            "span[class*='content']",
                            "div[class*='content']",
                            "span[class*='description']",
                            "div[class*='description']",
                            "span[class*='summary']",
                            "div[class*='summary']",
                            "p",
                            "span",
                            "div"
                        ]
                        
                        for selector in content_selectors:
                            try:
                                elements = notification.find_elements(By.CSS_SELECTOR, selector)
                                for elem in elements:
                                    text = elem.text.strip()
                                    if text and len(text) > 5 and ("mentioned" in text.lower() or "tagged" in text.lower()):
                                        notification_text = text
                                        logger.info(f"Found potential mention text: {text[:100]}...")
                                        break
                                if notification_text:
                                    break
                            except Exception:
                                continue
                    except Exception:
                        pass
                
                # Get notification URL if available
                notification_url = ""
                link_selectors = [
                    "a[href*='/feed/update/']",
                    "a[href*='/posts/']",
                    "a[href*='/notifications/']",
                    "a[class*='link']",
                    "a"
                ]
                
                for selector in link_selectors:
                    try:
                        link_elem = notification.find_element(By.CSS_SELECTOR, selector)
                        notification_url = link_elem.get_attribute("href")
                        if notification_url:
                            break
                    except Exception:
                        continue
                
                # Get timestamp if available
                timestamp = ""
                time_selectors = [
                    "span[class*='time']",
                    "div[class*='time']",
                    "span[class*='timestamp']",
                    "div[class*='timestamp']",
                    "time",
                    "span[class*='ago']",
                    "div[class*='ago']"
                ]
                
                for selector in time_selectors:
                    try:
                        elem = notification.find_element(By.CSS_SELECTOR, selector)
                        timestamp = elem.text.strip()
                        if timestamp:
                            break
                    except Exception:
                        continue
                
                # Get notification type/icon if available
                notification_type = ""
                icon_selectors = [
                    "img[alt]",
                    "svg[aria-label]",
                    "div[class*='icon']",
                    "span[class*='icon']"
                ]
                
                for selector in icon_selectors:
                    try:
                        elem = notification.find_element(By.CSS_SELECTOR, selector)
                        alt_text = elem.get_attribute("alt") or elem.get_attribute("aria-label") or ""
                        if alt_text:
                            notification_type = alt_text
                            break
                    except Exception:
                        continue
                
                # Compile notification data - only essential information
                notification_data = {
                    "message": notification_text,
                    "link": notification_url
                }
                
                extracted_notifications.append(notification_data)
                
                logger.info(f"Notification {i+1}: {notification_text[:100]}...")
                
            except Exception as e:
                logger.warning(f"Error processing notification {i+1}: {e}")
                continue
        
        logger.info(f"Successfully extracted {len(extracted_notifications)} notifications")
        return extracted_notifications
        
    except Exception as e:
        logger.error(f"Error getting notifications: {e}")
        return []

def save_notifications_to_file(notifications: List[Dict], filename: str = "linkedin_notifications_debug.json"):
    """Save notifications to a JSON file."""
    try:
        data = {
            "notifications": notifications
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ Saved {len(notifications)} notifications to: {filename}")
        return filename
        
    except Exception as e:
        logger.error(f"Error saving notifications: {e}")
        return None

def run_single_extraction():
    """Run a single notification extraction."""
    try:
        # Setup Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Run in background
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
            
            # Get notifications
            notifications = get_all_notifications(driver, max_notifications=10)
            
            if notifications:
                # Save to file
                filename = save_notifications_to_file(notifications)
                
                # Print summary
                print(f"\n📊 NOTIFICATION EXTRACTION COMPLETED!")
                print(f"{'='*50}")
                print(f"📋 SUMMARY:")
                print(f"   • Total notifications extracted: {len(notifications)}")
                print(f"   • File saved: {filename}")
                
                # Show notifications
                print(f"\n📝 NOTIFICATIONS:")
                for i, notification in enumerate(notifications, 1):
                    message = notification.get('message', 'No message')
                    link = notification.get('link', 'No link')
                    print(f"   {i}. Message: {message[:100]}...")
                    if link:
                        print(f"      Link: {link}")
                    print()
                
            else:
                print("❌ No notifications found")
                
        finally:
            driver.quit()
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

def run_realtime_monitoring():
    """Run real-time notification monitoring."""
    print("\n🚀 STARTING REAL-TIME MONITORING MODE")
    print("=" * 50)
    print("This will continuously monitor LinkedIn for new notifications.")
    print("Press Ctrl+C to stop monitoring.")
    print()
    
    try:
        # Setup Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Run in background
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
            driver.get("https://www.linkedin.com")
            time.sleep(2)
            
            # Load cookies and session
            with open("linkedin_state.json", 'r') as f:
                session_state = json.load(f)
            
            # Add cookies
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
                except Exception:
                    continue
            
            print("✅ Session loaded successfully")
            print("🔍 Starting continuous monitoring...")
            print()
            
            last_notification_count = 0
            check_count = 0
            
            while True:
                try:
                    check_count += 1
                    current_time = datetime.now().strftime("%H:%M:%S")
                    
                    print(f"[{current_time}] Check #{check_count}: Checking for new notifications...")
                    
                    # Get current notifications
                    notifications = get_all_notifications(driver, max_notifications=20)
                    current_count = len(notifications)
                    
                    if current_count > last_notification_count:
                        print(f"🎉 NEW NOTIFICATIONS DETECTED! ({current_count} total)")
                        
                        # Save to file with timestamp
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"linkedin_notifications_{timestamp}.json"
                        save_notifications_to_file(notifications, filename)
                        
                        # Show new notifications
                        print(f"📝 NEW NOTIFICATIONS:")
                        for i, notification in enumerate(notifications[last_notification_count:], last_notification_count + 1):
                            message = notification.get('message', 'No message')
                            link = notification.get('link', 'No link')
                            print(f"   {i}. Message: {message[:100]}...")
                            if link:
                                print(f"      Link: {link}")
                            print()
                        
                        last_notification_count = current_count
                        
                    elif current_count == last_notification_count:
                        print(f"📊 No new notifications ({current_count} total)")
                    else:
                        print(f"📉 Notification count decreased ({current_count} total)")
                        last_notification_count = current_count
                    
                    print(f"⏳ Waiting 30 seconds before next check...")
                    print("-" * 50)
                    
                    # Wait before next check
                    time.sleep(30)
                    
                except KeyboardInterrupt:
                    print("\n🛑 Monitoring stopped by user")
                    break
                except Exception as e:
                    print(f"⚠️  Error during monitoring: {e}")
                    print("🔄 Retrying in 30 seconds...")
                    time.sleep(30)
                    continue
                    
        finally:
            driver.quit()
            
    except Exception as e:
        print(f"❌ Error starting monitoring: {e}")
        return False
    
    return True

def main():
    """Main function to extract and save LinkedIn notifications."""
    print("🔍 LinkedIn Notification Extractor")
    print("=" * 40)
    print("This will get the latest 10 LinkedIn notifications and save them for analysis.")
    print("Choose mode:")
    print("1. Single extraction (default)")
    print("2. Real-time monitoring (continuous)")
    print()
    
    try:
        mode = input("Enter mode (1 or 2): ").strip()
        if mode == "2":
            return run_realtime_monitoring()
        else:
            return run_single_extraction()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    main()
