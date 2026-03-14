#!/usr/bin/env python3
"""Generate student bootstrap memories for AI一中"""

import json
import os
import shutil

BASE_PATH = "/home/huaiyuzhou46/agents_school/generative_agents/environment/frontend_server/storage/base_yizhong_school/personas"

# Student templates
students = [
    {"name": "学生1", "first_name": "学生1", "personality": "内向高敏", "innate": "内向, 敏感, 努力", "learned": "学生1是高三火箭班学生，擅长数学和物理，喜欢独自学习。", "currently": "学生1正在为高考做准备，成绩在班级前列。", "lifestyle": "学生1每天6:30起床，7:00早读，白天上课，晚上自习到10点。"},
    {"name": "学生2", "first_name": "学生2", "personality": "外向稳定", "innate": "外向, 开朗, 活跃", "learned": "学生2是高三火箭班学生，擅长英语和化学，喜欢和同学讨论问题。", "currently": "学生2正在为高考做准备，喜欢参加班级活动。", "lifestyle": "学生2每天6:30起床，7:00早读，白天上课，晚上会和同学一起讨论问题。"},
    {"name": "学生3", "first_name": "学生3", "personality": "摆烂型", "innate": "外向, 随性, 爱玩", "learned": "学生3是高三火箭班学生，成绩中等，喜欢打篮球。", "currently": "学生3有些贪玩，成绩起伏不定，家长有些担心。", "lifestyle": "学生3每天7:00起床，白天上课，但晚上经常偷偷玩游戏。"},
    {"name": "学生4", "first_name": "学生4", "personality": "焦虑型", "innate": "内向, 焦虑, 追求完美", "learned": "学生4是高三火箭班学生，擅长语文和历史，但对自己的成绩要求很高。", "currently": "学生4经常失眠，担心高考考不好。", "lifestyle": "学生4每天5:30就起床学习，晚上经常熬夜到11点。"},
    {"name": "学生5", "first_name": "学生5", "personality": "努力型", "innate": "勤奋, 踏实, 有毅力", "learned": "学生5是高三火箭班学生，各科成绩都很均衡。", "currently": "学生5正在刻苦学习，希望考上好大学。", "lifestyle": "学生5每天6:00起床，6:30开始早读，白天上课，晚上自习到10:30。"},
    {"name": "学生6", "first_name": "学生6", "personality": "活泼型", "innate": "活泼, 幽默, 人缘好", "learned": "学生6是高三火箭班学生，擅长英语，是班里的开心果。", "currently": "学生6喜欢和同学聊天，偶尔会因此耽误学习。", "lifestyle": "学生6每天6:30起床，白天上课，课间喜欢和同学聊天。"},
    {"name": "学生7", "first_name": "学生7", "personality": "沉默型", "innate": "内向, 沉默, 专注", "learned": "学生7是高三火箭班学生，擅长数学，寡言少语。", "currently": "学生7大部分时间都在学习，很少和同学交流。", "lifestyle": "学生7每天6:30起床，白天上课，晚上自习，很少参加课外活动。"},
    {"name": "学生8", "first_name": "学生8", "personality": "社交型", "innate": "外向, 人缘好, 爱分享", "learned": "学生8是高三火箭班学生，擅长化学，是班里的社交达人。", "currently": "学生8有很多朋友，经常帮助同学解答问题。", "lifestyle": "学生8每天6:30起床，白天上课，课间经常和同学交流。"},
    {"name": "学生9", "first_name": "学生9", "personality": "理性型", "innate": "理性, 冷静, 分析能力强", "learned": "学生9是高三火箭班学生，擅长物理和数学。", "currently": "学生9学习很有方法，成绩稳定。", "lifestyle": "学生9每天6:30起床，白天上课，晚上会制定计划学习。"},
    {"name": "学生10", "first_name": "学生10", "personality": "敏感型", "innate": "敏感, 情绪化, 善良", "learned": "学生10是高三火箭班学生，擅长英语和生物。", "currently": "学生10容易受情绪影响，成绩有波动。", "lifestyle": "学生10每天6:30起床，白天上课，情绪波动时会影响学习效率。"},
]

for student in students:
    name = student["name"]
    folder = os.path.join(BASE_PATH, name, "bootstrap_memory")
    assoc_folder = os.path.join(folder, "associative_memory")
    os.makedirs(assoc_folder, exist_ok=True)
    
    # scratch.json
    scratch = {
        "vision_r": 8,
        "att_bandwidth": 8,
        "retention": 8,
        "curr_time": None,
        "curr_tile": None,
        "daily_plan_req": f"{name}每天上课学习，为高考做准备。",
        "name": name,
        "first_name": student["first_name"],
        "last_name": "",
        "age": 17,
        "innate": student["innate"],
        "learned": student["learned"],
        "currently": student["currently"],
        "lifestyle": student["lifestyle"],
        "living_area": "一中:教学楼:高三(1)班",
        "concept_forget": 100,
        "daily_reflection_time": 180,
        "daily_reflection_size": 5,
        "overlap_reflect_th": 4,
        "kw_strg_event_reflect_th": 10,
        "kw_strg_thought_reflect_th": 9,
        "recency_w": 1,
        "relevance_w": 1,
        "importance_w": 1,
        "recency_decay": 0.995,
        "importance_trigger_max": 250,
        "importance_trigger_curr": 250,
        "importance_ele_n": 0,
        "thought_count": 5,
        "daily_req": [],
        "f_daily_schedule": [],
        "f_daily_schedule_hourly_org": [],
        "act_address": None,
        "act_start_time": None,
        "act_duration": None,
        "act_description": None,
        "act_pronunciatio": None,
        "act_event": [name, None, None],
        "act_obj_description": None,
        "act_obj_pronunciatio": None,
        "act_obj_event": [None, None, None],
        "chatting_with": None,
        "chat": None,
        "chatting_with_buffer": {},
        "chatting_end_time": None,
        "act_path_set": False,
        "planned_path": []
    }
    
    with open(os.path.join(folder, "scratch.json"), "w", encoding="utf-8") as f:
        json.dump(scratch, f, ensure_ascii=False, indent=2)
    
    # spatial_memory.json
    spatial = {
        "the Ville": {
            "the Ville": {
                "": {
                    "32125": ["32125"]
                }
            }
        }
    }
    
    with open(os.path.join(folder, "spatial_memory.json"), "w", encoding="utf-8") as f:
        json.dump(spatial, f, ensure_ascii=False, indent=2)
    
    # associative_memory files
    with open(os.path.join(assoc_folder, "nodes.json"), "w", encoding="utf-8") as f:
        json.dump({}, f)
    with open(os.path.join(assoc_folder, "kw_strength.json"), "w", encoding="utf-8") as f:
        json.dump({}, f)
    with open(os.path.join(assoc_folder, "embeddings.json"), "w", encoding="utf-8") as f:
        json.dump({}, f)
    
    print(f"Created {name}")

print("Done!")
