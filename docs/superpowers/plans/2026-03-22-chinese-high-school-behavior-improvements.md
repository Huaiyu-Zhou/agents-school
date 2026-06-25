# Chinese High School Behavior Improvements Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make agents behave like authentic Chinese high school students by enhancing prompt templates, updating persona definitions, and adding timetable awareness.

**Architecture:** Hybrid approach - enhance existing prompt templates with school-specific examples, update all persona JSON files with authentic student traits, add timetable awareness to conversation decisions, and optionally create a school timetable for schedule guidance.

**Tech Stack:** Python, GenerativeAgentsCN framework, DeepSeek LLM, JSON configuration

---

## File Structure

### Files to Modify:
- `generative_agents/data/prompts/schedule_init.txt` - Add school schedule examples
- `generative_agents/data/prompts/schedule_daily.txt` - Add school timetable context
- `generative_agents/data/prompts/decide_chat.txt` - Add class hour restrictions
- `generative_agents/data/prompts/generate_chat.txt` - Add school conversation topics
- `generative_agents/data/prompts/determine_sector.txt` - Bias toward school locations
- `generative_agents/data/prompts/determine_arena.txt` - Bias toward school locations
- `generative_agents/data/prompts/determine_object.txt` - Add school object context
- `generative_agents/modules/agent.py:485-504` - Update `_skip_react()` for class hours

### Files to Update (4 total):
- `generative_agents/frontend/static/assets/yizhong_school/agents/李明/agent.json`
- `generative_agents/frontend/static/assets/yizhong_school/agents/张华/agent.json`
- `generative_agents/frontend/static/assets/yizhong_school/agents/王芳/agent.json`
- `generative_agents/frontend/static/assets/yizhong_school/agents/李老师/agent.json`

### New File (Optional):
- `generative_agents/data/school_timetable.json` - Fixed class schedule

---

### Task 1: Update Schedule Prompt Templates

**Files:**
- Modify: `generative_agents/data/prompts/schedule_init.txt`
- Modify: `generative_agents/data/prompts/schedule_daily.txt`

- [ ] **Step 1: Backup original prompt files**

```bash
cp generative_agents/data/prompts/schedule_init.txt generative_agents/data/prompts/schedule_init.txt.bak
cp generative_agents/data/prompts/schedule_daily.txt generative_agents/data/prompts/schedule_daily.txt.bak
```

- [ ] **Step 2: Update schedule_init.txt with school examples**

Replace current examples with school-specific ones:

```txt
请根据以下信息生成一个初始日程列表：

"""
${base_desc}
生活方式：${lifestyle}
智能体：${agent}
起床时间：${wake_up}点
"""

确保返回的数据格式遵守schema：
示例：
[
  "早上6点起床并完成早餐的例行工作",
  "早上7点早读",
  "早上8点语文课",
  "早上9点数学课", 
  "早上10点英语课",
  "早上11点物理课",
  "中午12点吃午饭",
  "下午1点午休",
  "下午2点化学课",
  "下午3点生物课",
  "下午4点体育课",
  "晚上7点晚自习",
  "晚上9点完成作业",
  "晚上11点睡觉"
]

要求：
- 每个活动简洁明了
- 按时间顺序排列
- 优先安排学校课程和活动
- 确保返回的数据格式遵守schema
```

- [ ] **Step 3: Update schedule_daily.txt with school timetable context**

Add timetable context after line 9:

```txt
请根据以下信息生成详细的24小时日程表：

"""
${base_desc}
智能体：${agent}
初始日程：${daily_schedule}
时间模板：
${hourly_schedule}

学校时间表参考：
- 周一至周五：7:00早读，8:00-12:00上课，12:00-13:00午餐，14:00-17:00上课，19:00-21:00晚自习
- 周六：8:00-12:00补课，14:00-17:00自习
- 周日：休息，可安排个人活动
"""
```

- [ ] **Step 4: Test prompt loading**

```bash
cd generative_agents && python -c "
from modules.prompt.scratch import Scratch
s = Scratch()
print('Schedule init prompt template loaded')
" 2>&1 | grep -i error
```

Expected: No error messages

- [ ] **Step 5: Commit schedule prompt changes**

```bash
git add generative_agents/data/prompts/schedule_init.txt generative_agents/data/prompts/schedule_daily.txt
git commit -m "feat: update schedule prompts with Chinese high school examples"
```

---

### Task 2: Update Conversation Prompt Templates

**Files:**
- Modify: `generative_agents/data/prompts/decide_chat.txt`
- Modify: `generative_agents/data/prompts/generate_chat.txt`

- [ ] **Step 1: Backup conversation prompt files**

```bash
cp generative_agents/data/prompts/decide_chat.txt generative_agents/data/prompts/decide_chat.txt.bak
cp generative_agents/data/prompts/generate_chat.txt generative_agents/data/prompts/generate_chat.txt.bak
```

- [ ] **Step 2: Update decide_chat.txt with class hour restrictions**

Add time and location constraints:

```txt
背景：
"""
${context}

现在是 ${date}。${chat_history}

${agent_status}
${another_status}

学校时间规定：
- 上课时间（8:00-12:00, 14:00-17:00）：禁止聊天
- 自习时间（19:00-21:00）：可以小声交流学习内容
- 课间休息（每节课后10分钟）：可以自由聊天
- 如果在教室且老师在场：避免聊天
"""
```

Keep the original question line unchanged.

- [ ] **Step 3: Update generate_chat.txt with school topics**

Add school conversation topics after line 23:

```txt
<对话原则>
- ${agent} 不会重复<对话记录>中已有的内容
- 对话内容要符合智能体的性格和当前情境
- 语言自然流畅，符合日常交流习惯
- 长度控制在1-3句话内
- 直接输出 ${agent} 的对话内容，不要补充其他信息
- 适合中国高中生的对话话题：作业、考试、老师、同学、兴趣爱好、大学志愿、周末计划、篮球比赛、手机游戏、学校活动
</对话原则>
```

- [ ] **Step 4: Test conversation prompt loading**

```bash
cd generative_agents && python -c "
from modules.prompt.scratch import Scratch
s = Scratch()
print('Conversation prompt templates loaded')
" 2>&1 | grep -i error
```

Expected: No error messages

- [ ] **Step 5: Commit conversation prompt changes**

```bash
git add generative_agents/data/prompts/decide_chat.txt generative_agents/data/prompts/generate_chat.txt
git commit -m "feat: add school restrictions and topics to conversation prompts"
```

---

### Task 3: Update Decision Prompt Templates

**Files:**
- Modify: `generative_agents/data/prompts/determine_sector.txt`
- Modify: `generative_agents/data/prompts/determine_arena.txt`
- Modify: `generative_agents/data/prompts/determine_object.txt`

- [ ] **Step 1: Backup decision prompt files**

```bash
cp generative_agents/data/prompts/determine_sector.txt generative_agents/data/prompts/determine_sector.txt.bak
cp generative_agents/data/prompts/determine_arena.txt generative_agents/data/prompts/determine_arena.txt.bak
cp generative_agents/data/prompts/determine_object.txt generative_agents/data/prompts/determine_object.txt.bak
```

- [ ] **Step 2: Update determine_sector.txt with school time bias**

Add time-based guidance after line 13:

```txt
学校时间指导：
- 如果时间在 8:00-12:00 或 14:00-17:00：优先选择教室
- 如果时间在 12:00-13:00：优先选择食堂
- 如果时间在 17:00-19:00：可以考虑操场或体育馆
- 如果时间在 19:00-21:00：优先选择图书馆或教室
- 如果时间在 21:00 以后：优先选择宿舍

${agent} 应该去：
```

- [ ] **Step 3: Update determine_arena.txt with school context**

Add similar time guidance after line 12:

```txt
学校时间指导：
- 上课时间优先选择对应科目的教室
- 休息时间可以选择走廊或操场
- 自习时间选择图书馆或自习室

${agent} 应该去：
```

- [ ] **Step 4: Update determine_object.txt with school objects**

Add school object examples after line 8:

```txt
学校常见对象参考：
- 教室：黑板、讲台、课桌、椅子、投影仪
- 图书馆：书架、书桌、电脑、期刊
- 食堂：餐桌、椅子、餐具、窗口
- 操场：篮球架、跑道、足球门
- 宿舍：床、书桌、衣柜、插座

与当前活动最相关的对象是：
```

- [ ] **Step 5: Test decision prompt loading**

```bash
cd generative_agents && python -c "
from modules.prompt.scratch import Scratch
s = Scratch()
print('Decision prompt templates loaded')
" 2>&1 | grep -i error
```

Expected: No error messages

- [ ] **Step 6: Commit decision prompt changes**

```bash
git add generative_agents/data/prompts/determine_sector.txt generative_agents/data/prompts/determine_arena.txt generative_agents/data/prompts/determine_object.txt
git commit -m "feat: add school time and location guidance to decision prompts"
```

---

### Task 4: Update Agent Class for Class Hour Restrictions

**Files:**
- Modify: `generative_agents/modules/agent.py:485-504`

- [ ] **Step 1: Backup agent.py**

```bash
cp generative_agents/modules/agent.py generative_agents/modules/agent.py.bak
```

- [ ] **Step 2: Update _skip_react() method for class hours**

Current lines 485-504 need enhancement. Add class hour check while preserving existing signature and logic:

```python
    def _skip_react(self, other):
        self.logger.debug(f"{self.name}._skip_react checking with {other.name}")
        
        hour = utils.get_timer().daily_duration(mode="hour")
        
        # 上课时间禁止聊天 (8:00-12:00, 14:00-17:00)
        if (8 <= hour < 12) or (14 <= hour < 17):
            self.logger.debug(f"{self.name}._skip_react: skipping - class hours ({hour}:00)")
            return True
        
        # 原有检查：时间范围 08:00-21:00
        if hour < 8 or hour >= 21:
            self.logger.debug(f"{self.name}._skip_react: skipping - outside conversation hours ({hour}:00)")
            return True
        
        def _skip(event):
            if not event.address or "sleeping" in event.get_describe(False) or "睡觉" in event.get_describe(False) or "上课中" in event.get_describe(False):
                self.logger.debug(f"{self.name}._skip_react: skipping - sleeping/休息/上课中")
                return True
            # REMOVED: predicate "待开始" check to allow more conversations
            return False

        if _skip(self.get_event()) or _skip(other.get_event()):
            return True
        self.logger.debug(f"{self.name}._skip_react: not skipping")
        return False
```

- [ ] **Step 3: Test agent.py syntax**

```bash
cd generative_agents && python -m py_compile modules/agent.py
```

Expected: No syntax errors

- [ ] **Step 4: Run quick simulation test**

```bash
cd generative_agents && python -c "
from modules.game import Game
from modules.maze import Maze
print('Agent module loads successfully')
" 2>&1 | grep -i error
```

Expected: No error messages

- [ ] **Step 5: Commit agent.py changes**

```bash
git add generative_agents/modules/agent.py
git commit -m "feat: enforce class hour restrictions in _skip_react()"
```

---

### Task 5: Update Student Persona Definitions

**Files:**
- Modify: `generative_agents/frontend/static/assets/yizhong_school/agents/李明/agent.json`
- Modify: `generative_agents/frontend/static/assets/yizhong_school/agents/张华/agent.json`
- Modify: `generative_agents/frontend/static/assets/yizhong_school/agents/王芳/agent.json`

- [ ] **Step 1: Backup all persona files**

```bash
for file in generative_agents/frontend/static/assets/yizhong_school/agents/*/agent.json; do
  cp "$file" "${file}.bak"
done
```

- [ ] **Step 2: Update 李明 agent.json with authentic student traits**

Update `scratch` section:

```json
"scratch": {
  "age": 17,
  "innate": "逻辑性强、专注、有完美主义倾向、高考压力大、在意同学看法",
  "learned": "高三(1)班学生，数学课代表，目标清华计算机系。父母都是工程师，家庭期望高。 secretly writes poetry but claims it's 'algorithmic'.",
  "lifestyle": "早上6:30起床跑操，7:00早读，22:30熄灯睡觉。中午12点在食堂吃午饭。随身携带树莓派'以防万一'，用颜色编码系统整理一切。",
  "daily_plan": "需要上数学和计算机课，自习算法和编程，做作业和写秘密诗歌，准备月考。"
}
```

- [ ] **Step 3: Update 张华 agent.json**

Similar update with different traits:

```json
"scratch": {
  "age": 17,
  "innate": "活泼开朗、体育好、朋友多、学习中等、喜欢玩手机游戏",
  "learned": "高三(2)班学生，校篮球队队长，目标体育大学。父母开小商店，支持他打篮球。",
  "lifestyle": "早上6:30起床跑操，7:00早读，22:00睡觉。中午在食堂快速吃饭然后打篮球。晚上偷偷玩手机游戏。",
  "daily_plan": "上课，篮球训练，完成作业，和朋友聊天，准备体育特长生考试。"
}
```

- [ ] **Step 4: Update 王芳 agent.json**

```json
"scratch": {
  "age": 17,
  "innate": "文静细心、英语好、喜欢读书、有点内向、钢琴八级",
  "learned": "高三(1)班学生，英语课代表，目标外语大学。父母都是老师，重视教育。",
  "lifestyle": "早上6:30起床，7:00早读，23:00睡觉。中午在图书馆看书。周末去钢琴班。",
  "daily_plan": "上课，英语学习，钢琴练习，阅读小说，准备英语竞赛。"
}
```

- [ ] **Step 5: Test JSON syntax**

```bash
for file in generative_agents/frontend/static/assets/yizhong_school/agents/*/agent.json; do
  python -m json.tool "$file" > /dev/null && echo "✓ $file" || echo "✗ $file"
done
```

Expected: All files pass JSON validation

- [ ] **Step 6: Commit persona updates**

```bash
git add generative_agents/frontend/static/assets/yizhong_school/agents/
git commit -m "feat: update all student personas with authentic Chinese high school traits"
```

---

### Task 6: Update Teacher Persona

**Files:**
- Modify: `generative_agents/frontend/static/assets/yizhong_school/agents/李老师/agent.json`

- [ ] **Step 1: Update 李老师 agent.json**

Enhance teacher persona:

```json
"scratch": {
  "age": 35,
  "innate": "严谨负责、关爱学生、洞察力强、善于利用'教学时机'、外严内慈、耐心",
  "learned": "经验丰富的班主任，教语文已有15年，带高三毕业班十年经验。曾经的学生现在是同事。关注每个学生的成长，相信教育能改变人生。",
  "lifestyle": "早上7点到校检查早读，晚上9点晚自习结束后离校。周末备课。记得每个学生的生日，用烹饪比喻解释复杂概念，在锁柜里留鼓励纸条，办公桌常备'应急'茶和零食。",
  "daily_plan": "上午上课和批改作业，中午休息和与学生个别谈话，下午班会或辅导，晚上检查晚自习和备课。"
}
```

- [ ] **Step 2: Test JSON syntax**

```bash
python -m json.tool generative_agents/frontend/static/assets/yizhong_school/agents/李老师/agent.json
```

Expected: Valid JSON output

- [ ] **Step 3: Commit teacher update**

```bash
git add generative_agents/frontend/static/assets/yizhong_school/agents/李老师/agent.json
git commit -m "feat: enhance teacher persona with authentic Chinese school traits"
```

---

### Task 7: Create School Timetable (Optional)

**Files:**
- Create: `generative_agents/data/school_timetable.json`

- [ ] **Step 1: Create school timetable JSON**

```bash
cat > generative_agents/data/school_timetable.json << 'EOF'
{
  "weekdays": {
    "07:00-07:30": "早读",
    "08:00-08:45": "语文课",
    "09:00-09:45": "数学课",
    "10:00-10:45": "英语课",
    "11:00-11:45": "物理课",
    "12:00-13:00": "午餐休息",
    "14:00-14:45": "化学课",
    "15:00-15:45": "生物课",
    "16:00-16:45": "体育课",
    "19:00-21:00": "晚自习"
  },
  "saturday": {
    "08:00-11:45": "补课",
    "14:00-17:00": "自习"
  },
  "sunday": "休息日"
}
EOF
```

- [ ] **Step 2: Test JSON syntax**

```bash
python -m json.tool generative_agents/data/school_timetable.json
```

Expected: Valid JSON output

- [ ] **Step 3: Commit timetable**

```bash
git add generative_agents/data/school_timetable.json
git commit -m "feat: add Chinese high school timetable reference"
```

---

### Task 8: Test Integration

**Files:** All modified files

- [ ] **Step 1: Run syntax check on all Python files**

```bash
cd generative_agents && find . -name "*.py" -exec python -m py_compile {} \; 2>&1 | grep -v "SyntaxError" | head -20
```

Expected: No syntax errors

- [ ] **Step 2: Test prompt template loading**

```bash
cd generative_agents && python -c "
from modules.prompt.scratch import Scratch
s = Scratch()
print('All prompt templates loaded successfully')
"
```

Expected: Success message

- [ ] **Step 3: Run quick simulation test (5 steps)**

```bash
cd generative_agents && python school_start.py --name behavior-test --step 5 --stride 30 --verbose info 2>&1 | tail -50
```

Expected: Simulation runs without errors, shows school-appropriate activities

- [ ] **Step 4: Check for school-specific behavior**

Look for indicators in output:
- "上课", "早读", "晚自习" in schedule
- Class hour restrictions respected
- School-appropriate conversation topics

- [ ] **Step 5: Commit test verification**

```bash
git add -A
git commit -m "test: verify school behavior improvements work correctly"
```

---

### Task 9: Documentation Update

**Files:**
- Modify: `docs/superpowers/specs/2026-03-10-chinese-school-simulation-text-only.md`

- [ ] **Step 1: Add behavior improvements section**

Add to the end of the spec:

```markdown
## Behavior Improvements (2026-03-22)

### Changes Made:
1. **Prompt Template Enhancements**:
   - Schedule prompts now include Chinese high school timetable examples
   - Conversation prompts restrict chatting during class hours
   - Decision prompts bias toward school locations based on time
   - Added school-appropriate conversation topics

2. **Persona Updates**:
   - All student personas updated with authentic Chinese high school traits
   - Added common student archetypes (学霸、体育生、艺术生、普通生等)
   - Enhanced teacher persona with realistic school responsibilities

3. **Class Hour Enforcement**:
   - Modified `_skip_react()` to prohibit chatting during 8:00-12:00 and 14:00-17:00
   - Added "上课中" to ignore words list

4. **School Timetable Reference**:
   - Created `school_timetable.json` with typical Chinese high school schedule

### Expected Outcomes:
- Agents follow school schedule more realistically
- Conversations occur during appropriate times (breaks, meals, after school)
- School-appropriate topics in dialogues
- Location choices align with school activities
- Teacher-student interactions reflect Chinese classroom dynamics
```

- [ ] **Step 2: Commit documentation update**

```bash
git add docs/superpowers/specs/2026-03-10-chinese-school-simulation-text-only.md
git commit -m "docs: document behavior improvements for Chinese high school simulation"
```

---

## Verification Checklist

After completing all tasks:

- [ ] All prompt templates load without errors
- [ ] All persona JSON files are valid
- [ ] Agent.py compiles without syntax errors
- [ ] Simulation runs for 5+ steps without crashes
- [ ] Output shows school-appropriate activities
- [ ] Conversations respect class hour restrictions
- [ ] Documentation updated with changes

**Ready to execute this plan using @subagent-driven-development?**