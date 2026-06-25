# Chinese High School Simulation - Text-Only Migration

> **Status:** Migration completed March 14, 2026. Issues remain with embedding model caching and vector store operations.

## Overview
Migrated from the broken Stanford Generative Agents codebase to the modern, Chinese-localized GenerativeAgentsCN project, preserving our authentic yizhong_school environment and personas while focusing exclusively on text output (no frontend visualization).

**Date:** 2026-03-10  
**Updated:** 2026-03-14  
**Current Status:** See updated [AI_WORKFLOW_SUMMARY.md](../../../AI_WORKFLOW_SUMMARY.md)

## Goals ✅

### Primary
1. **Working simulation** - Get a running simulation of Chinese high school students within 1-2 sessions
2. **Text-only output** - Console/log output showing agent activities, conversations, thoughts
3. **Authentic environment** - Preserve yizhong_school locations and our 10 students + teacher personas
4. **Modern architecture** - Use GenerativeAgentsCN's refactored codebase (wonderland)
5. **DeepSeek integration** - Configure LLM provider with existing API key

### Secondary
6. **Chinese prompts** - Leverage project's fully translated prompt templates
7. **Maintainability** - Establish clean foundation for future experiments
8. **Minimal dependencies** - Avoid unnecessary frontend assets

## Non-Goals ❌

1. **Frontend visualization** - No browser-based replay, map rendering, or visual interface
2. **Asset conversion** - Don't convert complex Tiled maps or visual sprites
3. **Real-time interaction** - No user intervention during simulation
4. **Multi-session persistence** - Basic checkpointing sufficient

## Architecture

### System Components
```
generative_agents/              # New project root
├── data/
│   ├── config.json            # DeepSeek API configuration
│   └── prompts/              # Chinese prompt templates
├── modules/                  # Core engine (agents, maze, LLM)
├── frontend/                # (Optional, minimal static assets)
├── start.py                 # Simulation runner
├── compress.py              # Data post-processor
└── replay.py                # (Not used - frontend visualizer)
```

### Text Output Pipeline
```
Simulation (start.py) → Logger → Console/File → Human readable text
                     ↓
              Agent thoughts
              Agent movements  
              Agent conversations
              Schedule execution
```

### Data Flow
1. **Configuration** - Load DeepSeek API, agent personas, maze layout
2. **Simulation Loop** - For each time step (stride minutes):
   - Each agent perceives environment
   - Agent thinks (LLM call) → generates plan
   - Agent executes (movement, conversation)
   - Log activities to console
3. **Checkpointing** - Save state for resume capability

## Components

### 1. Maze Representation
**Minimal maze.json** with Chinese school locations:
- 教室 (classroom)
- 走廊 (corridor)  
- 办公室 (office)
- 操场 (playground)
- 食堂 (cafeteria)
- 体育馆 (gym)
- 图书馆 (library)
- 宿舍 (dormitory)

**Format:** Simple coordinate-based addressing, no complex visual layers.

### 2. Agent Personas
Migrate our existing 11 personas:
- 学生1 through 学生10 (10 students)
- 班主任 (teacher)

**Data structure:** Adapt from current `create_personas.py` output to GenerativeAgentsCN's agent.json format.

### 3. LLM Integration
**Provider:** DeepSeek (OpenAI-compatible API)
**Configuration:** `data/config.json`
```json
"llm": {
  "provider": "openai",
  "model": "deepseek-chat",
  "base_url": "https://api.deepseek.com",
  "api_key": "sk-08c9d2055c574b4f9964cd711f050fda"
}
```

### 4. Text Output Format
**Console logging levels:**
- INFO: Agent movements, conversation starts/ends
- DEBUG: LLM calls, plan generation, memory retrieval
- Custom format: `[TIME] [AGENT] [ACTION]: Details`

**Example:**
```
[09:30] [学生1] [WAKE_UP]: Woke up in dormitory
[09:35] [学生1] [THINK]: Planning schedule - breakfast then class
[09:40] [学生1] [MOVE]: 宿舍 → 食堂
[09:45] [学生1] [CONVERSE] [学生2]: "早上好！今天数学课有考试吗？"
```

## Data Migration

### Assets to Preserve
1. **Persona definitions** - Names, characteristics, schedules
2. **Location names** - Chinese school room names
3. **Spatial memory trees** - Agent knowledge of environment

### Assets to Discard
1. **Visual sprites** - PNG character images
2. **Map tile assets** - RPG Maker graphics
3. **Frontend HTML/CSS/JS** - Browser interface

### Conversion Tasks
1. Create minimal `maze.json` with school coordinates
2. Convert persona data to agent.json format
3. Verify Chinese prompt templates cover our use cases

## Configuration

### LLM Settings
- Provider: openai (DeepSeek compatible)
- Model: deepseek-chat
- Base URL: https://api.deepseek.com
- API Key: From existing utils.py

### Simulation Parameters
- Start time: 2024-09-01 07:00 (school morning)
- Stride: 10 minutes per step
- Steps: 50 (approx 8 hours school day)
- Log level: INFO for user, DEBUG for troubleshooting

### Agent Parameters
- Perception radius: 8 tiles
- Chat iteration limit: 4 turns
- Reflection interval: 1000 steps

## Text Output Specification

### Required Information
1. **Temporal context** - Simulation time
2. **Agent identity** - Which student/teacher
3. **Action type** - MOVE, THINK, CONVERSE, SLEEP, EAT, etc.
4. **Location** - Current and destination
5. **Content** - Dialogue lines, thought processes

### Optional Details
- LLM prompt/response snippets (DEBUG level)
- Memory retrieval results
- Plan generation steps

### Log File Strategy
- Console output for immediate viewing
- File log for later analysis (`logs/simulation-{name}.txt`)
- Structured JSON for programmatic processing

## Implementation Steps

### Phase 1: Foundation (Current Session)
1. Clone GenerativeAgentsCN to temporary location
2. Replace `generative_agents/` directory
3. Install dependencies (`pip install -r requirements.txt`)
4. Configure DeepSeek API in `data/config.json`
5. Test basic connectivity (`python -c "import openai; client = ..."`)

### Phase 2: Environment Setup
6. Create minimal `maze.json` for yizhong_school
7. Map coordinates to Chinese location names
8. Verify maze loads without errors

### Phase 3: Persona Migration  
9. Convert 11 personas to agent.json format
10. Set initial coordinates in school locations
11. Test agent loading and basic perception

### Phase 4: Simulation Test
12. Run 5-step simulation with text output
13. Verify: agents wake, move, think, converse
14. Adjust logging for clarity and completeness

### Phase 5: Polish & Validation
15. Run full school day simulation (50 steps)
16. Check conversation coherence and schedule adherence
17. Document any issues for next session

## Success Criteria

### Minimum Viable
- ✅ Simulation runs without errors
- ✅ Agents display Chinese names and locations
- ✅ Text output shows activities every 10 minutes
- ✅ At least 2 conversations occur between agents
- ✅ Schedule adherence (classes, meals, breaks)

### Target
- ✅ All 11 agents active and distinguishable
- ✅ Natural Chinese dialogue about school topics
- ✅ Location-appropriate activities (library study, gym exercise)
- ✅ Teacher-student interactions

### Stretch
- ✅ Multi-day simulation with overnight dorm activities
- ✅ Exam preparation and study groups
- ✅ Weekend activities variation

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| DeepSeek API rate limits | High | Implement retries, fallback to hash-based embeddings |
| Maze coordinate mapping errors | Medium | Start with minimal 5-location map, expand gradually |
| Persona conversion data loss | Medium | Preserve original JSON as backup, validate field mapping |
| Chinese prompt mismatch | Low | Test core prompts (schedule, conversation) first |
| Performance with 11 agents | Low | Start with 3 agents, scale up |

## Next Steps

1. **Approve this design** - Confirm approach matches expectations
2. **Invoke writing-plans skill** - Create detailed implementation plan
3. **Execute Phase 1** - Clone and configure new project

---

*Continuation of AI一中 (AI Yizhong) project - Chinese high school simulation.*