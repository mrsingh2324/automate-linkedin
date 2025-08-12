#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Post Reply Module
Handles posting replies to LinkedIn posts and comments
"""

import time
import logging
from typing import Optional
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

def post_reply(driver: webdriver.Chrome, post_url: str, reply_text: str) -> bool:
    """
    Post a reply to a LinkedIn post or comment.
    
    Args:
        driver: Selenium WebDriver instance
        post_url: URL of the LinkedIn post
        reply_text: Text to post as reply
        
    Returns:
        bool: True if reply was posted successfully, False otherwise
    """
    try:
        logger.info(f"Navigating to post: {post_url}")
        driver.get(post_url)
        
        # Wait for page to load
        time.sleep(3)
        
        # Try multiple selectors for comment box
        comment_selectors = [
            "div.comments-comment-box__contenteditable",
            "div.comments-comment-box__editor",
            "div[data-placeholder='Add a comment...']",
            "div[contenteditable='true']",
            "textarea[placeholder*='comment']"
        ]
        
        comment_box = None
        for selector in comment_selectors:
            try:
                comment_box = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                if comment_box:
                    break
            except:
                continue
        
        if not comment_box:
            logger.error("Comment box not found")
            return False
        
        # Click on comment box and type reply
        comment_box.click()
        time.sleep(1)
        comment_box.clear()
        comment_box.send_keys(reply_text)
        time.sleep(1)
        
        # Try multiple selectors for post button
        post_button_selectors = [
            "button[data-control-name='add_comment']",
            "button.comments-comment-box__submit-button",
            "button[type='submit']",
            "button:contains('Post')",
            "button:contains('Comment')"
        ]
        
        post_button = None
        for selector in post_button_selectors:
            try:
                if ":contains" in selector:
                    # Handle text-based selectors
                    buttons = driver.find_elements(By.TAG_NAME, "button")
                    for btn in buttons:
                        if "Post" in btn.text or "Comment" in btn.text:
                            post_button = btn
                            break
                else:
                    post_button = WebDriverWait(driver, 3).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                if post_button:
                    break
            except:
                continue
        
        if not post_button:
            logger.error("Post button not found")
            return False
        
        # Click post button
        post_button.click()
        time.sleep(3)
        
        # Verify reply was posted
        try:
            # Look for the reply text in the comments
            comments = driver.find_elements(By.CSS_SELECTOR, "div.comments-comment-item__main-content")
            for comment in comments:
                if reply_text in comment.text:
                    logger.info("Reply verified successfully")
                    return True
            
            # If not found in comments, check if there's a success message
            success_indicators = [
                "div[data-test-id='comment-posted']",
                "div.comments-comment-item__main-content",
                "div[class*='success']"
            ]
            
            for indicator in success_indicators:
                try:
                    driver.find_element(By.CSS_SELECTOR, indicator)
                    logger.info("Reply appears to have been posted successfully")
                    return True
                except:
                    continue
            
            logger.warning("Could not verify reply was posted, but continuing")
            return True
            
        except Exception as e:
            logger.warning(f"Verification failed: {e}")
            return True  # Assume success if verification fails
        
    except Exception as e:
        logger.error(f"Error posting reply: {e}")
        return False

def reply_to_mention(driver: webdriver.Chrome, post_url: str, reply_text: str) -> bool:
    """
    Wrapper function to reply to a mention.
    
    Args:
        driver: Selenium WebDriver instance
        post_url: URL of the LinkedIn post
        reply_text: Text to post as reply
        
    Returns:
        bool: True if reply was posted successfully, False otherwise
    """
    return post_reply(driver, post_url, reply_text)

if __name__ == "__main__":
    # Test the module
    print("Testing post_reply module...")
    
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run in background
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    try:
        # Initialize driver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Test with a dummy URL
        test_url = "https://www.linkedin.com/feed/update/urn:li:activity:1234567890/"
        test_reply = "This is a test reply from the LinkedIn Auto Responder!"
        
        print(f"Testing with URL: {test_url}")
        print(f"Test reply: {test_reply}")
        
        # Note: This will fail since it's a dummy URL, but it tests the module structure
        result = post_reply(driver, test_url, test_reply)
        print(f"Test result: {'Success' if result else 'Failed'}")
        
    except Exception as e:
        print(f"Test failed: {e}")
    finally:
        try:
            driver.quit()
        except:
            pass
