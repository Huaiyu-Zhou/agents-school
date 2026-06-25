# AI一中 (AI Yizhong) - Chinese High School Simulation

## Current State (2026-03-14)
Successfully migrated from broken Stanford code to GenerativeAgentsCN with text-only output. Fixed DeepSeek embedding compatibility issues by switching to local HuggingFace embeddings.

**⚠️ Current Issues:** 
- Embedding model caching not working properly (each agent loads separate instance)
- Simulation fails with 11 agents after first step (404 errors in vector store)
- Works with only 2 agents for limited steps
- Need to fix embedding cache and diagnose 404 errors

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
- `--verbose`: Log level (debug, info, warn)

## Configuration

### LLM Provider
- DeepSeek API configured in `data/config.json`
- Key: `sk-08c9d2055c574b4f9964cd711f050fda`
- Base URL: `https://api.deepseek.com`

### Embeddings
- Local HuggingFace embeddings using `BAAI/bge-small-zh-v1.5`
- Configured in `data/config.json` under `associate.embedding`
- No API calls needed for embeddings

### Environment
- Maze: `frontend/static/assets/yizhong_school/maze.json`
- 8 Chinese school locations: 教室, 走廊, 办公室, 操场, 食堂, 体育馆, 图书馆, 宿舍
- Coordinates mapped for navigation

### Personas
11 Chinese agents:
- 10 students (学生1-学生10)
- 1 teacher (班主任)

Agent files: `frontend/static/assets/yizhong_school/agents/{name}/agent.json`

## Text Output Format

Console shows agent activities in Chinese:

```
[07:00] [学生1] [WAKE_UP]: 在宿舍醒来
[07:10] [学生1] [MOVE]: 宿舍 → 食堂
[07:20] [学生1] [CONVERSE]: 与 学生2 在 食堂 开始对话
[07:20] [学生1] [SAY]: "早上好！今天数学课有考试吗？"
```

Detailed simulation logs show agent thoughts, movements, and conversations.

## Troubleshooting

### API Errors
```bash
python scripts/test_deepseek_connectivity.py
```

### Missing Dependencies
```bash
pip install -r generative_agents/requirements.txt
pip install sentence-transformers torch transformers  # Additional for embeddings
```

### Maze Loading
Check: `generative_agents/frontend/static/assets/yizhong_school/maze.json` exists

### Python 3 Compatibility
Fixed `dict_values` issue in `modules/maze.py` (converted to list for random.choice)

### Slow Startup
First run downloads HuggingFace embedding model (~100MB). Subsequent runs use cached model.

## Next Development Steps

1. **Expand maze** - Add more rooms and coordinates
2. **Enhance personas** - More detailed backgrounds and schedules
3. **Improve logging** - Add file output with structured JSON
4. **Add events** - Exams, sports meets, parent-teacher meetings
5. **Multi-day simulation** - Weekend activities, weekly schedule
6. **Performance optimization** - Share embedding model across agents
7. **Better text formatting** - Use custom `text_logger.py` for cleaner output

## File Structure

```
generative_agents/
├── data/
│   ├── config.json              # DeepSeek API & embedding settings
│   ├── school_config.py         # School-specific paths
│   └── prompts/                 # Chinese prompt templates
├── frontend/static/assets/yizhong_school/
│   ├── maze.json               # School layout (8 locations)
│   └── agents/                 # 11 persona definitions
├── school_start.py             # Custom simulation runner
├── text_logger.py              # Enhanced text output (available)
├── update_spatial_tree.py      # Utility for fixing spatial trees
└── scripts/                    # Utilities
    ├── test_deepseek_connectivity.py
    └── convert_personas.py
```

## Success Criteria Met

- ✅ 11 Chinese agents with school-appropriate backgrounds
- ✅ Text-only console output showing activities
- ✅ DeepSeek API integration working for LLM
- ✅ Local HuggingFace embeddings for memory
- ✅ School location navigation with Chinese names
- ✅ Basic conversation simulation framework
- ✅ Fixed Python 3 compatibility issues
- ✅ Custom school_start.py for easy execution

## Known Issues

1. **Embedding model caching not working** - Each agent loads embedding model separately (causing memory pressure and 404 errors)
2. **Vector store 404 errors** - `LlamaIndex.add_node() caused an error: Error code: 404` with >2 agents after first step
3. **Limited scalability** - Simulation works with only 2 agents for a few steps
4. **Address mapping complexity** - Spatial tree requires nested `yizhong_school:yizhong_school:` prefix
5. **Verbose logs** - Default logging shows technical details (use `--verbose warn` for cleaner output)

## Quick Start Example

```bash
cd /home/huaiyuzhou46/agents_school/generative_agents
# Test configuration
python test_school.py
# Run morning simulation (5 steps = 50 minutes)
python school_start.py --name morning --start "20240901-07:00" --step 5 --stride 10 --verbose info
```