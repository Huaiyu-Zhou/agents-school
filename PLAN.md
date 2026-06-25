# AI一中 (AI Yizhong) - Adaptation Plan (Historical)

> **Note:** This is the original adaptation plan for Stanford's Generative Agents project. The project has since migrated to GenerativeAgentsCN framework. This document is kept for historical reference.

## Overview

Original plan to adapt Stanford Generative Agents project for Chinese high school simulation.

## Configuration

| Setting | Value |
|---------|-------|
| Students | 10 |
| Teacher | 1 |
| Language | Chinese |
| Time scale | Same as Stanford (10 sec/step) |
| Start type | Fresh (empty memories) |

---

## Step 1: Create Environment

**Source**: `generative_agents/environment/frontend_server/storage/base_the_ville_n25`
**Target**: `generative_agents/environment/frontend_server/storage/base_yizhong_school`

### Files to modify:

1. `reverie/meta.json` - Simulation config
2. `env_matrix/maze_meta_info.json` - World metadata  
3. `env_matrix/maze/collision_maze.csv` - Map layout
4. `env_matrix/special_blocks/*.csv` - Location definitions

### Locations (replacing town locations):

| Original | New (Chinese) |
|----------|---------------|
| house | 教室 |
| cafe | 食堂 |
| office | 办公室 |
| park | 操场 |
| market | 小卖部 |
| gym | 体育馆 |
| school | (remove) |

---

## Step 2: Create Bootstrap Memories

**Folder**: `storage/base_yizhong_school/personas/`

### Personas to create:

1. **班主任** - Teacher (严厉型)
2. **学生1** - Student (内向高敏)
3. **学生2** - Student (外向稳定)
4. **学生3** - Student (摆烂型)
5. **学生4** - Student (焦虑型)
6. **学生5** - Student (random)
7. **学生6** - Student (random)
8. **学生7** - Student (random)
9. **学生8** - Student (random)
10. **学生9** - Student (random)
11. **学生10** - Student (random)

### Each persona needs:

1. `scratch.json` - Profile, daily schedule, settings
2. `spatial_memory.json` - School layout
3. `associative_memory/` - Empty (nodes.json, kw_strength.json, embeddings.json)

### Scratch.json template fields:

- `name`: "学生1"
- `daily_plan_req`: "学生1今天要上课，做作业，准备考试"
- `lifestyle`: "学生1每天6:30起床，7:00早读，白天上课，晚上自习，22:00睡觉"
- `innate`: personality traits
- `learned`: "学生1是高三火箭班学生，擅长数学"
- `currently`: current status
- `living_area`: "一中:教学楼:高三(1)班"

---

## Step 3: Translate Prompts

**Source**: `generative_agents/reverie/backend_server/persona/prompt_template/v3_ChatGPT/`
**Target**: Same folder (overwrite with Chinese versions)

### Key prompts to translate (~50 files):

#### Planning (核心)
- `daily_planning_v6.txt` → 每日计划
- `generate_hourly_schedule_v2.txt` →  hourly schedule
- `new_daily_plan_v1.txt` → new day plan
- `new_decomp_schedule_v1.txt` → decompose schedule
- `next_step_scheduling_v3.txt` → next step

#### Perception (感知)
- `poignancy_event_v1.txt` → event importance
- `poignancy_thought_v1.txt` → thought importance
- `poignancy_chat_v1.txt` → chat importance
- `generate_event_triple_v1.txt` → event S-P-O

#### Action (行动)
- `action_location_sector_v2.txt` → where to go
- `action_object_v2.txt` → what object
- `action_location_object_v1.txt` → location + object

#### Conversation (对话)
- `create_conversation_v2.txt` → start chat
- `generate_next_convo_line_v1.txt` → next line
- `decide_to_talk_v2.txt` → decide to talk

#### Reflection (反思)
- `insight_and_evidence_v1.txt` → generate insights
- `interpret_day_v1.txt` → summarize day

#### Other
- `wake_up_hour_v1.txt` → wake time
- `bed_hour_v1.txt` → sleep time
- `summarize_day_v1.txt` → daily summary
- `get_keywords_v1.txt` → extract keywords
- `keyword_to_thoughts_v1.txt` → thoughts from keywords

### Translation rules:

1. Keep same template structure (`{variable}`)
2. Translate instructions to Chinese
3. Replace context: "town" → "学校", "home" → "宿舍", "work" → "上课"
4. Keep output format in English (for parsing)

---

## Step 4: Update Configuration

### reverie/meta.json:

```json
{
  "fork_sim_code": "base_yizhong_school",
  "start_date": "September 1, 2024",
  "curr_time": "September 1, 2024, 00:00:00",
  "sec_per_step": 10,
  "maze_name": "yizhong_school",
  "persona_names": [
    "学生1", "学生2", "学生3", "学生4", "学生5",
    "学生6", "学生7", "学生8", "学生9", "学生10", "班主任"
  ],
  "step": 0
}
```

### Path configurations in code:

Check `global_methods.py` or utils for `fs_storage` path.

---

## Step 5: Test

Run 1 day simulation:
- Verify agents spawn correctly
- Verify cognitive cycle works
- Verify Chinese prompts work
- Check for errors

---

## File Structure (Final)

```
generative_agents/
├── reverie/
│   └── backend_server/
│       ├── reverie.py           # Main loop (no change)
│       ├── maze.py             # World map (may need updates)
│       ├── persona/
│       │   ├── persona.py       # Agent class (no change)
│       │   ├── cognitive_modules/
│       │   │   ├── perceive.py  # No change
│       │   │   ├── retrieve.py  # No change  
│       │   │   ├── plan.py      # No change
│       │   │   ├── execute.py   # May need tweaks
│       │   │   ├── converse.py  # No change
│       │   │   └── reflect.py   # No change
│       │   └── memory_structures/  # No change
│       └── persona/prompt_template/
│           └── v3_ChatGPT/     # TRANSLATED TO CHINESE
│
└── environment/
    └── frontend_server/
        └── storage/
            └── base_yizhong_school/  # NEW
                ├── reverie/meta.json
                ├── env_matrix/
                │   ├── maze_meta_info.json
                │   ├── maze/
                │   └── special_blocks/
                └── personas/
                    ├── 学生1/
                    ├── 学生2/
                    │   ...
                    └── 班主任/
```

---

## Estimated Work

| Task | Files | Effort |
|------|-------|--------|
| Environment | ~5 | Medium |
| Bootstrap memories | 11 | Medium |
| Prompts | ~50 | High |
| Config | 2 | Low |
| Test/Debug | - | Medium |

---

## Next Steps

1. Create `base_yizhong_school` environment folder
2. Modify maze files for school layout
3. Create persona bootstrap memories
4. Translate key prompts
5. Test simulation
