import requests
import base64
from src.config import Config
from src.logger import logger

def call_local_vision(image_url, user_intent, prompt="Describe the design aesthetic, layout, and color palette."):
    """
    Analyzes an image using Moondream via Ollama.
    """
    logger.info(f"Analyzing design inspiration: {image_url[:50]}...")
    try:
        # Download image
        response = requests.get(image_url)
        response.raise_for_status()
        img_base64 = base64.b64encode(response.content).decode('utf-8')

        # Direct Ollama API call
        ollama_url = "http://localhost:11434/api/generate"
        contextual_prompt = (
            f"I am building a landing page for: '{user_intent}'.\n"
            f"Analyze this image and {prompt} that would be relevant to this product."
        )
        
        payload = {
            "model": Config.VISION_MODEL,
            "prompt": contextual_prompt,
            "stream": False,
            "images": [img_base64]
        }
        
        vision_response = requests.post(ollama_url, json=payload)
        vision_response.raise_for_status()
        return vision_response.json().get("response", "")
    except Exception as e:
        logger.error(f"Local vision analysis failed: {e}")
        return ""
