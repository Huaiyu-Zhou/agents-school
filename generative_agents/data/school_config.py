import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MAZE_PATH = os.path.join(BASE_DIR, "frontend/static/assets/yizhong_school/maze.json")
ASSETS_ROOT = os.path.join("assets", "yizhong_school")

def get_agent_config_path(agent_name):
    return os.path.join(ASSETS_ROOT, "agents", agent_name.replace(" ", "_"), "agent.json")

SCHOOL_PERSONAS = [
    "deepseek", "ChatGPT", "豆包", "gemini"
]
