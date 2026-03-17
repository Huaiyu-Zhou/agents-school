#!/usr/bin/env python3
"""Run 144-step whole-day simulation with 2 agents and comprehensive tracking"""

import os
import sys
import json
from pathlib import Path

# Add generative_agents directory to path
root_dir = Path(__file__).parent
generative_agents_dir = root_dir / "generative_agents"
sys.path.insert(0, str(generative_agents_dir))

from modules.game import create_game
from modules import utils
import modules.model.llm_model as llm_module
from data.school_config import get_agent_config_path

def create_144step_game():
    """Create a game with 学生1 and 学生2 for 144-step simulation
    
    Note: This function intentionally duplicates logic from test_2agent_24step.py
    to follow the template pattern. Future implementations will add tracking features.
    """
    config = {
        "name": "test_2agent_144step",
        "start_time": "20240901-08:00",  # Start at 8:00 AM
        "stride": 10,  # 10-minute steps
        "agents": ["学生1", "学生2"],
        "positions": {
            "学生1": [15, 20],  # Classroom tile
            "学生2": [15, 20]   # Same classroom tile
        },
        "schedule_override": {
            "学生1": "正在教室准备上课",
            "学生2": "正在教室准备上课"
        },
        "max_steps": 144  # 144 steps = 24 hours
    }
    
    # Load base config from data/config.json
    with open(generative_agents_dir / "data/config.json", "r", encoding="utf-8") as f:
        base_config = json.load(f)
    
    # Create test config structure
    test_config = {
        "stride": config["stride"],
        "time": {"start": config["start_time"]},
        "maze": {"path": "assets/yizhong_school/maze.json"},
        "agent_base": base_config["agent"],
        "agents": {}
    }
    
    # Configure two agents
    for agent_name in config["agents"]:
        test_config["agents"][agent_name] = {
            "config_path": get_agent_config_path(agent_name),
            "coord": config["positions"][agent_name]
        }
    
    # Create game with debug logging
    logger = utils.create_io_logger("info")
    static_root = "frontend/static"
    game = create_game(config["name"], static_root, test_config, {}, logger=logger)
    game.reset_game()
    
    return game, config

if __name__ == "__main__":
    print("144-step whole-day simulation script - TODO: Implement main loop")
