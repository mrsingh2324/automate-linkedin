# deepseek_client.py 
import requests
import os
import logging
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
OPENROUTER_KEY = os.getenv("OPENROUTER_KEY")
DEFAULT_MODEL = "deepseek/deepseek-r1"
DEFAULT_MAX_TOKENS = 400

def call_deepseek(system_prompt: str, user_prompt: str, model: str = DEFAULT_MODEL, max_tokens: int = DEFAULT_MAX_TOKENS) -> Optional[str]:
    """
    Call DeepSeek AI model via OpenRouter API to generate responses.
    
    Args:
        system_prompt: System instructions for the AI
        user_prompt: User input/prompt for the AI
        model: AI model to use (default: deepseek/deepseek-r1)
        max_tokens: Maximum tokens for response (default: 400)
        
    Returns:
        str: AI generated response, or None if failed
    """
    if not OPENROUTER_KEY:
        logger.error("OPENROUTER_KEY environment variable not set")
        return None
    
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": 0.7,
        "top_p": 0.9
    }
    
    try:
        logger.info(f"Calling DeepSeek AI with model: {model}")
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        if "choices" in result and len(result["choices"]) > 0:
            content = result["choices"][0]["message"]["content"].strip()
            if content:  # Check if content is not empty
                logger.info(f"AI response generated successfully ({len(content)} characters)")
                return content
            else:
                logger.error("API returned empty content")
                return None
        else:
            logger.error("Unexpected API response format")
            return None
            
    except requests.exceptions.RequestException as e:
        logger.error(f"API request failed: {e}")
        return None
    except KeyError as e:
        logger.error(f"Unexpected response format: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return None

def generate_linkedin_reply(post_context: dict, mention_type: str = "general") -> Optional[str]:
    """
    Generate a LinkedIn reply using AI based on post context.
    
    Args:
        post_context: Dictionary containing post text and comments
        mention_type: Type of mention (e.g., "general", "question", "congratulation")
        
    Returns:
        str: Generated reply text, or None if failed
    """
    system_prompt = """You are a professional LinkedIn user who writes thoughtful, engaging, and appropriate responses to posts and comments. 

Your responses should be:
- Professional and courteous
- Relevant to the post content
- Engaging but not overly promotional
- Appropriate for LinkedIn's professional context
- 2-3 sentences maximum
- Personal and authentic

Avoid:
- Generic responses
- Overly promotional language
- Controversial topics
- Too casual or informal language"""

    # Build context-aware user prompt
    post_text = post_context.get("post_text", "")
    comments = post_context.get("comments", [])
    
    user_prompt = f"""Post content: {post_text}

Recent comments:"""
    
    for comment in comments[:5]:  # Include up to 5 recent comments
        author = comment.get("author", "Unknown")
        text = comment.get("text", "")
        user_prompt += f"\n- {author}: {text}"
    
    user_prompt += f"\n\nGenerate a professional, engaging reply to this post. Make it relevant to the content and context provided."
    
    return call_deepseek(system_prompt, user_prompt)

def generate_custom_reply(prompt: str, context: str = "") -> Optional[str]:
    """
    Generate a custom reply based on specific prompt and context.
    
    Args:
        prompt: Specific instruction for the reply
        context: Additional context information
        
    Returns:
        str: Generated reply text, or None if failed
    """
    system_prompt = """You are a professional LinkedIn user who writes thoughtful and appropriate responses."""
    
    user_prompt = f"Context: {context}\n\nInstruction: {prompt}"
    
    return call_deepseek(system_prompt, user_prompt)
