"""This module exists only so RQ can import a stable dotted path from the API container.

The actual task execution happens in the worker container with the same module path.
Both images ship an `app.worker_dispatch.dispatch` entrypoint.
"""

def dispatch(task_name: str, payload: dict):
    raise RuntimeError("This dispatch should run in the worker container, not the API container.")
