from crewai.tools import tool
import os
from datetime import datetime

@tool
def save_task_report(task_name: str, content: str) -> str:
    """Save a completed task report as Markdown file."""
    filename = f"outputs/{task_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    return f"✅ Task report saved: {filename}"

@tool
def list_saved_tasks() -> str:
    """List all previously saved task reports."""
    files = os.listdir("outputs") if os.path.exists("outputs") else []
    if not files:
        return "No tasks saved yet."
    return "Saved tasks:\n" + "\n".join([f"- {f}" for f in files])