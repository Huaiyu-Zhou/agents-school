import json
import os

base_dir = "frontend/static/assets/yizhong_school/agents"

for agent_name in os.listdir(base_dir):
    agent_dir = os.path.join(base_dir, agent_name)
    agent_file = os.path.join(agent_dir, "agent.json")
    if not os.path.exists(agent_file):
        continue
    
    with open(agent_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Update spatial tree structure
    if "spatial" in data and "tree" in data["spatial"]:
        tree = data["spatial"]["tree"]
        if "yizhong_school" in tree:
            # Wrap with extra yizhong_school level
            inner_tree = tree["yizhong_school"]
            tree["yizhong_school"] = {"yizhong_school": inner_tree}
            print(f"Updated {agent_name}")
    
    with open(agent_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

print("All agent spatial trees updated.")