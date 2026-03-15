# Design: Full-Day Simulation & Conversation Verification

**Date:** 2026-03-15  
**Author:** AI一中 (AI Yizhong) Simulation Team  
**Status:** Approved

## Overview

This document outlines the design for two critical tasks:
1. **24-step full-day simulation** to validate system stability
2. **Conversation system verification and fixes** to enable agent-to-agent interactions

Both tasks follow the successful embedding cache and HuggingFace authentication fixes.

## 1. Full-Day Simulation (24 Steps)

### Goal
Validate system stability over extended runtime (4 simulated hours = 24 steps at 10-minute stride).

### Success Criteria
- No 404 errors from HuggingFace or API endpoints
- Consistent embedding cache performance (<5% miss rate after initial load)
- All 11 agents remain active throughout simulation
- Checkpoint files generated correctly at each step
- Memory usage stable (no unbounded growth)

### Implementation Plan
- Extend `test_full_simulation_5steps.py` to 24 steps
- Maintain existing monitoring: cache hits/misses, API error rates
- Add enhanced logging for:
  - Memory usage tracking (resident set size)
  - Step completion timing
  - Error frequency per step
- Automatic failure detection with detailed error reporting

### Execution
Single test script: `test_full_simulation_24steps.py`

```python
# Key monitoring points
- Step 0-1: Initial embedding cache performance
- Step 2-6: Early stability check
- Step 7-18: Mid-simulation consistency
- Step 19-24: Late-stage reliability
```

### Validation Metrics
- **Embedding cache:** 1 miss, 10 hits at initialization; 0 misses thereafter
- **API errors:** <1% failure rate (excluding rate limits)
- **Completion rate:** 100% of steps completed
- **Checkpoint integrity:** All 24 JSON files readable and valid

## 2. Conversation System Verification & Fix

### Current State Analysis
The codebase (`agent.py:459-550`) contains conversation logic:
- `_reaction()` method triggers conversations based on perceived concepts
- `_chat_with()` handles conversation initiation and execution
- `_skip_react()` prevents conversations during incompatible states
- Existing conditions may be overly restrictive

### Goal
Verify existing conversation logic works and fix any blocking issues.

### Diagnostic Approach (Recommended)
Create controlled test scenario to isolate conversation system:

**Test Setup:**
- Two agents (e.g., "学生1", "学生2") positioned in same classroom tile
- Schedules aligned (both "上课" or "课间休息" at same time)
- Enhanced logging throughout conversation pipeline
- Manual override of restrictive conditions for testing

**Diagnostic Test:** `test_conversation_diagnostic.py`

**Key Investigation Points:**

1. **`_skip_react()` conditions** (agent.py:487-499):
   - Time-based skipping (>23:00)
   - Sleeping/休息状态 detection
   - Path movement blocking

2. **`_chat_with()` decision flow** (agent.py:501-550):
   - Schedule initialization check (line 502-504)
   - `retrieve_chats()` recency check (60-minute threshold)
   - `decide_chat()` LLM decision making
   - Chat iteration logic (4 iterations by default)

3. **Parameter Analysis:**
   - `chat_iter: 4` in config.json
   - `ignore_words: ["空闲"]` in `_reaction()`
   - Poignancy thresholds

### Implementation Strategy

**Phase 1: Enhanced Logging**
Add detailed logging to:
- `_reaction()`: Log all ignored concepts and reasons
- `_skip_react()`: Log each condition evaluation
- `_chat_with()`: Log decision process step-by-step
- `decide_chat()`: Log LLM response and interpretation

**Phase 2: Controlled Test**
Create minimal test environment:
```python
# Position both agents in same tile
agent1_coord = [x, y]  # Classroom coordinates
agent2_coord = [x, y]  # Same coordinates

# Align schedules
schedule_time = "08:00"  # During class
```

**Phase 3: Parameter Adjustment**
Based on findings, adjust:
- Reduce `_skip_react()` restrictions
- Lower chat recency threshold (from 60 to 30 minutes)
- Adjust `ignore_words` list
- Tune poignancy thresholds for conversation triggering

**Phase 4: Integration Test**
Verify fixes work in full simulation context.

### Success Criteria for Conversations
- **Diagnostic test:** At least one conversation occurs
- **Full simulation:** Conversations appear in logs
- **Quality:** Conversations are contextually appropriate (school topics)
- **Frequency:** Reasonable rate (not every step, but regularly)

## Architecture Considerations

### Minimal Changes Principle
- Fix only what's broken, don't redesign working systems
- Maintain existing `conversation.json` format for checkpoint compatibility
- Preserve all existing agent persona definitions

### Error Recovery
- Conversations should fail gracefully (log error, continue simulation)
- LLM failures shouldn't crash entire simulation
- Implement retry logic for transient conversation failures

### Monitoring Integration
- Log conversation attempts and outcomes
- Track conversation frequency per agent pair
- Record conversation topics for analysis

## Dependencies & Constraints

### Technical Dependencies
- Working embedding cache (completed)
- HF_TOKEN authentication (completed)
- DeepSeek API connectivity (verified)
- Existing agent personas and maze configuration

### Resource Constraints
- DeepSeek API credits sufficient for 24-step simulation + conversation LLM calls
- Memory: ~3.3GB for embedding model + ~1GB per agent context
- Time: 24 steps × 11 agents × ~10 seconds = ~44 minutes estimated

## Testing Strategy

### Unit Tests
1. `test_conversation_diagnostic.py`: Isolated conversation testing
2. `test_skip_react_conditions.py`: Validate skip logic

### Integration Tests
1. `test_full_simulation_24steps.py`: Full system stability
2. `test_conversation_integration.py`: Conversations in full context

### Validation Tests
- Manual review of conversation logs
- Checkpoint file integrity verification
- Memory usage trend analysis

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| API rate limiting | Exponential backoff, request queuing |
| Memory leaks | Periodic monitoring, forced GC |
| Conversation infinite loops | Max iteration limits, timeout detection |
| Checkpoint corruption | Write-verify-read validation |
| Agent state corruption | State validation before each step |

## Timeline & Milestones

**Phase 1 (Day 1):** Full-day simulation test
- Run 24-step simulation
- Analyze stability metrics
- Fix any stability issues found

**Phase 2 (Day 1-2):** Conversation diagnostics
- Create diagnostic test
- Identify blocking issues
- Implement targeted fixes

**Phase 3 (Day 2):** Integration verification
- Test conversations in full simulation
- Validate system-wide stability
- Document results

## Next Steps

1. Create implementation plan using writing-plans skill
2. Execute Phase 1: Full-day simulation
3. Execute Phase 2: Conversation diagnostics
4. Execute Phase 3: Integration verification
5. Final validation and documentation

---

*This design approved by user on 2026-03-15.*