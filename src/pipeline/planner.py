from src.tools.llm_tool import call_local_llm
from src.tools.search_tool import web_search_tool, pexels_search_tool
from src.tools.vision_tool import call_local_vision
from src.logger import logger

def run_planning_stage(user_intent):
    """
    Handles Step 1 (Research), Step 2 (Web Search), Step 2.5 (Design Inspiration), 
    and Step 3 (Structural Plan).
    """
    # Step 1: Research Queries
    logger.info("Phase 1: Researching competitors...")
    query_system = f"You are a marketing researcher for: '{user_intent}'."
    query_user = "Output the single best web search query to find competitor landing pages. Output query only."
    search_query = call_local_llm(query_system, query_user)
    
    # Step 2: Web Search
    search_context = web_search_tool(search_query)
    
    # Step 2.5: Design Inspiration
    logger.info("Phase 2: Gathering visual design inspiration...")
    design_urls = pexels_search_tool(f"{user_intent} website design", per_page=2)
    
    design_notes = []
    for url in design_urls:
        note = call_local_vision(url, user_intent)
        design_notes.append(note)
    design_context = "\n".join(design_notes) if design_notes else "No visual inspiration found."
    
    # Step 3: Combined Strategy
    logger.info("Phase 3: Creating structural strategy...")
    planning_system = f"You are an elite UX/UI strategist for: '{user_intent}'."
    planning_user = f"Competitor Context:\n{search_context}\n\nVisual Design Inspiration:\n{design_context}"
    page_plan = call_local_llm(planning_system, planning_user)
    
    return page_plan
