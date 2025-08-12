# config.py - Configuration settings for LinkedIn Auto Responder
import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for LinkedIn Auto Responder."""
    
    # LinkedIn settings
    LINKEDIN_BASE_URL = "https://www.linkedin.com"
    LINKEDIN_LOGIN_URL = f"{LINKEDIN_BASE_URL}/login"
    LINKEDIN_NOTIFICATIONS_URL = f"{LINKEDIN_BASE_URL}/notifications"
    LINKEDIN_FEED_URL = f"{LINKEDIN_BASE_URL}/feed"
    
    # Session storage
    STORAGE_PATH = os.getenv("STORAGE_PATH", "linkedin_state.json")
    
    # AI/OpenRouter settings
    OPENROUTER_KEY = os.getenv("OPENROUTER_KEY")
    OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
    DEFAULT_AI_MODEL = "deepseek/deepseek-r1"
    DEFAULT_MAX_TOKENS = 400
    AI_TEMPERATURE = 0.7
    AI_TOP_P = 0.9
    
    # Browser settings
    BROWSER_HEADLESS = os.getenv("BROWSER_HEADLESS", "false").lower() == "true"
    BROWSER_TIMEOUT = 30000  # 30 seconds
    PAGE_LOAD_WAIT = 3  # seconds
    RATE_LIMIT_DELAY = 5  # seconds between replies
    
    # Mention processing
    MAX_NOTIFICATIONS_TO_CHECK = int(os.getenv("MAX_NOTIFICATIONS", "50"))
    MAX_REPLIES_PER_RUN = int(os.getenv("MAX_REPLIES", "10"))
    MAX_COMMENTS_TO_ANALYZE = 20
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = "linkedin_auto_responder.log"
    
    # Reply generation
    REPLY_MAX_LENGTH = 500  # characters
    REPLY_MIN_LENGTH = 20   # characters
    
    # Error handling
    MAX_RETRIES = 3
    RETRY_DELAY = 2  # seconds
    
    @classmethod
    def validate(cls) -> Dict[str, Any]:
        """
        Validate configuration and return any issues.
        
        Returns:
            Dict with validation results
        """
        issues = []
        warnings = []
        
        # Required settings
        if not cls.OPENROUTER_KEY:
            issues.append("OPENROUTER_KEY environment variable is required")
        
        if not os.path.exists(cls.STORAGE_PATH):
            issues.append(f"LinkedIn session file not found: {cls.STORAGE_PATH}")
        
        # Warnings
        if cls.BROWSER_HEADLESS:
            warnings.append("Browser is running in headless mode - you won't see the browser window")
        
        if cls.MAX_REPLIES_PER_RUN > 20:
            warnings.append("High reply limit detected - be mindful of LinkedIn's rate limits")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings
        }
    
    @classmethod
    def print_config(cls) -> None:
        """Print current configuration."""
        print("LinkedIn Auto Responder Configuration")
        print("=" * 40)
        print(f"Storage Path: {cls.STORAGE_PATH}")
        print(f"OpenRouter Key: {'✅ Set' if cls.OPENROUTER_KEY else '❌ Not Set'}")
        print(f"AI Model: {cls.DEFAULT_AI_MODEL}")
        print(f"Browser Headless: {cls.BROWSER_HEADLESS}")
        print(f"Max Replies: {cls.MAX_REPLIES_PER_RUN}")
        print(f"Rate Limit Delay: {cls.RATE_LIMIT_DELAY}s")
        print(f"Log Level: {cls.LOG_LEVEL}")
        print(f"Log File: {cls.LOG_FILE}")
        
        # Validation
        validation = cls.validate()
        if validation["issues"]:
            print("\n❌ Configuration Issues:")
            for issue in validation["issues"]:
                print(f"   - {issue}")
        
        if validation["warnings"]:
            print("\n⚠️  Configuration Warnings:")
            for warning in validation["warnings"]:
                print(f"   - {warning}")
        
        if validation["valid"]:
            print("\n✅ Configuration is valid!")

# Environment variable documentation
ENV_VARS = {
    "OPENROUTER_KEY": "Your OpenRouter API key for AI response generation",
    "STORAGE_PATH": "Path to LinkedIn session storage file (default: linkedin_state.json)",
    "BROWSER_HEADLESS": "Set to 'true' to run browser in background (default: false)",
    "MAX_NOTIFICATIONS": "Maximum notifications to check (default: 50)",
    "MAX_REPLIES": "Maximum replies to post per run (default: 10)",
    "LOG_LEVEL": "Logging level: DEBUG, INFO, WARNING, ERROR (default: INFO)"
}
