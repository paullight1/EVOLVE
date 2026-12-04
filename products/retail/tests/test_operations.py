"""Offline API contracts against fixtures and the pinned ERPNext schemas."""
from pathlib import Path
import importlib
import json
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
APP = ROOT / "products/retail/evolve_retail"
sys.path.insert(0, str(APP))

class PermissionError_(Exception):
    pass

class ValidationError_(Exception):
    pass

def throw(message, exc):
    raise exc(message)

def fake_frappe():
    return SimpleNamespace(
        conf={"evolve_profile": "retail"}, session=SimpleNamespace(user="manager@example.test"),
        get_roles=lambda: ["Sales Manager"], PermissionError=PermissionError_,
        ValidationError=ValidationError_, throw=throw, whitelist=lambda **kw: lambda fn: fn,
        has_permission=lambda dt, ptype: True, get_list=lambda *a, **kw: [],
    )

with patch.dict(sys.modules, {"frappe": fake_frappe()}):
    operations = importlib.import_module("evolve_retail.operations")


class RetailOperationsTests(unittest.TestCase):
    def setUp(self):
        self.frappe = fake_frappe()
        self.patch = patch.object(operations, "frappe", self.frappe)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_exact_signed_activity(self):
        rows = [
            {"posting_date": "2026-12-04", "pos_profile": "Shop A", "is_return": 0, "base_grand_total": "12.10"},
            {"posting_date": "2026-12-04", "pos_profile": "Shop A", "is_return": 1, "base_grand_total": "-2.05"},
            {"posting_date": "2026-12-04", "pos_profile": "Shop B", "is_return": "0", "base_grand_total": "0.20"},
        ]
        result = operations.summarize_sales(rows)
        self.assertEqual(result["totals"], {"sales": 2, "returns": 1, "sales_amount": "12.30",
                         "return_amount": "-2.05", "net_amount": "10.25"})
        self.assertEqual(len(result["breakdown"]), 2)

    def test_invalid_filters(self):
        for start, end, level in [("20261204", "2026-12-04", 5), ("2026-12-04", "2026-12-01", 5),
                                  ("2026-11-01", "2026-12-04", 5), ("2026-12-04", "2026-12-04", "NaN"),
                                  ("2026-12-04", "2026-12-04", -1)]:
            with self.subTest(start=start, end=end, level=level), self.assertRaises(ValidationError_):
                operations.validate_filters("A", start, end, None, level)

    def test_manager_and_profile_required(self):
        self.frappe.get_roles = lambda: ["Sales User"]
        with self.assertRaises(PermissionError_):
            operations.check_manager()
        self.frappe.get_roles = lambda: ["Sales Manager"]
        self.frappe.conf["evolve_profile"] = "school"
        with self.assertRaises(PermissionError_):
            operations.check_manager()
        self.frappe.conf["evolve_profile"] = "retail"
        self.frappe.session.user = "Guest"
        with self.assertRaises(PermissionError_):
            operations.check_manager()

    def test_no_partial_sales_when_source_not_readable(self):
        self.frappe.has_permission = lambda dt, ptype: dt != "Sales Invoice"
        result = operations.permitted_section(operations.sales_section, "A", "2026-12-04", "2026-12-04")
        self.assertEqual(result["state"], "unavailable")
        self.assertNotIn("totals", result)

    def test_source_filters_prevent_consolidation_double_count(self):
        calls = []
        def get_list(dt, **kw):
            calls.append((dt, kw))
            return [{"name": dt, "posting_date": "2026-12-04", "pos_profile": "Shop",
                     "is_return": 0, "base_grand_total": "15.00"}]
        self.frappe.get_list = get_list
        result = operations.sales_section("A", "2026-12-04", "2026-12-04")
        self.assertEqual(result["totals"]["net_amount"], "30.00")
        self.assertEqual([dt for dt, _ in calls], ["POS Invoice", "Sales Invoice"])
        for dt, kw in calls:
            self.assertEqual(kw["filters"]["docstatus"], 1)
            self.assertEqual(kw["filters"]["company"], "A")
            self.assertNotIn("ignore_permissions", kw)
        self.assertNotIn("consolidated_invoice", calls[0][1]["filters"])
        self.assertEqual(calls[1][1]["filters"]["is_created_using_pos"], 1)
        self.assertEqual(calls[1][1]["filters"]["is_consolidated"], 0)

    def test_sales_limit_withholds_totals(self):
        self.frappe.get_list = lambda dt, **kw: [{}, {}, {}] if dt == "POS Invoice" else []
        with patch.object(operations, "INVOICE_LIMIT", 2):
            result = operations.sales_section("A", "2026-12-04", "2026-12-04")
        self.assertEqual(result["state"], "limit")
        self.assertNotIn("totals", result)

    def test_unreadable_amount_withholds_totals(self):
        self.frappe.get_list = lambda dt, **kw: [{"posting_date": "2026-12-04", "pos_profile": "X", "is_return": 0,
                                                 "base_grand_total": "*****"}]
        result = operations.sales_section("A", "2026-12-04", "2026-12-04")
        self.assertEqual(result["state"], "unavailable")

    def test_warehouse_scope_and_partial_list(self):
        calls = []
        def get_list(dt, **kw):
            calls.append((dt, kw))
            return [{"name": "W"}] if dt == "Warehouse" else [{"name": "B1"}, {"name": "B2"}]
        self.frappe.get_list = get_list
        with patch.object(operations, "BIN_LIMIT", 1):
            result = operations.stock_section("A", "W", operations.number("5"))
        self.assertTrue(result["partial"])
        self.assertEqual(len(result["entries"]), 1)
        self.assertEqual(calls[0][1]["filters"], {"name": "W", "company": "A", "is_group": 0, "disabled": 0})
        self.assertEqual(calls[1][1]["filters"], {"warehouse": "W", "company": "A", "actual_qty": ["<=", "5"]})
        self.frappe.get_list = lambda *a, **kw: []
        self.assertEqual(operations.permitted_section(operations.stock_section, "A", "Other", 5)["state"], "unavailable")

    def test_company_scope_required(self):
        with self.assertRaises(PermissionError_):
            operations.permitted_company("Other")
        self.frappe.get_list = lambda *a, **kw: [{"name": "A", "default_currency": "NGN"}]
        self.assertEqual(operations.permitted_company("A"), "NGN")

    def test_closing_checks_document_and_masks_before_reading(self):
        checks = []
        class Row(dict):
            __getattr__ = dict.__getitem__
        doc = SimpleNamespace(name="C1", company="A", posting_date="2026-12-04", pos_profile="Shop",
                              user="cashier@example.test", status="Submitted", docstatus=1,
                              payment_reconciliation=[Row(mode_of_payment="Cash", expected_amount="20", closing_amount="18",
                                                          difference="-2")],
                              check_permission=lambda p: checks.append(p),
                              apply_fieldlevel_read_permissions=lambda: checks.append("mask"))
        self.frappe.get_list = lambda *a, **kw: [{"name": "C1"}]
        self.frappe.get_doc = lambda *a: doc
        result = operations.closing_section("A", "2026-12-04", "2026-12-04")
        self.assertEqual(checks, ["read", "mask"])
        self.assertTrue(result["entries"][0]["needs_review"])
        self.assertEqual(result["entries"][0]["modes"][0]["difference"], "-2")
        doc.status = "Failed"
        self.assertFalse(operations.closing_section("A", "2026-12-04", "2026-12-04")["entries"][0]["reconciled"])
        def deny(p):
            raise PermissionError_
        doc.check_permission = deny
        self.assertEqual(operations.permitted_section(operations.closing_section, "A", "2026-12-04", "2026-12-04")["state"],
                         "unavailable")

    def test_pinned_schema_fields_exist(self):
        erp = ROOT / "foundations/frappe/erpnext/erpnext"
        required = {
            "accounts/doctype/pos_invoice/pos_invoice.json": {"company", "posting_date", "is_pos", "pos_profile", "is_return", "base_grand_total"},
            "accounts/doctype/sales_invoice/sales_invoice.json": {"company", "posting_date", "is_pos", "pos_profile", "is_return",
                                                                   "base_grand_total", "is_created_using_pos", "is_consolidated"},
            "accounts/doctype/pos_closing_entry/pos_closing_entry.json": {"company", "posting_date", "status", "pos_profile", "user", "payment_reconciliation"},
            "accounts/doctype/pos_closing_entry_detail/pos_closing_entry_detail.json": {"mode_of_payment", "expected_amount", "closing_amount", "difference"},
            "accounts/doctype/pos_opening_entry/pos_opening_entry.json": {"company", "status", "pos_profile", "user", "period_start_date"},
            "stock/doctype/bin/bin.json": {"company", "warehouse", "item_code", "actual_qty", "projected_qty", "stock_uom"},
            "stock/doctype/warehouse/warehouse.json": {"company", "is_group", "disabled"},
            "setup/doctype/company/company.json": {"is_group", "default_currency"},
        }
        for path, expected in required.items():
            with self.subTest(path=path):
                fields = {f["fieldname"] for f in json.loads((erp / path).read_text())["fields"]}
                self.assertTrue(expected <= fields, expected - fields)
        profile = json.loads((ROOT / "products/retail/profile.json").read_text())
        shared = json.loads((ROOT / "products/_frappe/evolve_branding/evolve_branding/profiles.json").read_text())
        self.assertEqual(profile["applications"], shared["retail"]["apps"])
        self.assertIn("evolve_retail", profile["applications"])
        page_file = APP / "evolve_retail/evolve_retail/page/evolve_retail_operations/evolve_retail_operations.json"
        page = json.loads(page_file.read_text())
        self.assertEqual({r["role"] for r in page["roles"]}, operations.MANAGER_ROLES)

if __name__ == "__main__":
    unittest.main()
