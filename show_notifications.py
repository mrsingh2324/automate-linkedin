#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Notification Viewer
Displays recent LinkedIn notifications in CLI for debugging and monitoring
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

def get_notifications(driver: webdriver.Chrome, max_notifications: int = 10) -> List[Dict]:
    """
    Get recent LinkedIn notifications.
    
    Args:
        driver: Selenium WebDriver instance
        max_notifications: Maximum number of notifications to fetch
        
    Returns:
        List of notification dictionaries
    """
    try:
        print("🌐 Navigating to LinkedIn notifications...")
        driver.get("https://www.linkedin.com/notifications/")
        
        # Wait longer for notifications to load completely
        print("⏳ Waiting for notifications to load...")
        time.sleep(5)
        
        # Try to wait for notifications to appear
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.notification-item, li.notification-item, div[class*='notification']"))
            )
            print("✅ Notifications loaded")
        except Exception:
            print("⚠️  Notifications may not have loaded completely, but continuing...")
        
        # Additional wait to ensure content is fully loaded
        time.sleep(3)
        
        # Find notification elements with multiple selectors
        notification_selectors = [
            "div.notification-item",
            "li.notification-item",
            "div[data-test-id='notification-item']",
            "div[class*='notification']",
            "li[class*='notification']",
            "div[data-test-id*='notification']"
        ]
        
        notifications = []
        for selector in notification_selectors:
            try:
                notifications = driver.find_elements(By.CSS_SELECTOR, selector)
                if notifications:
                    print(f"✅ Found {len(notifications)} notifications using selector: {selector}")
                    break
            except Exception:
                continue
        
        if not notifications:
            print("❌ No notifications found with any selector")
            return []
        
        print(f"\n📋 Processing {min(len(notifications), max_notifications)} notifications...")
        
        processed_notifications = []
        
        for i, notification in enumerate(notifications[:max_notifications]):
            try:
                print(f"\n--- Notification {i+1} ---")
                
                # Get notification text with multiple selectors
                text_selectors = [
                    "span.notification-item__message",
                    "div.notification-item__message",
                    "span[class*='message']",
                    "div[class*='message']",
                    "span[class*='text']",
                    "div[class*='text']",
                    "span[class*='content']",
                    "div[class*='content']",
                    "span",
                    "div"
                ]
                
                notification_text = ""
                text_element = None
                
                for selector in text_selectors:
                    try:
                        elements = notification.find_elements(By.CSS_SELECTOR, selector)
                        for elem in elements:
                            text = elem.text.strip()
                            if text and len(text) > 5:  # Only use elements with meaningful text
                                notification_text = text
                                text_element = elem
                                break
                        if notification_text:
                            break
                    except Exception:
                        continue
                
                if notification_text:
                    print(f"📝 Text: {notification_text[:200]}{'...' if len(notification_text) > 200 else ''}")
                else:
                    print("📝 Text: [No text found]")
                
                # Get notification time/date
                time_selectors = [
                    "span[class*='time']",
                    "div[class*='time']",
                    "span[class*='date']",
                    "div[class*='date']",
                    "span[class*='timestamp']",
                    "div[class*='timestamp']",
                    "time"
                ]
                
                notification_time = ""
                for selector in time_selectors:
                    try:
                        time_elem = notification.find_element(By.CSS_SELECTOR, selector)
                        notification_time = time_elem.text.strip()
                        if notification_time:
                            break
                    except Exception:
                        continue
                
                if notification_time:
                    print(f"⏰ Time: {notification_time}")
                else:
                    print("⏰ Time: [No time found]")
                
                # Get notification link/URL
                link_selectors = [
                    "a.notification-item__link",
                    "a[href*='/feed/update/']",
                    "a[href*='/posts/']",
                    "a[href*='/activity/']",
                    "a[class*='link']",
                    "a"
                ]
                
                notification_url = ""
                for selector in link_selectors:
                    try:
                        link_elem = notification.find_element(By.CSS_SELECTOR, selector)
                        notification_url = link_elem.get_attribute("href")
                        if notification_url:
                            break
                    except Exception:
                        continue
                
                if notification_url:
                    print(f"🔗 URL: {notification_url}")
                else:
                    print("🔗 URL: [No URL found]")
                
                # Check if it might be a mention
                mention_indicators = [
                    "mentioned you", "tagged you", "replied to your", "commented on your",
                    "reacted to your", "shared your", "commented", "tagged", "mentioned",
                    "replied", "responded", "said", "wrote", "posted", "commented on",
                    "replied to", "responded to"
                ]
                
                is_potential_mention = any(indicator.lower() in notification_text.lower() for indicator in mention_indicators)
                
                if is_potential_mention:
                    print("🎯 POTENTIAL MENTION DETECTED!")
                else:
                    print("ℹ️  Not a mention")
                
                # Get notification type/icon if available
                icon_selectors = [
                    "div[class*='icon']",
                    "span[class*='icon']",
                    "i[class*='icon']",
                    "svg",
                    "img"
                ]
                
                notification_type = ""
                for selector in icon_selectors:
                    try:
                        icon_elem = notification.find_element(By.CSS_SELECTOR, selector)
                        if icon_elem.get_attribute("class"):
                            notification_type = icon_elem.get_attribute("class")
                            break
                        elif icon_elem.get_attribute("alt"):
                            notification_type = icon_elem.get_attribute("alt")
                            break
                    except Exception:
                        continue
                
                if notification_type:
                    print(f"🎨 Type: {notification_type[:100]}")
                
                # Store notification data
                notification_data = {
                    "index": i + 1,
                    "text": notification_text,
                    "time": notification_time,
                    "url": notification_url,
                    "type": notification_type,
                    "is_potential_mention": is_potential_mention
                }
                
                processed_notifications.append(notification_data)
                
            except Exception as e:
                print(f"❌ Error processing notification {i+1}: {e}")
                continue
        
        return processed_notifications
        
    except Exception as e:
        logger.error(f"Error getting notifications: {e}")
        print(f"❌ Error: {e}")
        return []

def save_notifications_to_file(notifications: List[Dict], filename: str = "linkedin_notifications.json"):
    """Save notifications to a JSON file for further analysis."""
    try:
        with open(filename, 'w') as f:
            json.dump(notifications, f, indent=2)
        print(f"\n💾 Notifications saved to: {filename}")
        return True
    except Exception as e:
        print(f"❌ Error saving notifications: {e}")
        return False

def main():
    """Main function to display LinkedIn notifications."""
    print("🔍 LinkedIn Notification Viewer")
    print("=" * 40)
    print("This will show you recent LinkedIn notifications to help debug mention detection.")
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
            load_session_state(driver)
            
            # Get notifications
            notifications = get_notifications(driver, max_notifications=10)
            
            if notifications:
                print(f"\n🎉 Successfully processed {len(notifications)} notifications!")
                
                # Summary
                potential_mentions = [n for n in notifications if n['is_potential_mention']]
                print(f"\n📊 Summary:")
                print(f"   • Total notifications: {len(notifications)}")
                print(f"   • Potential mentions: {len(potential_mentions)}")
                print(f"   • Regular notifications: {len(notifications) - len(potential_mentions)}")
                
                # Save to file for analysis
                save_notifications_to_file(notifications)
                
            else:
                print("❌ No notifications found or processed")
                
        finally:
            driver.quit()
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()
