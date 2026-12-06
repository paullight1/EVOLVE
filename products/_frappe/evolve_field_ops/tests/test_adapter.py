"""Fake DB contract tests; these do not verify live database semantics."""
from copy import deepcopy
from datetime import datetime, date
import hashlib
import importlib
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
NOW = datetime(2026, 12, 6, 9)


class Denied(Exception):
    pass


class Invalid(Exception):
    pass


class Doc(SimpleNamespace):
    def get(self, key):
        return getattr(self, key, None)

    def as_dict(self):
        return dict(vars(self))

    def check_permission(self, action):
        if self.fake.deny_docs:
            raise Denied("document denied")
        if self.doctype.startswith("Evolve") and not self.fake.access.document_permission(self, action):
            raise Denied("document denied")


class DB:
    def __init__(self, state, events):
        self.state, self.events, self.calls = state, events, []

    def savepoint(self, name):
        self.snapshot = deepcopy(self.state), deepcopy(self.events)
        self.calls.append(("savepoint", name))

    def rollback(self, *, save_point):
        self.state.clear()
        self.state.update(self.snapshot[0])
        self.events[:] = self.snapshot[1]
        self.calls.append(("rollback", save_point))

    def set_value(self, dt, name, patch):
        self.calls.append(("write", dt, name))
        self.state[(dt, name)].update(patch)

    def exists(self, dt, name):
        return name if (dt, name) in self.state else None

    def escape(self, user):
        return "'" + user.replace("'", "''") + "'"


class Adapter(unittest.TestCase):
    def setUp(self):
        self.rows = {
            ("Evolve Waste Route", "R1"): {"enabled": 1, "weekday": "Sunday"},
            ("Evolve Waste Pickup", "P1"): {"status": "Scheduled", "revision": 0, "service_date": NOW.date(), "customer": "C1"},
            ("Evolve Guard Shift", "S1"): {"status": "Scheduled", "revision": 0, "assigned_user": "staff",
                "planned_start": NOW.replace(hour=8), "planned_end": NOW.replace(hour=17),
                "checkpoint_plan": '["CP1"]', "visited_checkpoints": "[]", "pending_incidents": "[]"},
            ("Sales Invoice", "I1"): {"docstatus": 1, "customer": "C1", "is_return": 0},
            ("Sales Invoice", "I2"): {"docstatus": 1, "customer": "OTHER", "is_return": 0},
        }
        self.events = []
        self.db = DB(self.rows, self.events)
        self.fail_event = False
        fake = ModuleType("frappe")
        fake.conf = {"evolve_profile": "waste"}
        fake.session = SimpleNamespace(user="staff")
        fake.deny_docs = False
        fake.PermissionError = Denied
        fake.db = self.db
        fake.get_roles = lambda user: self.assigned.get(user, [])
        self.assigned = {"staff": ["Evolve Waste Operator"], "boss": ["Evolve Waste Manager"]}
        fake.whitelist = lambda **kw: lambda f: f
        fake.get_doc = self.get_doc
        fake.get_list = lambda *a, **kw: [SimpleNamespace(name="BIN1", customer="C1", pickup_address="Address")]
        def throw(msg, exc=Invalid):
            raise exc(msg)
        fake.throw = throw
        utils = ModuleType("frappe.utils")
        utils.get_datetime = lambda value: value if isinstance(value, datetime) else datetime.fromisoformat(value)
        utils.getdate = lambda value: value.date() if isinstance(value, datetime) else (value if isinstance(value, date) else date.fromisoformat(value))
        utils.now_datetime = lambda: NOW
        self.fake = fake
        self.patcher = patch.dict(sys.modules, {"frappe": fake, "frappe.utils": utils})
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        for name in ("evolve_field_ops.access", "evolve_field_ops.operations"):
            sys.modules.pop(name, None)
            self.addCleanup(sys.modules.pop, name, None)
        self.access = importlib.import_module("evolve_field_ops.access")
        self.ops = importlib.import_module("evolve_field_ops.operations")
        fake.access = self.access

    def get_doc(self, dt, name=None, for_update=False):
        if isinstance(dt, dict):
            doc = Doc(**dt)
            doc.flags = SimpleNamespace()
            doc.name = dt.get("pickup_key", dt.get("event_key"))
            def insert(ignore_permissions=False):
                self.assertTrue(ignore_permissions)
                self.assertIs(doc.flags.field_ops_token, self.ops.TOKEN)
                if dt["doctype"].endswith("Event"):
                    if self.fail_event:
                        raise RuntimeError("event write failed")
                    self.events.append(dict(dt))
                else:
                    self.rows[(dt["doctype"], doc.name)] = dict(dt)
            doc.insert = insert
            return doc
        self.assertTrue(for_update)
        self.db.calls.append(("lock", dt, name))
        row = dict(self.rows[(dt, name)])
        row.pop("doctype", None)
        return Doc(doctype=dt, name=name, fake=self.fake, **row)

    def action(self, kind, name, action, revision, **kw):
        return self.ops.perform_action(kind, name, action, revision, "REF", **kw)

    def test_generate_idempotent(self):
        self.fake.session.user = "boss"
        first = self.ops.generate_pickups("R1", "2026-12-06")
        second = self.ops.generate_pickups("R1", "2026-12-06")
        self.assertEqual((first["created"], second["existing"]), (1, 1))
        self.assertEqual(second["created"], 0)
        key = hashlib.sha256(b"BIN1|2026-12-06").hexdigest()
        self.assertIn(("Evolve Waste Pickup", key), self.rows)
        self.assertEqual(self.events[0]["event_key"], key + "-0")

    def test_waste_rollback_and_stale_revision(self):
        self.action("waste", "P1", "Collect", 0)
        before = deepcopy(self.rows)
        self.fail_event = True
        with self.assertRaises(RuntimeError):
            self.action("waste", "P1", "Dispose", 1, gross_grams=1000, tare_grams=100, detail="Site")
        self.assertEqual(self.rows, before)
        self.fail_event = False
        with self.assertRaises(Invalid):
            self.action("waste", "P1", "Dispose", 0, gross_grams=1000, tare_grams=100, detail="Site")
        self.assertEqual(len(self.events), 1)

    def test_invoice_must_belong_to_customer_and_be_submitted(self):
        self.rows[("Evolve Waste Pickup", "P1")]["status"] = "Disposed"
        self.fake.session.user = "boss"
        with self.assertRaises(Invalid):
            self.action("waste", "P1", "Link Invoice", 0, invoice="I2")
        self.action("waste", "P1", "Link Invoice", 0, invoice="I1")
        self.assertEqual(self.rows[("Evolve Waste Pickup", "P1")]["sales_invoice"], "I1")

    def test_wrong_profile_and_guest(self):
        self.fake.session.user = "Guest"
        with self.assertRaises(Denied):
            self.action("waste", "P1", "Collect", 0)
        self.fake.session.user = "staff"
        with self.assertRaises(Denied):
            self.action("guard", "S1", "Start", 0)
        self.assertEqual(self.db.calls, [])

    def guard_setup(self):
        self.fake.conf["evolve_profile"] = "guard"
        self.assigned = {"staff": ["Evolve Guard Officer"], "other": ["Evolve Guard Officer"], "boss": ["Evolve Guard Manager"]}

    def test_guard_list_and_document_isolation(self):
        self.guard_setup()
        self.assertEqual(self.access.query_conditions("staff", "Evolve Guard Shift"),
                         "`tabEvolve Guard Shift`.`assigned_user` = 'staff'")
        self.assertEqual(self.access.query_conditions("staff", "Evolve Guard Post"), "1=0")
        self.assertEqual(self.access.query_conditions("staff", "Evolve Waste Pickup"), "1=0")
        self.fake.session.user = "other"
        with self.assertRaises(Denied):
            self.action("guard", "S1", "Start", 0)
        self.fake.session.user = "staff"
        self.action("guard", "S1", "Start", 0)
        self.assertEqual(self.events[-1]["assigned_user"], "staff")

    def test_patrol_event_actor_and_incident_resolution(self):
        self.guard_setup()
        self.action("guard", "S1", "Start", 0)
        self.action("guard", "S1", "Visit", 1, checkpoint="CP1")
        self.action("guard", "S1", "Incident", 2, detail="Incident")
        self.action("guard", "S1", "Finish", 3)
        self.fake.session.user = "boss"
        self.action("guard", "S1", "Resolve Incident", 4, incident="S1-3")
        self.assertEqual(self.events[-1]["actor"], "boss")
        self.assertEqual(self.events[-1]["incident_event"], "S1-3")
        self.assertEqual(self.rows[("Evolve Guard Shift", "S1")]["pending_incidents"], "[]")


if __name__ == "__main__":
    unittest.main()
