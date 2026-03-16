# Design: Whole-Day Simulation Tracking System

**Date:** 2026-03-16  
**Author:** AI一中 (AI Yizhong) Simulation Team  
**Status:** Approved

## Overview

This document outlines the design for a 144-step whole-day simulation tracking system for 2 agents (学生1 and 学生2) starting at 08:00 with comprehensive metrics collection across location, activities, decisions, mood, beliefs, and memories. The system generates three parallel outputs: console summary, JSON log, and CSV timeline.

## 1. Simulation Configuration

### Core Parameters
- **Steps**: 144 steps (24 hours at 10-minute stride)
- **Start Time**: "20240901-08:00" (within conversation hours 08:00-21:00)
- **Agents**: 学生1 and 学生2 (positioned in classroom: [15, 20])
- **Stride**: 10 minutes per step
- **Estimated Runtime**: ~8.4 minutes (based on 83.9s for 24 steps)

### Time Advancement Fix
Critical fix required: Ensure `utils.get_timer().forward(stride)` is called after each step to advance simulation time. Current test script line 148 implements this, but validation needed to confirm working correctly.

## 2. Data Collection Schema

### Primary Data Source: agent.abstract()
The Agent class's `abstract()` method provides comprehensive state:
- `name`: Agent identifier
- `currently`: Natural language description of current state
- `tile`: Current location (address, coordinates, objects)
- `status`: Mood/poignancy score (0-100 scale)
- `concepts`: Beliefs/thoughts as {node_id: abstract} mapping
- `chats`: Conversation history
- `action`: Current activity (address, description, start_time, duration)
- `associate`: Memory associations (retrieved, added, removed)
- `schedule`: Daily plan (if scheduled)

### Enhanced Metrics Tracked
1. **Time**: Simulation timestamp after each time advancement
2. **Location Changes**: Movement between steps (from → to)
3. **Decision Triggers**: Why agent changed activities (LLM reasoning)
4. **Conversation Details**: Full dialogue content and participants
5. **Memory Operations**: Concepts retrieved/added each step
6. **Performance**: Step execution time, LLM cache statistics

## 3. Output Formats

### 1. Console Summary (Real-time)
**Format**: Human-readable progress updates every 12 steps (2 hours)
```
--- Step 12/144 (10:00) ---
学生1: 教室 → 正在上课 (poignancy: 45)
学生2: 教室 → 正在做笔记 (poignancy: 38)
Conversation: 学生1 ↔ 学生2 about 数学作业
```

### 2. JSON Log (Complete Data)
**File**: `simulation_144step.json`
**Structure**: Array of step objects with full agent state
```json
{
  "step": 12,
  "simulation_time": "20240901-10:00",
  "agents": {
    "学生1": {
      "name": "学生1",
      "currently": "正在教室上课",
      "location": {"address": "yizhong_school:yizhong_school:教室", "coord": [15, 20]},
      "status": {"poignancy": 45},
      "action": {"description": "上课", "start_time": "09:50", "duration": 60},
      "concepts": {"math_homework": {"description": "数学作业需要完成"}},
      "associate": {"retrieved": ["class_schedule"], "added": ["math_problem"]}
    }
  },
  "conversations": [],
  "performance": {"step_time": 4.2, "llm_calls": 3}
}
```

### 3. CSV Timeline (Structured Analysis)
**File**: `timeline_144step.csv`
**Columns** (flattened for spreadsheet analysis):
- step, simulation_time, agent, location_address, location_x, location_y
- currently, poignancy, action_description, action_duration
- concepts_count, retrieved_count, added_count
- conversation_partner, conversation_topic, conversation_length

## 4. Implementation Details

### File Structure
New script: `test_2agent_144step_whole_day.py` with:
1. **Config Section**: 144 steps, 08:00 start, 10-minute stride
2. **Agent Setup**: Load 学生1 and 学生2 from school_config.py
3. **Main Loop**: Steps 0-143 with comprehensive data capture
4. **Output Writers**: Three parallel writers (Console, JSON, CSV)
5. **Validation**: Address format fixes, time advancement verification

### Core Algorithm
```
for step in range(144):
    # 1. Capture pre-step agent states via agent.abstract()
    step_data = {"step": step, "simulation_time": current_time}
    
    # 2. Process each agent with game.agent_think()
    for agent in [学生1, 学生2]:
        result = game.agent_think(agent_name, status)
        # Extract comprehensive metrics
        
    # 3. Record metrics to all three outputs
    console_writer.write_summary(step_data)
    json_writer.append_step(step_data)
    csv_writer.add_row(flattened_data)
    
    # 4. CRITICAL: Advance simulation time
    utils.get_timer().forward(10)
```

### Error Handling
1. **Address Format Validation**: Fix `yizhong_school:yizhong_school:yizhong_school:教室` → `yizhong_school:yizhong_school:教室`
2. **LLM API Retry**: Inherit existing exponential backoff logic
3. **Graceful Degradation**: Continue if certain data unavailable
4. **Data Validation**: Verify all three outputs generated correctly

## 5. Validation Steps

1. **24-Step Validation Run**: Confirm time advancement works before full 144-step run
2. **Output Verification**: Check console, JSON, CSV all contain expected data
3. **Field Completeness**: Ensure all designed metrics captured
4. **Realism Check**: Spot-check for realistic daily patterns:
   - Morning classes (08:00-12:00)
   - Lunch break (12:00-13:00)
   - Afternoon activities (13:00-17:00)
   - Evening study (19:00-21:00)
   - Sleep patterns (outside conversation hours)

## 6. Success Criteria

### Primary Objectives
- ✅ 144 steps completed without fatal errors
- ✅ Time advances correctly throughout simulation (08:00 → 08:00 next day)
- ✅ All three outputs generated with complete data
- ✅ Comprehensive metrics captured (mood, beliefs, memories)

### Performance Targets
- **Runtime**: < 10 minutes (based on 83.9s for 24 steps)
- **LLM Cache**: Track hits/misses (expected low hit rate due to prompt uniqueness)
- **Memory Usage**: Stable throughout 144 steps
- **Output Size**: JSON < 50MB, CSV < 5MB

### Data Quality
- **Consistency**: Same data across all three output formats
- **Completeness**: All designed fields populated
- **Accuracy**: Location addresses validated against maze
- **Realism**: Daily patterns reflect Chinese high school schedule

## 7. Future Extensions

1. **Multi-Day Simulation**: Extend to 3-7 days for behavior pattern analysis
2. **Interactive Visualization**: Web interface for exploring timeline data
3. **Comparative Analysis**: Run multiple simulations with different agent pairs
4. **Automated Reporting**: Generate summary reports with key insights
5. **Integration Tests**: Use as regression test for simulation stability

---

**Approval**: User approved design on March 16, 2026 for immediate implementation.