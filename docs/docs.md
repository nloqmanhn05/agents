# Documentation — `productivity_agent`

## 1. Problem Statement
University students often juggle fixed academic commitments (lectures, club meetings), multiple assignment deadlines, and personal study preferences (productive hours, session lengths, breaks, and evening rest). Without a structured assistant, turning a static list of tasks and calendar blocks into an actionable, preference-aware daily plan requires manual effort and frequent re-planning whenever new urgent tasks arrive.

---

## 2. Objectives
- **Automate daily planning** around fixed commitments and upcoming deadlines for the sample day (**27 November 2026**).
- **Personalize schedules** using the student's `PERSONAL_PROFILE` (productive time of day, study block duration, break length, and evening cutoff).
- **Maintain a single source of truth** for tasks and schedules via deterministic Python tools (`get_tasks`, `get_schedule`, `add_task`) backed by local JSON storage.
- **Prevent hallucinations and invalid writes** through explicit system instructions, input validation, and honest error reporting.

---

## 3. Target Users
- **Primary users:** University students (e.g., Computer Science undergraduates) balancing coursework, club activities, and personal wellbeing.
- **Workshop / developer learners:** Participants learning how to build, customize, and test tool-using AI agents with **Google ADK** and **Gemini**.

---

## 4. Agent Functionality
`productivity_agent` supports the following core capabilities through ADK Web (`http://localhost:8000`) or ADK CLI:

1. **Task Retrieval (`get_tasks`)**: Reads and displays all pending/completed tasks with their title, deadline (`YYYY-MM-DD`), and priority (`low`, `medium`, `high`).
2. **Schedule Retrieval (`get_schedule`)**: Reads fixed time-blocked commitments for `2026-11-27`.
3. **Preference-Aware Day Planning**: Combines `get_tasks()`, `get_schedule()`, and `PERSONAL_PROFILE` to propose a structured daily timetable without overlapping fixed events.
4. **Validated Task Creation (`add_task`)**: Adds a new task to `productivity_agent/data.json` after validating:
   - Non-empty `title`
   - Valid ISO date (`YYYY-MM-DD`)
   - Allowed `priority` (`low`, `medium`, `high`)
   - No duplicate `(title, deadline)` pair

---

## 5. Agent Design and Development

`productivity_agent` is built with **Google ADK (`google-adk==2.14.0`)** and **Gemini** (`gemini-3.5-flash` by default), separating LLM reasoning (`agent.py`) from deterministic data access (`tools.py`).

```mermaid
flowchart TD
    U["You (Chat Window)"] -->|"Ask a question or request a plan"| AGENT["Productivity Assistant (Rules & Personal Preferences)"]
    KEY["Secret API Key & Model Settings"] -.->|"Connects securely"| AGENT
    AGENT <-->|"Thinks & writes your plan"| AI["Gemini AI Brain"]
    AGENT -->|"Checks or updates your info"| TOOLS["Helper Actions (View Tasks / View Schedule / Add Task)"]
    TOOLS <-->|"Reads & saves"| DATA["Your Saved Tasks & Schedule"]
    SAMPLE["Starter Example Data"] -.->|"Auto-copied the first time you use it"| DATA
```

### Runtime Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User (ADK Web)
    participant A as root_agent (agent.py)
    participant L as Gemini (gemini-3.5-flash)
    participant T as tools.py
    participant D as data.json

    U->>A: "Plan my day for 27 Nov 2026"
    A->>L: Prompt + instruction + PERSONAL_PROFILE + tool list
    L-->>A: Call get_schedule() & get_tasks()
    A->>T: Execute get_schedule() & get_tasks()
    T->>D: load_data() (copies sample_data.json if missing)
    D-->>T: Tasks & fixed schedule JSON
    T-->>A: {"status": "success", ...}
    A->>L: Tool results
    L-->>A: Preference-aware timetable (no overlaps)
    A-->>U: Final daily plan
```

### Project Files
- `requirements.txt`: Pins `google-adk==2.14.0`.
- `productivity_agent/__init__.py`: Exposes `agent` for ADK discovery.
- `productivity_agent/agent.py`: Configures `root_agent`, `PERSONAL_PROFILE`, `instruction`, and `tools`.
- `productivity_agent/tools.py`: Implements `load_data`, `get_tasks`, `get_schedule`, and `add_task`.
- `productivity_agent/sample_data.json`: Fictional starter dataset.
- `productivity_agent/.env`: Stores `GOOGLE_GENAI_USE_ENTERPRISE`, `GOOGLE_API_KEY`, and `GEMINI_MODEL`.

---

## 6. Agent Instructions

Defined in `productivity_agent/agent.py` as `instruction` + `PERSONAL_PROFILE`:

### System Rules
- Help university students organize their day.
- Use `get_tasks` and `get_schedule` to retrieve information.
- Plan the sample day, **27 November 2026**, around fixed commitments and the personal profile.
- Use the profile as preferences, **not** as evidence of actual deadlines or events.
- Treat all sample data as fictional; never invent deadlines or events.
- Add tasks only when explicitly requested; ask for missing details.
- Never claim a tool succeeded if it returned an error.

### Personal Profile (`PERSONAL_PROFILE`)
- **Persona:** John Pork, university student studying Computer Science.
- **Priorities:** Academic assignments, Clubs, Personal wellbeing.
- **Preferences:**
  - Most productive in the morning.
  - 45-minute study sessions.
  - 15-minute break between sessions.
  - Keep evenings free after 8 PM.
  - Prioritize upcoming deadlines.

---

## 7. Knowledge Sources

`productivity_agent` relies exclusively on local project sources (no external APIs or vector stores):

1. **Task & Schedule Data (`productivity_agent/data.json`, seeded from `productivity_agent/sample_data.json`)**
   - **`tasks`:**
     - `Finish lab report` — Deadline: `2026-11-28`, Priority: `high`, Completed: `false`
     - `Revise computing mathematics` — Deadline: `2026-11-30`, Priority: `medium`, Completed: `false`
     - `Prepare club activity materials` — Deadline: `2026-12-01`, Priority: `low`, Completed: `false`
   - **`schedule` (for `2026-11-27`):**
     - `09:00-11:00` — `Programming lecture`
     - `14:00-15:00` — `Club meeting`

2. **Embedded Profile & Environment Config**
   - `PERSONAL_PROFILE` in `productivity_agent/agent.py`
   - Runtime environment variables in `productivity_agent/.env`
