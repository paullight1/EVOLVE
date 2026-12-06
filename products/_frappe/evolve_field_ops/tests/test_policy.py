"""Pure business rules and checked repository wiring; no Frappe runtime."""
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import sys
import unittest

APP = Path(__file__).resolve().parents[1]
ROOT = APP.parents[2]
sys.path.insert(0, str(APP))
from evolve_field_ops.policy import (
    RuleViolation, waste_transition, guard_transition, revision, service_date, shift_window,
)

NOW = datetime(2026, 12, 6, 9, 0)


class WasteRules(unittest.TestCase):
    def action(self, state, action, **kw):
        return waste_transition(state, action, "EVIDENCE-1", **kw)

    def test_collection_disposal_and_invoice(self):
        state = {"status": "Scheduled"}
        state.update(self.action(state, "Dispatch Reference", manager=True))
        state.update(self.action(state, "Collect"))
        state.update(self.action(state, "Dispose", gross_grams=120000, tare_grams=20000, detail="Approved disposal site"))
        state.update(self.action(state, "Link Invoice", manager=True, invoice="INV-1"))
        self.assertEqual(state["status"], "Disposed")
        self.assertEqual(state["net_grams"], 100000)
        self.assertEqual(state["sales_invoice"], "INV-1")
        with self.assertRaises(RuleViolation):
            self.action(state, "Link Invoice", manager=True, invoice="INV-2")

    def test_missed_retry_requires_manager(self):
        state = {"status": "Scheduled"}
        state.update(self.action(state, "Miss", detail="Gate closed"))
        with self.assertRaises(RuleViolation):
            self.action(state, "Collect")
        with self.assertRaises(RuleViolation):
            self.action(state, "Retry")
        state.update(self.action(state, "Retry", manager=True))
        self.assertEqual(state["status"], "Scheduled")
        self.assertIsNone(state["miss_reason"])

    def test_weight_and_state_validation(self):
        for gross, tare in ((1, 1), (20, 21), (-1, 0), ("1.1", 0), (True, 0), (2000000001, 0)):
            with self.subTest(gross=gross, tare=tare), self.assertRaises(RuleViolation):
                self.action({"status": "Collected"}, "Dispose", gross_grams=gross, tare_grams=tare, detail="Site")
        with self.assertRaises(RuleViolation):
            self.action({"status": "Scheduled"}, "Dispose", gross_grams=10, tare_grams=0, detail="Site")
        with self.assertRaises(RuleViolation):
            self.action({"status": "Disposed"}, "Collect")
        with self.assertRaises(RuleViolation):
            self.action({"status": "Scheduled"}, "Miss", detail="")

    def test_route_date_and_revision(self):
        today = date(2026, 12, 6)
        self.assertEqual(service_date(today, 6, today), today)
        for day, weekday in ((today, 0), (today - timedelta(days=7), 6), (today + timedelta(days=98), 6)):
            with self.assertRaises(RuleViolation):
                service_date(day, weekday, today)
        for invalid in (True, -1, "²", "1.2", "9" * 20, 2147483647):
            with self.assertRaises(RuleViolation):
                revision(invalid)
        self.assertEqual(revision("1"), 1)


class GuardRules(unittest.TestCase):
    def setUp(self):
        self.state = {
            "status": "Scheduled", "planned_start": NOW - timedelta(minutes=1),
            "planned_end": NOW + timedelta(hours=8),
            "checkpoint_plan": '["GATE","LOBBY"]', "visited_checkpoints": "[]",
            "pending_incidents": "[]",
        }

    def action(self, action, **kw):
        return guard_transition(self.state, action, "EVIDENCE-1", now=NOW, **kw)

    def test_complete_patrol(self):
        self.state.update(self.action("Start", assigned=True))
        with self.assertRaises(RuleViolation):
            self.action("Finish", assigned=True)
        self.state.update(self.action("Visit", assigned=True, checkpoint="GATE"))
        with self.assertRaises(RuleViolation):
            self.action("Visit", assigned=True, checkpoint="GATE")
        with self.assertRaises(RuleViolation):
            self.action("Visit", assigned=True, checkpoint="NOT-PLANNED")
        self.state.update(self.action("Visit", assigned=True, checkpoint="LOBBY"))
        self.state.update(self.action("Finish", assigned=True))
        self.assertEqual(self.state["status"], "Completed")
        self.assertEqual(json.loads(self.state["visited_checkpoints"]), ["GATE", "LOBBY"])

    def test_incident_manager_resolution(self):
        self.state.update(self.action("Start", assigned=True))
        self.state.update(self.action("Incident", assigned=True, detail="Damaged lock", event_key="SHIFT-2"))
        with self.assertRaises(RuleViolation):
            self.action("Resolve Incident", incident="SHIFT-2")
        with self.assertRaises(RuleViolation):
            self.action("Resolve Incident", manager=True, incident="OTHER")
        self.state.update(self.action("Resolve Incident", manager=True, incident="SHIFT-2"))
        self.assertEqual(self.state["pending_incidents"], "[]")

    def test_only_assigned_officer_and_manager_abort(self):
        with self.assertRaises(RuleViolation):
            self.action("Start", manager=True)
        with self.assertRaises(RuleViolation):
            self.action("Abort", assigned=True)
        self.state.update(self.action("Abort", manager=True))
        self.assertEqual(self.state["status"], "Aborted")
        with self.assertRaises(RuleViolation):
            self.action("Start", assigned=True)

    def test_time_and_corrupt_plan(self):
        with self.assertRaises(RuleViolation):
            shift_window(NOW, NOW)
        with self.assertRaises(RuleViolation):
            shift_window(NOW, NOW + timedelta(days=2))
        self.state["planned_start"] = NOW + timedelta(minutes=1)
        with self.assertRaises(RuleViolation):
            self.action("Start", assigned=True)
        self.state["checkpoint_plan"] = '["GATE","GATE"]'
        with self.assertRaises(RuleViolation):
            self.action("Start", assigned=True)

    def test_visit_after_end_rejected(self):
        self.state.update(self.action("Start", assigned=True))
        with self.assertRaises(RuleViolation):
            guard_transition(self.state, "Visit", "REF", assigned=True, checkpoint="GATE",
                             now=self.state["planned_end"] + timedelta(seconds=1))


class Wiring(unittest.TestCase):
    def test_roles_immutable_event_schemas_and_profile_wiring(self):
        dt = APP / "evolve_field_ops/evolve_field_ops/doctype"
        for path in dt.glob("*/*.json"):
            schema = json.loads(path.read_text())
            self.assertEqual(schema["field_order"], [field["fieldname"] for field in schema["fields"]])
            self.assertEqual(schema["allow_rename"], 0)
            self.assertEqual(schema["allow_import"], 0)
            for perm in schema["permissions"]:
                self.assertNotIn(perm["role"], {"Guest", "All", "Desk User"})
                self.assertFalse(any(perm.get(key) for key in ("delete", "share", "export", "email", "print")))
                if schema["name"].endswith("Event"):
                    self.assertFalse(perm.get("write") or perm.get("create"))
        self.assertEqual(len(list(dt.glob("*/*.json"))), 8)
        profiles = json.loads((ROOT / "products/_frappe/evolve_branding/evolve_branding/profiles.json").read_text())
        for name, route in (("waste", "/app/evolve-waste-route"), ("guard", "/app/evolve-guard-shift")):
            profile = json.loads((ROOT / "products" / name / "profile.json").read_text())
            self.assertEqual(profile["applications"], profiles[name]["apps"])
            self.assertEqual(profile["applications"][-2:], ["evolve_field_ops", "evolve_branding"])
            self.assertEqual(profile["entry_path"], route)
            self.assertEqual(profiles[name]["home"], route)


if __name__ == "__main__":
    unittest.main()
