import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from productivity_agent import tools

SAMPLE = {
    "tasks": [
        {"title": "Finish lab report", "deadline": "2026-11-28", "priority": "high", "completed": False},
        {"title": "Revise computing mathematics", "deadline": "2026-11-30", "priority": "medium", "completed": False},
        {"title": "Prepare club activity materials", "deadline": "2026-12-01", "priority": "low", "completed": False},
    ],
    "schedule": [
        {"time": "09:00-11:00", "event": "Programming lecture"},
        {"time": "14:00-15:00", "event": "Club meeting"},
    ],
}


class ToolTestCase(unittest.TestCase):
    def use_data(self, data):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "data.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        patcher = mock.patch.object(tools, "DATA", path)
        patcher.start()
        self.addCleanup(patcher.stop)

    def setUp(self):
        self.use_data(SAMPLE)


class GetUpcomingTasksTests(ToolTestCase):
    def test_sample_order_and_days_left(self):
        result = tools.get_upcoming_tasks(7)
        self.assertEqual(result["status"], "success")
        self.assertEqual([t["days_left"] for t in result["tasks"]], [1, 3, 4])
        self.assertEqual(result["tasks"][0]["title"], "Finish lab report")

    def test_window_excludes_later_tasks(self):
        titles = [t["title"] for t in tools.get_upcoming_tasks(3)["tasks"]]
        self.assertEqual(titles, ["Finish lab report", "Revise computing mathematics"])

    def test_completed_excluded(self):
        data = json.loads(json.dumps(SAMPLE))
        data["tasks"][0]["completed"] = True
        self.use_data(data)
        titles = [t["title"] for t in tools.get_upcoming_tasks(7)["tasks"]]
        self.assertNotIn("Finish lab report", titles)

    def test_overdue_flagged(self):
        data = json.loads(json.dumps(SAMPLE))
        data["tasks"][0]["deadline"] = "2026-11-25"
        self.use_data(data)
        first = tools.get_upcoming_tasks(7)["tasks"][0]
        self.assertTrue(first["overdue"])
        self.assertEqual(first["days_left"], -2)

    def test_priority_breaks_deadline_ties(self):
        data = {"tasks": [
            {"title": "low one", "deadline": "2026-11-28", "priority": "low", "completed": False},
            {"title": "high one", "deadline": "2026-11-28", "priority": "high", "completed": False},
        ], "schedule": []}
        self.use_data(data)
        titles = [t["title"] for t in tools.get_upcoming_tasks(7)["tasks"]]
        self.assertEqual(titles, ["high one", "low one"])

    def test_invalid_input(self):
        self.assertEqual(tools.get_upcoming_tasks(7, "27/11/2026")["status"], "error")
        self.assertEqual(tools.get_upcoming_tasks(-1)["status"], "error")


class AgentRegistrationTests(unittest.TestCase):
    def test_tools_registered(self):
        from productivity_agent.agent import root_agent

        names = {getattr(t, "__name__", None) for t in root_agent.tools}
        self.assertEqual(
            names,
            {"get_tasks", "get_schedule", "add_task", "get_upcoming_tasks"},
        )


if __name__ == "__main__":
    unittest.main()
