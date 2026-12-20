# Agent Specification — `productivity_agent`

## 1. Agent Design and Development

### Overview
`productivity_agent` is a personal student productivity assistant built with **Google ADK (`google-adk==2.14.0`)** and **Gemini** (`gemini-3.5-flash` by default, configurable via `GEMINI_MODEL` in `productivity_agent/.env`).

```mermaid
flowchart TD
    U["User (ADK Web / localhost:8000)"] --> INIT["__init__.py (exports agent)"]
    INIT --> AGENT["agent.py (root_agent + PERSONAL_PROFILE + instruction)"]
    ENV[".env (GOOGLE_API_KEY + GEMINI_MODEL)"] -.-> AGENT
    AGENT <-->|"Prompt + Tool Calls"| LLM["Gemini (gemini-3.5-flash)"]
    AGENT -->|"get_tasks() / get_schedule() / add_task()"| TOOLS["tools.py (load_data + validation)"]
    TOOLS <-->|"Read / Write"| DATA["data.json (local runtime data)"]
    SAMPLE["sample_data.json (starter seed)"] -.->|"Copied on 1st call if missing"| DATA
```

### Architecture & File Layout
- **`productivity_agent/__init__.py`**: Exposes `agent` so ADK discovers `root_agent`.
- **`productivity_agent/agent.py`**: Defines `PERSONAL_PROFILE` and instantiates `root_agent` (`google.adk.agents.Agent`) with its model, description, system instructions, and registered tools.
- **`productivity_agent/tools.py`**: Implements deterministic Python tool functions and local JSON persistence (`data.json`).
- **`productivity_agent/sample_data.json`**: Holds fictional starter tasks and schedule data for `2026-11-27`.
- **`productivity_agent/data.json`**: Git-ignored local working copy created automatically from `sample_data.json` on the first tool call.

### Registered Tools
| Tool | Signature | Purpose | Validation / Behavior |
| --- | --- | --- | --- |
| `get_tasks` | `get_tasks() -> dict` | Returns all tasks (`title`, `deadline`, `priority`, `completed`). | Calls `load_data()` and returns `{"status": "success", "tasks": ...}`. |
| `get_schedule` | `get_schedule() -> dict` | Returns the fixed schedule for `2026-11-27`. | Calls `load_data()` and returns `{"status": "success", "date": "2026-11-27", "schedule": ...}`. |
| `add_task` | `add_task(title: str, deadline: str, priority: str) -> dict` | Appends a new task to `data.json` with `completed: false`. | Enforces `YYYY-MM-DD` ISO date, `priority` in `("low", "medium", "high")`, non-empty `title`, and duplicate check (`title` case-insensitive + `deadline`). Returns `{"status": "error", "message": ...}` on invalid input. |

---

## 2. Agent Instructions

The agent's behavior is controlled by the `instruction` string plus `PERSONAL_PROFILE` in `productivity_agent/agent.py`:

### Core System Instructions
- **Role:** Help university students organize their day.
- **Required tool usage:** Use `get_tasks` and `get_schedule` to retrieve information.
- **Planning target:** Plan the sample day, **27 November 2026**, around fixed commitments and the personal profile.
- **Profile vs. facts:** Use the personal profile as planning preferences, not as evidence of actual deadlines or events.
- **No hallucination:** Treat all sample data as fictional and never invent deadlines or events.
- **Write guardrail:** Add tasks (`add_task`) only when explicitly requested; ask for missing details first.
- **Honest error reporting:** Never claim a tool succeeded if it returned an error (`status: "error"`).

### Personal Profile (`PERSONAL_PROFILE`)
Appended to `instruction` under `Personal profile:`:
- **Persona:** John Pork, a university student studying Computer Science.
- **Priorities:** Academic assignments, Clubs, Personal wellbeing.
- **Planning Preferences:**
  - Most productive in the morning.
  - Prefers 45-minute study sessions.
  - 15-minute break between sessions.
  - Keep evenings free after 8 PM.
  - Prioritize upcoming deadlines.

---

## 3. Knowledge Sources

`productivity_agent` does not use external APIs or vector databases; its knowledge comes from two local sources:

1. **Runtime Local Data (`productivity_agent/data.json`, seeded from `productivity_agent/sample_data.json`)**
   - **`tasks`**: List of task objects (`title`, `deadline`, `priority`, `completed`).
     - Default sample tasks:
       - `Finish lab report` (`2026-11-28`, `high`)
       - `Revise computing mathematics` (`2026-11-30`, `medium`)
       - `Prepare club activity materials` (`2026-12-01`, `low`)
   - **`schedule`**: Fixed commitments for `2026-11-27` (`time`, `event`).
     - Default sample schedule:
       - `09:00-11:00`: `Programming lecture`
       - `14:00-15:00`: `Club meeting`

2. **Embedded Profile & Configuration**
   - **`PERSONAL_PROFILE`** in `productivity_agent/agent.py` (user preferences and priorities).
   - **`productivity_agent/.env`** (API key `GOOGLE_API_KEY` and model `GEMINI_MODEL`).
