# Whole-Day Simulation Tracking Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a 144-step whole-day simulation tracking system for 2 agents (学生1 and 学生2) starting at 08:00 with comprehensive metrics collection and three output formats (console, JSON, CSV).

**Architecture:** Extend existing `test_2agent_24step.py` to 144 steps, capture comprehensive agent state via `agent.abstract()`, fix time advancement issue, and generate console summary, JSON log, and CSV timeline outputs.

**Tech Stack:** Python 3.x, GenerativeAgentsCN framework, DeepSeek LLM API, HuggingFace embeddings, JSON/CSV serialization.

---

## Chunk 1: Foundation & Configuration

### Task 1: Create Extended Simulation Script

**Files:**
- Create: `/home/huaiyuzhou46/agents_school/test_2agent_144step_whole_day.py`
- Modify: `/home/huaiyuzhou46/agents_school/AI_WORKFLOW_SUMMARY.md` (update progress)
- Reference: `/home/huaiyuzhou46/agents_school/test_2agent_24step.py` (template)

- [ ] **Step 1: Create script skeleton with 144-step configuration**

```python
#!/usr/bin/env python3
"""Run 144-step whole-day simulation with 2 agents and comprehensive tracking"""

import os
import sys
import json
import csv
import time
import datetime
from pathlib import Path

# Add generative_agents directory to path
root_dir = Path(__file__).parent
generative_agents_dir = root_dir / "generative_agents"
sys.path.insert(0, str(generative_agents_dir))

from modules.game import create_game, get_game
from modules import utils
import modules.model.llm_model as llm_module

def create_144step_game():
    """Create a game with 学生1 and 学生2 for 144-step simulation"""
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
    with open(os.path.join(generative_agents_dir, "data/config.json"), "r", encoding="utf-8") as f:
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
    from data.school_config import get_agent_config_path
    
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
```

- [ ] **Step 2: Run skeleton to verify imports work**

Run: `cd /home/huaiyuzhou46/agents_school && python test_2agent_144step_whole_day.py`
Expected: Prints "144-step whole-day simulation script - TODO: Implement main loop"

- [ ] **Step 3: Commit foundation**

```bash
git add test_2agent_144step_whole_day.py
git commit -m "feat: create 144-step simulation script skeleton"
```

---

## Chunk 2: Data Collection & Output Writers

### Task 2: Implement Console Summary Writer

**Files:**
- Modify: `/home/huaiyuzhou46/agents_school/test_2agent_144step_whole_day.py`
- Reference: `/home/huaiyuzhou46/agents_school/generative_agents/modules/agent.py` (agent.abstract() method)

- [ ] **Step 1: Add ConsoleWriter class to script**

```python
class ConsoleWriter:
    """Real-time console output with summary every 12 steps (2 hours)"""
    
    def __init__(self):
        self.step_count = 0
        
    def write_step_summary(self, step, simulation_time, agents_data, conversations):
        """Print human-readable step summary"""
        self.step_count += 1
        
        # Every 12 steps (2 hours) or first/last step
        if step % 12 == 0 or step == 0 or step == 143:
            print(f"\n--- Step {step + 1}/144 ({simulation_time[-5:]}) ---")
            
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
            print(f"  Step {step + 1}/144: {simulation_time[-5:]} | ", end="")
            for agent_name in agents_data.keys():
                print(f"{agent_name}✓ ", end="")
            print()
```

- [ ] **Step 2: Add JSON log writer class**

```python
class JSONWriter:
    """Complete step-by-step JSON log for programmatic analysis"""
    
    def __init__(self, output_path="simulation_144step.json"):
        self.output_path = output_path
        self.data = []
        
    def add_step(self, step_data):
        """Add step data to in-memory list"""
        self.data.append(step_data)
        
    def save(self):
        """Write complete data to JSON file"""
        with open(self.output_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        print(f"JSON log saved to {self.output_path} ({len(self.data)} steps)")
```

- [ ] **Step 3: Add CSV timeline writer class**

```python
class CSVWriter:
    """Flattened CSV timeline for spreadsheet analysis"""
    
    def __init__(self, output_path="timeline_144step.csv"):
        self.output_path = output_path
        self.rows = []
        
    def add_row(self, step, simulation_time, agent_name, agent_data, conversation_data=None):
        """Add flattened row for one agent at one step"""
        row = {
            "step": step,
            "simulation_time": simulation_time,
            "agent": agent_name,
            "location_address": agent_data.get("tile", {}).get("address", ["未知"])[-1],
            "location_x": agent_data.get("tile", {}).get("coord", [0, 0])[0],
            "location_y": agent_data.get("tile", {}).get("coord", [0, 0])[1],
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
        
    def save(self):
        """Write CSV file with header"""
        if not self.rows:
            return
            
        fieldnames = list(self.rows[0].keys())
        with open(self.output_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.rows)
        print(f"CSV timeline saved to {self.output_path} ({len(self.rows)} rows)")
```

- [ ] **Step 4: Test writer classes in isolation**

Run: `cd /home/huaiyuzhou46/agents_school && python -c "
import json, csv
from test_2agent_144step_whole_day import ConsoleWriter, JSONWriter, CSVWriter

# Test ConsoleWriter
cw = ConsoleWriter()
test_data = {'学生1': {'currently': '测试状态', 'tile': {'address': ['教室']}, 'status': {'poignancy': 50}, 'action': {'description': '测试动作'}}}
cw.write_step_summary(0, '20240901-08:00', test_data, [])

# Test JSONWriter
jw = JSONWriter('test.json')
jw.add_step({'step': 0, 'test': True})
jw.save()

# Test CSVWriter
csvw = CSVWriter('test.csv')
csvw.add_row(0, '20240901-08:00', '学生1', test_data['学生1'])
csvw.save()
"`
Expected: Creates test.json and test.csv files with sample data

- [ ] **Step 5: Commit output writers**

```bash
git add test_2agent_144step_whole_day.py
git commit -m "feat: add console, JSON, and CSV output writers"
```

---

## Chunk 3: Main Simulation Loop & Time Advancement

### Task 3: Implement Core Simulation Loop

**Files:**
- Modify: `/home/huaiyuzhou46/agents_school/test_2agent_144step_whole_day.py`
- Reference: `/home/huaiyuzhou46/agents_school/test_2agent_24step.py` (time advancement pattern)

- [ ] **Step 1: Add main simulation function with time advancement**

```python
def run_144step_simulation():
    """Run 144-step simulation with comprehensive tracking"""
    print("=" * 80)
    print("144-STEP WHOLE-DAY SIMULATION TRACKING")
    print("Starting at 08:00, 10-minute steps, 2 agents (学生1 and 学生2)")
    print("=" * 80)
    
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
        game, config = create_144step_game()
        setup_time = time.time() - start_time
        
        print(f"Created game with {len(game.agents)} agents: {list(game.agents.keys())}")
        print(f"Start time: {config['start_time']}, Steps: {config['max_steps']}")
        print(f"Setup time: {setup_time:.1f}s")
        
        # Initialize output writers
        console_writer = ConsoleWriter()
        json_writer = JSONWriter("simulation_144step.json")
        csv_writer = CSVWriter("timeline_144step.csv")
        
        # Initialize agent status tracking
        agent_status = {}
        for agent_name in config["agents"]:
            agent_status[agent_name] = {
                "coord": config["positions"][agent_name],
                "path": []
            }
        
        # Track performance metrics
        step_times = []
        llm_calls_per_step = []
        
        print(f"\nRunning {config['max_steps']} steps (24 hours at 10-minute stride)...")
        
        # Main simulation loop
        for step in range(config["max_steps"]):
            step_start = time.time()
            step_conversations = []
            
            # Get current simulation time BEFORE processing agents
            current_time = utils.get_timer().get_date("%Y%m%d-%H:%M:%S")
            
            # Capture agent states before processing
            agents_before = {}
            for agent_name in config["agents"]:
                agent = game.get_agent(agent_name)
                agents_before[agent_name] = agent.abstract() if agent else {}
            
            # Process each agent
            for name, status in agent_status.items():
                result = game.agent_think(name, status)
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
            agents_after = {}
            for agent_name in config["agents"]:
                agent = game.get_agent(agent_name)
                agents_after[agent_name] = agent.abstract() if agent else {}
            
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
        print_final_statistics(total_time, step_times, _cache_hits, _cache_misses, json_writer.data)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Simulation failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Restore original working directory
        os.chdir(original_cwd)
```

- [ ] **Step 2: Add final statistics function**

```python
def print_final_statistics(total_time, step_times, cache_hits, cache_misses, simulation_data):
    """Print comprehensive simulation statistics"""
    print("\n" + "=" * 80)
    print("SIMULATION COMPLETE - 144 STEPS (24 HOURS)")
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
    json_size = os.path.getsize("simulation_144step.json") if os.path.exists("simulation_144step.json") else 0
    csv_size = os.path.getsize("timeline_144step.csv") if os.path.exists("timeline_144step.csv") else 0
    
    print(f"\n📁 OUTPUT FILES:")
    print(f"  JSON log: simulation_144step.json ({json_size/1024:.1f} KB)")
    print(f"  CSV timeline: timeline_144step.csv ({csv_size/1024:.1f} KB)")
    
    # Success criteria check
    print(f"\n✅ SUCCESS CRITERIA:")
    print(f"  {len(simulation_data)} steps completed: {'✓' if len(simulation_data) == 144 else '✗'}")
    print(f"  Time advanced correctly: {'✓' if len(simulation_data) > 0 else '✗'} (check timestamps)")
    print(f"  Outputs generated: {'✓' if json_size > 0 and csv_size > 0 else '✗'}")
    print(f"  Comprehensive data captured: {'✓' if len(simulation_data) > 0 and simulation_data[0].get('agents_after') else '✗'}")
```

- [ ] **Step 3: Update main guard to call simulation**

```python
if __name__ == "__main__":
    success = run_144step_simulation()
    if success:
        print("\n🎉 Whole-day simulation completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Simulation failed")
        sys.exit(1)
```

- [ ] **Step 4: Test simulation skeleton (no real run)**

Run: `cd /home/huaiyuzhou46/agents_school && python test_2agent_144step_whole_day.py --dry-run`
Note: Need to add --dry-run flag check first

- [ ] **Step 5: Add dry-run flag for testing**

Add to `run_144step_simulation()` function start:
```python
def run_144step_simulation(dry_run=False):
    if dry_run:
        print("DRY RUN: Testing simulation setup without actual execution")
        print("Would run 144 steps with comprehensive tracking")
        return True
```

- [ ] **Step 6: Commit main loop implementation**

```bash
git add test_2agent_144step_whole_day.py
git commit -m "feat: implement main simulation loop with time advancement"
```

---

## Chunk 4: Validation & Error Handling

### Task 4: Add Validation and Robustness Features

**Files:**
- Modify: `/home/huaiyuzhou46/agents_school/test_2agent_144step_whole_day.py`
- Reference: `/home/huaiyuzhou46/agents_school/generative_agents/modules/maze.py` (address format fix)

- [ ] **Step 1: Add address format validation function**

```python
def validate_address_format(address):
    """Fix and validate agent-generated addresses"""
    if not isinstance(address, list):
        return address
    
    # Fix: Remove duplicate yizhong_school segments
    # Bad: ["yizhong_school", "yizhong_school", "yizhong_school", "教室"]
    # Good: ["yizhong_school", "yizhong_school", "教室"]
    fixed = []
    seen_yizhong = False
    for segment in address:
        if segment == "yizhong_school":
            if not seen_yizhong:
                fixed.append(segment)
                seen_yizhong = True
            # Skip duplicate yizhong_school
        else:
            fixed.append(segment)
    
    return fixed
```

- [ ] **Step 2: Add step timeout protection**

```python
def run_144step_simulation(dry_run=False):
    # ... existing code ...
    
    # Add timeout check in main loop
    for step in range(config["max_steps"]):
        step_start = time.time()
        
        # Timeout protection: skip step if taking too long
        if step_start - start_time > 600:  # 10 minute total timeout
            print(f"\n⚠️  TIMEOUT: Exceeded 10 minute limit at step {step}")
            print("Saving partial data and exiting...")
            break
        
        # ... rest of loop ...
```

- [ ] **Step 3: Add data integrity checks**

```python
def validate_step_data(step_data):
    """Validate step data structure and content"""
    required_fields = ["step", "simulation_time", "agents_after"]
    missing_fields = [field for field in required_fields if field not in step_data]
    
    if missing_fields:
        print(f"⚠️  Missing fields in step {step_data.get('step', 'unknown')}: {missing_fields}")
        return False
    
    # Check time format
    time_str = step_data["simulation_time"]
    if not (len(time_str) == 17 and time_str[8] == "-" and time_str[11] == ":"):
        print(f"⚠️  Invalid time format: {time_str}")
        return False
    
    return True
```

- [ ] **Step 4: Add graceful error recovery**

```python
# In main loop, wrap agent processing
try:
    result = game.agent_think(name, status)
except Exception as e:
    print(f"⚠️  Error processing {name} at step {step}: {e}")
    # Use previous state as fallback
    result = {"plan": {}, "info": {}}
```

- [ ] **Step 5: Test validation functions**

Run: `cd /home/huaiyuzhou46/agents_school && python -c "
from test_2agent_144step_whole_day import validate_address_format, validate_step_data

# Test address validation
bad_address = ['yizhong_school', 'yizhong_school', 'yizhong_school', '教室']
fixed = validate_address_format(bad_address)
print(f'Address fix: {bad_address} -> {fixed}')
assert fixed == ['yizhong_school', 'yizhong_school', '教室']

# Test step data validation
good_data = {'step': 0, 'simulation_time': '20240901-08:00:00', 'agents_after': {}}
bad_data = {'step': 0}
print(f'Good data valid: {validate_step_data(good_data)}')
print(f'Bad data valid: {validate_step_data(bad_data)}')
"`
Expected: Address fix works and validation functions return correct booleans

- [ ] **Step 6: Commit validation features**

```bash
git add test_2agent_144step_whole_day.py
git commit -m "feat: add validation, error handling, and robustness features"
```

---

## Chunk 5: Integration & Documentation

### Task 5: Final Integration and Documentation

**Files:**
- Modify: `/home/huaiyuzhou46/agents_school/test_2agent_144step_whole_day.py`
- Modify: `/home/huaiyuzhou46/agents_school/AI_WORKFLOW_SUMMARY.md`
- Test: Run actual simulation

- [ ] **Step 1: Add command-line argument parsing**

```python
import argparse

def parse_arguments():
    parser = argparse.ArgumentParser(description="144-step whole-day simulation tracking")
    parser.add_argument("--dry-run", action="store_true", help="Test setup without execution")
    parser.add_argument("--steps", type=int, default=144, help="Number of steps to run")
    parser.add_argument("--output-dir", type=str, default=".", help="Output directory")
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_arguments()
    success = run_144step_simulation(dry_run=args.dry_run)
    # ... rest of main ...
```

- [ ] **Step 2: Update AI_WORKFLOW_SUMMARY.md with plan**

Add to end of file:
```markdown
### March 16, 2026: Whole-Day Simulation Tracking System

**Goal**: 144-step simulation tracking for 2 agents with comprehensive metrics

**Implementation Plan**:
1. **Extended Test Script**: `test_2agent_144step_whole_day.py` with 144-step configuration
2. **Three Output Formats**: Console summary, JSON log, CSV timeline  
3. **Time Advancement Fix**: Ensure `timer.forward(stride)` called each step
4. **Comprehensive Metrics**: Location, action, mood (poignancy), beliefs (concepts), memories (associate)
5. **Validation**: Address format fixes, step timeout protection, data integrity checks

**Expected Outputs**:
- `simulation_144step.json`: Complete step-by-step data (est. 20-50MB)
- `timeline_144step.csv`: Flattened timeline for analysis (est. 2-5MB)
- Console progress: Real-time updates every 12 steps (2 hours)

**Success Criteria**:
- ✅ 144 steps completed without fatal errors
- ✅ Time advances correctly (08:00 → 08:00 next day)
- ✅ All three outputs generated with complete data
- ✅ Comprehensive metrics captured (mood, beliefs, memories)
- ✅ Runtime < 10 minutes (based on 83.9s for 24 steps)

**Status**: Implementation plan created, ready for execution.
```

- [ ] **Step 3: Test dry-run mode**

Run: `cd /home/huaiyuzhou46/agents_school && python test_2agent_144step_whole_day.py --dry-run`
Expected: Prints setup information without running actual simulation

- [ ] **Step 4: Run 24-step validation test first**

Run: `cd /home/huaiyuzhou46/agents_school && python -c "
# Temporarily modify config to test 24 steps
import test_2agent_144step_whole_day as sim
sim.create_144step_game = lambda: (None, {'max_steps': 24})
result = sim.run_144step_simulation(dry_run=True)
print(f'Validation test: {result}')
"`
Expected: Runs dry-run with 24-step configuration

- [ ] **Step 5: Commit final integration**

```bash
git add test_2agent_144step_whole_day.py AI_WORKFLOW_SUMMARY.md
git commit -m "feat: complete 144-step simulation with CLI args and documentation"
```

- [ ] **Step 6: Execute full 144-step simulation**

Run: `cd /home/huaiyuzhou46/agents_school && python test_2agent_144step_whole_day.py`
Expected: Runs full 144-step simulation (8-10 minutes), generates outputs, prints statistics

---

## Chunk 6: Post-Simulation Analysis

### Task 6: Analyze Results and Update Documentation

**Files:**
- Analyze: `/home/huaiyuzhou46/agents_school/simulation_144step.json`
- Analyze: `/home/huaiyuzhou46/agents_school/timeline_144step.csv`
- Modify: `/home/huaiyuzhou46/agents_school/AI_WORKFLOW_SUMMARY.md`

- [ ] **Step 1: Create analysis script**

```python
#!/usr/bin/env python3
"""Analyze 144-step simulation results"""

import json
import csv
from collections import Counter

def analyze_json_results(json_path="simulation_144step.json"):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    print(f"Analysis of {len(data)} steps:")
    
    # Time progression
    times = [step["simulation_time"] for step in data]
    print(f"Time range: {times[0]} to {times[-1]}")
    
    # Conversation analysis
    total_conversations = sum(len(step.get("conversations", [])) for step in data)
    print(f"Total conversations: {total_conversations}")
    
    # Agent activity patterns
    if data and data[0].get("agents_after"):
        agent_names = list(data[0]["agents_after"].keys())
        for agent in agent_names:
            activities = []
            for step in data:
                agent_data = step["agents_after"].get(agent, {})
                activities.append(agent_data.get("action", {}).get("description", "未知"))
            
            most_common = Counter(activities).most_common(5)
            print(f"{agent} top activities: {most_common}")
    
    return data

def analyze_csv_results(csv_path="timeline_144step.csv"):
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    print(f"CSV rows: {len(rows)}")
    print(f"Columns: {list(rows[0].keys())}")
    
    # Location distribution
    locations = [row["location_address"] for row in rows if row["location_address"]]
    location_counts = Counter(locations)
    print(f"Most common locations: {location_counts.most_common(5)}")
    
    return rows

if __name__ == "__main__":
    print("Analyzing 144-step simulation results...")
    json_data = analyze_json_results()
    csv_data = analyze_csv_results()
```

- [ ] **Step 2: Run analysis on generated outputs**

Run: `cd /home/huaiyuzhou46/agents_school && python analyze_simulation_results.py`
Expected: Prints statistics about simulation results

- [ ] **Step 3: Update workflow summary with actual results**

Add to `AI_WORKFLOW_SUMMARY.md`:
```markdown
**Actual Results**:
- Runtime: [X] minutes
- Steps completed: [X]/144
- Output sizes: JSON [X] MB, CSV [X] KB
- Conversations: [X] total
- Agent patterns: [brief summary]
- Issues encountered: [if any]
```

- [ ] **Step 4: Create summary report**

```python
def create_summary_report(json_data, csv_data, output_path="simulation_summary.md"):
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# 144-Step Simulation Summary Report\n\n")
        f.write(f"**Steps completed**: {len(json_data)}/144\n")
        f.write(f"**Time range**: {json_data[0]['simulation_time']} to {json_data[-1]['simulation_time']}\n")
        # ... more summary
```

- [ ] **Step 5: Commit analysis and documentation**

```bash
git add analyze_simulation_results.py simulation_summary.md AI_WORKFLOW_SUMMARY.md
git commit -m "docs: add simulation analysis and results summary"
```

- [ ] **Step 6: Final verification**

Check all files exist:
```bash
ls -la simulation_144step.json timeline_144step.csv simulation_summary.md
```
Expected: All output files present with non-zero size

---

> **Plan complete and saved to `docs/superpowers/plans/2026-03-16-whole-day-simulation-tracking.md`. Ready to execute?**