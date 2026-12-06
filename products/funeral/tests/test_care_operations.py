"""Exercise the adapter contract with a fake DB and rollback; not a database test."""
from copy import deepcopy
from datetime import datetime
import importlib
from pathlib import Path
import sys
from types import SimpleNamespace, ModuleType
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evolve_care"))
from evolve_care.policy import OPERATOR, SUPERVISOR


class Denied(Exception):
    pass


class Invalid(Exception):
    pass


class FakeDoc(SimpleNamespace):
    def get(self, key):
        return getattr(self, key, None)

    def check_permission(self, permission):
        self.checks.append((self.name, permission))
        if not self.allowed:
            raise Denied("Doc permission denied")


class FakeDB:
    def __init__(self, state):
        self.state = state
        self.events = []
        self.calls = []

    def savepoint(self, name):
        self.snapshot = deepcopy(self.state), deepcopy(self.events)
        self.calls.append(("savepoint", name))

    def set_value(self, doctype, name, key, value=None):
        self.calls.append(("write", doctype, name))
        update = key if isinstance(key, dict) else {key: value}
        self.state[(doctype, name)].update(update)

    def rollback(self, *, save_point):
        self.calls.append(("rollback", save_point))
        self.state.clear()
        self.state.update(self.snapshot[0])
        self.events[:] = self.snapshot[1]


class OperationsContractTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 6, 9, 0)
        self.state = {
            ("Evolve Care Case", "CARE-1"): dict(
                name="CARE-1", profile="mortuary", revision=0, status="Registered",
                current_bay=None, hold_reference=None, authorization_reference=None,
                release_reference=None, service_at=None, service_location=None,
            ),
            ("Evolve Care Bay", "B1"): dict(name="B1", enabled=1, occupied_case=None),
            ("Evolve Care Bay", "B2"): dict(name="B2", enabled=1, occupied_case=None),
        }
        self.db = FakeDB(self.state)
        self.checks = []
        self.user = "operator@example.invalid"
        self.assigned = [OPERATOR]
        self.fail_event = False
        self.deny_document = False
        fake = ModuleType("frappe")
        fake.conf = {"evolve_profile": "mortuary"}
        fake.session = SimpleNamespace(user=self.user)
        fake.get_roles = lambda user: list(self.assigned)
        fake.PermissionError = Denied
        fake.db = self.db
        fake.get_doc = self.get_doc
        fake.whitelist = lambda **kw: lambda f: f
        def throw(msg, exc=Invalid):
            raise exc(msg)
        fake.throw = throw
        utils = ModuleType("frappe.utils")
        utils.get_datetime = lambda value: value if isinstance(value, datetime) else datetime.fromisoformat(value)
        utils.now_datetime = lambda: self.now
        self.fake = fake
        self.patcher = patch.dict(sys.modules, {"frappe": fake, "frappe.utils": utils})
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.addCleanup(sys.modules.pop, "evolve_care.operations", None)
        sys.modules.pop("evolve_care.operations", None)
        self.ops = importlib.import_module("evolve_care.operations")

    def get_doc(self, doctype, name=None, *, for_update=False):
        if isinstance(doctype, dict):
            payload = dict(doctype)
            def insert(ignore_permissions=False):
                if self.fail_event:
                    raise RuntimeError("event insert failed")
                self.assertTrue(ignore_permissions)
                self.assertIs(record.flags.care_event_token, self.ops.EVENT_TOKEN)
                self.db.events.append(payload)
            record = SimpleNamespace(flags=SimpleNamespace(), insert=insert)
            return record
        self.assertTrue(for_update)
        self.db.calls.append(("lock", doctype, name))
        return FakeDoc(**self.state[(doctype, name)], checks=self.checks, allowed=not self.deny_document)

    def call(self, action, rev, **kw):
        return self.ops.perform_action("CARE-1", action, "DOC-REF", rev, **kw)

    def case(self):
        return self.state[("Evolve Care Case", "CARE-1")]

    def bay(self, name):
        return self.state[("Evolve Care Bay", name)]

    def test_admission_and_transfer_lock_order_and_event(self):
        self.call("Admit", 0, bay="B2")
        self.assertEqual(self.case()["current_bay"], "B2")
        self.assertEqual(self.bay("B2")["occupied_case"], "CARE-1")
        self.db.calls.clear()
        self.call("Transfer", 1, bay="B1")
        self.assertEqual([c for c in self.db.calls if c[0] == "lock"], [
            ("lock", self.ops.CASE, "CARE-1"), ("lock", self.ops.BAY, "B1"), ("lock", self.ops.BAY, "B2")
        ])
        self.assertEqual(self.bay("B1")["occupied_case"], "CARE-1")
        self.assertIsNone(self.bay("B2")["occupied_case"])
        event = self.db.events[-1]
        self.assertEqual((event["event_key"], event["actor"], event["from_bay"], event["to_bay"]),
                         ("CARE-1-2", self.user, "B2", "B1"))
        self.assertEqual(event["event_at"], self.now)

    def test_release_is_supervised_and_hold_blocks_it(self):
        self.call("Admit", 0, bay="B1")
        with self.assertRaises(Invalid):
            self.call("Authorize", 1)
        self.assigned = [SUPERVISOR]
        self.call("Authorize", 1)
        self.call("Hold", 2)
        with self.assertRaises(Invalid):
            self.call("Release", 3)
        self.assertEqual(self.case()["revision"], 3)
        self.assertEqual(self.bay("B1")["occupied_case"], "CARE-1")
        self.call("Clear Hold", 3)
        self.call("Release", 4)
        self.assertEqual(self.case()["status"], "Released")
        self.assertIsNone(self.bay("B1")["occupied_case"])

    def test_stale_submission_does_not_write_or_append(self):
        self.call("Admit", 0, bay="B1")
        before = deepcopy(self.state)
        with self.assertRaises(Invalid):
            self.call("Transfer", 0, bay="B2")
        self.assertEqual(before, self.state)
        self.assertEqual(len(self.db.events), 1)

    def test_occupied_bay_rejected_without_state_change(self):
        self.bay("B1")["occupied_case"] = "OTHER"
        before = deepcopy(self.state)
        with self.assertRaises(Invalid):
            self.call("Admit", 0, bay="B1")
        self.assertEqual(before, self.state)
        self.assertEqual(self.db.events, [])

    def test_failed_event_rolls_back_case_and_storage(self):
        before = deepcopy(self.state)
        self.fail_event = True
        with self.assertRaises(RuntimeError):
            self.call("Admit", 0, bay="B1")
        self.assertEqual(before, self.state)
        self.assertEqual(self.db.events, [])
        self.assertEqual(self.db.calls[-1][0], "rollback")

    def test_role_and_document_permissions_required(self):
        self.assigned = []
        with self.assertRaises(Denied):
            self.call("Admit", 0, bay="B1")
        self.assertEqual(self.db.calls, [])
        self.assigned = [OPERATOR]
        self.deny_document = True
        with self.assertRaises(Denied):
            self.call("Admit", 0, bay="B1")
        self.assertEqual(self.case()["revision"], 0)
        self.assertEqual(self.db.events, [])
        self.assertIn(("CARE-1", "write"), self.checks)

    def test_wrong_site_and_guest_rejected_before_writes(self):
        self.fake.conf["evolve_profile"] = "retail"
        with self.assertRaises(Denied):
            self.call("Admit", 0, bay="B1")
        self.fake.conf["evolve_profile"] = "mortuary"
        self.fake.session.user = "Guest"
        with self.assertRaises(Denied):
            self.call("Admit", 0, bay="B1")
        self.assertEqual(self.db.calls, [])

    def test_invalid_revision_rejected(self):
        for value in (True, -1, "2.5", "²", "9" * 100, "2147483647"):
            with self.subTest(value=value), self.assertRaises(Invalid):
                self.call("Admit", value, bay="B1")
        self.assertEqual(self.db.calls, [])


if __name__ == "__main__":
    unittest.main()
