import re
import os
import time
from src.logger import logger

def slugify(text):
    """Converts a prompt string into a clean, safe filename."""
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_-]+', '-', text)
    return text

def get_versioned_filename(base_filename):
    """
    Checks if a file exists and returns a versioned filename (e.g., name-v1.html).
    """
    if not os.path.exists(base_filename):
        return base_filename
    
    name, ext = os.path.splitext(base_filename)
    counter = 1
    while True:
        versioned_name = f"{name}-v{counter}{ext}"
        if not os.path.exists(versioned_name):
            return versioned_name
        counter += 1

def extract_html(text):
    """Extracts HTML content from markdown code blocks."""
    if "```html" in text:
        return text.split("```html")[1].split("```")[0].strip()
    if "```" in text:
        return text.split("```")[1].split("```")[0].strip()
    return text.strip()

def call_gemini_with_retry(func, model_list, *args, max_retries=3, initial_delay=2, **kwargs):
    """
    Universal wrapper to handle Gemini '429/503 Unavailable' errors with 
    exponential backoff and automatic model failover.
    """
    for model in model_list:
        delay = initial_delay
        for attempt in range(1, max_retries + 1):
            try:
                # Update kwargs with the current model
                current_kwargs = kwargs.copy()
                current_kwargs['model'] = model
                return func(*args, **current_kwargs)
            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg or "503" in error_msg or "UNAVAILABLE" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                    logger.warning(f"Gemini model {model} failed (Attempt {attempt}/{max_retries}). Retrying in {delay}s...")
                    if attempt == max_retries:
                        break # Move to next model
                    time.sleep(delay)
                    delay *= 2
                else:
                    raise e
    raise Exception("All Gemini models failed due to quota/availability.")
