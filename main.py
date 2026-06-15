import os
import threading
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from src.config import Config
from src.logger import logger
from src.utils import slugify, get_versioned_filename, extract_html
from src.tools.search_tool import pexels_search_tool
from src.pipeline.planner import run_planning_stage
from src.pipeline.generator import generate_assets_and_html
from src.pipeline.reflector import run_reflection_stage
from src.pipeline.task_manager import TaskManager

app = FastAPI(title="Landing Page Agent")
templates = Jinja2Templates(directory="templates")

class IntentRequest(BaseModel):
    intent: str

def run_full_pipeline(task_id, user_intent):
    """
    Orchestrator that updates TaskManager at each step.
    """
    try:
        logger.info(f"--- Starting Pipeline for Task: {task_id} ---")
        
        # 1. Planning
        TaskManager.add_step(task_id, "🔍 Researching competitors and design trends...")
        page_plan = run_planning_stage(user_intent)
        TaskManager.add_step(task_id, "🔍 Researching competitors and design trends...", completed=True)
        
        # 2. Assets
        TaskManager.add_step(task_id, "🖼️ Fetching high-quality visual assets from Pexels...")
        all_image_urls = pexels_search_tool(user_intent, per_page=6)
        TaskManager.add_step(task_id, "🖼️ Fetching high-quality visual assets from Pexels...", completed=True)
        
        # 3. Generation
        TaskManager.add_step(task_id, "🏗️ Architecting HTML structure with Gemini 2.0 Flash...")
        raw_output = generate_assets_and_html(user_intent, page_plan, all_image_urls)
        clean_html = extract_html(raw_output)
        TaskManager.add_step(task_id, "🏗️ Architecting HTML structure with Gemini 2.0 Flash...", completed=True)
        
        # 4. Reflection
        TaskManager.add_step(task_id, "⚖️ Performing Two-Stage Technical Audit (Llama + Gemini)...")
        final_html = run_reflection_stage(clean_html, user_intent, all_image_urls, page_plan)
        TaskManager.add_step(task_id, "⚖️ Performing Two-Stage Technical Audit (Llama + Gemini)...", completed=True)
        
        # 5. Finalize
        base_filename = f"{slugify(user_intent)}.html"
        filename = get_versioned_filename(base_filename)
        with open(filename, "w", encoding="utf-8") as f:
            f.write(final_html)
        
        TaskManager.complete_task(task_id, filename)
        logger.info(f"--- Task {task_id} Finished. Saved to: {filename} ---")

    except Exception as e:
        logger.error(f"Critical failure in task {task_id}: {e}")
        TaskManager.set_error(task_id, str(e))

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.post("/generate")
async def start_generation(request: IntentRequest, background_tasks: BackgroundTasks):
    task_id = TaskManager.create_task()
    background_tasks.add_task(run_full_pipeline, task_id, request.intent)
    return {"task_id": task_id}

@app.get("/progress/{task_id}")
async def get_progress(task_id: str):
    task = TaskManager.get_task(task_id)
    if not task:
        return {"error": "Task not found"}
    return task

@app.get("/download/{filename}")
async def download_file(filename: str):
    if os.path.exists(filename):
        return FileResponse(path=filename, filename=filename, media_type='application/octet-stream')
    return {"error": "File not found"}

if __name__ == "__main__":
    import uvicorn
    # Health Check
    missing_keys = Config.validate()
    if missing_keys:
        print(f"ERROR: Missing keys {missing_keys}")
        exit(1)
        
    print(f"Starting Agent Dashboard at http://localhost:{Config.DEFAULT_PORT}")
    uvicorn.run(app, host="0.0.0.0", port=Config.DEFAULT_PORT)
