from google import genai
from src.config import Config
from src.logger import logger
from src.tools.llm_tool import call_local_llm
from src.utils import extract_html, call_gemini_with_retry

def run_reflection_stage(html_code, user_intent, image_urls, page_plan):
    """
    Step 6: Technical audit (Local) and Refinement (Cloud).
    """
    logger.info("Starting Two-Stage Reflection...")
    
    # Stage 1: Local Audit
    logger.info("Phase 1: Local Technical Audit (Llama 3.1)...")
    audit_system = f"You are an expert Frontend QA for: '{user_intent}'."
    audit_user = (
        "Analyze this HTML for console errors (Favicon, security) and mobile logic.\n"
        "Output ONLY a specific bulleted list of fixes.\n\n"
        f"HTML:\n{html_code}"
    )
    try:
        feedback = call_local_llm(audit_system, audit_user)
        logger.info(f"Technical Feedback received: {feedback[:100]}...")
    except Exception as e:
        logger.warning(f"Local audit failed: {e}")
        feedback = "Ensure standalone reliability and responsiveness."

    # Stage 2: Cloud Refinement
    if not Config.GEMINI_API_KEY:
        logger.warning("No Gemini Key for refinement. Returning original HTML.")
        return html_code

    logger.info("Phase 2: High-Fidelity Refinement (Gemini 2.0 Flash)...")
    client = genai.Client(api_key=Config.GEMINI_API_KEY)
    
    # Local Compression
    compressed_feedback = call_local_llm("Summarize this technical feedback into a concise checklist.", feedback)
    image_context = "\n".join(image_urls) if image_urls else ""
    
    prompt = (
        f"CONTEXT: Finalizing landing page for: '{user_intent}'.\n"
        f"BLUEPRINT: {page_plan}\n"
        f"FIXES TO APPLY:\n{compressed_feedback}\n"
        f"RULES: Standalone HTML, CDN favicon, no iframes, use assets:\n{image_context[:300]}...\n\n"
        f"ORIGINAL HTML:\n{html_code}"
    )
    
    try:
        # Wrapped with retry logic
        response = call_gemini_with_retry(
            client.models.generate_content,
            model=Config.GENERATOR_MODEL, 
            contents=prompt
        )
        return extract_html(response.text)
    except Exception as e:
        logger.error(f"Refinement failed: {e}")
        return html_code
