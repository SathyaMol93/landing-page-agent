import time
import uuid

class TaskManager:
    """
    Simple in-memory store for tracking pipeline progress.
    """
    _tasks = {}

    @classmethod
    def create_task(cls):
        task_id = str(uuid.uuid4())
        cls._tasks[task_id] = {
            "status": "running",
            "steps": [],
            "filename": None,
            "message": None
        }
        return task_id

    @classmethod
    def add_step(cls, task_id, text, completed=False):
        if task_id in cls._tasks:
            step = {
                "text": text,
                "time": time.strftime('%H:%M:%S'),
                "completed": completed
            }
            # If the last step has the same text, update it instead of appending
            if cls._tasks[task_id]["steps"] and cls._tasks[task_id]["steps"][-1]["text"] == text:
                cls._tasks[task_id]["steps"][-1] = step
            else:
                cls._tasks[task_id]["steps"].append(step)

    @classmethod
    def complete_task(cls, task_id, filename):
        if task_id in cls._tasks:
            cls._tasks[task_id]["status"] = "completed"
            cls._tasks[task_id]["filename"] = filename

    @classmethod
    def set_error(cls, task_id, message):
        if task_id in cls._tasks:
            cls._tasks[task_id]["status"] = "error"
            cls._tasks[task_id]["message"] = message

    @classmethod
    def get_task(cls, task_id):
        return cls._tasks.get(task_id)
