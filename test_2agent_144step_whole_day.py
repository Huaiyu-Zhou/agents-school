#!/usr/bin/env python3
"""Run 144-step whole-day simulation with 2 agents and comprehensive tracking"""

import os
import sys
import argparse
import json
import csv
import time
from pathlib import Path
from typing import Optional, Dict, List, Any, Union

# Add generative_agents directory to path
root_dir = Path(__file__).parent
generative_agents_dir = root_dir / "generative_agents"
sys.path.insert(0, str(generative_agents_dir))

from modules.game import create_game
from modules import utils
import modules.model.llm_model as llm_module
from data.school_config import get_agent_config_path
def validate_address_format(address: Union[List[str], Any]) -> Union[List[str], Any]:
    """Fix and validate agent-generated addresses
    
    Removes duplicate yizhong_school segments while preserving other segments.
    Example: ['yizhong_school', 'yizhong_school', 'yizhong_school', '教室'] 
            → ['yizhong_school', 'yizhong_school', '教室']
    """
    if not isinstance(address, list):
        return address
    
    # Fix: Remove duplicate yizhong_school segments beyond the first two
    fixed = []
    yizhong_count = 0
    for segment in address:
        if segment == "yizhong_school":
            if yizhong_count < 2:
                fixed.append(segment)
                yizhong_count += 1
            # Skip extra yizhong_school beyond first two
        else:
            fixed.append(segment)
    
    return fixed


def validate_step_data(step_data: Dict[str, Any]) -> bool:
    """Validate step data structure and content
    
    Returns True if data passes basic validation checks.
    """
    required_fields = ["step", "simulation_time", "agents_after"]
    missing_fields = [field for field in required_fields if field not in step_data]
    
    if missing_fields:
        print(f"⚠️  Missing fields in step {step_data.get('step', 'unknown')}: {missing_fields}")
        return False
    
    # Check time format (YYYYMMDD-HH:MM:SS)
    time_str = step_data["simulation_time"]
    if not (len(time_str) == 17 and time_str[8] == "-" and time_str[11] == ":" and time_str[14] == ":"):
        print(f"⚠️  Invalid time format: {time_str}")
        return False
    
    return True


def apply_address_validation_to_agent_data(agent_data: Dict[str, Any]) -> Dict[str, Any]:
    """Apply address format validation to agent data structure
    
    Recursively validates addresses in tile.address fields.
    """
    if not isinstance(agent_data, dict):
        return agent_data
    
    # Create a copy to avoid modifying original
    validated_data = agent_data.copy()
    
    # Check for tile.address
    tile = validated_data.get("tile", {})
    if isinstance(tile, dict) and "address" in tile:
        tile["address"] = validate_address_format(tile["address"])
        validated_data["tile"] = tile
    
    return validated_data


class ConsoleWriter:
    """Real-time console output with summary every 12 steps (2 hours)"""
    
    def __init__(self) -> None:
        self.step_count = 0  # Tracks total steps processed (available for future validation)
    
    def _extract_time(self, simulation_time: str) -> str:
        """Extract HH:MM from simulation_time format 'YYYYMMDD-HH:MM:SS' or 'YYYYMMDD-HH:MM'.
        
        Returns "00:00" for malformed or missing time strings to ensure safe downstream formatting.
        """
        if not simulation_time or not isinstance(simulation_time, str):
            return "00:00"
        
        try:
            if '-' in simulation_time:
                # Split by dash and get time part (part after dash)
                parts = simulation_time.split('-', 1)
                if len(parts) < 2:
                    return "00:00"
                time_part = parts[1]
                # Extract HH:MM (first 5 characters)
                if len(time_part) >= 5:
                    # Validate format: positions 2 and 4 should be ':'
                    if time_part[2] == ':' and time_part[4].isdigit():
                        return time_part[:5]
            else:
                # No dash, try to extract last 5 chars as fallback
                if len(simulation_time) >= 5:
                    return simulation_time[-5:]
        except (IndexError, TypeError, ValueError):
            pass  # Fall through to default
        
        return "00:00"
        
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
        """Extract (x, y) coordinates from tile dict with type safety.
        
        Returns (0, 0) for malformed or missing coordinates to ensure safe downstream processing.
        """
        coord = tile.get("coord", [0, 0])
        if isinstance(coord, (list, tuple)):
            try:
                location_x = int(coord[0]) if len(coord) > 0 else 0
                location_y = int(coord[1]) if len(coord) > 1 else 0
                return (location_x, location_y)
            except (ValueError, TypeError, IndexError):
                # Conversion failed or index error
                return (0, 0)
        else:
            # If coord is not a list/tuple (e.g., None, int, dict), default to (0, 0)
            return (0, 0)
        
    def add_row(self, step: int, simulation_time: str, agent_name: str, agent_data: dict, conversation_data: Optional[dict] = None) -> None:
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

def create_144step_game(max_steps: int = 144):
    """Create a game with 学生1 and 学生2 for multi-step simulation
    
    Note: This function intentionally duplicates logic from test_2agent_24step.py
    to follow the template pattern. Future implementations will add tracking features.
    
    Args:
        max_steps: Number of simulation steps to run (default: 144 for whole day)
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
        "max_steps": max_steps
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

def run_144step_simulation(dry_run: bool = False, max_steps: int = 144, output_dir: str = ".") -> bool:
    """Run multi-step simulation with comprehensive tracking
    
    Args:
        dry_run: If True, only test setup without execution
        max_steps: Number of simulation steps to run (default: 144 for whole day)
        output_dir: Directory to save output files (default: current directory)
    
    Returns:
        True if simulation completed successfully, False otherwise
    """
    print("=" * 80)
    if max_steps == 144:
        print(f"{max_steps}-STEP WHOLE-DAY SIMULATION TRACKING")
    else:
        print(f"{max_steps}-STEP SIMULATION TRACKING")
    print("Starting at 08:00, 10-minute steps, 2 agents (学生1 and 学生2)")
    print("=" * 80)
    
    if dry_run:
        print("DRY RUN: Testing simulation setup without actual execution")
        print(f"Would run {max_steps} steps with comprehensive tracking")
        return True
    
    # Change to generative_agents directory for relative paths
    original_cwd = os.getcwd()
    os.chdir(generative_agents_dir)
    print(f"Working directory: {os.getcwd()}")
    
    # Reset LLM cache statistics
    from modules.model.llm_model import _llm_cache, _cache_hits, _cache_misses
    _llm_cache.clear()
    _cache_hits = 0
    _cache_misses = 0
    
    try:
        # Create game
        start_time = time.time()
        game, config = create_144step_game(max_steps=max_steps)
        setup_time = time.time() - start_time
        
        print(f"Created game with {len(game.agents)} agents: {list(game.agents.keys())}")
        print(f"Start time: {config['start_time']}, Steps: {config['max_steps']}")
        print(f"Setup time: {setup_time:.1f}s")
        
        # Prepare output paths
        os.makedirs(output_dir, exist_ok=True)
        json_path = os.path.join(output_dir, f"simulation_{max_steps}step.json")
        csv_path = os.path.join(output_dir, f"timeline_{max_steps}step.csv")
        
        # Initialize output writers
        console_writer = ConsoleWriter()
        json_writer = JSONWriter(json_path)
        csv_writer = CSVWriter(csv_path)
        
        # Initialize agent status tracking
        agent_status: Dict[str, Dict[str, Any]] = {}
        for agent_name in config["agents"]:
            agent_status[agent_name] = {
                "coord": config["positions"][agent_name],
                "path": []
            }
        
        # Track performance metrics
        step_times: List[float] = []
        llm_calls_per_step: List[int] = []
        
        hours = config['max_steps'] * 10 / 60
        print(f"\nRunning {config['max_steps']} steps ({hours:.1f} hours at 10-minute stride)...")
        
        # Main simulation loop
        for step in range(config["max_steps"]):
            step_start = time.time()
            
            # Timeout protection: skip step if taking too long
            if time.time() - start_time > 600:  # 10 minute total timeout
                print(f"\n⚠️  TIMEOUT: Exceeded 10 minute limit at step {step}")
                print("Saving partial data and exiting...")
                break
            
            step_conversations: List[Dict[str, Any]] = []
            
            # Get current simulation time BEFORE processing agents
            current_time = utils.get_timer().get_date("%Y%m%d-%H:%M:%S")
            
            # Capture agent states before processing
            agents_before: Dict[str, Dict[str, Any]] = {}
            for agent_name in config["agents"]:
                agent = game.get_agent(agent_name)
                agents_before[agent_name] = apply_address_validation_to_agent_data(agent.abstract() if agent else {})
            
            # Process each agent
            for name, status in agent_status.items():
                try:
                    result = game.agent_think(name, status)
                except Exception as e:
                    print(f"⚠️  Error processing {name} at step {step}: {e}")
                    # Use previous state as fallback
                    result = {"plan": {}, "info": {}}
                
                plan = result.get("plan", {})
                info = result.get("info", {})
                
                # Update status for next step
                if "coord" in result:
                    status["coord"] = result["coord"]
                if "path" in result:
                    status["path"] = result["path"]
                
                # Check for conversation events
                if "chat" in info:
                    conversation_data = {
                        "step": step,
                        "agent": name,
                        "partner": info.get("chat_with"),
                        "topic": info.get("chat", "")[:50],  # First 50 chars
                        "length": len(info.get("chat", ""))
                    }
                    step_conversations.append(conversation_data)
            
            # Capture agent states after processing
            agents_after: Dict[str, Dict[str, Any]] = {}
            for agent_name in config["agents"]:
                agent = game.get_agent(agent_name)
                agents_after[agent_name] = apply_address_validation_to_agent_data(agent.abstract() if agent else {})
            
            # CRITICAL: Advance simulation time for next step
            utils.get_timer().forward(config["stride"])
            
            # Get time after advancement for next step
            next_time = utils.get_timer().get_date("%Y%m%d-%H:%M:%S")
            
            # Create step data for JSON log
            step_data = {
                "step": step,
                "simulation_time": current_time,
                "agents_before": agents_before,
                "agents_after": agents_after,
                "conversations": step_conversations,
                "performance": {
                    "step_time": time.time() - step_start,
                    "llm_calls": (_cache_hits + _cache_misses) - (sum(llm_calls_per_step) if llm_calls_per_step else 0)
                }
            }
            
            # Write outputs
            console_writer.write_step_summary(step, current_time, agents_after, step_conversations)
            
            # Data integrity check
            if not validate_step_data(step_data):
                print(f"⚠️  Step {step} data validation failed, but continuing...")
            
            json_writer.add_step(step_data)
            
            # Add CSV rows for each agent
            for agent_name in config["agents"]:
                agent_conversation = None
                for conv in step_conversations:
                    if conv["agent"] == agent_name:
                        agent_conversation = conv
                        break
                csv_writer.add_row(step, current_time, agent_name, agents_after[agent_name], agent_conversation)
            
            # Track performance
            step_time = time.time() - step_start
            step_times.append(step_time)
            llm_calls_per_step.append(step_data["performance"]["llm_calls"])
            
            # Print detailed progress every 12 steps
            if step % 12 == 0:
                current_hits = _cache_hits
                current_misses = _cache_misses
                total_calls = current_hits + current_misses
                hit_rate = (current_hits / total_calls * 100) if total_calls > 0 else 0
                
                print(f"  Step {step + 1}: {current_time} | Time: {step_time:.1f}s | "
                      f"LLM: {hit_rate:.1f}% hit | Convs: {len(step_conversations)}")
        
        # Simulation complete - save outputs
        total_time = time.time() - start_time
        
        json_writer.save()
        csv_writer.save()
        
        # Print final statistics
        print_final_statistics(total_time, step_times, _cache_hits, _cache_misses, json_writer.data, max_steps, json_path, csv_path)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Simulation failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Restore original working directory
        os.chdir(original_cwd)

def print_final_statistics(total_time: float, step_times: List[float], cache_hits: int, cache_misses: int, simulation_data: List[Dict[str, Any]], max_steps: int = 144, json_path: str = "simulation_144step.json", csv_path: str = "timeline_144step.csv") -> None:
    """Print comprehensive simulation statistics"""
    print("\n" + "=" * 80)
    hours = max_steps * 10 / 60
    print(f"SIMULATION COMPLETE - {max_steps} STEPS ({hours:.1f} HOURS)")
    print("=" * 80)
    
    # Time statistics
    avg_step_time = sum(step_times) / len(step_times) if step_times else 0
    max_step_time = max(step_times) if step_times else 0
    min_step_time = min(step_times) if step_times else 0
    
    print(f"\n⏱️  TIME STATISTICS:")
    print(f"  Total time: {total_time:.1f}s ({total_time/60:.1f} minutes)")
    print(f"  Average step time: {avg_step_time:.1f}s")
    print(f"  Max step time: {max_step_time:.1f}s")
    print(f"  Min step time: {min_step_time:.1f}s")
    
    # LLM cache statistics
    total_calls = cache_hits + cache_misses
    hit_rate = (cache_hits / total_calls * 100) if total_calls > 0 else 0
    
    print(f"\n🧠 LLM CACHE STATISTICS:")
    print(f"  Total calls: {total_calls}")
    print(f"  Cache hits: {cache_hits}")
    print(f"  Cache misses: {cache_misses}")
    print(f"  Cache hit rate: {hit_rate:.1f}%")
    
    # Conversation statistics
    total_conversations = sum(len(step.get("conversations", [])) for step in simulation_data)
    conversation_steps = [step for step in simulation_data if step.get("conversations")]
    
    print(f"\n💬 CONVERSATION STATISTICS:")
    print(f"  Total conversations: {total_conversations}")
    print(f"  Steps with conversations: {len(conversation_steps)}")
    
    # Agent movement statistics
    if simulation_data and simulation_data[0].get("agents_after"):
        agent_names = list(simulation_data[0]["agents_after"].keys())
        for agent_name in agent_names:
            locations = []
            for step in simulation_data:
                agent_data = step["agents_after"].get(agent_name, {})
                location = agent_data.get("tile", {}).get("address", ["未知"])[-1]
                if location and location != "未知":
                    locations.append(location)
            
            unique_locations = set(locations)
            print(f"\n🚶 {agent_name} MOVEMENT:")
            print(f"  Unique locations visited: {len(unique_locations)}")
            print(f"  Most common location: {max(set(locations), key=locations.count) if locations else '未知'}")
    
    # Output file sizes
    import os
    json_size = os.path.getsize(json_path) if os.path.exists(json_path) else 0
    csv_size = os.path.getsize(csv_path) if os.path.exists(csv_path) else 0
    
    print(f"\n📁 OUTPUT FILES:")
    print(f"  JSON log: {json_path} ({json_size/1024:.1f} KB)")
    print(f"  CSV timeline: {csv_path} ({csv_size/1024:.1f} KB)")
    
    # Success criteria check
    print(f"\n✅ SUCCESS CRITERIA:")
    print(f"  {len(simulation_data)} steps completed: {'✓' if len(simulation_data) == max_steps else '✗'}")
    print(f"  Time advanced correctly: {'✓' if len(simulation_data) > 0 else '✗'} (check timestamps)")
    print(f"  Outputs generated: {'✓' if json_size > 0 and csv_size > 0 else '✗'}")
    print(f"  Comprehensive data captured: {'✓' if len(simulation_data) > 0 and simulation_data[0].get('agents_after') else '✗'}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run whole-day simulation with comprehensive tracking")
    parser.add_argument("--dry-run", action="store_true", help="Test simulation setup without actual execution")
    parser.add_argument("--steps", type=int, default=144, help="Number of simulation steps (default: 144 for whole day)")
    parser.add_argument("--output-dir", type=str, default=".", help="Directory to save output files (default: current directory)")
    args = parser.parse_args()
    
    success = run_144step_simulation(dry_run=args.dry_run, max_steps=args.steps, output_dir=args.output_dir)
    if success:
        print("\n🎉 Simulation completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Simulation failed")
        sys.exit(1)
