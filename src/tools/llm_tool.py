import time
import aisuite as ai
from src.config import Config
from src.logger import logger

def call_local_llm(system_prompt, user_prompt, model=Config.LLM_MODEL, max_retries=3, initial_delay=2):
    """
    Utility client wrapper for local Ollama models.
    """
    client = ai.Client()
    client.configure({"ollama": {"timeout": None}})
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    delay = initial_delay
    for attempt in range(1, max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=f"ollama:{model}", 
                messages=messages,
                temperature=0.2
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.warning(f"Ollama call failed (Attempt {attempt}/{max_retries}): {e}")
            if attempt == max_retries:
                raise e
            time.sleep(delay)
            delay *= 2
