#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Main Orchestrator
Coordinates all components for automated LinkedIn responses
"""

import os
import sys
import time
import logging
import argparse
import json
from typing import List, Dict, Optional
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import our modules
from check_mentions import find_mentions, filter_relevant_mentions
from fetch_post_context import fetch_post_context
from deepseek_client import generate_linkedin_reply
from post_reply import reply_to_mention
from save_session import verify_session

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('linkedin_auto_responder.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration
STORAGE_PATH = os.getenv("STORAGE_PATH", "linkedin_state.json")
OPENROUTER_KEY = os.getenv("OPENROUTER_KEY")

class LinkedInAutoResponder:
    """Main orchestrator class for LinkedIn auto responses."""
    
    def __init__(self, dry_run: bool = False, max_replies: int = 10):
        self.dry_run = dry_run
        self.max_replies = max_replies
        self.replies_posted = 0
        self.errors = []
        self.driver = None
        self._validate_config()
    
    def _validate_config(self):
        """Validate required configuration."""
        if not OPENROUTER_KEY:
            raise ValueError("OPENROUTER_KEY environment variable is required")
        
        if not os.path.exists(STORAGE_PATH):
            raise ValueError(f"Session file not found: {STORAGE_PATH}. Please run save_session.py first.")
    
    def _setup_driver(self) -> webdriver.Chrome:
        """Setup and configure Selenium WebDriver."""
        chrome_options = Options()
        
        if os.getenv("BROWSER_HEADLESS", "false").lower() == "true":
            chrome_options.add_argument("--headless")
        
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Remove automation indicators
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # Load session state
        self._load_session_state(driver)
        
        return driver
    
    def _load_session_state(self, driver: webdriver.Chrome):
        """Load saved LinkedIn session state."""
        try:
            with open(STORAGE_PATH, 'r') as f:
                session_state = json.load(f)
            
            # Navigate to LinkedIn first
            driver.get("https://www.linkedin.com")
            
            # Add cookies
            def _safe_add_cookie(driver, cookie):
                # Selenium expects at minimum: name, value (and domain/path optional)
                allowed = {'name', 'value', 'path', 'domain', 'secure', 'httpOnly', 'expiry', 'sameSite'}
                c = {k: v for k, v in cookie.items() if k in allowed}
                # expiry must be int (if present)
                if 'expiry' in c:
                    try:
                        c['expiry'] = int(c['expiry'])
                    except Exception:
                        c.pop('expiry', None)
                # domain must not be None
                if 'domain' in c and c['domain'] is None:
                    c.pop('domain', None)
                try:
                    driver.add_cookie(c)
                except Exception as e:
                    logger.debug(f"Skipping cookie (could not add): {e}")

            for cookie in session_state.get("cookies", []):
                try:
                    driver.add_cookie(cookie)
                except Exception:
                    continue
            
            # Set local storage
            try:
                for key, value in session_state.get("localStorage", {}).items():
                    driver.execute_script(f"window.localStorage.setItem('{key}', '{value}');")
            except Exception:
                pass
            
            # Set session storage
            try:
                for key, value in session_state.get("sessionStorage", {}).items():
                    driver.execute_script(f"window.sessionStorage.setItem('{key}', '{value}');")
            except Exception:
                pass
            
            logger.info("Session state loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading session state: {e}")
            raise
    
    def run(self, keywords: List[str] = None) -> Dict:
        """Main execution method."""
        start_time = time.time()
        
        try:
            logger.info("Starting LinkedIn Auto Responder...")
            
            # Verify session
            if not verify_session(STORAGE_PATH):
                raise ValueError("LinkedIn session is invalid or expired. Please run save_session.py again.")
            
            # Setup driver
            self.driver = self._setup_driver()
            
            # Find mentions
            logger.info("Finding LinkedIn mentions...")
            mentions = find_mentions(self.driver)
            
            if not mentions:
                logger.info("No mentions found")
                return self._create_summary(start_time)
            
            # Filter relevant mentions
            if keywords:
                mentions = filter_relevant_mentions(mentions, keywords)
                logger.info(f"Filtered to {len(mentions)} relevant mentions")
            
            # Process mentions
            processed_mentions = self._process_mentions(mentions)
            
            return self._create_summary(start_time, processed_mentions)
            
        except Exception as e:
            logger.error(f"Error in main execution: {e}")
            self.errors.append(str(e))
            return self._create_summary(start_time)
        
        finally:
            if self.driver:
                try:
                    self.driver.quit()
                except Exception:
                    pass
    
    def _process_mentions(self, mentions: List[Dict]) -> List[Dict]:
        """Process mentions and generate responses."""
        processed = []
        
        for mention in mentions[:self.max_replies]:
            try:
                logger.info(f"Processing mention: {mention['text'][:100]}...")
                
                # Fetch post context
                context = self._fetch_context(mention['url'])
                if not context:
                    logger.warning(f"Could not fetch context for {mention['url']}")
                    continue
                
                # Generate AI reply
                reply_text = self._generate_reply(context)
                if not reply_text:
                    logger.warning(f"Could not generate reply for {mention['url']}")
                    continue
                
                # Post reply
                if not self.dry_run:
                    success = self._post_reply(mention['url'], reply_text)
                    if success:
                        self.replies_posted += 1
                        logger.info(f"Reply posted successfully to {mention['url']}")
                    else:
                        logger.error(f"Failed to post reply to {mention['url']}")
                        self.errors.append(f"Failed to post reply to {mention['url']}")
                else:
                    logger.info(f"[DRY RUN] Would post reply: {reply_text[:100]}...")
                    self.replies_posted += 1
                
                processed.append({
                    "url": mention['url'],
                    "text": mention['text'],
                    "reply": reply_text,
                    "success": not self.dry_run or True
                })
                
                # Rate limiting
                if not self.dry_run:
                    time.sleep(int(os.getenv("RATE_LIMIT_DELAY", "5")))
                
            except Exception as e:
                logger.error(f"Error processing mention {mention['url']}: {e}")
                self.errors.append(f"Error processing {mention['url']}: {e}")
                continue
        
        return processed
    
    def _fetch_context(self, url: str) -> Optional[Dict]:
        """Fetch post context using the current driver."""
        try:
            return fetch_post_context(self.driver, url)
        except Exception as e:
            logger.error(f"Error fetching context: {e}")
            return None
    
    def _generate_reply(self, context: Dict) -> Optional[str]:
        """Generate AI reply using the context."""
        try:
            return generate_linkedin_reply(context)
        except Exception as e:
            logger.error(f"Error generating reply: {e}")
            return None
    
    def _post_reply(self, url: str, reply_text: str) -> bool:
        """Post reply using the current driver."""
        try:
            return reply_to_mention(self.driver, url, reply_text)
        except Exception as e:
            logger.error(f"Error posting reply: {e}")
            return False
    
    def _create_summary(self, start_time: float, processed_mentions: List[Dict] = None) -> Dict:
        """Create execution summary."""
        duration = time.time() - start_time
        
        summary = {
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": round(duration, 2),
            "dry_run": self.dry_run,
            "replies_posted": self.replies_posted,
            "errors": self.errors,
            "processed_mentions": processed_mentions or []
        }
        
        return summary

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="LinkedIn Auto Responder")
    parser.add_argument("--dry-run", action="store_true", 
                       help="Simulate the process without posting actual replies")
    parser.add_argument("--keywords", nargs="+", 
                       help="Keywords to filter mentions (e.g., --keywords python ai automation)")
    parser.add_argument("--max-replies", type=int, default=10, 
                       help="Maximum number of replies to post per run")
    
    args = parser.parse_args()
    
    try:
        # Create and run the auto responder
        responder = LinkedInAutoResponder(
            dry_run=args.dry_run,
            max_replies=args.max_replies
        )
        
        results = responder.run(keywords=args.keywords)
        
        # Print summary
        print("\n" + "="*60)
        print("LINKEDIN AUTO RESPONDER - EXECUTION SUMMARY")
        print("="*60)
        print(f"Timestamp: {results['timestamp']}")
        print(f"Duration: {results['duration_seconds']} seconds")
        print(f"Mode: {'DRY RUN' if results['dry_run'] else 'LIVE'}")
        print(f"Replies Posted: {results['replies_posted']}")
        print(f"Errors: {len(results['errors'])}")
        
        if results['errors']:
            print("\nErrors encountered:")
            for error in results['errors']:
                print(f"  ❌ {error}")
        
        if results['processed_mentions']:
            print(f"\nProcessed {len(results['processed_mentions'])} mentions:")
            for mention in results['processed_mentions']:
                status = "✅" if mention['success'] else "❌"
                print(f"  {status} {mention['url']}")
                if mention['reply']:
                    print(f"     Reply: {mention['reply'][:100]}...")
        
        print("\n" + "="*60)
        
        if results['dry_run']:
            print("💡 This was a dry run. No actual replies were posted.")
            print("   Run without --dry-run to post actual replies.")
        
        return 0
        
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"\n❌ Fatal error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
