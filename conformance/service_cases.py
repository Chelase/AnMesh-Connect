"""Offline simulation for the draft service fixtures only."""

import json
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock


FIXTURE = Path(__file__).resolve().parents[1] / "examples/service-cases.json"


def simulate(context, steps, now):
    provider = Mock(return_value=None)
    reminders = {}
    permissions = set(context["permissions"])

    def run(step, events):
        op = step["op"]
        if op not in ("query", "request", "confirm", "cancel"):
            raise ValueError(f"Unknown fixture operation: {op}")
        service, effect = ("export.status", "read") if op == "query" else ("reminder.create", "write")
        if context["version"] != "demo-1":
            return "unsupported_version"
        if permissions - {"display", "read", "write"}:
            return "unknown_permission"
        if service not in context["services"]:
            return "unsupported_service"
        if effect not in permissions:
            return "permission_denied"

        if op == "query":
            provider(service)
            events.extend(["called", "completed"])
            return

        key = (context["caller"], context["target"], service, step["key"])
        state, saved = reminders.get(key, (None, None))
        if op == "request":
            args = step["args"]
            if not args.get("time"):
                return "missing_time"
            if not args.get("timezone"):
                return "missing_timezone"
            if args["timezone"] != "UTC" or datetime.fromisoformat(args["time"] + "Z") <= now:
                return "invalid_time"
            if saved is not None and args != saved:
                return "key_conflict"
            if state == "completed":
                events.append("replayed")
                return
            if state == "cancelled":
                return "cancelled"
            reminders[key] = ("pending", args)
            events.append("awaiting_confirmation")
            return

        if state != "pending":
            return "cancelled" if state == "cancelled" else "not_pending"
        if op == "cancel":
            reminders[key] = ("cancelled", saved)
            events.append("cancelled")
            return
        events.append("confirmed")
        provider(service, saved)
        events.extend(["called", "completed"])
        reminders[key] = ("completed", saved)

    for step in steps:
        events = []
        error = run(step, events)
        if error:
            events.append("rejected")
        yield {"events": events, "error": error, "calls": provider.call_count}


class ServiceCases(unittest.TestCase):
    def test_draft_services(self):
        data = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.assertEqual(data["fixture"], "service-cases-draft-1")
        now = datetime.fromisoformat(data["now"])
        # A truncated sequence must not pass by checking only its surviving prefix.
        self.assertCountEqual([(c["id"], len(c["steps"])) for c in data["cases"]], [
            ("read-only", 1), ("missing-capability", 1), ("display-only", 1),
            ("read-cannot-write", 1), ("missing-fields", 2), ("confirmed-retry", 4),
            ("cancel-before-confirm", 3), ("unknown-version", 1), ("unknown-permission", 1),
        ])
        for case in data["cases"]:
            context = {**data["defaults"], **case.get("context", {})}
            steps = case["steps"]
            self.assertTrue(steps, case["id"])
            results = simulate(context, steps, now)
            for index, (step, actual) in enumerate(zip(steps, results, strict=True), 1):
                with self.subTest(case=case["id"], step=index):
                    expected = step["expect"]
                    self.assertIs(type(expected["calls"]), int)
                    self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
