#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Fetch Post Context Module
Extracts post text and comments from LinkedIn posts
"""

import time
import logging
from typing import Dict, List, Optional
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

def fetch_post_context(driver: webdriver.Chrome, post_url: str) -> Optional[Dict]:
    """
    Fetch context from a LinkedIn post including text and comments.
    
    Args:
        driver: Selenium WebDriver instance
        post_url: URL of the LinkedIn post
        
    Returns:
        Dict containing post context or None if failed
    """
    try:
        logger.info(f"Fetching context from: {post_url}")
        driver.get(post_url)
        
        # Wait for page to load
        time.sleep(3)
        
        # Extract post text
        post_text = ""
        post_selectors = [
            "div.feed-shared-update-v2__description-wrapper",
            "div.feed-shared-text",
            "div.feed-shared-update-v2__description",
            "div[data-test-id='post-text']",
            "div[class*='post-text']"
        ]
        
        for selector in post_selectors:
            try:
                element = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                post_text = element.text.strip()
                if post_text:
                    break
            except Exception:
                continue
        
        # Extract comments
        comments = []
        comment_selectors = [
            "div.comments-comment-item",
            "div.comment-item",
            "div[data-test-id='comment']",
            "div[class*='comment']"
        ]
        
        for selector in comment_selectors:
            try:
                comment_elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if comment_elements:
                    break
            except Exception:
                continue
        
        for comment_element in comment_elements[:10]:  # Limit to first 10 comments
            try:
                # Extract author
                author = ""
                author_selectors = [
                    "span.comments-post-meta__name-text",
                    "a.comments-post-meta__name-text",
                    "span[class*='author']",
                    "a[class*='author']"
                ]
                
                for author_selector in author_selectors:
                    try:
                        author_elem = comment_element.find_element(By.CSS_SELECTOR, author_selector)
                        author = author_elem.text.strip()
                        if author:
                            break
                    except Exception:
                        continue
                
                # Extract comment text
                comment_text = ""
                text_selectors = [
                    "div.comments-comment-item__main-content",
                    "div.comment-text",
                    "div[class*='comment-text']",
                    "span[class*='comment-text']"
                ]
                
                for text_selector in text_selectors:
                    try:
                        text_elem = comment_element.find_element(By.CSS_SELECTOR, text_selector)
                        comment_text = text_elem.text.strip()
                        if comment_text:
                            break
                    except Exception:
                        continue
                
                if author and comment_text:
                    comments.append({
                        "author": author,
                        "text": comment_text,
                        "timestamp": time.time()
                    })
                    
            except Exception as e:
                logger.warning(f"Failed to extract comment: {e}")
                continue
        
        # Extract post author
        post_author = ""
        author_selectors = [
            "span.feed-shared-actor__name",
            "a.feed-shared-actor__name",
            "span[data-test-id='post-author']",
            "a[class*='author']"
        ]
        
        for selector in author_selectors:
            try:
                author_elem = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                post_author = author_elem.text.strip()
                if post_author:
                    break
            except Exception:
                continue
        
        context = {
            "post_url": post_url,
            "post_text": post_text,
            "post_author": post_author,
            "comments": comments,
            "comment_count": len(comments),
            "timestamp": time.time()
        }
        
        logger.info(f"Successfully extracted context: {len(comments)} comments found")
        return context
        
    except Exception as e:
        logger.error(f"Error fetching post context: {e}")
        return None

if __name__ == "__main__":
    # Test the module
    print("Testing fetch_post_context module...")
    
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
        
        print(f"Testing with URL: {test_url}")
        
        # Note: This will fail since it's a dummy URL, but it tests the module structure
        context = fetch_post_context(driver, test_url)
        if context:
            print("Test successful!")
            print(f"Post text: {context['post_text'][:100]}...")
            print(f"Comments found: {context['comment_count']}")
        else:
            print("Test failed - no context returned")
        
    except Exception as e:
        print(f"Test failed: {e}")
    finally:
        try:
            driver.quit()
        except:
            pass
