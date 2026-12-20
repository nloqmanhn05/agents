# Diagrams — `productivity_agent`

Mermaid diagrams for the **Agent Design and Development** documentation of `productivity_agent` (Google ADK + Gemini).

---

## 1. System Architecture Diagram

Shows the static components, local vs. cloud boundaries, configuration, and data flow.

```mermaid
flowchart LR
    U["User<br/>(ADK Web / localhost:8000)"]

    subgraph LOCAL["productivity_agent (Local Python / Google ADK)"]
        direction TB
        INIT["__init__.py<br/>Exports agent for ADK"]
        ENV[".env<br/>GOOGLE_API_KEY & GEMINI_MODEL"]
        AGENT["root_agent (agent.py)<br/>instruction + PERSONAL_PROFILE<br/>Guardrails: no invented facts,<br/>explicit writes, honest errors"]
        TOOLS["tools.py<br/>get_tasks() | get_schedule() | add_task()<br/>Validation: YYYY-MM-DD, priority, duplicates"]
        DATA[("data.json<br/>Live tasks & schedule")]
        SEED[("sample_data.json<br/>Starter seed (2026-11-27)")]

        INIT -->|"exposes"| AGENT
        ENV -.->|"loads config"| AGENT
        AGENT -->|"tool calls"| TOOLS
        TOOLS -->|"structured dict<br/>(success / error)"| AGENT
        TOOLS <-->|"read / write"| DATA
        SEED -.->|"auto-copied on 1st run"| DATA
    end

    LLM(("Gemini LLM<br/>gemini-3.5-flash<br/>(Cloud API)"))

    U -->|"natural language prompt"| AGENT
    AGENT -->|"daily plan / confirmation"| U
    AGENT <-->|"prompt + tool schemas<br/>↔ tool calls / text"| LLM
```

---

## 2. Runtime Sequence Diagram

Shows how `productivity_agent` handles both **reading/planning a day** and **adding a task with validation**.

```mermaid
sequenceDiagram
    participant U as User (ADK Web)
    participant A as root_agent (agent.py)
    participant L as Gemini (gemini-3.5-flash)
    participant T as tools.py
    participant D as data.json

    Note over U,D: Flow A — Read & Plan the Day
    U->>A: "Plan my day for 27 Nov 2026"
    A->>L: Prompt + instruction + PERSONAL_PROFILE + tool schemas
    L-->>A: Call get_schedule() & get_tasks()
    A->>T: Execute get_schedule() & get_tasks()
    T->>D: load_data() (copies sample_data.json if missing)
    D-->>T: Tasks & fixed schedule JSON
    T-->>A: {"status": "success", ...}
    A->>L: Tool results
    L-->>A: Preference-aware timetable (no overlaps)
    A-->>U: Final daily plan

    Note over U,D: Flow B — Add a Task (Validated Write)
    U->>A: "Add task: Submit OS worksheet, 2026-11-27, high"
    A->>L: Prompt + instruction + tool schemas
    L-->>A: Call add_task(title, deadline, priority)
    A->>T: Execute add_task(...)
    alt Valid & not duplicate
        T->>D: Append task & write data.json
        D-->>T: Saved
        T-->>A: {"status": "success", "task": ...}
        A->>L: Success result
        L-->>A: Confirmation message
        A-->>U: Task added confirmation
    else Invalid date/priority/title or duplicate
        T-->>A: {"status": "error", "message": ...}
        A->>L: Error result
        L-->>A: Honest error explanation
        A-->>U: Reports error (never claims success)
    end
```

---

## Reading Guide

| Symbol / Arrow | Meaning |
| --- | --- |
| **Solid arrow (`-->` / `->>`)** | Runtime request, tool call, or returned data |
| **Dashed arrow (`-.->`)** | Configuration (`.env`) or one-time seed copy (`sample_data.json`) |
| **Cylinder (`[(...)]`)** | Persistent JSON file storage |
| **Circle (`((...))`)** | External cloud LLM (`gemini-3.5-flash`) |
| **Subgraph boundary** | Local Python / Google ADK code boundary |
