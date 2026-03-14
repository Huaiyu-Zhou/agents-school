# AI一中 Utils Configuration
# For Chinese high school simulation
import os

# Get absolute base path (go up to generative_agents root)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# API Key - DeepSeek (preferred)
openai_api_key = "sk-08c9d2055c574b4f9964cd711f050fda"
key_owner = "ai_yizhong"

# Path configurations
maze_assets_loc = os.path.join(BASE_DIR, "environment/frontend_server/static_dirs/assets")
env_matrix = os.path.join(maze_assets_loc, "yizhong_school/matrix")
env_visuals = os.path.join(maze_assets_loc, "yizhong_school/visuals")

fs_storage = os.path.join(BASE_DIR, "environment/frontend_server/storage")
fs_temp_storage = os.path.join(BASE_DIR, "environment/frontend_server/temp_storage")

collision_block_id = "32125"

# Debug mode
debug = True