#!/usr/bin/env python3
"""Run 144-step whole-day simulation with 2 agents and comprehensive tracking"""

import os
import sys
import json
import csv
from pathlib import Path

# Add generative_agents directory to path
root_dir = Path(__file__).parent
generative_agents_dir = root_dir / "generative_agents"
sys.path.insert(0, str(generative_agents_dir))

from modules.game import create_game
from modules import utils
import modules.model.llm_model as llm_module
from data.school_config import get_agent_config_path

class ConsoleWriter:
    """Real-time console output with summary every 12 steps (2 hours)"""
    
    def __init__(self) -> None:
        self.step_count = 0  # Tracks total steps processed (available for future validation)
    
    def _extract_time(self, simulation_time: str) -> str:
        """Extract HH:MM from simulation_time format 'YYYYMMDD-HH:MM:SS' or 'YYYYMMDD-HH:MM'."""
        try:
            if '-' in simulation_time:
                time_part = simulation_time.split('-')[1]
                return time_part[:5]  # Get "HH:MM"
            else:
                return simulation_time[-5:] if len(simulation_time) >= 5 else simulation_time
        except (IndexError, TypeError):
            return simulation_time  # Fallback to original
        
    def write_step_summary(self, step: int, simulation_time: str, agents_data: dict, conversations: list) -> None:
        """Print human-readable step summary"""
        self.step_count += 1
        # Extract HH:MM from simulation_time format "YYYYMMDD-HH:MM:SS" or "YYYYMMDD-HH:MM"
        time_str = self._extract_time(simulation_time)
        
        # Every 12 steps (2 hours) or first/last step
        if step % 12 == 0 or step == 0 or step == 143:
            print(f"\n--- Step {step + 1}/144 ({time_str}) ---")
            
            for agent_name, agent_data in agents_data.items():
                location = agent_data.get("tile", {}).get("address", ["未知"])[-1]
                currently = agent_data.get("currently", "未知状态")
                poignancy = agent_data.get("status", {}).get("poignancy", 0)
                action = agent_data.get("action", {}).get("description", "无动作")
                
                print(f"{agent_name}: {location} → {action} (poignancy: {poignancy})")
                print(f"  状态: {currently}")
            
            if conversations:
                for conv in conversations:
                    print(f"💬 对话: {conv['agent']} ↔ {conv['partner']} 关于 {conv.get('topic', '未知')}")
        
        # Always print step progress every step
        if step % 6 == 0:  # Every hour
            print(f"  Step {step + 1}/144: {time_str} | ", end="")
            for agent_name in agents_data.keys():
                print(f"{agent_name}✓ ", end="")
            print()

class JSONWriter:
    """Complete step-by-step JSON log for programmatic analysis"""
    
    def __init__(self, output_path: str = "simulation_144step.json") -> None:
        self.output_path = output_path
        self.data = []
        
    def add_step(self, step_data: dict) -> None:
        """Add step data to in-memory list"""
        self.data.append(step_data)
        
    def save(self) -> None:
        """Write complete data to JSON file"""
        try:
            with open(self.output_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            print(f"JSON log saved to {self.output_path} ({len(self.data)} steps)")
        except (IOError, OSError) as e:
            print(f"Error saving JSON log to {self.output_path}: {e}")
            raise

class CSVWriter:
    """Flattened CSV timeline for spreadsheet analysis"""
    
    def __init__(self, output_path: str = "timeline_144step.csv") -> None:
        self.output_path = output_path
        self.rows = []
    
    def _extract_coordinates(self, tile: dict) -> tuple[int, int]:
        """Extract (x, y) coordinates from tile dict with type safety."""
        coord = tile.get("coord", [0, 0])
        if isinstance(coord, (list, tuple)):
            location_x = coord[0] if len(coord) > 0 else 0
            location_y = coord[1] if len(coord) > 1 else 0
            return (location_x, location_y)
        else:
            # If coord is not a list/tuple (e.g., None, int, dict), default to (0, 0)
            return (0, 0)
        
    def add_row(self, step: int, simulation_time: str, agent_name: str, agent_data: dict, conversation_data: dict = None) -> None:
        """Add flattened row for one agent at one step"""
        tile = agent_data.get("tile", {})
        address_list = tile.get("address", ["未知"])
        location_address = address_list[-1] if address_list else "未知"
        location_x, location_y = self._extract_coordinates(tile)
        
        row = {
            "step": step,
            "simulation_time": simulation_time,
            "agent": agent_name,
            "location_address": location_address,
            "location_x": location_x,
            "location_y": location_y,
            "currently": agent_data.get("currently", "未知状态"),
            "poignancy": agent_data.get("status", {}).get("poignancy", 0),
            "action_description": agent_data.get("action", {}).get("description", "无动作"),
            "action_duration": agent_data.get("action", {}).get("duration", 0),
            "concepts_count": len(agent_data.get("concepts", {})),
            "retrieved_count": len(agent_data.get("associate", {}).get("retrieved", [])),
            "added_count": len(agent_data.get("associate", {}).get("added", [])),
            "conversation_partner": conversation_data.get("partner") if conversation_data else "",
            "conversation_topic": conversation_data.get("topic", "") if conversation_data else "",
            "conversation_length": conversation_data.get("length", 0) if conversation_data else 0
        }
        self.rows.append(row)
        
    def save(self) -> None:
        """Write CSV file with header"""
        if not self.rows:
            print("Warning: No rows to write to CSV")
            return
            
        fieldnames = list(self.rows[0].keys())
        try:
            with open(self.output_path, "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(self.rows)
            print(f"CSV timeline saved to {self.output_path} ({len(self.rows)} rows)")
        except (IOError, OSError) as e:
            print(f"Error saving CSV timeline to {self.output_path}: {e}")
            raise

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
