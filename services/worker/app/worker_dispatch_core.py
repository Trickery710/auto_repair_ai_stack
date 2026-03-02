from app import tasks

def dispatch(task_name: str, payload: dict):
    fn = getattr(tasks, task_name, None)
    if not fn:
        raise ValueError(f"Unknown task: {task_name}")
    return fn(**payload)
