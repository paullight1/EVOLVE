from datetime import datetime, timedelta
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
APP = ROOT / "products/funeral/evolve_care"
sys.path.insert(0, str(APP))
from evolve_care.policy import RuleViolation, plan_bays, plan_transition

NOW = datetime(2026, 12, 6, 9, 0)


def state(profile, **values):
    return dict(profile=profile, status="Registered", current_bay=None,
                hold_reference=None, authorization_reference=None, **values)


def action(s, name, **kw):
    return plan_transition(s["profile"], s, name, "DOC-001", now=NOW, **kw)


class CarePolicyTests(unittest.TestCase):
    def test_funeral_full_lifecycle(self):
        s = state("funeral")
        s.update(action(s, "Authorize", supervisor=True))
        s.update(action(s, "Schedule Service", service_at=NOW + timedelta(hours=1), location="Chapel"))
        s.update(action(s, "Receive"))
        s.update(action(s, "Release", supervisor=True))
        with self.assertRaises(RuleViolation):
            action(s, "Complete Service")
        s["service_at"] = NOW - timedelta(minutes=1)
        s.update(action(s, "Complete Service"))
        self.assertEqual(s["status"], "Completed")
        with self.assertRaises(RuleViolation):
            action(s, "Schedule Service", service_at=NOW + timedelta(hours=1), location="Chapel")

    def test_mortuary_intake_transfer_release(self):
        s = state("mortuary")
        s.update(action(s, "Admit", bay="A1"))
        self.assertEqual(s["current_bay"], "A1")
        s.update(action(s, "Transfer", bay="A2"))
        s.update(action(s, "Authorize", supervisor=True))
        s.update(action(s, "Release", supervisor=True))
        self.assertEqual(s["status"], "Released")
        self.assertIsNone(s["current_bay"])

    def test_supervisor_and_hold_gate(self):
        s = state("funeral")
        s.update(action(s, "Receive"))
        with self.assertRaises(RuleViolation):
            action(s, "Release", supervisor=True)
        with self.assertRaises(RuleViolation):
            action(s, "Authorize")
        s.update(action(s, "Authorize", supervisor=True))
        s.update(action(s, "Hold", supervisor=True))
        with self.assertRaises(RuleViolation):
            action(s, "Release", supervisor=True)
        s.update(action(s, "Clear Hold", supervisor=True))
        s.update(action(s, "Revoke Authorization", supervisor=True))
        with self.assertRaises(RuleViolation):
            action(s, "Release", supervisor=True)

    def test_profile_and_invalid_action_gates(self):
        with self.assertRaises(RuleViolation):
            action(state("funeral"), "Admit", bay="A1")
        with self.assertRaises(RuleViolation):
            action(state("mortuary"), "Receive")
        with self.assertRaises(RuleViolation):
            action(state("mortuary"), "Schedule Service", service_at=NOW + timedelta(hours=1), location="Chapel")
        with self.assertRaises(RuleViolation):
            action(state("mortuary"), "Transfer", bay="A1")
        with self.assertRaises(RuleViolation):
            action(state("funeral"), "Edit")
        with self.assertRaises(RuleViolation):
            plan_transition("mortuary", state("funeral"), "Receive", "DOC-1")

    def test_reference_and_time_validation(self):
        s = state("funeral")
        for ref in ("", " ", "x" * 141, "a\nb", None):
            with self.subTest(ref=ref), self.assertRaises(RuleViolation):
                plan_transition("funeral", s, "Receive", ref)
        with self.assertRaises(RuleViolation):
            action(s, "Schedule Service", service_at=NOW, location="Chapel")
        with self.assertRaises(RuleViolation):
            action(s, "Schedule Service", service_at=NOW + timedelta(hours=1), location="")

    def test_bay_occupancy_and_release(self):
        bays = {"A": {"enabled": 1, "occupied_case": "CASE-1"},
                "B": {"enabled": 1, "occupied_case": None},
                "C": {"enabled": 0, "occupied_case": None},
                "D": {"enabled": 1, "occupied_case": "CASE-2"}}
        self.assertEqual(plan_bays("CASE-1", "A", "B", bays), {"A": None, "B": "CASE-1"})
        self.assertEqual(plan_bays("CASE-1", "A", None, bays), {"A": None})
        for target in ("C", "D", "Z"):
            with self.assertRaises(RuleViolation):
                plan_bays("CASE-1", "A", target, bays)
        with self.assertRaises(RuleViolation):
            plan_bays("CASE-2", "A", "B", bays)
        self.assertEqual(plan_bays("CASE-1", "A", "A", bays), {})

    def test_schema_permissions_and_profile_wiring(self):
        root = APP / "evolve_care/evolve_care/doctype"
        for slug in ("evolve_care_case", "evolve_care_bay", "evolve_care_event"):
            schema = json.loads((root / slug / (slug + ".json")).read_text())
            self.assertEqual(schema["field_order"], [f["fieldname"] for f in schema["fields"]])
            self.assertEqual(schema["allow_rename"], 0)
            self.assertEqual(schema["allow_import"], 0)
            for p in schema["permissions"]:
                self.assertNotIn(p["role"], ("Guest", "All", "Desk User"))
                self.assertFalse(any(p.get(k) for k in ("delete", "share", "export", "email", "print")))
                if slug.endswith("event"):
                    self.assertFalse(p.get("create") or p.get("write"))
        profiles = json.loads((ROOT / "products/_frappe/evolve_branding/evolve_branding/profiles.json").read_text())
        for name in ("funeral", "mortuary"):
            profile = json.loads((ROOT / "products" / name / "profile.json").read_text())
            self.assertEqual(profile["applications"], profiles[name]["apps"])
            self.assertEqual(profile["entry_path"], "/app/evolve-care-case")
            self.assertIn("evolve_care", profile["applications"])
            self.assertTrue((ROOT / "products/funeral/evolve_care/pyproject.toml").is_file())


if __name__ == "__main__":
    unittest.main()
