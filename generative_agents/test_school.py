import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from school_start import personas, get_config

# Quick test: verify config loads
config = get_config("20240901-07:00", 30)
print(f"✅ Config loaded with {len(config['agents'])} agents:")
for agent in config['agents']:
    print(f"  - {agent}")

# Test maze path
maze_path = config['maze']['path']
if os.path.exists(maze_path):
    print(f"✅ Maze file exists: {maze_path}")
else:
    print(f"❌ Maze file missing: {maze_path}")

print("\nReady for simulation. Run:")
print("python school_start.py --name school-test --start 20240901-07:00 --step 5 --stride 30")
