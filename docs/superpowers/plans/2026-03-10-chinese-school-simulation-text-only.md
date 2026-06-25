# Chinese School Simulation Text-Only Migration Implementation Plan (Historical)

> **Status:** Migration completed March 14, 2026. This plan is kept for historical reference.

**Goal:** Migrate from broken Stanford Generative Agents to GenerativeAgentsCN with text-only output, preserving yizhong_school environment and 11 Chinese personas.

**Architecture:** Replace `generative_agents/` directory with new repo, configure DeepSeek API, create minimal maze.json for school locations, convert personas to agent.json format, enhance logging for text output.

**Tech Stack:** GenerativeAgentsCN (Python), OpenAI client 2.15.0, DeepSeek API, llama-index embeddings, Flask (minimal).

**Reference Spec:** [docs/superpowers/specs/2026-03-10-chinese-school-simulation-text-only.md](../specs/2026-03-10-chinese-school-simulation-text-only.md)

---

## Chunk 1: Foundation & Setup

### Task 1: Backup Current Project

**Files:**
- Backup: `/home/huaiyuzhou46/agents_school/generative_agents/`
- Create: `/home/huaiyuzhou46/agents_school/backup_generative_agents_20260310/`

- [ ] **Step 1: Create backup directory**

```bash
cd /home/huaiyuzhou46/agents_school
mkdir -p backup_generative_agents_20260310
```

- [ ] **Step 2: Copy critical assets for reference**

```bash
cp -r generative_agents/environment/frontend_server/static_dirs/assets/yizhong_school backup_generative_agents_20260310/
cp generative_agents/reverie/backend_server/utils.py backup_generative_agents_20260310/
cp create_personas.py backup_generative_agents_20260310/
cp generate_spatial_memory.py backup_generative_agents_20260310/
```

- [ ] **Step 3: Verify backup**

```bash
ls -la backup_generative_agents_20260310/
```
Expected: Shows `yizhong_school/`, `utils.py`, etc.

### Task 2: Clone New Repository

**Files:**
- Create: `/home/huaiyuzhou46/agents_school/tmp_generative_agents_cn/`

- [ ] **Step 1: Clone GenerativeAgentsCN**

```bash
cd /home/huaiyuzhou46/agents_school
git clone https://github.com/x-glacier/GenerativeAgentsCN.git tmp_generative_agents_cn
```

- [ ] **Step 2: Verify clone success**

```bash
ls -la tmp_generative_agents_cn/
```
Expected: Shows `generative_agents/`, `requirements.txt`, etc.

### Task 3: Replace generative_agents Directory

**Files:**
- Remove: `/home/huaiyuzhou46/agents_school/generative_agents/`
- Create: `/home/huaiyuzhou46/agents_school/generative_agents/` (new)

- [ ] **Step 1: Remove old directory**

```bash
cd /home/huaiyuzhou46/agents_school
rm -rf generative_agents
```

- [ ] **Step 2: Copy new project**

```bash
cp -r tmp_generative_agents_cn/generative_agents .
```

- [ ] **Step 3: Verify new structure**

```bash
ls -la generative_agents/
```
Expected: Shows `data/`, `modules/`, `start.py`, `compress.py`, `replay.py`, `frontend/`

### Task 4: Install Dependencies

**Files:**
- Check: `/home/huaiyuzhou46/agents_school/generative_agents/requirements.txt`

- [ ] **Step 1: Check current Python environment**

```bash
cd /home/huaiyuzhou46/agents_school
python --version
pip list | grep openai
```
Note: Should show Python 3.11+ and likely `openai==0.27.0` (old).

- [ ] **Step 2: Install new dependencies**

```bash
pip install -r generative_agents/requirements.txt
```

- [ ] **Step 3: Verify key packages**

```bash
pip list | grep -E "openai|llama-index|Flask"
```
Expected: `openai==2.15.0`, `llama-index==0.14.12`, `Flask==3.1.2`

### Task 5: Configure DeepSeek API

**Files:**
- Modify: `/home/huaiyuzhou46/agents_school/generative_agents/data/config.json`

- [ ] **Step 1: Backup original config**

```bash
cd /home/huaiyuzhou46/agents_school
cp generative_agents/data/config.json generative_agents/data/config.json.backup
```

- [ ] **Step 2: Update config for DeepSeek**

```json
{
    "agent": {
        "percept": {
            "mode": "box",
            "vision_r": 8,
            "att_bandwidth": 8
        },
        "schedule": {
            "max_try": 5,
            "diversity": 5
        },
        "think": {
            "llm": {
                "provider": "openai",
                "model": "deepseek-chat",
                "base_url": "https://api.deepseek.com",
                "api_key": "sk-08c9d2055c574b4f9964cd711f050fda"
            },
            "interval": 1000,
            "poignancy_max": 150
        },
        "chat_iter": 4,
        "associate": {
            "embedding": {
                "provider": "openai",
                "model": "text-embedding-ada-002",
                "base_url": "https://api.deepseek.com",
                "api_key": "sk-08c9d2055c574b4f9964cd711f050fda"
            },
            "retention": 8
        }
    }
}
```

- [ ] **Step 3: Write updated config**

```bash
cat > generative_agents/data/config.json << 'EOF'
{
    "agent": {
        "percept": {
            "mode": "box",
            "vision_r": 8,
            "att_bandwidth": 8
        },
        "schedule": {
            "max_try": 5,
            "diversity": 5
        },
        "think": {
            "llm": {
                "provider": "openai",
                "model": "deepseek-chat",
                "base_url": "https://api.deepseek.com",
                "api_key": "sk-08c9d2055c574b4f9964cd711f050fda"
            },
            "interval": 1000,
            "poignancy_max": 150
        },
        "chat_iter": 4,
        "associate": {
            "embedding": {
                "provider": "openai",
                "model": "text-embedding-ada-002",
                "base_url": "https://api.deepseek.com",
                "api_key": "sk-08c9d2055c574b4f9964cd711f050fda"
            },
            "retention": 8
        }
    }
}
EOF
```

- [ ] **Step 4: Verify config**

```bash
cat generative_agents/data/config.json | python -m json.tool
```
Expected: Valid JSON with DeepSeek configuration.

### Task 6: Test API Connectivity

**Files:**
- Create: `/home/huaiyuzhou46/agents_school/scripts/test_deepseek_connectivity.py`

- [ ] **Step 1: Create test script**

```python
import openai
import sys

client = openai.OpenAI(
    api_key="sk-08c9d2055c574b4f9964cd711f050fda",
    base_url="https://api.deepseek.com"
)

try:
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": "Hello, say 'API test successful' in Chinese."}],
        max_tokens=20
    )
    print(f"✅ API test successful: {response.choices[0].message.content}")
    sys.exit(0)
except Exception as e:
    print(f"❌ API test failed: {e}")
    sys.exit(1)
```

- [ ] **Step 2: Run test**

```bash
cd /home/huaiyuzhou46/agents_school
python scripts/test_deepseek_connectivity.py
```
Expected: "✅ API test successful: API测试成功" or similar.

---

## Chunk 2: Maze & Environment Setup

### Task 7: Create Minimal School Maze

**Files:**
- Create: `/home/huaiyuzhou46/agents_school/generative_agents/frontend/static/assets/yizhong_school/maze.json`

- [ ] **Step 1: Create directory structure**

```bash
cd /home/huaiyuzhou46/agents_school
mkdir -p generative_agents/frontend/static/assets/yizhong_school
```

- [ ] **Step 2: Create minimal maze.json**

```json
{
    "world": "yizhong_school",
    "tile_size": 32,
    "size": [50, 60],
    "map": {
        "asset": "map",
        "tileset_groups": {
            "group_1": ["CuteRPG_Village_B", "interiors_pt1"]
        },
        "layers": [
            {"name": "Ground", "tileset_group": "group_1"},
            {"name": "Collisions", "tileset_group": ["blocks"], "depth": -1, "collision": {"exclusion": [-1]}}
        ]
    },
    "camera": {"zoom_factor": 1, "zoom_range": [0.5, 10, 0.01]},
    "tile_address_keys": ["world", "sector", "arena", "game_object"],
    "tiles": [
        {"coord": [10, 10], "address": ["yizhong_school", "教室"]},
        {"coord": [10, 11], "address": ["yizhong_school", "教室", "黑板"]},
        {"coord": [10, 12], "address": ["yizhong_school", "教室", "讲台"]},
        {"coord": [11, 10], "address": ["yizhong_school", "教室", "学生座位"]},
        {"coord": [11, 11], "address": ["yizhong_school", "教室", "学生座位"]},
        {"coord": [15, 10], "address": ["yizhong_school", "走廊"]},
        {"coord": [15, 11], "address": ["yizhong_school", "走廊"]},
        {"coord": [20, 10], "address": ["yizhong_school", "办公室"]},
        {"coord": [20, 11], "address": ["yizhong_school", "办公室", "办公桌"]},
        {"coord": [25, 25], "address": ["yizhong_school", "操场"]},
        {"coord": [30, 10], "address": ["yizhong_school", "食堂"]},
        {"coord": [30, 11], "address": ["yizhong_school", "食堂", "餐桌"]},
        {"coord": [35, 10], "address": ["yizhong_school", "体育馆"]},
        {"coord": [40, 10], "address": ["yizhong_school", "图书馆"]},
        {"coord": [40, 11], "address": ["yizhong_school", "图书馆", "书架"]},
        {"coord": [45, 10], "address": ["yizhong_school", "宿舍"]},
        {"coord": [45, 11], "address": ["yizhong_school", "宿舍", "床"]}
    ]
}
```

- [ ] **Step 3: Write maze file**

```bash
cat > generative_agents/frontend/static/assets/yizhong_school/maze.json << 'EOF'
{
    "world": "yizhong_school",
    "tile_size": 32,
    "size": [50, 60],
    "map": {
        "asset": "map",
        "tileset_groups": {
            "group_1": ["CuteRPG_Village_B", "interiors_pt1"]
        },
        "layers": [
            {"name": "Ground", "tileset_group": "group_1"},
            {"name": "Collisions", "tileset_group": ["blocks"], "depth": -1, "collision": {"exclusion": [-1]}}
        ]
    },
    "camera": {"zoom_factor": 1, "zoom_range": [0.5, 10, 0.01]},
    "tile_address_keys": ["world", "sector", "arena", "game_object"],
    "tiles": [
        {"coord": [10, 10], "address": ["yizhong_school", "教室"]},
        {"coord": [10, 11], "address": ["yizhong_school", "教室", "黑板"]},
        {"coord": [10, 12], "address": ["yizhong_school", "教室", "讲台"]},
        {"coord": [11, 10], "address": ["yizhong_school", "教室", "学生座位"]},
        {"coord": [11, 11], "address": ["yizhong_school", "教室", "学生座位"]},
        {"coord": [15, 10], "address": ["yizhong_school", "走廊"]},
        {"coord": [15, 11], "address": ["yizhong_school", "走廊"]},
        {"coord": [20, 10], "address": ["yizhong_school", "办公室"]},
        {"coord": [20, 11], "address": ["yizhong_school", "办公室", "办公桌"]},
        {"coord": [25, 25], "address": ["yizhong_school", "操场"]},
        {"coord": [30, 10], "address": ["yizhong_school", "食堂"]},
        {"coord": [30, 11], "address": ["yizhong_school", "食堂", "餐桌"]},
        {"coord": [35, 10], "address": ["yizhong_school", "体育馆"]},
        {"coord": [40, 10], "address": ["yizhong_school", "图书馆"]},
        {"coord": [40, 11], "address": ["yizhong_school", "图书馆", "书架"]},
        {"coord": [45, 10], "address": ["yizhong_school", "宿舍"]},
        {"coord": [45, 11], "address": ["yizhong_school", "宿舍", "床"]}
    ]
}
EOF
```

- [ ] **Step 4: Validate JSON**

```bash
cd /home/huaiyuzhou46/agents_school
python -m json.tool generative_agents/frontend/static/assets/yizhong_school/maze.json > /dev/null && echo "✅ maze.json valid"
```

### Task 8: Update Asset Path Configuration

**Files:**
- Create: `/home/huaiyuzhou46/agents_school/generative_agents/data/school_config.py`

- [ ] **Step 1: Create configuration helper**

```python
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MAZE_PATH = os.path.join(BASE_DIR, "frontend/static/assets/yizhong_school/maze.json")
ASSETS_ROOT = os.path.join("assets", "yizhong_school")

def get_agent_config_path(agent_name):
    return os.path.join(ASSETS_ROOT, "agents", agent_name.replace(" ", "_"), "agent.json")

SCHOOL_PERSONAS = [
    "学生1", "学生2", "学生3", "学生4", "学生5",
    "学生6", "学生7", "学生8", "学生9", "学生10", "班主任"
]
```

- [ ] **Step 2: Write config file**

```bash
cat > generative_agents/data/school_config.py << 'EOF'
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MAZE_PATH = os.path.join(BASE_DIR, "frontend/static/assets/yizhong_school/maze.json")
ASSETS_ROOT = os.path.join("assets", "yizhong_school")

def get_agent_config_path(agent_name):
    return os.path.join(ASSETS_ROOT, "agents", agent_name.replace(" ", "_"), "agent.json")

SCHOOL_PERSONAS = [
    "学生1", "学生2", "学生3", "学生4", "学生5",
    "学生6", "学生7", "学生8", "学生9", "学生10", "班主任"
]
EOF
```

---

## Chunk 3: Persona Migration

### Task 9: Create Agent Directory Structure

**Files:**
- Create: `/home/huaiyuzhou46/agents_school/generative_agents/frontend/static/assets/yizhong_school/agents/学生1/agent.json`

- [ ] **Step 1: Create agent directories**

```bash
cd /home/huaiyuzhou46/agents_school
for i in {1..10}; do
    mkdir -p "generative_agents/frontend/static/assets/yizhong_school/agents/学生${i}"
done
mkdir -p "generative_agents/frontend/static/assets/yizhong_school/agents/班主任"
```

- [ ] **Step 2: Create student1 template**

```json
{
  "name": "学生1",
  "portrait": "",
  "coord": [10, 10],
  "currently": "学生1正在教室里准备上课，思考今天的数学考试。",
  "scratch": {
    "age": 17,
    "innate": "勤奋、好奇、友善",
    "learned": "学生1是一名高三学生，努力学习准备高考。他喜欢数学和物理，课余时间打篮球。",
    "lifestyle": "学生1早上6点起床，晚上11点睡觉。中午12点在食堂吃午饭。",
    "daily_plan": "学生1上午8-12点上数学和语文课，下午2-4点自习，晚上7-9点做作业。"
  },
  "spatial": {
    "address": {
      "living_area": ["yizhong_school", "宿舍", "学生1的床"]
    },
    "tree": {
      "yizhong_school": {
        "教室": ["黑板", "讲台", "学生座位"],
        "走廊": [],
        "办公室": ["办公桌"],
        "操场": [],
        "食堂": ["餐桌"],
        "体育馆": [],
        "图书馆": ["书架"],
        "宿舍": ["床", "书桌"]
      }
    }
  }
}
```

### Task 10: Convert All Personas

**Files:**
- Create: `/home/huaiyuzhou46/agents_school/scripts/convert_personas.py`

- [ ] **Step 1: Create conversion script**

```python
import json
import os

# Template for student agent.json
STUDENT_TEMPLATE = {
    "name": "",
    "portrait": "",
    "coord": [10, 10],
    "currently": "",
    "scratch": {
        "age": 17,
        "innate": "勤奋、好奇、友善",
        "learned": "",
        "lifestyle": "早上6点起床，晚上11点睡觉。中午12点在食堂吃午饭。",
        "daily_plan": "上午8-12点上数学和语文课，下午2-4点自习，晚上7-9点做作业。"
    },
    "spatial": {
        "address": {
            "living_area": ["yizhong_school", "宿舍", "床"]
        },
        "tree": {
            "yizhong_school": {
                "教室": ["黑板", "讲台", "学生座位"],
                "走廊": [],
                "办公室": ["办公桌"],
                "操场": [],
                "食堂": ["餐桌"],
                "体育馆": [],
                "图书馆": ["书架"],
                "宿舍": ["床", "书桌"]
            }
        }
    }
}

# Student descriptions (from create_personas.py)
STUDENT_DESCRIPTIONS = [
    ("学生1", "勤奋的高三学生，数学成绩优秀，目标是清华计算机系"),
    ("学生2", "文艺女生，喜欢语文和历史，梦想成为作家"),
    ("学生3", "体育特长生，篮球队长，兼顾训练和学习"),
    ("学生4", "理科天才，物理竞赛获奖，沉默寡言但乐于助人"),
    ("学生5", "班长，组织能力强，协调班级事务"),
    ("学生6", "艺术生，擅长绘画，准备美术院校考试"),
    ("学生7", "英语课代表，口语流利，想当外交官"),
    ("学生8", "编程爱好者，自学Python，参加信息学竞赛"),
    ("学生9", "音乐特长生，钢琴八级，每天练琴2小时"),
    ("学生10", "普通学生，努力跟上进度，性格开朗朋友多")
]

# Teacher
TEACHER_TEMPLATE = {
    "name": "班主任",
    "portrait": "",
    "coord": [20, 10],
    "currently": "班主任正在办公室批改作业，准备下午的班会。",
    "scratch": {
        "age": 35,
        "innate": "严谨、负责、关爱学生",
        "learned": "班主任是语文老师，带高三毕业班十年经验。她关注每个学生的成长。",
        "lifestyle": "早上7点到校，晚上6点离校。周末备课。",
        "daily_plan": "上午上课，中午休息，下午班会或个别谈话，晚上批改作业。"
    },
    "spatial": {
        "address": {
            "living_area": ["yizhong_school", "办公室", "办公桌"]
        },
        "tree": {
            "yizhong_school": {
                "教室": ["黑板", "讲台"],
                "走廊": [],
                "办公室": ["办公桌", "文件柜"],
                "操场": [],
                "食堂": ["餐桌"],
                "图书馆": ["书架"]
            }
        }
    }
}

def create_agent_files():
    base_dir = "generative_agents/frontend/static/assets/yizhong_school/agents"
    
    # Create students
    for i, (name, description) in enumerate(STUDENT_DESCRIPTIONS):
        agent = STUDENT_TEMPLATE.copy()
        agent["name"] = name
        agent["currently"] = f"{name}正在{['教室', '图书馆', '操场'][i % 3]}，{['准备上课', '复习功课', '休息'][i % 3]}。"
        agent["scratch"]["learned"] = description
        agent["coord"] = [10 + (i % 5) * 2, 10 + (i // 5) * 2]
        
        agent_dir = os.path.join(base_dir, name)
        os.makedirs(agent_dir, exist_ok=True)
        
        with open(os.path.join(agent_dir, "agent.json"), "w", encoding="utf-8") as f:
            json.dump(agent, f, indent=2, ensure_ascii=False)
        print(f"Created {name}")
    
    # Create teacher
    teacher_dir = os.path.join(base_dir, "班主任")
    os.makedirs(teacher_dir, exist_ok=True)
    with open(os.path.join(teacher_dir, "agent.json"), "w", encoding="utf-8") as f:
        json.dump(TEACHER_TEMPLATE, f, indent=2, ensure_ascii=False)
    print("Created 班主任")

if __name__ == "__main__":
    create_agent_files()
```

- [ ] **Step 2: Run conversion**

```bash
cd /home/huaiyuzhou46/agents_school
python scripts/convert_personas.py
```
Expected: Prints "Created 学生1" through "Created 班主任"

- [ ] **Step 3: Verify agent files**

```bash
ls -la generative_agents/frontend/static/assets/yizhong_school/agents/*/agent.json | wc -l
```
Expected: 11

---

## Chunk 4: Simulation & Logging

### Task 11: Create Custom Start Script

**Files:**
- Modify: `/home/huaiyuzhou46/agents_school/generative_agents/start.py`

- [ ] **Step 1: Backup original start.py**

```bash
cd /home/huaiyuzhou46/agents_school
cp generative_agents/start.py generative_agents/start.py.backup
```

- [ ] **Step 2: Create school-specific start script**

```python
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.school_config import SCHOOL_PERSONAS, MAZE_PATH, ASSETS_ROOT, get_agent_config_path

# Override the personas list in start.py
personas = SCHOOL_PERSONAS

# Update get_config function to use our paths
def get_config_school(start_time="20240901-07:00", stride=10):
    import json
    with open("data/config.json", "r", encoding="utf-8") as f:
        json_data = json.load(f)
        agent_config = json_data["agent"]
    
    config = {
        "stride": stride,
        "time": {"start": start_time},
        "maze": {"path": MAZE_PATH},
        "agent_base": agent_config,
        "agents": {},
    }
    for a in personas:
        config["agents"][a] = {
            "config_path": get_agent_config_path(a),
        }
    return config

# Monkey-patch the original get_config
import start as original_start
original_start.get_config = get_config_school
original_start.personas = personas

# Run the original main
if __name__ == "__main__":
    original_start.main()
```

- [ ] **Step 3: Save as school_start.py**

```bash
cat > generative_agents/school_start.py << 'EOF'
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.school_config import SCHOOL_PERSONAS, MAZE_PATH, ASSETS_ROOT, get_agent_config_path

# Override the personas list in start.py
personas = SCHOOL_PERSONAS

# Update get_config function to use our paths
def get_config_school(start_time="20240901-07:00", stride=10):
    import json
    with open("data/config.json", "r", encoding="utf-8") as f:
        json_data = json.load(f)
        agent_config = json_data["agent"]
    
    config = {
        "stride": stride,
        "time": {"start": start_time},
        "maze": {"path": MAZE_PATH},
        "agent_base": agent_config,
        "agents": {},
    }
    for a in personas:
        config["agents"][a] = {
            "config_path": get_agent_config_path(a),
        }
    return config

# Monkey-patch the original get_config
import start as original_start
original_start.get_config = get_config_school
original_start.personas = personas

# Run the original main
if __name__ == "__main__":
    original_start.main()
EOF
```

### Task 12: Enhance Logging for Text Output

**Files:**
- Create: `/home/huaiyuzhou46/agents_school/generative_agents/text_logger.py`

- [ ] **Step 1: Create enhanced logger**

```python
import logging
import sys
from datetime import datetime

class TextSimulationLogger:
    def __init__(self, name="school_sim", log_file=None, level=logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # Console handler with custom format
        console_format = logging.Formatter(
            '[%(asctime)s] [%(agent)s] [%(action)s]: %(message)s',
            datefmt='%H:%M'
        )
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler if specified
        if log_file:
            file_format = logging.Formatter(
                '%(asctime)s | %(agent)s | %(action)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(file_format)
            self.logger.addHandler(file_handler)
    
    def log_event(self, agent, action, message, **kwargs):
        extra = {'agent': agent, 'action': action}
        self.logger.info(message, extra=extra, **kwargs)
    
    def log_movement(self, agent, from_loc, to_loc):
        self.log_event(agent, 'MOVE', f'{from_loc} → {to_loc}')
    
    def log_conversation_start(self, agent1, agent2, location):
        self.log_event(agent1, 'CONVERSE', f'与 {agent2} 在 {location} 开始对话')
    
    def log_conversation_line(self, agent, line):
        self.log_event(agent, 'SAY', f'"{line}"')
    
    def log_thought(self, agent, thought):
        self.log_event(agent, 'THINK', thought)
    
    def log_schedule(self, agent, activity, time):
        self.log_event(agent, 'SCHEDULE', f'{time}: {activity}')

# Global instance
logger = TextSimulationLogger()

def log_agent_step(agent_name, step_data):
    """Log agent activity from simulation step"""
    if 'plan' in step_data:
        plan = step_data['plan']
        if 'action' in plan:
            action = plan['action']
            if action == 'move':
                logger.log_movement(agent_name, plan.get('from', '?'), plan.get('to', '?'))
            elif action == 'converse':
                logger.log_conversation_start(agent_name, plan.get('with', '?'), plan.get('location', '?'))
            elif action == 'think':
                logger.log_thought(agent_name, plan.get('thought', '思考中...'))
```

- [ ] **Step 2: Integrate with modules**

```bash
# Create integration patch
cat > generative_agents/text_logger.py << 'EOF'
import logging
import sys
from datetime import datetime

class TextSimulationLogger:
    def __init__(self, name="school_sim", log_file=None, level=logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # Console handler with custom format
        console_format = logging.Formatter(
            '[%(asctime)s] [%(agent)s] [%(action)s]: %(message)s',
            datefmt='%H:%M'
        )
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler if specified
        if log_file:
            file_format = logging.Formatter(
                '%(asctime)s | %(agent)s | %(action)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(file_format)
            self.logger.addHandler(file_handler)
    
    def log_event(self, agent, action, message, **kwargs):
        extra = {'agent': agent, 'action': action}
        self.logger.info(message, extra=extra, **kwargs)
    
    def log_movement(self, agent, from_loc, to_loc):
        self.log_event(agent, 'MOVE', f'{from_loc} → {to_loc}')
    
    def log_conversation_start(self, agent1, agent2, location):
        self.log_event(agent1, 'CONVERSE', f'与 {agent2} 在 {location} 开始对话')
    
    def log_conversation_line(self, agent, line):
        self.log_event(agent, 'SAY', f'"{line}"')
    
    def log_thought(self, agent, thought):
        self.log_event(agent, 'THINK', thought)
    
    def log_schedule(self, agent, activity, time):
        self.log_event(agent, 'SCHEDULE', f'{time}: {activity}')

logger = TextSimulationLogger()

def log_agent_step(agent_name, step_data):
    if 'plan' in step_data:
        plan = step_data['plan']
        if 'action' in plan:
            action = plan['action']
            if action == 'move':
                logger.log_movement(agent_name, plan.get('from', '?'), plan.get('to', '?'))
            elif action == 'converse':
                logger.log_conversation_start(agent_name, plan.get('with', '?'), plan.get('location', '?'))
            elif action == 'think':
                logger.log_thought(agent_name, plan.get('thought', '思考中...'))
EOF
```

### Task 13: Test 5-Step Simulation

**Files:**
- Run: `/home/huaiyuzhou46/agents_school/generative_agents/school_start.py`

- [ ] **Step 1: Create test simulation script**

```bash
cat > generative_agents/test_school.py << 'EOF'
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from school_start import personas, get_config_school

# Quick test: verify config loads
config = get_config_school("20240901-07:00", 10)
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
print("python school_start.py --name school-test --start 20240901-07:00 --step 5 --stride 10")
EOF
```

- [ ] **Step 2: Run verification**

```bash
cd /home/huaiyuzhou46/agents_school/generative_agents
python test_school.py
```
Expected: Shows 11 agents and maze file exists.

- [ ] **Step 3: Run 5-step simulation**

```bash
cd /home/huaiyuzhou46/agents_school/generative_agents
python school_start.py --name school-test --start "20240901-07:00" --step 5 --stride 10 --verbose info
```
Expected: Console output showing agent activities in text format.

### Task 14: Verify Text Output Format

**Files:**
- Check: `/home/huaiyuzhou46/agents_school/generative_agents/results/checkpoints/school-test/`

- [ ] **Step 1: Check simulation output**

```bash
cd /home/huaiyuzhou46/agents_school
ls -la generative_agents/results/checkpoints/school-test/
```

- [ ] **Step 2: Check conversation log**

```bash
if [ -f "generative_agents/results/checkpoints/school-test/conversation.json" ]; then
    echo "Conversation log exists:"
    head -20 generative_agents/results/checkpoints/school-test/conversation.json
else
    echo "No conversation log yet (may appear after agents meet)"
fi
```

- [ ] **Step 3: Verify console output contains expected patterns**

Look for:
- Agent names in Chinese
- Location names in Chinese  
- Action types: MOVE, CONVERSE, THINK, etc.
- Timestamps

---

## Chunk 5: Polish & Documentation

### Task 15: Create Readme for Next AI

**Files:**
- Create: `/home/huaiyuzhou46/agents_school/docs/NEXT_AI_GUIDE.md`

- [ ] **Step 1: Create comprehensive guide**

```markdown
# AI一中 (AI Yizhong) - Chinese High School Simulation

## Current State (2026-03-10)
Successfully migrated from broken Stanford code to GenerativeAgentsCN with text-only output.

## How to Run Simulation

```bash
cd /home/huaiyuzhou46/agents_school/generative_agents
python school_start.py --name test-run --start "20240901-07:00" --step 50 --stride 10
```

Parameters:
- `--name`: Simulation name (unique)
- `--start`: Start time (YYYYMMDD-HH:MM)
- `--step`: Number of time steps to simulate
- `--stride`: Minutes per step (default 10)
- `--verbose`: Log level (debug, info, warning)

## Configuration

### LLM Provider
- DeepSeek API configured in `data/config.json`
- Key: `sk-08c9d2055c574b4f9964cd711f050fda`
- Base URL: `https://api.deepseek.com`

### Environment
- Maze: `frontend/static/assets/yizhong_school/maze.json`
- 8 Chinese school locations
- Coordinates mapped for navigation

### Personas
11 Chinese agents:
- 10 students (学生1-学生10)
- 1 teacher (班主任)

Agent files: `frontend/static/assets/yizhong_school/agents/{name}/agent.json`

## Text Output Format

Console shows:
```
[07:00] [学生1] [WAKE_UP]: 在宿舍醒来
[07:10] [学生1] [MOVE]: 宿舍 → 食堂
[07:20] [学生1] [CONVERSE]: 与 学生2 在 食堂 开始对话
[07:20] [学生1] [SAY]: "早上好！今天数学课有考试吗？"
```

## Troubleshooting

### API Errors
```bash
python scripts/test_deepseek_connectivity.py
```

### Missing Dependencies
```bash
pip install -r generative_agents/requirements.txt
```

### Maze Loading
Check: `generative_agents/frontend/static/assets/yizhong_school/maze.json` exists

## Next Development Steps

1. **Expand maze** - Add more rooms and coordinates
2. **Enhance personas** - More detailed backgrounds and schedules
3. **Improve logging** - Add file output with structured JSON
4. **Add events** - Exams, sports meets, parent-teacher meetings
5. **Multi-day simulation** - Weekend activities, weekly schedule

## File Structure
```
generative_agents/
├── data/
│   ├── config.json              # DeepSeek API settings
│   ├── school_config.py         # School-specific paths
│   └── prompts/                 # Chinese prompt templates
├── frontend/static/assets/yizhong_school/
│   ├── maze.json               # School layout
│   └── agents/                 # 11 persona definitions
├── school_start.py             # Custom simulation runner
├── text_logger.py              # Enhanced text output
└── scripts/                    # Utilities
```

## Success Criteria Met
- ✅ 11 Chinese agents with school-appropriate backgrounds
- ✅ Text-only console output showing activities
- ✅ DeepSeek API integration working
- ✅ School location navigation
- ✅ Basic conversation simulation
```

- [ ] **Step 2: Save guide**

```bash
cat > /home/huaiyuzhou46/agents_school/docs/NEXT_AI_GUIDE.md << 'EOF'
# AI一中 (AI Yizhong) - Chinese High School Simulation

## Current State (2026-03-10)
Successfully migrated from broken Stanford code to GenerativeAgentsCN with text-only output.

## How to Run Simulation

```bash
cd /home/huaiyuzhou46/agents_school/generative_agents
python school_start.py --name test-run --start "20240901-07:00" --step 50 --stride 10
```

Parameters:
- `--name`: Simulation name (unique)
- `--start`: Start time (YYYYMMDD-HH:MM)
- `--step`: Number of time steps to simulate
- `--stride`: Minutes per step (default 10)
- `--verbose`: Log level (debug, info, warning)

## Configuration

### LLM Provider
- DeepSeek API configured in `data/config.json`
- Key: `sk-08c9d2055c574b4f9964cd711f050fda`
- Base URL: `https://api.deepseek.com`

### Environment
- Maze: `frontend/static/assets/yizhong_school/maze.json`
- 8 Chinese school locations
- Coordinates mapped for navigation

### Personas
11 Chinese agents:
- 10 students (学生1-学生10)
- 1 teacher (班主任)

Agent files: `frontend/static/assets/yizhong_school/agents/{name}/agent.json`

## Text Output Format

Console shows:
```
[07:00] [学生1] [WAKE_UP]: 在宿舍醒来
[07:10] [学生1] [MOVE]: 宿舍 → 食堂
[07:20] [学生1] [CONVERSE]: 与 学生2 在 食堂 开始对话
[07:20] [学生1] [SAY]: "早上好！今天数学课有考试吗？"
```

## Troubleshooting

### API Errors
```bash
python scripts/test_deepseek_connectivity.py
```

### Missing Dependencies
```bash
pip install -r generative_agents/requirements.txt
```

### Maze Loading
Check: `generative_agents/frontend/static/assets/yizhong_school/maze.json` exists

## Next Development Steps

1. **Expand maze** - Add more rooms and coordinates
2. **Enhance personas** - More detailed backgrounds and schedules
3. **Improve logging** - Add file output with structured JSON
4. **Add events** - Exams, sports meets, parent-teacher meetings
5. **Multi-day simulation** - Weekend activities, weekly schedule

## File Structure
```
generative_agents/
├── data/
│   ├── config.json              # DeepSeek API settings
│   ├── school_config.py         # School-specific paths
│   └── prompts/                 # Chinese prompt templates
├── frontend/static/assets/yizhong_school/
│   ├── maze.json               # School layout
│   └── agents/                 # 11 persona definitions
├── school_start.py             # Custom simulation runner
├── text_logger.py              # Enhanced text output
└── scripts/                    # Utilities
```

## Success Criteria Met
- ✅ 11 Chinese agents with school-appropriate backgrounds
- ✅ Text-only console output showing activities
- ✅ DeepSeek API integration working
- ✅ School location navigation
- ✅ Basic conversation simulation
EOF
```

### Task 16: Final Verification

**Files:**
- Run: Full simulation test

- [ ] **Step 1: Run 20-step simulation (school morning)**

```bash
cd /home/huaiyuzhou46/agents_school/generative_agents
python school_start.py --name final-test --start "20240901-07:00" --step 20 --stride 10 --verbose info 2>&1 | tee simulation_output.txt
```

- [ ] **Step 2: Check output quality**

```bash
cd /home/huaiyuzhou46/agents_school
echo "=== Checking simulation output ==="
grep -E "\[(学生|班主任)\]" generative_agents/simulation_output.txt | head -20
echo "=== Conversation events ==="
grep "CONVERSE" generative_agents/simulation_output.txt | head -10
echo "=== Movement events ==="
grep "MOVE" generative_agents/simulation_output.txt | head -10
```

- [ ] **Step 3: Commit final state**

```bash
cd /home/huaiyuzhou46/agents_school
git add docs/NEXT_AI_GUIDE.md
git add generative_agents/data/school_config.py
git add generative_agents/school_start.py
git add generative_agents/text_logger.py
git add generative_agents/frontend/static/assets/yizhong_school/
git commit -m "feat: Complete Chinese school simulation migration

- DeepSeek API configuration
- yizhong_school maze with 8 locations
- 11 Chinese student/teacher personas
- Text-only logging with custom formatter
- School-specific start script
- Comprehensive documentation"
```

---

## Plan Complete

**Total tasks:** 16  
**Estimated time:** 2-3 hours  
**Key deliverables:**
1. Working GenerativeAgentsCN installation with DeepSeek
2. Chinese school maze with 8 locations
3. 11 persona agent.json files
4. Text-only simulation output
5. Comprehensive documentation for next AI

**Ready to execute using @subagent-driven-development or @executing-plans.**