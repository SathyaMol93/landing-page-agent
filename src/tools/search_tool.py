import requests
from duckduckgo_search import DDGS
from src.config import Config
from src.logger import logger

def web_search_tool(query, max_results=3):
    """Retrieves competitor details using duckduckgo_search."""
    logger.info(f"Executing web search for: {query}")
    results_summary = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results_summary.append(f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}\n---")
    except Exception as e:
        logger.warning(f"Web search tool warning: {e}")
    return "\n".join(results_summary) if results_summary else "No search results found."

def pexels_search_tool(query, per_page=5):
    """Searches Pexels for high-quality images."""
    if not Config.PEXELS_API_KEY:
        logger.warning("PEXELS_API_KEY not found. Skipping image search.")
        return []

    logger.info(f"Searching Pexels for: {query}")
    url = f"https://api.pexels.com/v1/search?query={query}&per_page={per_page}"
    headers = {"Authorization": Config.PEXELS_API_KEY}
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return [photo["src"]["large"] for photo in data.get("photos", [])]
    except Exception as e:
        logger.error(f"Pexels search failed: {e}")
        return []
