#!/usr/bin/env python3
"""
LinkedIn Auto Responder - Message Extractor
Extracts all messages from LinkedIn chat/messaging system and saves them locally
"""

import json
import time
import logging
import os
from datetime import datetime
from typing import List, Dict, Optional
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

# Storage directories
MESSAGES_DIR = "linkedin_messages"
CHATS_DIR = os.path.join(MESSAGES_DIR, "chats")
METADATA_FILE = os.path.join(MESSAGES_DIR, "metadata.json")

def create_storage_directories():
    """Create necessary directories for storing messages."""
    try:
        os.makedirs(MESSAGES_DIR, exist_ok=True)
        os.makedirs(CHATS_DIR, exist_ok=True)
        print(f"✅ Created storage directories: {MESSAGES_DIR}")
        return True
    except Exception as e:
        print(f"❌ Error creating directories: {e}")
        return False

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

def navigate_to_messaging(driver: webdriver.Chrome) -> bool:
    """Navigate to LinkedIn messaging page."""
    try:
        print("🌐 Navigating to LinkedIn messaging...")
        
        # Try multiple messaging URLs
        messaging_urls = [
            "https://www.linkedin.com/messaging/",
            "https://www.linkedin.com/inbox/",
            "https://www.linkedin.com/checkpoint/rm/sign-in-another-account"
        ]
        
        for url in messaging_urls:
            try:
                driver.get(url)
                time.sleep(3)
                
                # Check if we're on messaging page
                messaging_indicators = [
                    "div[data-test-id='messaging']",
                    "div[class*='messaging']",
                    "div[class*='inbox']",
                    "div[data-test-id='inbox']",
                    "div[class*='conversation']",
                    "div[class*='chat']"
                ]
                
                for indicator in messaging_indicators:
                    try:
                        element = driver.find_element(By.CSS_SELECTOR, indicator)
                        if element.is_displayed():
                            print(f"✅ Successfully navigated to messaging using: {url}")
                            return True
                    except:
                        continue
                
            except Exception as e:
                print(f"⚠️  Failed to navigate to {url}: {e}")
                continue
        
        print("❌ Could not navigate to messaging page")
        return False
        
    except Exception as e:
        print(f"❌ Error navigating to messaging: {e}")
        return False

def get_chat_list(driver: webdriver.Chrome) -> List[Dict]:
    """Get list of all available chats/conversations."""
    try:
        print("📋 Getting chat list...")
        time.sleep(3)
        
        # Multiple selectors for chat list items
        chat_selectors = [
            "div[data-test-id='conversation-item']",
            "div[class*='conversation-item']",
            "div[class*='chat-item']",
            "li[class*='conversation']",
            "div[class*='message-item']",
            "div[class*='inbox-item']"
        ]
        
        chats = []
        for selector in chat_selectors:
            try:
                chats = driver.find_elements(By.CSS_SELECTOR, selector)
                if chats:
                    print(f"✅ Found {len(chats)} chats using: {selector}")
                    break
            except Exception:
                continue
        
        if not chats:
            print("❌ No chats found")
            return []
        
        chat_list = []
        for i, chat in enumerate(chats[:20]):  # Limit to first 20 chats
            try:
                # Get chat name/participant
                name_selectors = [
                    "span[class*='name']",
                    "div[class*='name']",
                    "span[class*='participant']",
                    "div[class*='participant']",
                    "span[class*='title']",
                    "div[class*='title']"
                ]
                
                chat_name = ""
                for selector in name_selectors:
                    try:
                        elem = chat.find_element(By.CSS_SELECTOR, selector)
                        chat_name = elem.text.strip()
                        if chat_name:
                            break
                    except:
                        continue
                
                if not chat_name:
                    chat_name = f"Chat {i+1}"
                
                # Get last message preview
                preview_selectors = [
                    "span[class*='preview']",
                    "div[class*='preview']",
                    "span[class*='snippet']",
                    "div[class*='snippet']",
                    "span[class*='message']",
                    "div[class*='message']"
                ]
                
                last_message = ""
                for selector in preview_selectors:
                    try:
                        elem = chat.find_element(By.CSS_SELECTOR, selector)
                        last_message = elem.text.strip()
                        if last_message:
                            break
                    except:
                        continue
                
                # Get chat URL if available
                chat_url = ""
                try:
                    link_elem = chat.find_element(By.CSS_SELECTOR, "a")
                    chat_url = link_elem.get_attribute("href")
                except:
                    pass
                
                # Get timestamp if available
                timestamp = ""
                time_selectors = [
                    "span[class*='time']",
                    "div[class*='time']",
                    "span[class*='timestamp']",
                    "div[class*='timestamp']"
                ]
                
                for selector in time_selectors:
                    try:
                        elem = chat.find_element(By.CSS_SELECTOR, selector)
                        timestamp = elem.text.strip()
                        if timestamp:
                            break
                    except:
                        continue
                
                chat_info = {
                    "index": i + 1,
                    "name": chat_name,
                    "last_message": last_message[:100],
                    "timestamp": timestamp,
                    "url": chat_url,
                    "element": chat
                }
                
                chat_list.append(chat_info)
                print(f"  📝 {i+1}: {chat_name} - {last_message[:50]}...")
                
            except Exception as e:
                print(f"  ❌ Error processing chat {i+1}: {e}")
                continue
        
        return chat_list
        
    except Exception as e:
        print(f"❌ Error getting chat list: {e}")
        return []

def extract_messages_from_chat(driver: webdriver.Chrome, chat_info: Dict) -> List[Dict]:
    """Extract all messages from a specific chat."""
    try:
        chat_name = chat_info['name']
        print(f"\n💬 Extracting messages from: {chat_name}")
        
        # Click on the chat to open it
        try:
            chat_info['element'].click()
            time.sleep(3)
        except Exception as e:
            print(f"⚠️  Could not click on chat: {e}")
            return []
        
        # Wait for messages to load
        print("⏳ Waiting for messages to load...")
        time.sleep(5)
        
        # Find message elements
        message_selectors = [
            "div[data-test-id='message']",
            "div[class*='message']",
            "div[class*='chat-message']",
            "div[class*='conversation-message']",
            "li[class*='message']",
            "div[class*='bubble']"
        ]
        
        messages = []
        for selector in message_selectors:
            try:
                messages = driver.find_elements(By.CSS_SELECTOR, selector)
                if messages:
                    print(f"✅ Found {len(messages)} messages using: {selector}")
                    break
            except Exception:
                continue
        
        if not messages:
            print("❌ No messages found in this chat")
            return []
        
        extracted_messages = []
        
        # Scroll to load more messages
        print("📜 Scrolling to load more messages...")
        for scroll_attempt in range(5):
            try:
                driver.execute_script("window.scrollTo(0, 0);")
                time.sleep(1)
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                # Check if we got more messages
                new_messages = driver.find_elements(By.CSS_SELECTOR, message_selectors[0])
                if len(new_messages) > len(messages):
                    messages = new_messages
                    print(f"📜 Loaded more messages: {len(messages)}")
                
            except Exception as e:
                print(f"⚠️  Scroll attempt {scroll_attempt + 1} failed: {e}")
                break
        
        print(f"📋 Processing {len(messages)} messages...")
        
        for i, message in enumerate(messages):
            try:
                # Get message text
                text_selectors = [
                    "span[class*='text']",
                    "div[class*='text']",
                    "span[class*='content']",
                    "div[class*='content']",
                    "span",
                    "div",
                    "p"
                ]
                
                message_text = ""
                for selector in text_selectors:
                    try:
                        elem = message.find_element(By.CSS_SELECTOR, selector)
                        text = elem.text.strip()
                        if text and len(text) > 2:
                            message_text = text
                            break
                    except:
                        continue
                
                if not message_text:
                    continue
                
                # Get sender information
                sender_selectors = [
                    "span[class*='sender']",
                    "div[class*='sender']",
                    "span[class*='author']",
                    "div[class*='author']",
                    "span[class*='name']",
                    "div[class*='name']"
                ]
                
                sender = "Unknown"
                for selector in sender_selectors:
                    try:
                        elem = message.find_element(By.CSS_SELECTOR, selector)
                        sender = elem.text.strip()
                        if sender:
                            break
                    except:
                        continue
                
                # Get timestamp
                timestamp = ""
                time_selectors = [
                    "span[class*='time']",
                    "div[class*='time']",
                    "span[class*='timestamp']",
                    "div[class*='timestamp']",
                    "time"
                ]
                
                for selector in time_selectors:
                    try:
                        elem = message.find_element(By.CSS_SELECTOR, selector)
                        timestamp = elem.text.strip()
                        if timestamp:
                            break
                    except:
                        continue
                
                # Determine if it's from you or someone else
                is_from_me = "you" in sender.lower() or "me" in sender.lower() or "your" in sender.lower()
                
                message_data = {
                    "index": i + 1,
                    "text": message_text,
                    "sender": sender,
                    "timestamp": timestamp,
                    "is_from_me": is_from_me,
                    "extraction_time": datetime.now().isoformat()
                }
                
                extracted_messages.append(message_data)
                
                if i < 5:  # Show first 5 messages for debugging
                    print(f"  📝 {i+1}: {sender} - {message_text[:50]}...")
                
            except Exception as e:
                print(f"  ❌ Error processing message {i+1}: {e}")
                continue
        
        print(f"✅ Extracted {len(extracted_messages)} messages from {chat_name}")
        return extracted_messages
        
    except Exception as e:
        print(f"❌ Error extracting messages from chat: {e}")
        return []

def save_chat_messages(chat_name: str, messages: List[Dict]):
    """Save chat messages to a JSON file."""
    try:
        # Clean filename
        safe_name = "".join(c for c in chat_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_name = safe_name.replace(' ', '_')
        
        filename = os.path.join(CHATS_DIR, f"{safe_name}_messages.json")
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(messages, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved {len(messages)} messages to: {filename}")
        return filename
        
    except Exception as e:
        print(f"❌ Error saving chat messages: {e}")
        return None

def save_metadata(all_chats: List[Dict], total_messages: int):
    """Save metadata about the extraction."""
    try:
        metadata = {
            "extraction_time": datetime.now().isoformat(),
            "total_chats": len(all_chats),
            "total_messages": total_messages,
            "chats": []
        }
        
        for chat in all_chats:
            chat_metadata = {
                "name": chat.get('name', 'Unknown'),
                "message_count": len(chat.get('messages', [])),
                "last_message": chat.get('last_message', ''),
                "timestamp": chat.get('timestamp', ''),
                "filename": chat.get('filename', '')
            }
            metadata["chats"].append(chat_metadata)
        
        with open(METADATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved metadata to: {METADATA_FILE}")
        return True
        
    except Exception as e:
        print(f"❌ Error saving metadata: {e}")
        return False

def main():
    """Main function to extract all LinkedIn messages."""
    print("💬 LinkedIn Message Extractor")
    print("=" * 40)
    print("This will extract all messages from your LinkedIn chats and save them locally.")
    print()
    
    # Create storage directories
    if not create_storage_directories():
        return False
    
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
            
            # Navigate to messaging
            if not navigate_to_messaging(driver):
                print("❌ Failed to navigate to messaging")
                return False
            
            # Get chat list
            chat_list = get_chat_list(driver)
            
            if not chat_list:
                print("❌ No chats found")
                return False
            
            print(f"\n📋 Found {len(chat_list)} chats to process")
            
            # Process each chat
            all_chats = []
            total_messages = 0
            
            for i, chat_info in enumerate(chat_list):
                print(f"\n{'='*50}")
                print(f"Processing chat {i+1}/{len(chat_list)}: {chat_info['name']}")
                print(f"{'='*50}")
                
                # Extract messages from this chat
                messages = extract_messages_from_chat(driver, chat_info)
                
                if messages:
                    # Save messages to file
                    filename = save_chat_messages(chat_info['name'], messages)
                    
                    # Update chat info
                    chat_info['messages'] = messages
                    chat_info['filename'] = filename
                    chat_info['message_count'] = len(messages)
                    
                    all_chats.append(chat_info)
                    total_messages += len(messages)
                    
                    print(f"✅ Chat {i+1} completed: {len(messages)} messages")
                else:
                    print(f"⚠️  Chat {i+1} completed: No messages extracted")
                
                # Small delay between chats
                time.sleep(2)
            
            # Save metadata
            save_metadata(all_chats, total_messages)
            
            # Final summary
            print(f"\n🎉 MESSAGE EXTRACTION COMPLETED!")
            print(f"{'='*50}")
            print(f"📊 SUMMARY:")
            print(f"   • Total chats processed: {len(all_chats)}")
            print(f"   • Total messages extracted: {total_messages}")
            print(f"   • Storage location: {MESSAGES_DIR}/")
            print(f"   • Metadata file: {METADATA_FILE}")
            print(f"   • Individual chat files: {CHATS_DIR}/")
            
            if all_chats:
                print(f"\n📁 EXTRACTED CHATS:")
                for chat in all_chats:
                    print(f"   • {chat['name']}: {chat['message_count']} messages")
            
        finally:
            driver.quit()
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()
