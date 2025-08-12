#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Check Mentions Module
Finds LinkedIn mentions and notifications
"""

import json
import time
import logging
import re
from typing import List, Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def find_mentions(driver: webdriver.Chrome, max_notifications: int = 50) -> List[Dict]:
    """
    Find LinkedIn mentions and notifications.
    
    Args:
        driver: Selenium WebDriver instance
        max_notifications: Maximum number of notifications to check
        
    Returns:
        List of mention dictionaries
    """
    try:
        logger.info("Navigating to LinkedIn notifications...")
        driver.get("https://www.linkedin.com/notifications/")
        time.sleep(3)
        
        # Wait for notifications to load
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.notification-item, li.notification-item"))
            )
        except Exception:
            logger.warning("Notifications may not have loaded completely")
        
        # Find notification elements - expanded selectors for better coverage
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
                notifications = driver.find_elements(By.CSS_SELECTOR, selector)
                if notifications:
                    break
            except Exception:
                continue
        
        if not notifications:
            logger.warning("No notifications found")
            return []
        
        # IMPORTANT: Click on the "Mentions" tab to get mentions specifically
        logger.info("Looking for Mentions tab...")
        mentions_tab_selectors = [
            "button[aria-label*='Mentions']",
            "button[data-test-id*='mentions']",
            "button[class*='mentions']",
            "a[href*='mentions']",
            "div[class*='mentions']",
            "button",
            "a",
            "div[role='button']"
        ]
        
        mentions_tab_clicked = False
        for selector in mentions_tab_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    try:
                        if "mentions" in element.text.lower() or "mentions" in element.get_attribute("aria-label", "").lower():
                            logger.info("Found Mentions tab, clicking it...")
                            element.click()
                            time.sleep(3)
                            mentions_tab_clicked = True
                            break
                    except Exception:
                        continue
                if mentions_tab_clicked:
                    break
            except Exception:
                continue
        
        if mentions_tab_clicked:
            logger.info("✅ Successfully navigated to Mentions tab")
            # Refresh notifications after clicking Mentions tab
            time.sleep(2)
            notifications = []
            for selector in notification_selectors:
                try:
                    notifications = driver.find_elements(By.CSS_SELECTOR, selector)
                    if notifications:
                        break
                except Exception:
                    continue
            logger.info(f"Found {len(notifications)} notifications in Mentions tab")
        else:
            logger.info("⚠️  Could not find Mentions tab, checking All notifications")
        
        logger.info(f"Found {len(notifications)} notifications, checking for mentions...")
        
        mentions = []
        mention_indicators = [
            "mentioned you",
            "tagged you",
            "replied to your",
            "commented on your",
            "reacted to your",
            "shared your",
            "commented",
            "tagged",
            "mentioned",
            "replied",
            "responded",
            "said",
            "wrote",
            "posted",
            "commented on",
            "replied to",
            "responded to",
            "tagged you",
            "mentioned you",
            "replied to you",
            "commented to you",
            "said to you",
            "wrote to you",
            "posted to you",
            "replied to you",
            "responded to you",
            "tagged you",
            "mentioned you",
            "replied to you",
            "commented to you",
            "said to you",
            "wrote to you",
            "posted to you",
            "mentioned you in a comment",
            "tagged you in a comment",
            "mentioned you in a post",
            "tagged you in a post",
            "replied to your comment",
            "replied to your post",
            "commented on your post",
            "commented on your comment"
        ]
        
        for i, notification in enumerate(notifications[:max_notifications]):
            try:
                # Get notification text - try multiple approaches
                notification_text = ""
                
                # Method 1: Try to get text from the notification element itself
                try:
                    notification_text = notification.text.strip()
                    if notification_text:
                        logger.info(f"Raw notification text: {notification_text[:200]}")
                        # Clean up the text - remove extra whitespace and newlines
                        notification_text = ' '.join(notification_text.split())
                except Exception:
                    pass
                
                # Method 2: Try specific selectors if raw text didn't work
                if not notification_text:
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
                    
                    for selector in text_selectors:
                        try:
                            elem = notification.find_element(By.CSS_SELECTOR, selector)
                            text = elem.text.strip()
                            if text and len(text) > 5:  # Only use meaningful text
                                notification_text = text
                                break
                        except Exception:
                            continue
                
                # Method 3: Try to get text from any child elements
                if not notification_text:
                    try:
                        all_text = []
                        for elem in notification.find_elements(By.CSS_SELECTOR, "*"):
                            text = elem.text.strip()
                            if text and len(text) > 3:
                                all_text.append(text)
                        if all_text:
                            notification_text = " | ".join(all_text[:5])  # Combine first 5 text elements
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
                
                # Debug: Print notification text to see what's being captured
                logger.info(f"Notification {i}: '{notification_text[:100]}...'")
                
                # Check if it's a mention - multiple detection methods
                is_mention = False
                
                # Method 1: Check against mention indicators
                if any(indicator.lower() in notification_text.lower() for indicator in mention_indicators):
                    is_mention = True
                    logger.info(f"✅ Mention detected via indicators: {notification_text[:100]}...")
                
                # Method 2: Check for specific mention patterns from your screenshot
                mention_patterns = [
                    "mentioned you in a comment",
                    "tagged you in a comment", 
                    "mentioned you in a post",
                    "tagged you in a post",
                    "replied to your comment",
                    "replied to your post"
                ]
                
                if any(pattern in notification_text.lower() for pattern in mention_patterns):
                    is_mention = True
                    logger.info(f"✅ Mention detected via patterns: {notification_text[:100]}...")
                
                # Method 3: Check for "mentioned you" anywhere in the text
                if "mentioned you" in notification_text.lower() or "tagged you" in notification_text.lower():
                    is_mention = True
                    logger.info(f"✅ Mention detected via direct text: {notification_text[:100]}...")
                
                # Method 4: Check for the specific pattern from your screenshot: "Sparsh Sharma mentioned you in a comment"
                if "mentioned you in a comment" in notification_text.lower() or "tagged you in a comment" in notification_text.lower():
                    is_mention = True
                    logger.info(f"✅ Mention detected via comment pattern: {notification_text[:100]}...")
                
                # Method 5: Check for name + mentioned pattern (like "Sparsh Sharma mentioned you")
                name_mention_pattern = r'(\w+\s+\w+)\s+(?:mentioned|tagged)\s+you'
                if re.search(name_mention_pattern, notification_text, re.IGNORECASE):
                    is_mention = True
                    logger.info(f"✅ Mention detected via name pattern: {notification_text[:100]}...")
                
                # Method 4: Check if the notification contains both a name and "mentioned you"
                mention_regex = r'(\w+)\s+(?:mentioned|tagged)\s+you'
                if re.search(mention_regex, notification_text, re.IGNORECASE):
                    is_mention = True
                    logger.info(f"✅ Mention detected via regex: {notification_text[:100]}...")
                
                if is_mention:
                    logger.info(f"✅ Found mention in notification {i}: {notification_text[:100]}...")
                    # Find the link to the post
                    link_selectors = [
                        "a.notification-item__link",
                        "a[href*='/feed/update/']",
                        "a[href*='/posts/']",
                        "a[class*='link']"
                    ]
                    
                    post_url = ""
                    for selector in link_selectors:
                        try:
                            link_elem = notification.find_element(By.CSS_SELECTOR, selector)
                            post_url = link_elem.get_attribute("href")
                            if post_url and ("/feed/update/" in post_url or "/posts/" in post_url):
                                break
                        except Exception:
                            continue
                    
                    if post_url:
                        mention_data = {
                            "type": "mention",
                            "text": notification_text,
                            "url": post_url,
                            "timestamp": time.time(),
                            "notification_index": i
                        }
                        mentions.append(mention_data)
                        logger.info(f"Found mention: {notification_text[:100]}...")
                else:
                    logger.info(f"❌ Not a mention: {notification_text[:100]}...")
                
            except Exception as e:
                logger.warning(f"Error processing notification {i}: {e}")
                continue
        
        logger.info(f"Found {len(mentions)} mentions out of {len(notifications)} notifications")
        
        # If no mentions found in notifications, try checking the main feed
        if not mentions:
            logger.info("No mentions found in notifications, checking main feed...")
            try:
                driver.get("https://www.linkedin.com/feed/")
                time.sleep(5)
                
                # Look for mentions in the main feed
                feed_selectors = [
                    "div[class*='feed-shared-update-v2']",
                    "div[class*='feed-shared-text']",
                    "div[class*='feed-shared-update']",
                    "div[class*='feed-shared']",
                    "div[class*='feed']",
                    "article",
                    "div"
                ]
                
                feed_elements = []
                for selector in feed_selectors:
                    try:
                        elements = driver.find_elements(By.CSS_SELECTOR, selector)
                        if elements:
                            feed_elements = elements[:10]  # Check first 10 feed items
                            break
                    except Exception:
                        continue
                
                for i, element in enumerate(feed_elements):
                    try:
                        element_text = element.text.strip()
                        if element_text and ("mentioned you" in element_text.lower() or "tagged you" in element_text.lower()):
                            logger.info(f"✅ Found mention in feed element {i}: {element_text[:100]}...")
                            mention_data = {
                                "type": "mention",
                                "text": element_text,
                                "url": driver.current_url,
                                "timestamp": time.time(),
                                "source": "feed"
                            }
                            mentions.append(mention_data)
                    except Exception:
                        continue
                
                logger.info(f"Found {len(mentions)} mentions in main feed")
                
            except Exception as e:
                logger.warning(f"Error checking main feed: {e}")
        
        return mentions
        
    except Exception as e:
        logger.error(f"Error finding mentions: {e}")
        return []

def filter_relevant_mentions(mentions: List[Dict], keywords: List[str] = None) -> List[Dict]:
    """
    Filter mentions based on keywords.
    
    Args:
        mentions: List of mention dictionaries
        keywords: List of keywords to filter by
        
    Returns:
        Filtered list of mentions
    """
    if not keywords:
        return mentions
    
    filtered = []
    for mention in mentions:
        mention_text = mention.get("text", "").lower()
        if any(keyword.lower() in mention_text for keyword in keywords):
            filtered.append(mention)
    
    logger.info(f"Filtered {len(filtered)} relevant mentions from {len(mentions)} total mentions")
    return filtered

def save_mentions_to_file(mentions: List[Dict], filename: str = "mentions.json") -> bool:
    """
    Save mentions to a JSON file.
    
    Args:
        mentions: List of mention dictionaries
        filename: Name of the file to save to
        
    Returns:
        bool: True if saved successfully, False otherwise
    """
    try:
        with open(filename, 'w') as f:
            json.dump(mentions, f, indent=2)
        logger.info(f"Saved {len(mentions)} mentions to {filename}")
        return True
    except Exception as e:
        logger.error(f"Error saving mentions to file: {e}")
        return False

if __name__ == "__main__":
    # Test the module
    print("Testing check_mentions module...")
    
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run in background
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    try:
        # Initialize driver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        print("Searching for LinkedIn mentions...")
        
        # Note: This will fail without proper LinkedIn login, but it tests the module structure
        mentions = find_mentions(driver, max_notifications=10)
        
        if mentions:
            print(f"Found {len(mentions)} mentions:")
            for mention in mentions:
                print(f"- {mention['text'][:100]}...")
                print(f"  URL: {mention['url']}")
            
            # Save to file
            save_mentions_to_file(mentions, "test_mentions.json")
        else:
            print("No mentions found (this is expected without proper LinkedIn login)")
        
    except Exception as e:
        print(f"Test failed: {e}")
    finally:
        try:
            driver.quit()
        except Exception:
            pass
 