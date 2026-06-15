from google import genai
from google.genai import types
from src.config import Config
from src.logger import logger
from src.tools.llm_tool import call_local_llm
from src.utils import call_gemini_with_retry

# Define model chain for failover
MODEL_CHAIN = [Config.GENERATOR_MODEL, "gemini-1.5-flash"]

def generate_assets_and_html(user_intent, page_plan, image_urls):
    """
    Handles Step 4 (Mockup) and Step 5 (HTML Generation).
    """
    if not Config.GEMINI_API_KEY:
        logger.warning("GEMINI_API_KEY not found. Falling back to local text generation.")
        return _generate_fallback_text(user_intent, page_plan, image_urls)

    client = genai.Client(api_key=Config.GEMINI_API_KEY)
    
    # Step 4: Mockup Image
    mockup_path = _generate_mockup(client, user_intent, page_plan)
    
    # Step 5: HTML Generation
    if mockup_path:
        return _generate_from_mockup(client, mockup_path, user_intent, page_plan, image_urls)
    else:
        return _generate_from_text(client, user_intent, page_plan, image_urls)

def _generate_mockup(client, user_intent, page_plan):
    logger.info("Generating visual UI/UX layout image (Imagen)...")
    try:
        compressed_plan = call_local_llm("Summarize structural plan into a dense visual description.", page_plan)
        image_prompt = (f"Product: '{user_intent}'. Mockup based on: {compressed_plan}. Highly detailed.")
        
        # Wrapped with retry logic
        result = call_gemini_with_retry(
            client.models.generate_images,
            [Config.MOCKUP_MODEL],
            prompt=image_prompt,
            config=types.GenerateImagesConfig(number_of_images=1, aspect_ratio="16:9", output_mime_type="image/png")
        )
        
        path = "ui_mockup.png"
        for img in result.generated_images:
            with open(path, "wb") as f:
                f.write(img.image.image_bytes)
        return path
    except Exception as e:
        logger.error(f"Imagen generation failed: {e}")
        return None

def _generate_from_mockup(client, image_path, user_intent, page_plan, image_urls):
    logger.info("Converting design image to HTML/Tailwind...")
    with open(image_path, "rb") as f:
        image_bytes = f.read()

    compressed_plan = call_local_llm("Summarize structural plan into a concise design spec.", page_plan)
    image_context = "\n".join(image_urls) if image_urls else ""
    prompt = (
        f"CONTEXT: Building landing page for: '{user_intent}'.\n"
        "TASK: Convert this design image into a standalone Tailwind HTML file.\n"
        "RULES: No iframes, include CDN favicon, use fluid responsiveness.\n"
        f"Design Spec: {compressed_plan}\n"
        f"Pexels Assets: {image_context[:300]}..."
    )
    
    safety_settings = [
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=types.HarmBlockThreshold.BLOCK_NONE),
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
    ]

    response = call_gemini_with_retry(
        client.models.generate_content,
        MODEL_CHAIN,
        contents=[types.Part.from_bytes(data=image_bytes, mime_type='image/png'), prompt],
        config=types.GenerateContentConfig(safety_settings=safety_settings)
    )
    return response.text

def _generate_from_text(client, user_intent, page_plan, image_urls):
    logger.info("Generating HTML/Tailwind from strategy text...")
    
    compressed_plan = call_local_llm("Summarize structural plan into a concise design spec.", page_plan)
    image_context = "\n".join(image_urls) if image_urls else ""
    prompt = (
        f"CONTEXT: Building landing page for: '{user_intent}'.\n"
        f"STRATEGY: {compressed_plan}\n"
        "TASK: Create a standalone Tailwind HTML file.\n"
        "RULES: No iframes, include CDN favicon, use Pexels assets.\n"
        f"Assets: {image_context[:300]}..."
    )
    
    safety_settings = [
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=types.HarmBlockThreshold.BLOCK_NONE),
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
    ]

    response = call_gemini_with_retry(
        client.models.generate_content, 
        MODEL_CHAIN,
        contents=prompt,
        config=types.GenerateContentConfig(safety_settings=safety_settings)
    )
    return response.text

def _generate_fallback_text(user_intent, page_plan, image_urls):
    logger.info("Local fallback: Generating HTML with Llama 3.1...")
    return call_local_llm("You are a Creative Frontend Architect.", f"Build landing page for: {user_intent}. Plan: {page_plan}.")
