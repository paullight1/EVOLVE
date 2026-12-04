"""Offline tests of Evolve's extension contract; not a Frappe runtime test."""

from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

APP = Path(__file__).resolve().parents[1] / "evolve_branding"
sys.path.insert(0, str(APP))

from evolve_branding import branding, install


class BrandingContractTests(unittest.TestCase):
    def test_invalid_profile_fails_before_configuration(self):
        with self.assertRaises(ValueError):
            branding.get_profile("../../private")

    def test_boot_changes_identity_without_changing_internal_ids(self):
        boot = {"app_data": [
            {"app_name": "erpnext", "app_title": "ERPNext", "route": "/desk/home"},
            {"app_name": "client_custom", "app_title": "Client custom"},
        ], "apps_data": {"apps": [{"app_name": "erpnext", "title": "ERPNext"}]}, "company": "Example Ltd"}
        fake = SimpleNamespace(conf={"evolve_profile": "accounting"})
        with patch.dict(sys.modules, {"frappe": fake}):
            branding.extend_bootinfo(boot)
        self.assertEqual(boot["app_data"][0]["app_title"], "Evolve Accounting")
        self.assertEqual(boot["app_data"][0]["app_name"], "erpnext")
        self.assertEqual(boot["app_data"][0]["route"], "/desk/home")
        self.assertEqual(boot["app_data"][1], {"app_name": "client_custom", "app_title": "Client custom"})
        self.assertEqual(boot["company"], "Example Ltd")
        self.assertEqual(boot["apps_data"]["apps"][0]["title"], "Evolve Accounting")

    def test_site_profiles_do_not_leak_between_requests(self):
        first = SimpleNamespace(conf={"evolve_profile": "hospital"})
        second = SimpleNamespace(conf={"evolve_profile": "school"})
        with patch.dict(sys.modules, {"frappe": first}):
            hospital = branding.site_brand()
        with patch.dict(sys.modules, {"frappe": second}):
            school = branding.site_brand()
        self.assertEqual(hospital["name"], "Evolve Hospital")
        self.assertEqual(school["name"], "Evolve School")

    def test_website_context_escapes_dynamic_identity(self):
        with patch.object(branding, "site_brand", return_value={"name": '<script>bad</script>', "id": "erp"}):
            result = branding.update_website_context({})
        self.assertNotIn("<script>", result["brand_html"])
        self.assertIn("&lt;script&gt;", result["brand_html"])

    def test_website_brand_reaches_serialized_boot_and_preserves_existing_values(self):
        context = {"boot": {"lang": "en", "sitename": "school.example"}}
        fake = SimpleNamespace(conf={"evolve_profile": "school"})
        with patch.dict(sys.modules, {"frappe": fake}):
            result = branding.update_website_context(context)
        self.assertEqual(result["boot"]["evolve_branding"]["name"], "Evolve School")
        self.assertEqual(result["boot"]["lang"], "en")
        self.assertEqual(result["boot"]["sitename"], "school.example")
        self.assertEqual(context["boot"], {"lang": "en", "sitename": "school.example"})

    def test_install_only_writes_available_branding_fields(self):
        writes = []
        supported = {"Website Settings": {"app_name", "favicon"}, "Navbar Settings": {"app_logo"}}
        fake = SimpleNamespace(
            conf={"evolve_profile": "retail"},
            db=SimpleNamespace(
                exists=lambda doctype, name: name in supported,
                set_single_value=lambda doctype, values: writes.append((doctype, values)),
            ),
            get_meta=lambda doctype: SimpleNamespace(has_field=lambda field: field in supported[doctype]),
            clear_cache=lambda: None,
        )
        with patch.dict(sys.modules, {"frappe": fake}):
            result = install.apply_branding()
        self.assertEqual(result["name"], "Evolve Retail")
        self.assertEqual([doctype for doctype, values in writes], ["Website Settings", "Navbar Settings"])
        self.assertEqual(set(writes[0][1]), {"app_name", "favicon"})

    def test_profiles_resolve_real_sources_and_install_branding_last(self):
        root = APP.parents[2]
        for key, profile in branding.profiles().items():
            self.assertEqual(profile["apps"][-1], "evolve_branding")
            self.assertTrue(profile["home"].startswith("/"))
            self.assertTrue((root / "products" / key / "profile.json").is_file(), key)
        original = {"retail", "school", "pharmacy", "hospital", "accounting", "erp", "hr", "warehouse", "crm", "procurement", "property", "manufacturing"}
        added = {"maintenance", "waste", "funeral", "mortuary", "water", "equipment", "attendance", "guard", "collections", "franchise", "quality", "invoice", "trade"}
        self.assertEqual(set(branding.profiles()), original | added)

    def test_new_extension_app_labels_follow_site_identity(self):
        for profile, app, expected in [
            ("attendance", "hrms", "Evolve Attendance"),
            ("guard", "hrms", "Evolve Guard"),
            ("collections", "lending", "Evolve Collections"),
            ("invoice", "nigeria_compliance_via_digitax", "Evolve Invoice"),
            ("trade", "exim", "Evolve Trade"),
        ]:
            with self.subTest(profile=profile):
                boot = {"app_data": [{"app_name": app, "route": "/app"}]}
                with patch.dict(sys.modules, {"frappe": SimpleNamespace(conf={"evolve_profile": profile})}):
                    branding.extend_bootinfo(boot)
                    context = branding.update_website_context({"boot": {"language": "en"}})
                self.assertEqual(boot["app_data"][0]["app_name"], app)
                self.assertEqual(boot["app_data"][0]["app_title"], expected)
                self.assertEqual(context["boot"]["evolve_branding"]["name"], expected)
                self.assertEqual(context["boot"]["language"], "en")


if __name__ == "__main__":
    unittest.main()

