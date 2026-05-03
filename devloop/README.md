# 🔁 DevLoop — Multi-Agent Autonomous Code Generation

> **Describe what you want to build. Watch three AI agents plan it, write it, and review it.**

DevLoop is a lightweight, extensible multi-agent framework that turns a plain English task into production-ready code. Three specialized agents collaborate in a pipeline:

```
Your task → 🧠 Planner → ⚙️ Coder → 🔍 Critic → 📁 Files
```

---

## ✨ What it does

| Step | Agent | Responsibility |
|------|-------|----------------|
| 1 | **Planner** | Reads your task, defines deliverables, requirements, edge cases |
| 2 | **Coder** | Implements each file with full type hints, docstrings, error handling |
| 3 | **Critic** | Reviews code quality, scores it, rewrites weak parts |

Each agent is independent, prompt-driven, and easy to customize or extend.

---

## 🚀 Quickstart

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/devloop.git
cd devloop

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your Anthropic API key
cp .env.example .env
# edit .env and add: ANTHROPIC_API_KEY=sk-ant-...

# 4. Run!
python main.py "Build a REST API client for OpenWeatherMap with in-memory caching"
```

---

## 📦 Example Usage

### Basic
```bash
python main.py "Write a Redis-based rate limiter class in Python"
```

### With output directory
```bash
python main.py "Create a CSV data cleaner that handles missing values and outliers" --output ./my_projects
```

### With multiple review iterations
```bash
python main.py "Build a CLI todo app with SQLite persistence" --iterations 2 --verbose
```

### Print only (no files saved)
```bash
python main.py "Write a binary search tree implementation" --no-save
```

---

## 📁 Output

Each run creates a timestamped directory under `./output/`:

```
output/
└── 20240315_143022_Build_a_REST_API_client/
    ├── weather_client.py       ← main implementation
    ├── test_weather_client.py  ← generated tests
    └── _devloop_manifest.json  ← plan + review scores
```

---

## 🏗️ Architecture

```
devloop/
├── main.py                  # CLI entry point
├── agents/
│   ├── base.py              # BaseAgent with Anthropic client
│   ├── planner.py           # PlannerAgent — task decomposition
│   ├── coder.py             # CoderAgent — code generation
│   ├── critic.py            # CriticAgent — review & refinement
│   └── orchestrator.py      # Pipeline controller
└── utils/
    └── output.py            # File saving & rich display
```

---

## 🔌 Extending DevLoop

### Add a new agent

```python
# agents/security_auditor.py
from .base import BaseAgent

class SecurityAuditorAgent(BaseAgent):
    def __init__(self, verbose=False):
        super().__init__(
            name="SecurityAuditor",
            role_description="You audit code for security vulnerabilities...",
            verbose=verbose
        )
    
    def audit(self, code: str) -> dict:
        result = self._call(f"Audit this code:\n{code}")
        return result
```

Then plug it into `orchestrator.py` — the pipeline is just Python.

### Swap models

Each agent uses `BaseAgent.MODEL`. Override per-agent:

```python
class FastPlannerAgent(PlannerAgent):
    MODEL = "claude-haiku-4-5"  # Faster, cheaper planning
```

---

## 🗺️ Roadmap

- [ ] **Tool use** — let agents read/write files, run code, search the web
- [ ] **GitHub integration** — auto-create PRs from task descriptions
- [ ] **Streaming output** — see code being written in real time
- [ ] **Multi-language** — explicit TypeScript, Go, Rust support
- [ ] **Memory** — remember past runs, avoid redundant code
- [ ] **Web UI** — browser-based interface with live agent status
- [ ] **LangGraph / CrewAI adapter** — drop-in compatibility

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feat/my-feature`
3. Make your changes, add tests
4. Open a PR with a clear description

Bug reports and ideas via [Issues](../../issues) are very welcome.

---

## 📄 License

MIT — free to use, modify, and build on.

---

*Built with [Anthropic Claude](https://anthropic.com) · Styled with [Rich](https://github.com/Textualize/rich)*
