# Prompt Engineering Examples — `productivity_agent`

## Prompt 1: Daily Time-Blocked Study Planner

**Use case:** Planning 27 November 2026 around lectures, club meetings, and deadlines.

1. **Role & Objective:**  
   Act as a student academic planner and build my complete daily schedule for **27 November 2026**.
2. **Context & Constraints:**  
   Follow my `PERSONAL_PROFILE` (most productive in the morning, 45-minute study sessions, 15-minute breaks, evenings free after 8:00 PM). Never move or overlap fixed commitments, and never invent deadlines.
3. **Source Material:**  
   Call `get_schedule()` and `get_tasks()` first and base the plan strictly on those returned results.
4. **Output Format:**  
   Return a **Markdown table** with columns: `Time`, `Activity`, `Category (Fixed / Study / Break)`, and `Priority / Reason`, followed by a 2-bullet summary of deferred tasks.
5. **Examples & Iteration:**  
   *Example row:* `| 11:15 – 12:00 | Finish lab report | Study | High priority (due 2026-11-28) |`  
   *(If the first output skips lunch or packs sessions too tightly, iterate by adding: "Include a 60-minute lunch break between 12:00 and 14:00.")*

---

## Prompt 2: Urgent Task Insertion & Afternoon Re-Planner

**Use case:** Adding a new deadline and re-optimizing the rest of the day.

1. **Role & Objective:**  
   Act as an adaptive schedule coordinator: add a new urgent task and rebuild my afternoon plan for **27 November 2026**.
2. **Context & Constraints:**  
   Only add the task if all required fields are valid (`YYYY-MM-DD` date and `low`/`medium`/`high` priority). Keep my evening free after 8:00 PM and respect 45-minute study blocks with 15-minute breaks.
3. **Source Material:**  
   New task details: **Title:** `"Submit OS lab worksheet"`, **Deadline:** `"2026-11-27"`, **Priority:** `"high"`. After calling `add_task()`, call `get_tasks()` and `get_schedule()` to inspect the updated data.
4. **Output Format:**  
   Output two short sections:  
   - **Confirmation:** One sentence confirming the saved task (or error if failed).  
   - **Updated Afternoon Plan (11:00 – 20:00):** A numbered timeline showing what moved and why.
5. **Examples & Iteration:**  
   *Example timeline item:* `1. 11:15 – 12:00: Submit OS lab worksheet (moved ahead of lab report due to today's deadline).`  
   *(Iterate by asking: "Which lower-priority task should I shift to 2026-11-28?")*

---

## Prompt 3: Weekly Triage & Deadline Risk Audit

**Use case:** Checking workload risk across all upcoming deadlines.

1. **Role & Objective:**  
   Act as a productivity coach and audit my current task backlog to identify deadline risks and suggest what to tackle first.
2. **Context & Constraints:**  
   Audience is a busy Computer Science student balancing coursework and club duties. Be direct and practical; do not add or modify any tasks, and do not invent missing estimates.
3. **Source Material:**  
   Base your audit only on `get_tasks()` and `get_schedule()` for **27 November 2026**.
4. **Output Format:**  
   Return a **bulleted risk report** grouped into `High Risk (Due ≤ 2 days)`, `Medium Risk`, and `Low Risk`, plus a **JSON summary** block at the end with `{"top_task": "...", "free_study_slots_today": <number>}`.
5. **Examples & Iteration:**  
   *Example bullet:* `- Finish lab report (Due: 2026-11-28, High) — Needs immediate morning/early-afternoon focus after the 09:00–11:00 lecture.`  
   *(Iterate by adding: "Estimate how many 45-minute blocks I have free today and assign them to the top 2 tasks.")*
