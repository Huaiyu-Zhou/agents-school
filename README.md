# AI一中 (AI Yizhong) - Agents School

A reconstruction and adaptation of [Stanford's Generative Agents](https://github.com/joonspk-research/generative_agents) (also known as "AI Town") in a Chinese high school setting.

## Overview

This project recreates the generative agent simulation architecture originally developed by Stanford researchers (Park et al., 2023 - "Generative Agents: Interactive Simulacra of Human Behavior"), adapting it to simulate daily life in a Chinese high school (一中/Yizhong). The agents exhibit believable social behaviors including:

- Daily scheduling (classes, study, meals, rest)
- Spatial navigation within the school environment
- Memory formation, retrieval, and reflection
- Natural language conversation
- Relationship building and social dynamics

## Key Differences from Stanford Original

| Aspect | Stanford Original | AI Yizhong |
|--------|------------------|------------|
| Setting | Small American town | Chinese high school (一中) |
| Language | English | Chinese |
| Agents | ~25 townspeople | 10 students + 1 teacher |
| Locations | Houses, cafe, bar, etc. | 教室, 食堂, 操场, 宿舍, etc. |
| Prompts | English | Chinese (translated) |

## Tech Stack

- **LLM**: OpenAI API (GPT-4) / LLaMA index
- **Embeddings**: HuggingFace / OpenAI / Ollama
- **Frontend**: Flask-based web interface
- **Framework**: GenerativeAgentsCN

## Project Structure

```
generative_agents/
├── start.py              # Main entry point with CLI
├── modules/              # Game simulation modules
├── data/                 # Configuration data
├── frontend/             # Web frontend assets
├── results/              # Simulation checkpoints and logs
├── tests/                # Test suite
├── compress.py           # Simulation compression
├── replay.py             # Simulation replay
├── school_start.py       # School-specific startup
├── text_logger.py        # Text logging utilities
└── update_spatial_tree.py
```

## Getting Started

1. Install dependencies:
   ```bash
   pip install -r generative_agents/requirements.txt
   ```

2. Set up your OpenAI API key in `.env`:
   ```
   OPENAI_API_KEY=your_key_here
   ```

3. Run a simulation:
   ```bash
   cd generative_agents
   python start.py --name sim-test --step 10 --stride 30
   ```

## License

MIT
